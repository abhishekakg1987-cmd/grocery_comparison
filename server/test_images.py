import urllib.request
import json

try:
    resp = urllib.request.urlopen("http://127.0.0.1:8000/api/search?q=milk")
    data = json.load(resp)
    for r in data.get("results", [])[:10]:
        print(f"[{r['platform']}] Img: {r.get('image', 'N/A')[:60]}... URL: {r.get('image')}")
except Exception as e:
    print(e)
