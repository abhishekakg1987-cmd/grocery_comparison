import asyncio
import urllib.request, json
from playwright.async_api import async_playwright
from playwright_stealth import Stealth
import sys, os

sys.path.insert(0, os.path.dirname(__file__))
from scrapers.bigbasket import scrape_bigbasket
from scrapers.swiggy import scrape_swiggy

async def main():
    try:
        loc = json.loads(urllib.request.urlopen("http://ip-api.com/json", timeout=2).read())
        lat, lon = loc['lat'], loc['lon']
    except:
        lat, lon = 28.6139, 77.2090

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=False,
            args=["--disable-blink-features=AutomationControlled"]
        )
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            permissions=["geolocation"],
            geolocation={"latitude": lat, "longitude": lon}
        )

        results_bb, results_sw = await asyncio.gather(
            scrape_bigbasket(context, "milk"),
            scrape_swiggy(context, "milk"),
            return_exceptions=True
        )
        
        print(f"BigBasket: {len(results_bb) if isinstance(results_bb, list) else results_bb}")
        print(f"Swiggy: {len(results_sw) if isinstance(results_sw, list) else results_sw}")
        
        if isinstance(results_bb, list):
            for r in results_bb: print(" BB:", r['name'], r['price'])
        
        if isinstance(results_sw, list):
            for r in results_sw: print(" SW:", r['name'], r['price'])

        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
