
import csv
import io
import json
import os
import re
import urllib.request
from decimal import Decimal, InvalidOperation

products = []
seen = set()

for number in range(1, 11):
    feed_url = os.getenv(f"FEED_URL_{number}", "").strip()
    if not feed_url:
        continue

    if not feed_url.startswith("https://"):
        print(f"Skipping feed {number}: HTTPS required")
        continue

    try:
        request = urllib.request.Request(
            feed_url,
            headers={"User-Agent": "LuxuryDealsFinder/1.0"}
        )
        with urllib.request.urlopen(request, timeout=30) as response:
            content = response.read(10_000_001)

        if len(content) > 10_000_000:
            raise ValueError("Feed too large")

        reader = csv.DictReader(
            io.StringIO(content.decode("utf-8-sig"))
        )

        for row in reader:
            title = (row.get("title") or "").strip()
            affiliate_url = (row.get("affiliate_url") or "").strip()
            currency = (row.get("currency") or "").strip().upper()

            try:
                price = Decimal((row.get("price") or "").strip())
            except InvalidOperation:
                continue

            if not title or price <= 0:
                continue
            if not re.fullmatch(r"[A-Z]{3}", currency):
                continue
            if not affiliate_url.startswith("https://"):
                continue

            if affiliate_url in seen:
                continue
            seen.add(affiliate_url)

            original = (row.get("original_price") or "").strip()
            try:
                original_price = float(Decimal(original)) if original else None
            except InvalidOperation:
                original_price = None

            product = {
                "title": title,
                "brand": (row.get("brand") or "").strip(),
                "price": float(price),
                "currency": currency,
                "original_price": original_price,
                "affiliate_url": affiliate_url,
                "image_url": (row.get("image_url") or "").strip(),
                "retailer": (row.get("retailer") or "").strip(),
                "availability": (row.get("availability") or "").strip(),
                "condition": (row.get("condition") or "").strip(),
                "gtin": (row.get("gtin") or "").strip(),
                "mpn": (row.get("mpn") or "").strip(),
                "category": (row.get("category") or "").strip(),
                "region": (row.get("region") or "").strip()
            }
            products.append(product)

    except Exception as error:
        print(f"Feed {number} could not be imported: {error}")

with open("products.json", "w", encoding="utf-8") as file:
    json.dump(products, file, indent=2, ensure_ascii=False)

print(f"Imported {len(products)} valid offers.")
