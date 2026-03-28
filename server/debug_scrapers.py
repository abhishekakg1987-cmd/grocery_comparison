import asyncio
from playwright.async_api import async_playwright
import json
import urllib.parse

async def debug_scrapers():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        
        query = "milk"
        
        platforms = [
            ("Blinkit", f"https://blinkit.com/s/?q={urllib.parse.quote(query)}"),
            ("BigBasket", f"https://www.bigbasket.com/ps/?q={urllib.parse.quote(query)}&nc=as&sort=pricelth"),
            ("Swiggy", f"https://www.swiggy.com/instamart/search?query={urllib.parse.quote(query)}")
        ]
        
        results = {}
        for name, url in platforms:
            page = await context.new_page()
            try:
                await page.goto(url, wait_until="domcontentloaded", timeout=15000)
                await page.wait_for_timeout(4000)
                html = await page.content()
                
                # Check for common bot blocks
                bot_block = False
                if "access denied" in html.lower() or "verify you are human" in html.lower() or "captcha" in html.lower() or "security check" in html.lower():
                    bot_block = True
                    
                text_len = len(html)
                title = await page.title()
                
                results[name] = {
                    "url": url,
                    "bot_block": bot_block,
                    "html_length": text_len,
                    "title": title,
                    "snippet": html[:500]
                }
            except Exception as e:
                results[name] = {"error": str(e)}
            finally:
                await page.close()
                
        with open("debug_results.json", "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2)
            
        await browser.close()

if __name__ == "__main__":
    asyncio.run(debug_scrapers())
