#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""补齐缺失的静态资源：assets/img/wechat-qr.png（全站 39942 页引用但文件缺失）。"""
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = "https://raw.githubusercontent.com/nenghuadianyuan888/nhpwr-zhengliu/main/assets/img/wechat-qr.png"
DST = ROOT / "assets" / "img" / "wechat-qr.png"


def main():
    if DST.exists() and DST.stat().st_size > 1000:
        print("exists:", DST, DST.stat().st_size)
        return
    DST.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(SRC, headers={"User-Agent": "seo-bot"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read()
    DST.write_bytes(data)
    print("written:", DST, len(data))


if __name__ == "__main__":
    main()
