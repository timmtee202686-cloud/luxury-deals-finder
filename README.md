# Luxury Deals Finder — zero-budget starter

This is the next-stage static website package. It includes:
- Responsive worldwide luxury-offer search page.
- Search, category shortcuts, region filter and price sorting.
- Product cards showing retailer, currency, condition, availability and feed-import timestamp.
- A CSV feed importer that only accepts HTTPS affiliate/tracking URLs and valid positive prices.
- A GitHub Actions workflow scheduled every six hours to refresh configured feeds.
- Affiliate disclosure and careful pricing/coverage language.

## Important: what is and isn't automatic

The website does not have any affiliate accounts or retailer feeds connected yet. It does not contain invented products, fake discounts or sample affiliate links. The catalog will remain empty until you are accepted by networks/retailers and configure their authorized feeds.

The included importer is a generic CSV adapter. Affiliate networks may provide CSV, XML, JSON, APIs, or custom formats. Some feeds require authentication or have field names/terms that need a network-specific adapter. Do not use scraping or a retailer's feed unless its agreement permits this use.

The importer labels the timestamp as a feed import time, not an independent verification of the retailer's checkout price. It does not guarantee a global lowest price. Currency conversion is intentionally omitted: prices in different currencies are not ranked against each other.

## Zero-cost launch path

Use **Cloudflare Pages** for hosting, not GitHub Pages. GitHub explicitly says Pages is not intended or allowed for websites primarily directed at facilitating commercial transactions, so it is not the right host for this affiliate business.

1. Create a free GitHub account and a **public** repository named `luxury-deals-finder`. Upload the contents of this folder to the repository root. Keep `.github/workflows/refresh-offers.yml` in place. The repository is public, so do not commit private feed URLs, API keys, personal information or other secrets.
2. Create a free Cloudflare account and open **Workers & Pages → Create → Pages → Connect to Git**.
3. Connect the GitHub repository. Choose the production branch `main`, framework preset **None**, and leave the build command blank. Set the output directory to `/` (the repository root).
4. Deploy. Cloudflare gives the site a free `*.pages.dev` address. A custom domain is not needed.
5. In GitHub repository Settings → Secrets and variables → Actions, add each approved partner feed URL as a repository secret named `FEED_URL_1`, `FEED_URL_2`, etc. Never commit private feed URLs or API keys into files.
6. Add optional repository variables `FEED_NAME_1`, `FEED_REGION_1`, `FEED_CURRENCY_1`, etc. Region examples: US, CA, GB, EU, AU, GLOBAL. Currency must be ISO 4217, e.g. USD, CAD, GBP, EUR, AUD.
7. Run Actions → Refresh retailer offers → Run workflow once to test. It then runs every six hours. When the workflow commits an updated `products.json`, Cloudflare Pages rebuilds and republishes the site from GitHub.
8. Check the deployed page. It will show offers only after a feed is accepted and the feed rows pass validation.

GitHub Actions is used only for scheduled feed importing and committing the public product catalog. Cloudflare Pages hosts the commercial website. The free GitHub Actions runner allowance depends on repository visibility and account plan; this starter assumes a public repository. Check current plan limits before relying on scheduled automation.

## Affiliate application order

Apply only with accurate information and your real public site URL:
- CJ: https://www.cj.com/join
- Rakuten Advertising: https://rakutenadvertising.com/
- impact.com: https://impact.com/partner/
- Amazon Associates: https://affiliate-program.amazon.com/

Approval is not guaranteed. A network account is not the same as acceptance into each advertiser's program. Some advertisers require traffic, editorial content, geographic eligibility, or other checks. Amazon has separate country programs; apply individually where eligible.

## CSV feed expectations

The generic importer attempts to detect common column names for:
- title / product_name
- price / sale_price
- currency / currency_code
- affiliate_url / tracking_url / deep_link / click_url
- retailer / merchant
- image_url / image_link
- brand, original_price, availability, condition, gtin/ean/upc, mpn, region/country

A row is ignored if it has no title, no positive price, invalid currency, or no HTTPS affiliate destination. Check the partner's feed license and terms before using product images or displaying prices.

## Before promoting the site

- Add a real contact address and privacy policy.
- Add your affiliate disclosure where visitors can see it before they click.
- Add country-specific shipping/tax/duty information where relevant.
- Make original buying guides and editorial content. Do not mass-publish thin or auto-generated pages just to target search phrases.
- Verify feed accuracy, stock, link tracking and retailer permissions.
- Submit the site to Google Search Console after deployment and submit the sitemap if you add one. Ranking is never guaranteed.

## Known limitations of this zero-cost MVP

- No account, no analytics dashboard, no email alerts, no checkout and no product authentication.
- No product feed is bundled; partner approval and credentials are needed.
- Generic importer supports CSV only. Partner-specific adapters may be needed.
- The six-hour schedule is a target, not a real-time guarantee.
- Prices from different currencies are displayed in their source currency, not normalized.
- “Lowest” means lowest among comparable feed offers actually available in the catalog, not every seller on the internet.
