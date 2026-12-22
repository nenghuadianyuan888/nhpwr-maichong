#!/usr/bin/env python3
"""IndexNow 推送：读取 sitemap，把 URL 批量提交给 Bing / Yandex / Seznam / Naver。
用法：python3 scripts/indexnow.py [--dry]
"""
import os, re, sys, json, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOST = "maichong.nhpwr.com"
KEY = "63c7cb0acafe847ea3d5583f7238623a"

def sitemap_urls():
    urls = []
    for fn in os.listdir(ROOT):
        if fn.startswith("sitemap") and fn.endswith(".xml"):
            txt = open(os.path.join(ROOT, fn), encoding="utf-8").read()
            urls += re.findall(r"<loc>(.*?)</loc>", txt)
    # 只保留页面 URL，排除 sitemap 自身
    return [u for u in dict.fromkeys(urls) if not u.endswith(".xml")]

def main():
    urls = sitemap_urls()
    print(f"{HOST}: {len(urls)} URLs")
    if "--dry" in sys.argv:
        print("\n".join(urls[:5])); return
    for i in range(0, len(urls), 5000):
        batch = urls[i:i + 5000]
        body = json.dumps({"host": HOST, "key": KEY,
                           "keyLocation": f"https://{HOST}/{KEY}.txt",
                           "urlList": batch}).encode()
        req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body,
                                     headers={"Content-Type": "application/json; charset=utf-8"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                print("batch", i // 5000 + 1, r.status, len(batch))
        except Exception as e:
            print("batch", i // 5000 + 1, "FAILED", e)

if __name__ == "__main__":
    main()
