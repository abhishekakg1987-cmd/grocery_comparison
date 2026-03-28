import asyncio
import urllib.parse
from playwright.async_api import BrowserContext
from playwright_stealth import Stealth

async def scrape_swiggy(context: BrowserContext, query: str):
    page = await context.new_page()
    await Stealth().apply_stealth_async(page)
    url = f"https://www.swiggy.com/instamart/search?custom_back=true&query={urllib.parse.quote(query)}"
    results = []
    
    try:
        await page.goto(url, wait_until="domcontentloaded", timeout=15000)
        await page.wait_for_timeout(4000)
        
        # Detect Swiggy's "Something went wrong" error page and retry once
        page_text = await page.evaluate("() => document.body.innerText")
        if "Something went wrong" in page_text or "went wrong" in page_text:
            print("Swiggy: Retrying after error page...")
            await page.reload(wait_until="domcontentloaded", timeout=15000)
            await page.wait_for_timeout(4000)
        
        items = await page.evaluate('''() => {
            const priceEls = Array.from(document.querySelectorAll('*')).filter(el => 
                el.children.length === 0 && el.textContent.includes('₹')
            );
            
            const uniqueCards = new Set();
            const extracted = [];
            
            for(let el of priceEls) {
                if(extracted.length >= 3) break;
                
                let parent = el.parentElement;
                let limit = 7;
                let foundImg = null;
                
                while(parent && limit > 0) {
                    const media = parent.querySelectorAll('img, source');
                    for(let m of media) {
                        let src = m.src || m.getAttribute('src') || m.srcset || m.getAttribute('srcset') || '';
                        if (src.includes(' ')) src = src.split(' ')[0].trim();
                        if(src && src.startsWith('http') && !src.includes('data:image') && !src.includes('.svg')) {
                            foundImg = src;
                            break;
                        }
                    }
                    if (foundImg) break;
                    parent = parent.parentElement;
                    limit--;
                }
                
                if(parent && !uniqueCards.has(parent)) {
                    uniqueCards.add(parent);
                    const text = parent.innerText;
                    extracted.push({
                        text: text,
                        img: foundImg || ''
                    });
                }
            }
            return extracted;
        }''')
        
        for i, data in enumerate(items):
            lines = data['text'].split('\n')
            price = "₹"
            for line in lines:
                if '₹' in line:
                    price = line.strip()
                    break
                    
            name = f"Swiggy Item {i+1}"
            for line in lines:
                l = line.strip()
                if not l: continue
                upper_l = l.upper()
                if upper_l in ["ADD", "GET"] or "MINS" in upper_l or " MIN " in upper_l or "OFF" in upper_l or "₹" in l or "RS " in upper_l or upper_l in ["BEST SELLER", "SPONSORED", "OUT OF STOCK", "NEW", "MUST TRY"]:
                    continue
                name = l
                break
            
            results.append({
                "name": name,
                "price": price,
                "quantity": "",
                "image": data['img'],
                "platform": "Swiggy",
                "link": url
            })
            
    except Exception as e:
        print(f"Swiggy error: {e}")
    finally:
        await page.close()
        
    return results
