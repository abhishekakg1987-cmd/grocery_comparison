import asyncio
import urllib.request, json
from playwright.async_api import async_playwright
from playwright_stealth import Stealth
import sys, os

# Simulate running scrape_bigbasket in isolation, using the same context setup as runner.py
sys.path.insert(0, os.path.dirname(__file__))
from scrapers.bigbasket import scrape_bigbasket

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

        results = await scrape_bigbasket(context, "milk")
        print(f"BigBasket results: {len(results)}")
        for r in results:
            print(r)
            print()

        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
