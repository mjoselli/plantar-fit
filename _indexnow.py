#!/usr/bin/env python3
"""Tell Bing and the other IndexNow engines (Yandex, Seznam, Naver…) that the site changed. Run after pushing:
python3 _indexnow.py            all URLs in sitemap.xml, plus llms.txt
python3 _indexnow.py URL …      just these
The key file (<KEY>.txt) must stay published in the site root. Google doesn't use IndexNow: use Search Console."""
import json, re, sys, urllib.request

KEY = "7433582055014e8ffcb475c062d6e77b"
SITE = "https://mjoselli.github.io/plantar-fit/"
urls = sys.argv[1:] or re.findall(r"<loc>([^<]+)</loc>", open(__file__.rsplit("/", 1)[0] + "/sitemap.xml" if "/" in __file__ else "sitemap.xml").read()) + [SITE + "llms.txt"]
body = json.dumps({"host": "mjoselli.github.io", "key": KEY, "keyLocation": f"{SITE}{KEY}.txt", "urlList": urls}).encode()
req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body, headers={"Content-Type": "application/json; charset=utf-8"})
try:
    print(len(urls), "URLs ->", urllib.request.urlopen(req).status)  # 200 or 202 = accepted
except urllib.error.HTTPError as e:
    print(len(urls), "URLs ->", e.code, e.read().decode()[:300])
