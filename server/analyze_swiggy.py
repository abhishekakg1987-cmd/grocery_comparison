import asyncio
from playwright.async_api import async_playwright
import urllib.parse
import json

async def analyze_swiggy():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        query = "milk"
        page = await context.new_page()
        await page.goto(f"https://www.swiggy.com/instamart/search?query={urllib.parse.quote(query)}", wait_until="domcontentloaded", timeout=15000)
        await page.wait_for_timeout(4000)
        
        swiggy_data = await page.evaluate('''() => {
            return document.body.innerText.substring(0, 3000);
        }''')
        print(f"Swiggy Milk Items:\\n{json.dumps(swiggy_data, indent=2)}")
        await page.close()
        await browser.close()

if __name__ == "__main__":
    asyncio.run(analyze_swiggy())
