# -*- coding: utf-8 -*-
"""站点自检：SEO 结构、内链、重复度、体积、Schema 校验。用法：python3 check.py sites/maichong"""
import os, sys, re, json, html, hashlib, collections
from urllib.parse import unquote

def text_of(h):
    h = re.sub(r"<script.*?</script>", " ", h, flags=re.S)
    h = re.sub(r"<style.*?</style>", " ", h, flags=re.S)
    h = re.sub(r"<[^>]+>", " ", h)
    return re.sub(r"\s+", " ", html.unescape(h)).strip()

def shingles(s, n=5):
    s = re.sub(r"[^\u4e00-\u9fa5a-zA-Z0-9]", "", s)
    return {s[i:i+n] for i in range(0, max(0, len(s) - n + 1))}

def main(root):
    pages = []
    for dp, _, fs in os.walk(root):
        for f in fs:
            if f.endswith(".html") and f != "404.html":
                pages.append(os.path.join(dp, f))
    issues = collections.Counter()
    samples = collections.defaultdict(list)
    titles, descs, h1s = {}, {}, {}
    links_bad = []
    sizes = []
    jsonld_ok = 0
    for p in pages:
        raw = open(p, "rb").read()
        sizes.append((len(raw), p))
        h = raw.decode("utf-8")
        t = re.search(r"<title>(.*?)</title>", h, re.S)
        d = re.search(r'<meta name="description" content="(.*?)"', h, re.S)
        h1 = re.findall(r"<h1[^>]*>(.*?)</h1>", h, re.S)
        can = re.search(r'<link rel="canonical" href="(.*?)"', h)
        if not t or not t.group(1).strip():
            issues["缺 title"] += 1; samples["缺 title"].append(p)
        else:
            tl = len(text_of(t.group(1)))
            if tl > 65: issues["title 过长"] += 1; samples["title 过长"].append((p, tl))
            if tl < 12: issues["title 过短"] += 1; samples["title 过短"].append((p, tl))
            titles.setdefault(t.group(1), []).append(p)
        if not d:
            issues["缺 description"] += 1; samples["缺 description"].append(p)
        else:
            dl = len(text_of(d.group(1)))
            if dl > 165: issues["description 过长"] += 1; samples["description 过长"].append((p, dl))
            if dl < 50: issues["description 过短"] += 1; samples["description 过短"].append((p, dl))
            descs.setdefault(d.group(1), []).append(p)
        if len(h1) != 1:
            issues["H1 数量异常"] += 1; samples["H1 数量异常"].append((p, len(h1)))
        else:
            h1s.setdefault(text_of(h1[0]), []).append(p)
        if not can:
            issues["缺 canonical"] += 1
        if 'hreflang="zh-CN"' not in h:
            issues["缺 hreflang"] += 1
        # jsonld
        for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S):
            try:
                json.loads(m); jsonld_ok += 1
            except Exception:
                issues["JSON-LD 解析失败"] += 1; samples["JSON-LD 解析失败"].append(p)
        # img alt
        for img in re.findall(r"<img\b[^>]*>", h):
            if "alt=" not in img:
                issues["img 缺 alt"] += 1; samples["img 缺 alt"].append(p)
        # internal links
        for href in re.findall('href="(/[^"#]*)"', h):
            href = href.split("?")[0]
            if href.startswith(("/assets/", "/sitemap", "/robots", "/llms", "/rss")):
                continue
            target = os.path.join(root, unquote(href).lstrip("/"))
            if href.endswith("/"):
                target = os.path.join(target, "index.html")
            if not os.path.exists(target):
                links_bad.append((p, href))
    # duplicates
    dups = {k: v for k, v in titles.items() if len(v) > 1}
    dupd = {k: v for k, v in descs.items() if len(v) > 1}
    duph = {k: v for k, v in h1s.items() if len(v) > 1}

    # near-duplicate detection on article text (sample 120)
    arts = [p for p in pages if "/news/" in p and p.endswith("index.html") is False][:600]
    texts = {}
    for p in arts[::max(1, len(arts) // 120)]:
        h = open(p, encoding="utf-8").read()
        m = re.search(r'<div class="prose">(.*?)</div>\s*</main>', h, re.S)
        texts[p] = shingles(text_of(m.group(1) if m else h))
    near = []
    keys = list(texts)
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            a, b = texts[keys[i]], texts[keys[j]]
            if not a or not b:
                continue
            jac = len(a & b) / len(a | b)
            if jac > 0.75:
                near.append((round(jac, 3), keys[i], keys[j]))

    sizes.sort(reverse=True)
    report = dict(
        pages=len(pages), jsonld_blocks=jsonld_ok,
        avg_kb=round(sum(s for s, _ in sizes) / len(sizes) / 1024, 1),
        max_kb=round(sizes[0][0] / 1024, 1), max_page=sizes[0][1],
        total_mb=round(sum(s for s, _ in sizes) / 1024 / 1024, 1),
        issues=dict(issues), dup_titles=len(dups), dup_desc=len(dupd), dup_h1=len(duph),
        bad_links=len(links_bad), near_dup_pairs=len(near),
        samples={k: v[:5] for k, v in samples.items()},
        top_dups=[(k[:60], len(v), v[:2]) for k, v in list(dups.items())[:5]],
        top_dup_desc=[(k[:60], len(v), v[:2]) for k, v in list(dupd.items())[:5]],
        top_bad_links=links_bad[:10],
        near_examples=near[:5],
    )
    print(json.dumps(report, ensure_ascii=False, indent=1))
    return report

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "sites/maichong")
