import asyncio
from playwright.async_api import async_playwright
import json
import urllib.parse

async def inspect_dom():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        query = "milk"
        
        # Blinkit
        page = await context.new_page()
        await page.goto(f"https://blinkit.com/s/?q={urllib.parse.quote(query)}", wait_until="domcontentloaded", timeout=15000)
        await page.wait_for_timeout(4000)
        
        blinkit_prices = await page.evaluate('''() => {
            return Array.from(document.querySelectorAll('*'))
                .filter(el => el.children.length === 0 && (el.textContent.includes('₹') || el.textContent.includes('Rs')))
                .slice(0, 5).map(el => {
                    let parent = el.parentElement;
                    let i = 0;
                    while(parent && i < 5) {
                        if(parent.innerText && parent.innerText.includes('ADD')) return parent.innerText.replace(/\\n/g, ' | ');
                        parent = parent.parentElement;
                        i++;
                    }
                    return "NO ADD: " + el.parentElement.parentElement.innerText.replace(/\\n/g, ' | ');
                });
        }''')
        print(f"Blinkit Prices: {blinkit_prices}")
        await page.close()
        
        # Swiggy
        page = await context.new_page()
        await page.goto(f"https://www.swiggy.com/instamart/search?query={urllib.parse.quote(query)}", wait_until="domcontentloaded", timeout=15000)
        await page.wait_for_timeout(4000)
        swiggy_prices = await page.evaluate('''() => {
            return Array.from(document.querySelectorAll('*'))
                .filter(el => el.children.length === 0 && (el.textContent.includes('₹') || el.textContent.includes('Rs')))
                .slice(0, 5).map(el => {
                    let parent = el.parentElement;
                    let i = 0;
                    while(parent && i < 5) {
                        if(parent.innerText && parent.innerText.includes('ADD')) return parent.innerText.replace(/\\n/g, ' | ');
                        parent = parent.parentElement;
                        i++;
                    }
                    return "NO ADD: " + el.parentElement.parentElement.innerText.replace(/\\n/g, ' | ');
                });
        }''')
        print(f"Swiggy Prices: {swiggy_prices}")
        await page.close()
        
        await browser.close()

if __name__ == "__main__":
    asyncio.run(inspect_dom())
