import asyncio
import urllib.parse
from playwright.async_api import async_playwright
from playwright_stealth import Stealth
import urllib.request
import json

async def main():
    try:
        loc = json.loads(urllib.request.urlopen("http://ip-api.com/json").read())
        lat, lon = loc['lat'], loc['lon']
        city = loc.get('city', 'New Delhi')
    except:
        lat, lon = 28.6139, 77.2090
        city = 'New Delhi'
        
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=[
                "--disable-blink-features=AutomationControlled"
            ]
        )
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            geolocation={"latitude": lat, "longitude": lon},
            permissions=["geolocation"]
        )
        page = await context.new_page()
        await Stealth().apply_stealth_async(page)
        
        # Inject cookie or local storage by visiting a non-403 page or just setting it on the domain
        # Wait, you can only set localStorage for a domain after navigating to it.
        # So we go to /instamart first (which doesn't 403 unlike root)
        print("Navigating to /instamart to set local storage...")
        await page.goto("https://www.swiggy.com/instamart", wait_until="domcontentloaded", timeout=20000)
        
        # Set local storage using script
        await page.evaluate(f"""() => {{
            window.localStorage.setItem('userLocation', JSON.stringify({{
                address: '{city}',
                lat: {lat},
                lng: {lon},
                id: '',
                annotation: '',
                name: '{city}'
            }}));
        }}""")
        
        # Now go directly to search
        query = "Milk"
        url = f"https://www.swiggy.com/instamart/search?custom_back=true&query={urllib.parse.quote(query)}"
        print(f"Navigating to Swiggy search: {url}")
        
        await page.goto(url, wait_until="domcontentloaded", timeout=20000)
        await page.wait_for_timeout(5000)
        await page.screenshot(path="swiggy_final_test.png", full_page=False)
        print("Swiggy test finished")
        
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
