import asyncio
import urllib.parse
from playwright.async_api import BrowserContext
from playwright_stealth import Stealth

async def scrape_bigbasket(context: BrowserContext, query: str):
    page = await context.new_page()
    await Stealth().apply_stealth_async(page)
    url = f"https://www.bigbasket.com/ps/?q={urllib.parse.quote(query)}&nc=as&sort=pricelth"
    results = []
    
    try:
        await page.goto(url, wait_until="domcontentloaded", timeout=15000)
        await page.wait_for_timeout(4000)
        
        # Check if BigBasket redirected us to homepage (Akamai bot block)
        current_url = page.url
        print(f"BigBasket landed on: {current_url}")
        if '/ps/?q=' not in current_url:
            print("BigBasket: Got redirected to homepage, retrying...")
            await page.goto(url, wait_until="domcontentloaded", timeout=15000)
            await page.wait_for_timeout(5000)
            current_url = page.url
            print(f"BigBasket retry landed on: {current_url}")
        
        title = await page.title()
        body_snippet = await page.evaluate("() => document.body.innerText.slice(0, 200)")
        print(f"BigBasket title: {title}")
        print(f"BigBasket snippet: {body_snippet[:120]}")
        
        items = await page.evaluate('''() => {
            // Target li elements in the product grid that contain an image (actual product cards)
            const allLi = Array.from(document.querySelectorAll('li'));
            const productCards = allLi.filter(li => {
                const img = li.querySelector('img');
                if (!img) return false;
                const src = img.src || img.getAttribute('src') || '';
                if (!src || src.includes('data:image') || src.includes('.svg')) return false;
                const text = li.innerText || '';
                // Must have a price with ₹ sign and not be a category/filter element
                return (text.includes('₹') || text.includes('Rs')) && !text.includes('Less than') && !text.includes('and above');
            });

            const extracted = [];
            for (let card of productCards) {
                if (extracted.length >= 5) break;
                const img = card.querySelector('img');
                let src = '';
                if (img) {
                    src = img.src || img.getAttribute('src') || img.srcset || img.getAttribute('srcset') || '';
                    if (src.includes(' ')) src = src.split(' ')[0].trim();
                }
                extracted.push({ text: card.innerText, img: src });
            }
            return extracted;
        }''')
        
        for i, data in enumerate(items):
            lines = data['text'].split('\n')
            # Find selling price - first ₹ line that isn't just MRP label
            price = "₹"
            price_lines = [l.strip() for l in lines if ('₹' in l or 'Rs' in l) and l.strip()]
            if price_lines:
                price = price_lines[0]
            
            skip_terms = {"ADD", "GET", "SPONSORED", "BEST SELLER", "OUT OF STOCK", "NEW", "MUST TRY"}
            name_parts = []
            for line in lines:
                l = line.strip()
                if not l: continue
                upper_l = l.upper()
                if any(term in upper_l for term in ["MINS", " MIN ", "OFF", "₹", "RS "]) or upper_l in skip_terms:
                    continue
                name_parts.append(l)
                if len(name_parts) == 2:
                    break
            name = " - ".join(name_parts) if name_parts else f"BigBasket Item {i+1}"
            
            results.append({
                "name": name,
                "price": price,
                "quantity": "",
                "image": data['img'],
                "platform": "BigBasket",
                "link": url
            })
            
    except Exception as e:
        print(f"BigBasket error: {e}")
    finally:
        await page.close()
        
    return results
