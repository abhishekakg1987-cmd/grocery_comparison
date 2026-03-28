import asyncio
from playwright.async_api import async_playwright
from playwright_stealth import Stealth

async def test_platforms():
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=["--disable-blink-features=AutomationControlled"]
        )
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        
        platforms = [
            ("Blinkit", "https://blinkit.com/s/?q=milk"),
            ("Zepto", "https://www.zepto.com/search?query=milk"),
            ("BigBasket", "https://www.bigbasket.com/ps/?q=milk&sort=pricelth"),
            ("Swiggy", "https://www.swiggy.com/instamart/search?query=milk")
        ]
        
        for name, url in platforms:
            page = await context.new_page()
            await Stealth().apply_stealth_async(page)
            try:
                print(f"Navigating to {name}...")
                await page.goto(url, wait_until="domcontentloaded", timeout=15000)
                await page.wait_for_timeout(4000)
                
                # Take a screenshot to see if it loaded or blocked
                await page.screenshot(path=f"{name.lower()}_test.png")
                
                # Execute JS to find common structures
                html_snippet = await page.evaluate("document.body.innerHTML.substring(0, 1000)")
                print(f"[{name}] Success!")
                
                # Get elements containing '₹'
                rupees = await page.evaluate('''() => {
                    return Array.from(document.querySelectorAll('*'))
                        .filter(el => el.children.length === 0 && (el.textContent.includes('₹') || el.textContent.includes('Rs')))
                        .slice(0, 3)
                        .map(el => {
                            // Find closest parent that looks like a card
                            let parent = el.parentElement;
                            let limit = 5;
                            while(parent && limit > 0) {
                                if(parent.querySelector('img')) break;
                                parent = parent.parentElement;
                                limit--;
                            }
                            return parent ? parent.innerText.replace(/\\n/g, ' | ') : el.textContent;
                        });
                }''')
                print(f"[{name}] Sample Item texts: {rupees}")
                
            except Exception as e:
                print(f"[{name}] Failed: {e}")
            finally:
                await page.close()
                
        await browser.close()

if __name__ == "__main__":
    asyncio.run(test_platforms())
