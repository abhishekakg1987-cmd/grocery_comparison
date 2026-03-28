import asyncio
from playwright.async_api import async_playwright
from playwright_stealth import Stealth

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=[
                "--disable-blink-features=AutomationControlled",
                "--disable-infobars",
                "--no-sandbox"
            ]
        )
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            viewport={"width": 1280, "height": 720}
        )
        
        print("Testing BigBasket with Headless=False...")
        page = await context.new_page()
        await Stealth().apply_stealth_async(page)
        
        await page.goto("https://www.bigbasket.com/ps/?q=milk&sort=pricelth", wait_until="domcontentloaded", timeout=20000)
        await page.wait_for_timeout(5000)
        await page.screenshot(path="bigbasket_debug.png", full_page=False)
        print("Bigbasket done.")

        print("Testing Swiggy with Headless=False...")
        page2 = await context.new_page()
        await Stealth().apply_stealth_async(page2)
        
        await page2.goto("https://www.swiggy.com/instamart/search?query=milk", wait_until="domcontentloaded", timeout=20000)
        await page2.wait_for_timeout(5000)
        await page2.screenshot(path="swiggy_debug.png", full_page=False)
        print("Swiggy done.")

        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
