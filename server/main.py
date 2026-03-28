import asyncio
from fastapi import FastAPI, Query
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os
from pydantic import BaseModel
from typing import List

# Import our scrapers (we will create these)
# from scrapers.blinkit import scrape_blinkit
# from scrapers.zepto import scrape_zepto
# from scrapers.bigbasket import scrape_bigbasket
# from scrapers.swiggy import scrape_swiggy

app = FastAPI(title="Vedarsh Grocery Price Compare API")

# Serve the frontend statically
CLIENT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "client")

class ItemResult(BaseModel):
    name: str
    price: str
    image: str
    quantity: str
    platform: str
    link: str

# Since playwright can act up, we provide a unified scrape function
async def unified_scrape(query: str):
    # This will be replaced with actual parallel playwright calls
    results = []
    
    # Example structure:
    # results = await asyncio.gather(
    #     scrape_blinkit(query),
    #     scrape_zepto(query),
    #     scrape_bigbasket(query),
    #     scrape_swiggy(query)
    # )
    
    # Flatten results
    # flat_results = [item for sublist in results for item in sublist]
    # return flat_results
    return []

@app.get("/api/search")
async def search_groceries(
    q: str = Query(..., description="The query string (e.g., 'milk')"),
    lat: float = Query(None, description="User latitude"),
    lon: float = Query(None, description="User longitude")
):
    try:
        from scrapers.runner import run_all_scrapers
        results = await run_all_scrapers(q, lat=lat, lon=lon)
        return {"results": results}
    except Exception as e:
        print(f"Error during scraping: {e}")
        return {"results": [], "error": str(e)}

@app.get("/")
async def serve_index():
    return FileResponse(os.path.join(CLIENT_DIR, "index.html"))

# Mount the static files so styles.css and scripts.js can be served
app.mount("/", StaticFiles(directory=CLIENT_DIR), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
