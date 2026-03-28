import asyncio
from playwright.async_api import BrowserContext
from typing import List, Dict

from .blinkit import scrape_blinkit
from .zepto import scrape_zepto
from .bigbasket import scrape_bigbasket
from .swiggy import scrape_swiggy

async def run_all_scrapers(query: str, lat: float = None, lon: float = None) -> List[Dict]:
    from playwright.async_api import async_playwright
    import urllib.request
    import json
    
    if lat is None or lon is None:
        # Fall back to IP-based location if GPS not provided by browser
        try:
            loc = json.loads(urllib.request.urlopen("http://ip-api.com/json", timeout=2).read())
            lat, lon = loc['lat'], loc['lon']
        except:
            lat, lon = 28.6139, 77.2090
    
    print(f"Using location: lat={lat:.4f}, lon={lon:.4f}")
    
    LAUNCH_ARGS = ["--disable-blink-features=AutomationControlled"]
    UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    
    async with async_playwright() as p:
        # Browser for Blinkit, Zepto, Swiggy
        browser1 = await p.chromium.launch(headless=False, args=LAUNCH_ARGS)
        context1 = await browser1.new_context(
            user_agent=UA,
            permissions=["geolocation"],
            geolocation={"latitude": lat, "longitude": lon}
        )
        
        # Separate browser for BigBasket to avoid Akamai cross-session detection
        browser2 = await p.chromium.launch(headless=False, args=LAUNCH_ARGS)
        context2 = await browser2.new_context(
            user_agent=UA,
            permissions=["geolocation"],
            geolocation={"latitude": lat, "longitude": lon}
        )
        
        # Run in parallel - BigBasket on its own isolated browser
        tasks = [
            scrape_blinkit(context1, query),
            scrape_zepto(context1, query),
            scrape_bigbasket(context2, query),
            scrape_swiggy(context1, query)
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        await browser1.close()
        await browser2.close()
        
        flat_results = []
        for res in results:
            if isinstance(res, list):
                flat_results.extend(res)
            elif isinstance(res, Exception):
                print(f"Scraper error: {res}")
                
        return flat_results
