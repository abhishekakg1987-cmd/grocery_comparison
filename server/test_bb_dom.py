import asyncio
import urllib.parse
from playwright.async_api import async_playwright
from playwright_stealth import Stealth

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=False,
            args=["--disable-blink-features=AutomationControlled"]
        )
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = await context.new_page()
        await Stealth().apply_stealth_async(page)
        
        url = f"https://www.bigbasket.com/ps/?q={urllib.parse.quote('milk')}&nc=as&sort=pricelth"
        await page.goto(url, wait_until="domcontentloaded", timeout=20000)
        await page.wait_for_timeout(5000)
        
        # Debug: check exactly what img.src vs srcset looks like for li product cards
        debug = await page.evaluate("""() => {
            const allLi = Array.from(document.querySelectorAll('li'));
            const results = [];
            for (let li of allLi) {
                const img = li.querySelector('img');
                if (!img) continue;
                const src = img.src;
                const srcset = img.getAttribute('srcset') || img.srcset || '';
                const text = li.innerText || '';
                const hasPrice = text.includes('₹') || text.includes('Rs');
                if (!hasPrice) continue;
                results.push({
                    src: src ? src.slice(0, 80) : '(empty)',
                    srcset: srcset ? srcset.slice(0, 80) : '(empty)',
                    isDataImg: src && src.includes('data:image'),
                    isSvg: src && src.includes('.svg'),
                    text: text.slice(0, 100)
                });
                if (results.length >= 4) break;
            }
            return results;
        }""")
        
        for r in debug:
            print(r)
            print()
        
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
