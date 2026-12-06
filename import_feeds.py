#!/usr/bin/env python3
"""Import authorized CSV affiliate feeds into products.json.

Configure FEED_URL_1..FEED_URL_5 as GitHub Actions secrets.
Optional FEED_NAME_n, FEED_REGION_n, FEED_CURRENCY_n.
Only partner-provided feeds are supported by this generic starter adapter.
A network-specific XML/JSON/API adapter may be needed for some affiliate networks.
"""
import csv, io, json, os, re, sys
from datetime import datetime, timezone
from urllib.request import Request, urlopen
from urllib.parse import urlparse

OUT = "products.json"
MAX_BYTES = 30 * 1024 * 1024

ALIASES = {
 "title": ["title","product_name","name","product title","item_name"],
 "brand": ["brand","brand_name","manufacturer"],
 "price": ["price","sale_price","current_price","amount"],
 "currency": ["currency","price_currency","currency_code"],
 "original_price": ["original_price","rrp","regular_price","list_price","was_price"],
 "affiliate_url": ["affiliate_url","tracking_url","deep_link","click_url","link","url"],
 "image_url": ["image_url","image_link","image","imageurl"],
 "retailer": ["retailer","merchant","merchant_name","store","advertiser"],
 "availability": ["availability","stock_status","in_stock"],
 "condition": ["condition","item_condition"],
 "gtin": ["gtin","ean","upc","barcode"],
 "mpn": ["mpn","manufacturer_part_number","sku"],
 "category": ["category","product_type"],
 "product_id": ["product_id","id","offer_id","sku"],
 "updated_at": ["updated_at","last_updated","feed_date","modified"],
 "region": ["region","market","country","country_code"],
}
def norm(s): return re.sub(r"[^a-z0-9]+","_",str(s or "").strip().lower()).strip("_")
def get(row, key, default=""):
    normalized={norm(k):v for k,v in row.items()}
    for alias in ALIASES[key]:
        if norm(alias) in normalized and str(normalized[norm(alias)]).strip():
            return str(normalized[norm(alias)]).strip()
    return default
def valid_http(url):
    try:
        p=urlparse(url)
        return p.scheme=="https" and bool(p.netloc)
    except Exception: return False
def parse_price(s):
    s=str(s or "").strip().replace(",","")
    m=re.search(r"\d+(?:\.\d{1,4})?",s)
    return float(m.group()) if m else None
def load_feed(n):
    url=os.getenv(f"FEED_URL_{n}","").strip()
    if not url: return []
    if not valid_http(url):
        print(f"Feed {n}: skipped; URL must be HTTPS",file=sys.stderr); return []
    req=Request(url,headers={"User-Agent":"LuxuryDealsFinderFeedImporter/1.0"})
    with urlopen(req,timeout=45) as r:
        raw=r.read(MAX_BYTES+1)
    if len(raw)>MAX_BYTES: raise ValueError(f"Feed {n} exceeds 30 MB limit")
    text=raw.decode("utf-8-sig",errors="replace")
    dialect=csv.Sniffer().sniff(text[:8192], delimiters=",\t;|")
    rows=csv.DictReader(io.StringIO(text),dialect=dialect)
    imported=[]
    default_region=os.getenv(f"FEED_REGION_{n}","GLOBAL").upper()
    default_currency=os.getenv(f"FEED_CURRENCY_{n}","").upper()
    default_retailer=os.getenv(f"FEED_NAME_{n}",f"Partner feed {n}")
    now=datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00","Z")
    for row in rows:
        title=get(row,"title")
        price=parse_price(get(row,"price"))
        affiliate=get(row,"affiliate_url")
        if not title or price is None or price<=0 or not valid_http(affiliate):
            continue
        currency=get(row,"currency",default_currency).upper()
        if not re.fullmatch(r"[A-Z]{3}",currency or ""): continue
        image=get(row,"image_url")
        if image and not valid_http(image): image=""
        item={
          "product_id":get(row,"product_id"),
          "title":title[:240],
          "brand":get(row,"brand"),
          "price":round(price,2),
          "currency":currency,
          "original_price":parse_price(get(row,"original_price")),
          "affiliate_url":affiliate,
          "image_url":image,
          "retailer":get(row,"retailer",default_retailer),
          "availability":get(row,"availability","Not supplied by feed"),
          "condition":get(row,"condition","Not supplied by feed"),
          "gtin":get(row,"gtin"),
          "mpn":get(row,"mpn"),
          "category":get(row,"category"),
          "region":get(row,"region",default_region).upper(),
          "updated_at":now,
          "feed_imported_at":now
        }
        if item["original_price"] is not None:
            item["original_price"]=round(item["original_price"],2)
        imported.append(item)
    print(f"Feed {n}: imported {len(imported)} eligible rows")
    return imported

def main():
    products=[]
    for n in range(1,6):
        try: products.extend(load_feed(n))
        except Exception as e: print(f"Feed {n} error: {e}",file=sys.stderr)
    # Deduplicate by partner product ID + retailer; otherwise tracked URL.
    unique={}
    for p in products:
        key=(p["retailer"].lower(),p["product_id"] or p["affiliate_url"])
        unique[key]=p
    result={"generated_at":datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00","Z"),
            "products":list(unique.values())}
    with open(OUT,"w",encoding="utf-8") as f: json.dump(result,f,ensure_ascii=False,indent=2)
    print(f"Wrote {len(result['products'])} offers to {OUT}")
if __name__=="__main__": main()
