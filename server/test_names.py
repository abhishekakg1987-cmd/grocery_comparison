import urllib.request
import json
import sys

try:
    resp = urllib.request.urlopen("http://127.0.0.1:8000/api/search?q=milk")
    data = json.load(resp)
    for r in data.get("results", [])[:10]:
        print(f"--- {r['platform']} ---")
        print(repr(r['name']))
        # We need to see the raw text if possible, but the API doesn't return it.
        # So we can't see the full text unless we modify the server temporarily or guess.
        # I'll just print name and price.
        print(f"Name: {r['name']}")
        print(f"Price: {r['price']}")
except Exception as e:
    print(e)
