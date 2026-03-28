import asyncio
import urllib.parse
from playwright.async_api import BrowserContext
from playwright_stealth import Stealth

async def scrape_zepto(context: BrowserContext, query: str):
    page = await context.new_page()
    await Stealth().apply_stealth_async(page)
    url = f"https://www.zepto.com/search?query={urllib.parse.quote(query)}"
    results = []
    
    try:
        await page.goto(url, wait_until="domcontentloaded", timeout=15000)
        await page.wait_for_timeout(3000)
        
        # Zepto price typically starts with ₹
        items = await page.evaluate('''() => {
            const rupeeEls = Array.from(document.querySelectorAll('*')).filter(el => 
                el.children.length === 0 && el.textContent.includes('₹')
            );
            
            const uniqueCards = new Set();
            const extracted = [];
            
            for(let el of rupeeEls) {
                if(extracted.length >= 3) break;
                
                let parent = el.parentElement;
                let limit = 6;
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
            # Try to grab price from text
            lines = data['text'].split('\n')
            price = "₹XX"
            for line in lines:
                if '₹' in line:
                    price = line.strip()
                    break
                    
            name = f"Zepto Item {i+1}"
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
                "platform": "Zepto",
                "link": url
            })
            
    except Exception as e:
        print(f"Zepto error: {e}")
    finally:
        await page.close()
        
    return results
