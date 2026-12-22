# -*- coding: utf-8 -*-
"""静态站群生成器：python3 build.py maichong [--lang zh|en|both]"""
import os, sys, re, json, math, hashlib, datetime, shutil
from jinja2 import Environment, FileSystemLoader, select_autoescape
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_config import SITES, COMPANY, get_site
import content_products as CP
import content_news as CN
import cn_en as CNEN
import cp_en as CPEN
import en_pages as ENP
import publish as PUB

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("NH_ROOT") or os.path.dirname(HERE)
TPL = os.environ.get("NH_TPL") or os.path.join(HERE, "templates")
ASSETS = os.environ.get("NH_ASSETS") or os.path.join(HERE, "assets")
SITE_ROOT = os.environ.get("NH_OUT")          # 站点输出根（CI 内直接覆盖仓库根）
_T = os.environ.get("NH_TODAY")
TODAY = datetime.date(*[int(x) for x in _T.split("-")]) if _T else datetime.date(2026, 12, 22)

# 单个 sitemap 上限：协议硬限 50,000 条 URL / 50 MB（未压缩），留余量自动分片
SITEMAP_MAX_URLS = 45000
SITEMAP_MAX_BYTES = 45 * 1024 * 1024


def _sm_head():
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">')


def write_sitemap_section(out_dir, name, urls, base):
    """写一类 sitemap，超限自动分页；返回写入的文件名列表（不含目录，供索引使用）。

    未超限时仍写 name.xml（保持旧地址不变）；超限时写 name-1.xml、name-2.xml……
    返回的列表可直接拼进 sitemap 索引。
    """
    import glob as _glob
    head, tail = _sm_head(), "</urlset>"
    for old in _glob.glob(os.path.join(out_dir, f"{name}*.xml")):
        os.remove(old)

    def row(u):
        return (f"<url><loc>{base}{u[0]}</loc><lastmod>{u[1]}</lastmod>"
                f"<changefreq>{u[3]}</changefreq><priority>{u[2]:.1f}</priority></url>")

    chunks, cur, size = [], [], len(head) + len(tail)
    for u in urls:
        r = row(u)
        b = len(r.encode("utf-8"))
        if cur and (len(cur) >= SITEMAP_MAX_URLS or size + b > SITEMAP_MAX_BYTES):
            chunks.append(cur)
            cur, size = [], len(head) + len(tail)
        cur.append(r)
        size += b
    if cur or not chunks:
        chunks.append(cur)

    names = []
    for i, rows in enumerate(chunks, 1):
        fn = f"{name}.xml" if len(chunks) == 1 else f"{name}-{i}.xml"
        with open(os.path.join(out_dir, fn), "w", encoding="utf-8") as f:
            f.write(head + "".join(rows) + tail)
        names.append(fn)
    return names


def sitemap_index(names, base, now):
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            + "".join(f"<sitemap><loc>{base}/{n}</loc><lastmod>{now}</lastmod></sitemap>"
                      for n in names) + "</sitemapindex>")

CATS = [
    dict(slug="pulse-plating", name="脉冲电镀电源", en="Pulse Plating Power Supplies",
         code="PS", img="b/ps-mid-1", desc="单向方波脉冲，峰值可达直流 3 倍，用于五金、PCB 与阳极氧化", desc_en="Unipolar pulsed output with peak up to 3× DC, for hardware, PCB and anodising lines"),
    dict(slug="dual-pulse", name="双脉冲电源", en="Dual-Pulse Power Supplies",
         code="DPS", img="b/dps-high-1", desc="正反向独立设定，改善深孔与凹位覆盖，提高深镀能力", desc_en="Independent forward and reverse settings for hole and recess coverage"),
    dict(slug="high-frequency", name="高频脉冲电源", en="High-Frequency Pulse Power Supplies",
         code="HPS", img="b/hps-high-1", desc="20–100 kHz 软开关，纹波 ≤0.5%，适合连续镀与精密镀层", desc_en="20–100 kHz soft switching, ripple ≤ 0.5%, for continuous and precision plating"),
    dict(slug="micro-arc", name="微弧氧化电源", en="Micro-Arc Oxidation Power Supplies",
         code="MAO", img="b/mao-mid-2", desc="双极性高压脉冲 400–750 V，铝镁钛表面原位生长陶瓷膜", desc_en="Bipolar 400–750 V pulses for in-situ ceramic coatings on Al, Mg and Ti"),
    dict(slug="pulse-electrolysis", name="脉冲电解电源", en="Pulse Electrolysis Power Supplies",
         code="PE", img="b/pe-mid-1", desc="换向脉冲降低槽压 10–20%，用于电絮凝、电解氧化与金属回收", desc_en="Reversing pulses cut cell voltage by 10–20% for electrocoagulation and metal recovery"),
    dict(slug="high-power", name="大功率脉冲电源", en="High-Power Pulse Supplies",
         code="*", img="b/line-max-1", desc="30–100 kW 整线集中供电，模块并联、可降额运行", desc_en="30–100 kW central supply with parallel modules and derated operation"),
]
NEWSCATS = [
    dict(slug="case", name="应用案例", en="Applications"),
    dict(slug="guide", name="选型指南", en="Selection Guides"),
    dict(slug="qa", name="技术问答", en="Technical Q&A"),
    dict(slug="maint", name="故障与维护", en="Fault & Maintenance"),
    dict(slug="process", name="工艺与标准", en="Process & Standards"),
    dict(slug="buying", name="采购参考", en="Buying Guides"),
]
APPS = [
    dict(slug="pcb-plating", ind="pcb", name="PCB 电镀铜", cd="2–5 A/dm²", short="高纵横比通孔与盲孔填铜的脉冲供电方案", name_en="PCB copper plating", short_en="Pulse power for high-aspect-ratio through holes and blind-via fill"),
    dict(slug="hardware-plating", ind="hardware", name="五金挂镀", cd="2–6 A/dm²", short="镍铬挂镀的电流分布与峰值配置", name_en="Hardware rack plating", short_en="Current distribution and peak settings for nickel-chrome rack plating"),
    dict(slug="anodizing", ind="anodizing", name="铝型材阳极氧化", cd="1.2–1.8 A/dm²", short="硫酸阳极氧化与硬质氧化的膜厚控制", name_en="Aluminium anodising", short_en="Film thickness control in sulphuric and hard anodising"),
    dict(slug="micro-arc", ind="mao", name="微弧氧化", cd="5–20 A/dm²", short="双极性高压脉冲与膜层致密度", name_en="Micro-arc oxidation", short_en="Bipolar high-voltage pulses and coating density"),
    dict(slug="wastewater", ind="ec", name="电絮凝污水", cd="10–30 mA/cm²", short="换向脉冲降低槽压与极板钝化", name_en="Electrocoagulation", short_en="Reversing pulses cut cell voltage and plate passivation"),
    dict(slug="connector", ind="connector", name="连接器连续镀", cd="5–30 A/dm²", short="卷对卷高速镀的纹波与厚度控制", name_en="Connector reel-to-reel plating", short_en="Ripple and thickness control on high-speed reel-to-reel lines"),
]
IMG_BY_CODE = {c["code"]: c["img"] for c in CATS}

# 实拍图分组数量（与 gen_assets.POOL 一致）：series -> tier -> 张数
def _img_n():
    try:
        from gen_assets import POOL
        return {k: {t: len(v) for t, v in d.items()} for k, d in POOL.items()}
    except Exception:
        return {"PS": dict(small=4, mid=4, high=4, max=3), "DPS": dict(small=3, mid=3, high=3, max=3),
                "HPS": dict(small=4, mid=4, high=3, max=3), "MAO": dict(small=3, mid=3, high=3, max=3),
                "PE": dict(small=3, mid=3, high=3, max=3), "LINE": dict(max=4)}

IMG_N = _img_n()

def pimg_tier(p_kw):
    if p_kw <= 3: return "small"
    if p_kw <= 15: return "mid"
    if p_kw <= 50: return "high"
    return "max"

def pimg(p):
    code = p["series"]["code"]
    tier = pimg_tier(p["p"])
    n = IMG_N[code][tier]
    vi = p["series"]["volt"].index(p["v"]) if p["v"] in p["series"]["volt"] else 0
    pi = CP.POWERS.index(p["p"]) if p["p"] in CP.POWERS else 0
    k = (vi + pi) % n + 1
    return f"{code.lower()}-{tier}-{k}"



def site_url(site, lang="zh"):
    if lang == "en":
        return f"https://{site['sub']}.nhpwr.com/en"
    return f"https://{site['sub']}.nhpwr.com"

def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;"))

def news_date(i):
    d = TODAY - datetime.timedelta(days=int(i * 1.35))
    return d

class Builder:
    def __init__(self, sub, lang="zh"):
        self.site = get_site(sub)
        self.sub = sub
        self.lang = lang
        self.base = "" if lang == "zh" else "/en"
        _base = SITE_ROOT or os.path.join(ROOT, "sites", sub)
        self.out = _base if lang == "zh" else os.path.join(_base, "en")
        self.env = Environment(loader=FileSystemLoader(TPL), autoescape=select_autoescape(["html"]),
                               trim_blocks=True, lstrip_blocks=True)
        self.css = open(os.path.join(ASSETS, "style.css")).read()
        self.C = CN if lang == "zh" else CNEN
        self.PC = CP.product_content if lang == "zh" else CPEN.product_content_en
        self.products = CP.build_products(self.site)
        if self.lang != "zh":
            for _p in self.products:
                _p["cooling"] = CPEN.cool_en(_p["cooling"])
                _p["structure"] = CPEN.struct_en(_p["structure"])
        self.plan = self.C.build_news_plan()
        self.daily_items = []
        if self.lang != "zh" and os.environ.get("NH_DAILY") == "1":
            for _it in CNEN.daily_due(TODAY):
                _it["daily"] = True
                self.daily_items.append(_it)
            self.plan = self.plan + self.daily_items
        self.urls = []
        self.new_urls = []
        self.pages = 0
        self.bytes = 0

    # ---------- helpers ----------
    def _prefix_links(self, html):
        """英文页内所有根相对链接统一加 /en 前缀（已带 /en 与协议相对链接保持原样）。"""
        def rep(m):
            q, path = m.group(1), m.group(2)
            if path.startswith(("/en", "//")):
                return m.group(0)
            return "=" + q + "/en" + path
        return re.sub(r'=(["\'])(/[^"\']*)', rep, html)

    def pcat(self, prod):
        for c in CATS:
            if c["code"] == prod["series"]["code"]:
                return c
        return CATS[0]

    def cool(self, x):
        if self.lang == "zh":
            return x
        return {"水冷": "Water-cooled", "风冷": "Air-cooled"}.get(x, x)

    def struct(self, x):
        if self.lang == "zh":
            return x
        if "机架" in x:
            return "19-inch rack (3U)"
        if "动力柜" in x:
            return "Floor-standing power cabinet, front and rear doors"
        if "机柜" in x:
            return "Floor-standing cabinet with castors"
        return x

    def product_card(self, p):
        c = self.pcat(p)
        s = p["series"]
        _sid = pimg(p)
        return dict(model=p["model"], url=f"/products/{c['slug']}/{p['slug']}",
                    img=f"p/{_sid}", img_ban=f"b/{_sid}", series_name=(s["cn"] if self.lang == "zh" else s["en"]),
                    title_short=f"{p['p']}kW/{p['v']}V {s['cn']}" if self.lang == "zh" else f"{p['p']} kW / {p['v']} V {s['en']}",
                    p=p["p"], v=p["v"], i=p["i"], cooling=self.cool(p["cooling"]))

    def stat(self):
        n_products = len(self.products)
        sitemap_files = 3
        return dict(
            updated=TODAY.strftime("%Y-%m-%d"),
            pages="@@PAGES@@",
            sitemap_files=sitemap_files,
            sitemap_date=TODAY.strftime("%Y-%m-%d"),
            schema_types=7,
            indexnow=TODAY.strftime("%Y-%m-%d %H:%M"),
            llms="已发布" if self.lang == "zh" else "published",
            content_date=TODAY.strftime("%Y-%m-%d"),
            products=f"{n_products:,}",
            news=f"{len(self.plan):,}",
            rss=("已启用" if self.lang == "zh" else "enabled"),
        )

    def render(self, tpl, path, **ctx):
        nav_cats = [dict(slug=c["slug"], name=(c["name"] if self.lang == "zh" else c["en"])) for c in CATS]
        base_ctx = dict(
            site=self.site, co=COMPANY, base=self.base, site_url=site_url(self.site, self.lang),
            lang=self.lang, css=self.css, nav_cats=nav_cats, cats=[
                dict(slug=c["slug"], name=(c["name"] if self.lang == "zh" else c["en"]),
                     desc=(c["desc"] if self.lang == "zh" else c.get("desc_en", c["desc"])), img=c["img"], count="")
                for c in CATS],
            news_cats=[dict(slug=c["slug"], name=(c["name"] if self.lang == "zh" else c["en"]), count="") for c in NEWSCATS],
            year=TODAY.year, stat=self.stat(), keywords="",
            cur_path=("/" + path.lstrip("/")).replace("index.html", ""),
        )
        base_ctx.update(ctx)
        rel = "/" + path.lstrip("/")
        if rel.endswith("index.html"):
            rel = rel[: -len("index.html")]
        if rel.startswith("/en/"):
            rel = rel[3:]
        if not base_ctx.get("alt_zh"):
            base_ctx["alt_zh"] = site_url(self.site, "zh") + rel
        if not base_ctx.get("alt_en"):
            base_ctx["alt_en"] = site_url(self.site, "en") + rel
        html = self.env.get_template(tpl).render(**base_ctx)
        if self.lang == "en":
            html = self._prefix_links(html)
        html = self._minify(html)
        full = os.path.join(self.out, path.lstrip("/"))
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as f:
            f.write(html)
        self.pages += 1
        self.bytes += len(html.encode())
        return html

    @staticmethod
    def _minify(html):
        """去掉缩进与多余空白（不改动文案），单页体积约降 15%。"""
        html = re.sub(r"<!--(?!\[if).*?-->", "", html, flags=re.S)
        html = re.sub(r"\n[ \t]+", "\n", html)
        html = re.sub(r"\n{2,}", "\n", html)
        html = re.sub(r">\n<", "><", html)
        return html

    def add_url(self, loc, lastmod=None, pri=0.6, changefreq="weekly"):
        self.urls.append((loc, lastmod or TODAY.strftime("%Y-%m-%d"), pri, changefreq))

    # ---------- build ----------
    def build(self):
        # 英文站写入 <site>/en 子目录，不清理父目录
        if self.lang != "zh":
            if os.path.exists(self.out):
                shutil.rmtree(self.out)
            os.makedirs(self.out)
            shutil.copytree(ASSETS, os.path.join(self.out, "assets"),
                            ignore=shutil.ignore_patterns("cut"))
            for f in os.listdir(os.path.join(self.out, "assets", "img")):
                if f.endswith(".jpg"):
                    os.remove(os.path.join(self.out, "assets", "img", f))
            return self._build_all()

        # 保留 .git（部署仓库），避免重建时丢失版本历史
        keepmap = {}
        for name in (".git", "en", "_build", ".github"):
            src = os.path.join(self.out, name)
            if os.path.isdir(src):
                dst = self.out.rstrip("/") + f".save_{name.strip('.') or 'git'}"
                if os.path.exists(dst):
                    shutil.rmtree(dst)
                shutil.move(src, dst)
                keepmap[name] = dst
        # 保留搜索引擎验证文件（Bing / Google），否则每日重建会把它们删掉导致掉验证
        keepfiles = {}
        if os.path.isdir(self.out):
            for fn in os.listdir(self.out):
                if fn == "BingSiteAuth.xml" or (fn.startswith("google") and fn.endswith(".html")):
                    src = os.path.join(self.out, fn)
                    if os.path.isfile(src):
                        dst = self.out.rstrip("/") + ".save_f_" + fn
                        shutil.copy2(src, dst)
                        keepfiles[fn] = dst
        if os.path.exists(self.out):
            shutil.rmtree(self.out)
        os.makedirs(self.out)
        for name, dst in keepmap.items():
            shutil.move(dst, os.path.join(self.out, name))
        for fn, dst in keepfiles.items():
            shutil.move(dst, os.path.join(self.out, fn))
        shutil.copytree(ASSETS, os.path.join(self.out, "assets"),
                        ignore=shutil.ignore_patterns("cut"))
        for f in os.listdir(os.path.join(self.out, "assets", "img")):
            if f.endswith(".jpg"):
                os.remove(os.path.join(self.out, "assets", "img", f))
        return self._build_all()

    def _build_all(self):
        for c in CATS:
            c["count"] = sum(1 for p in self.products if self._in_cat(p, c))
        self.build_home()
        self.build_product_lists()
        self.build_products()
        self.build_news()
        self.build_apps()
        self.build_static()
        self.build_seo()
        self.build_admin()
        # 回填真实页数（每页底脚 AI/GEO 数据索引需与实际一致）
        token = b"@@PAGES@@"
        val = f"{self.pages:,}".encode()
        for root, _, files in os.walk(self.out):
            for fn in files:
                if fn.endswith(".html"):
                    fp = os.path.join(root, fn)
                    with open(fp, "rb") as f:
                        data = f.read()
                    if token in data:
                        with open(fp, "wb") as f:
                            f.write(data.replace(token, val))
        return dict(pages=self.pages, bytes=self.bytes, urls=len(self.urls))

    def _in_cat(self, p, c):
        if c["slug"] == "high-power":
            return p["p"] >= 30
        return p["series"]["code"] == c["code"]

    def build_home(self):
        kw = self.site["title_kw"]
        title = "_".join(kw) + " - " + COMPANY["name"] if self.lang == "zh" else \
            f"{self.site['en_head']} Manufacturer - {COMPANY['en']}"
        featured = [self.product_card(p) for p in self.products if p["p"] in (10, 30) and p["v"] in (24, 48, 400)][:8]
        latest = []
        for i, it in enumerate(self.plan[:6]):
            latest.append(self.news_card(it, i))
        ld = [self.ld_org(), self.ld_website()]
        self.render("home.html", "index.html",
                    title=title, desc=(self.site["intro"] if self.lang == "zh" else self.site.get("intro_en", self.site["en_head"]))[:160], canonical=site_url(self.site, self.lang) + "/",
                    alt_zh=site_url(self.site, "zh") + "/", alt_en="",
                    og_type="website", og_image="/assets/img/hero-hall.webp", jsonld=ld, nav_on="home",
                    hero_h1=(f"{self.site['head']}，" + "<em>按工况定参数</em>" if self.lang == "zh" else
                             f"{self.site['en_head']} built for <em>your process</em>"),
                    hero_sub=(f"{self.site['intro']} 提供 {len(self.products)} 个预配置型号，"
                              "1–100 kW、12–750 V，参数逐台标注，可按槽液与节拍调整波形。" if self.lang == "zh" else
                              f"{self.site.get('intro_en', self.site['en_head'])} {len(self.products)} pre-configured models, 1–100 kW, 12–750 V."),
                    featured=featured, latest_news=latest,
                    apps=(APPS if self.lang == "zh" else
                          [dict(a, name=a["name_en"], short=a["short_en"]) for a in APPS]))
        self.add_url("/", pri=1.0)

    def news_card(self, it, i):
        d = news_date(i)
        if it.get("date"):
            d = datetime.date(*[int(x) for x in it["date"].split("-")])
        return dict(title=self.C.make_title(it, i), url=f"/news/{it['cat']}/{self.C.slugify(it, i)}",
                    cat_name=dict((c["slug"], c["name"] if self.lang == "zh" else c["en"]) for c in NEWSCATS)[it["cat"]],
                    cat_slug=it["cat"], date=d.strftime("%Y-%m-%d"),
                    excerpt=self.C.excerpt_of(it["ind"], it, i), read=max(4, len(self.C.excerpt_of(it["ind"], it, i)) // 60))

    def build_product_lists(self):
        # 产品总栏目
        items = [self.product_card(p) for p in self.products]
        self.render_list_products("/products/", "products/index.html", items, 1,
                                  banner_title="产品中心：脉冲电源全系列" if self.lang == "zh" else "All pulse power supplies",
                                  banner_sub=(f"{len(self.products)} 个预配置型号，按功率与电压档位排列，点击查看每台参数。" if self.lang == "zh"
                                              else f"{len(self.products)} pre-configured models arranged by power and voltage class; open any model for its datasheet."),
                                  crumb=[dict(name="产品中心" if self.lang == "zh" else "Products", url="/products/")],
                                  total=len(items), intro_text=(self.site["intro"] if self.lang == "zh" else self.site.get("intro_en", self.site["en_head"])))
        self.add_url("/products/", pri=0.9)
        for c in CATS:
            sub = [self.product_card(p) for p in self.products if self._in_cat(p, c)]
            self.render_list_products(f"/products/{c['slug']}/", f"products/{c['slug']}/index.html", sub, 1,
                                      banner_title=(f"{c['name']}（{len(sub)} 个型号）" if self.lang == "zh" else f"{c['en']}"),
                                      banner_sub=(c["desc"] + f"。{self.site['head']}按功率与电压档预配置，参数逐台标注。" if self.lang == "zh"
                                              else c.get("desc_en", "") + ". Pre-configured by power and voltage, with a datasheet per unit."),
                                      crumb=[dict(name="产品中心" if self.lang == "zh" else "Products", url="/products/"),
                                             dict(name=c["name"] if self.lang == "zh" else c["en"], url=f"/products/{c['slug']}/")],
                                      total=len(sub), intro_text=(c["desc"] + "。" if self.lang == "zh" else c.get("desc_en", "")), cat=c)
            self.add_url(f"/products/{c['slug']}/", pri=0.8)

    def render_list_products(self, basepath, outpath, items, page, banner_title, banner_sub, crumb, total, intro_text, cat=None):
        per = 48
        pages = max(1, math.ceil(len(items) / per))
        for pg in range(1, pages + 1):
            chunk = items[(pg - 1) * per: pg * per]
            pager = self.pager(basepath, pg, pages)
            path = outpath if pg == 1 else outpath.replace("index.html", f"page-{pg}.html")
            can = site_url(self.site, self.lang) + (basepath if pg == 1 else f"{basepath}page-{pg}.html")
            ld = [self.ld_breadcrumb(crumb, basepath if pg == 1 else f"{basepath}page-{pg}.html")]
            if pg == 1:
                ld.append(self.ld_collection(banner_title, basepath, chunk))
            self.render("list_products.html", path,
                        title=(f"{banner_title} - 第{pg}页 - {COMPANY['name']}" if self.lang == "zh" and pg > 1 else
                               f"{banner_title} - {COMPANY['name']}") if self.lang == "zh" else f"{banner_title} - {COMPANY['en']}",
                        desc=(banner_sub + ((f" 第 {pg} 页。" if self.lang == "zh" else f" Page {pg}.") if pg > 1 else "") +
                              (f" 共 {total} 个型号，覆盖 1–100 kW、12–750 V，附参数表、选型计算与验收指标。" if self.lang == "zh"
                               else f" {total} models from 1 to 100 kW and 12 to 750 V, each with datasheet, sizing maths and acceptance criteria.")
                              )[:158], canonical=can,
                        alt_zh=site_url(self.site, "zh") + basepath, alt_en="",
                        jsonld=ld, nav_on="products", items=chunk, pager=pager if pages > 1 else None,
                        banner_title=banner_title,
                        h1=(banner_title if pg == 1 else (f"{banner_title}（第 {pg} 页）" if self.lang == "zh" else f"{banner_title} - page {pg}")),
                        banner_sub=banner_sub, crumb=crumb, total=total,
                        intro_text=intro_text, cat=cat, hot_news=[self.news_card(it, j) for j, it in enumerate(self.plan[:5])])
            if pg > 1:
                self.add_url(f"{basepath}page-{pg}.html", pri=0.4)

    def pager(self, basepath, cur, pages):
        def u(n):
            return basepath if n == 1 else f"{basepath}page-{n}.html"
        rng = list(range(max(1, cur - 2), min(pages, cur + 2) + 1))
        return dict(prev=(u(cur - 1) if cur > 1 else None), next=(u(cur + 1) if cur < pages else None),
                    pages=[dict(n=n, url=u(n), cur=(n == cur)) for n in rng])

    def build_products(self):
        self._index_plan()
        by_series = {}
        for p in self.products:
            by_series.setdefault(p["series"]["code"], []).append(p)
        pcards = {code: [self.product_card(x) for x in lst] for code, lst in by_series.items()}
        pos = {x["model"]: k for code, lst in by_series.items() for k, x in enumerate(lst)}
        rel_news = [self.cards[j] for j in range(len(self.plan))
                    if self.plan[j]["ind"]["key"] in ("pcb", "hardware", "anodizing")][:3]
        for p in self.products:
            c = self.pcat(p)
            cc = self.PC(p, self.site, COMPANY)
            url = f"/products/{c['slug']}/{p['slug']}"
            kw = self.site["title_kw"]
            if self.lang == "zh":
                title = f"{p['model']} {p['p']}kW/{p['v']}V {p['series']['cn']} - {kw[0]}·{kw[1]} - {COMPANY['short']}"
                desc = (f"{p['model']} {p['series']['cn']}：{p['p']} kW，{p['v']} V，{p['i']} A，"
                        f"{cc['freq']}，占空比 {cc['duty']}，{p['cooling']}。{COMPANY['name']}生产，附参数表与选型建议。")
                h1 = f"{p['p']}kW/{p['v']}V {p['series']['cn']}（{p['i']}A）"
            else:
                title = f"{p['model']} {p['p']}kW/{p['v']}V {p['series']['en']} - {COMPANY['en']}"
                desc = (f"{p['model']} {p['series']['en']}: {p['p']} kW, {p['v']} V, {p['i']} A, "
                        f"{CPEN.cool_en(p['cooling'])}, {CPEN.struct_en(p['structure'])}.")
                h1 = f"{p['p']} kW / {p['v']} V {p['series']['en']} ({p['i']} A)"
            lst = pcards[p["series"]["code"]]
            k0 = pos[p["model"]]
            nb = lst[k0 + 1:k0 + 10] + lst[:k0]
            related, same = nb[:3], nb[3:6]
            ld = [self.ld_product(p, cc, url), self.ld_breadcrumb(
                [dict(name="产品中心" if self.lang == "zh" else "Products", url="/products/"),
                 dict(name=c["name"] if self.lang == "zh" else c["en"], url=f"/products/{c['slug']}/"),
                 dict(name=p["model"], url=url)], url), self.ld_faq(cc["faqs"])]
            self.render("product.html", url.lstrip("/"),
                        title=title, desc=desc, canonical=site_url(self.site, self.lang) + url,
                        alt_zh=site_url(self.site, "zh") + f"/products/{c['slug']}/{p['slug']}",
                        alt_en="",
                        og_type="product", og_image=f"/assets/img/b/{pimg(p)}.webp", jsonld=ld, nav_on="products",
                        p=dict(p, cat_slug=c["slug"], series_name=(p["series"]["cn"] if self.lang == "zh" else p["series"]["en"]),
                               img=f"p/{pimg(p)}", img_ban=f"b/{pimg(p)}", peak=int(p["i"] * 1.2), url=url),
                        h1=h1, c=cc, key_summary=(
                            f"{p['model']} 为 {p['p']} kW / {p['v']} V / {p['i']} A {p['series']['cn']}，"
                            f"{cc['freq']}、占空比 {cc['duty']}，{p['cooling']}，适合{cc['tier']}工况的{cc['vc']}场景；"
                            f"选型时按电流密度×有效面积×1.2 核算电流，峰值按额定 1.2 倍短时使用。"
                            if self.lang == "zh" else
                            f"The {p['model']} is a {p['p']} kW / {p['v']} V / {p['i']} A "
                            f"{p['series']['en']}: {cc['freq']}, duty {cc['duty']}, {CPEN.cool_en(p['cooling'])}, "
                            f"built for {p.get('tier_en') or 'industrial'} duty. Size the current as current density × "
                            f"effective area × 1.2 and use peak only for short intervals at 1.2× rated."),
                        design_bullets=(["模块化功率单元，支持 N+1 冗余与在线更换", "输出铜排镀锡，接触电阻 ≤ 20 μΩ",
                                         "控制电源独立供电，掉电保存参数", "柜内温度、水压、电流三重联锁"] if self.lang == "zh" else
                                        ["Modular power units, N+1 redundant", "Tin-plated copper busbar", "Parameters saved on power loss", "Temperature / pressure / current interlock"]),
                        related_products=related, same_series=same, related_news=rel_news)
            self.add_url(url, pri=0.7)

    def _index_plan(self):
        """预计算卡片与索引，避免 9500 篇时的 O(n²) 重复构造。"""
        if getattr(self, "cards", None):
            return
        self.cards = [self.news_card(it, i) for i, it in enumerate(self.plan)]
        self.by_ind, self.by_cat, self.by_ind_cat = {}, {}, {}
        for i, it in enumerate(self.plan):
            k, c = it["ind"]["key"], it["cat"]
            self.by_ind.setdefault(k, []).append(i)
            self.by_cat.setdefault(c, []).append(i)
            self.by_ind_cat.setdefault((k, c), []).append(i)
        self.chunk_cards = {}

    def build_news(self):
        self._index_plan()
        # index
        cards = list(self.cards)
        cards.sort(key=lambda c: c["date"], reverse=True)
        self.render_news_list("/news/", "news/index.html", cards, 1,
                              banner_title="资讯中心：脉冲电源工艺与选型笔记" if self.lang == "zh" else "Technical notes",
                              banner_sub=("按行业与工艺整理的参数窗口、选型方法与现场排查经验。" if self.lang == "zh"
                                          else "Process windows, sizing methods and on-site troubleshooting notes, organised by industry."),
                              crumb=[dict(name="资讯中心" if self.lang == "zh" else "News", url="/news/")],
                              total=len(cards), layout_rows=True)
        self.add_url("/news/", pri=0.9)
        for c in NEWSCATS:
            sub = [self.cards[i] for i in self.by_cat.get(c["slug"], [])]
            sub.sort(key=lambda x: x["date"], reverse=True)
            self.render_news_list(f"/news/{c['slug']}/", f"news/{c['slug']}/index.html", sub, 1,
                                  banner_title=(f"{c['name']}（{len(sub)} 篇）" if self.lang == "zh" else c["en"]),
                                  banner_sub=("按行业整理的" + c["name"] + "，含参数表与验收指标。" if self.lang == "zh"
                                              else c["en"] + " by industry, with parameter tables and acceptance criteria."),
                                  crumb=[dict(name="资讯中心" if self.lang == "zh" else "News", url="/news/"),
                                         dict(name=c["name"] if self.lang == "zh" else c["en"], url=f"/news/{c['slug']}/")],
                                  total=len(sub), layout_rows=True)
            self.add_url(f"/news/{c['slug']}/", pri=0.6)
        # articles
        for i, it in enumerate(self.plan):
            card = self.cards[i]
            ind = it["ind"]
            body = "\n".join(self.C.article_body(it, i, self.site, {}, {}))
            faqs = self.article_faqs(ind, it)
            cc_ = self.C.calc(ind, i)
            cand = [p for p in self.products if p["series"]["code"] in ind["series"]]
            cand.sort(key=lambda p: abs(p["p"] - cc_["model_kw"]))
            related = [self.product_card(p) for p in cand[:4]]
            same_ind = [self.cards[j] for j in self.by_ind_cat.get((ind["key"], it["cat"]), []) if j != i]
            other_cat = [self.cards[j] for j in self.by_cat.get(it["cat"], [])
                         if self.plan[j]["ind"]["key"] != ind["key"]]
            related_news = (same_ind + other_cat)[:3]
            same = [self.cards[j] for j in self.by_ind.get(ind["key"], []) if j != i][:4]
            if len(same) < 4:
                same += [self.cards[j] for j in self.by_cat.get(it["cat"], []) if j != i][:6 - len(same)]
            url = card["url"]
            if it.get("daily"):
                self.new_urls.append(url)
            brand = self.site["head"] if self.lang == "zh" else self.site["en_head"]
            title = card["title"] + " - " + brand if len(card["title"]) < 42 else card["title"]
            ld = [self.ld_article(card, it, url), self.ld_breadcrumb(
                [dict(name="资讯中心" if self.lang == "zh" else "News", url="/news/"),
                 dict(name=card["cat_name"], url=f"/news/{it['cat']}/"),
                 dict(name=card["title"], url=url)], url), self.ld_faq(faqs)]
            self.render("article.html", url.lstrip("/"),
                        title=title, desc=card["excerpt"][:150], canonical=site_url(self.site, self.lang) + url,
                        alt_zh=site_url(self.site, "zh") + url, alt_en="",
                        og_type="article", og_image="/assets/img/hall-line.webp", jsonld=ld, nav_on="news",
                        n=card, body=body, faqs=faqs, ind_name=ind["name"], related_products=related,
                        related_news=related_news, same_cat=same)
            self.add_url(url, lastmod=card["date"], pri=0.5)

    def article_faqs(self, ind, it):
        if self.lang != "zh":
            return self.C.faqs(ind, it, CN._stable(it["focus"]) % 500)
        f = it["focus"]
        c = self.C.calc(ind, CN._stable(it["focus"]) % 500)
        return [
            (f"{ind['name']}的{f}一般取多少？",
             f"行业常规窗口为 {ind['cd']}，槽压 {ind['volt']}，温度 {ind['temp']}；具体取值按镀层/膜层目标与槽体尺寸核算，"
             f"建议预留 1.2 倍电流余量。"),
            ("换电源后需要重新做工艺试验吗？",
             "需要。不同拓扑的波形边沿与纹波不同，即使额定值相同，镀层外观与厚度分布也会有差异，建议做 3 组参数的对比试验。"),
            (f"{ind['name']}按 {c['cur']} A 配电源，峰值要怎么核？",
             f"峰值取额定 1.2 倍，即 {c['peak']} A，但只能短时（≤60 s）输出；铜排、挂具与接插件都要按峰值选，"
             f"否则峰值阶段压降明显，实际到槽的电流达不到设定值。"),
            (f"如何判断{f}是电源容量不足还是工艺参数偏移？",
             f"用 {max(2, c['model_kw']//2)} kW 假负载分级带载：输出与显示一致说明容量够，问题在槽液、极板或挂具；"
             f"带载后电压明显下跌，再查容量与线损。"),
        ]

    def render_news_list(self, basepath, outpath, items, page, banner_title, banner_sub, crumb, total, layout_rows=True):
        per = 40
        pages = max(1, math.ceil(len(items) / per))
        for pg in range(1, pages + 1):
            chunk = items[(pg - 1) * per: pg * per]
            pager = self.pager(basepath, pg, pages)
            path = outpath if pg == 1 else outpath.replace("index.html", f"page-{pg}.html")
            can = site_url(self.site, self.lang) + (basepath if pg == 1 else f"{basepath}page-{pg}.html")
            self.render("list_news.html", path,
                        title=((f"{banner_title} - 第{pg}页 - {COMPANY['short']}" if pg > 1 else f"{banner_title} - {COMPANY['name']}")
                               if self.lang == "zh" else
                               (f"{banner_title} - page {pg} - {COMPANY['en']}" if pg > 1 else f"{banner_title} - {COMPANY['en']}")),
                        desc=((banner_sub + (f" 第 {pg} 页，按时间倒序排列。" if pg > 1 else "") +
                               f" 共 {total} 篇，含工艺参数、核算示例与验收指标，由{COMPANY['name']}整理。")
                              if self.lang == "zh" else
                              (banner_sub + (f" Page {pg}, newest first." if pg > 1 else "") +
                               f" {total} articles with parameter tables, worked examples and acceptance criteria."))[:158], canonical=can,
                        alt_zh=site_url(self.site, "zh") + basepath, alt_en="",
                        jsonld=[self.ld_breadcrumb(crumb, basepath)], nav_on="news",
                        items=chunk, pager=pager if pages > 1 else None, banner_title=banner_title,
                        h1=(banner_title if pg == 1 else
                            (f"{banner_title}（第 {pg} 页）" if self.lang == "zh" else f"{banner_title} — page {pg}")),
                        banner_sub=banner_sub, crumb=crumb, total=total, layout_rows=layout_rows)
            if pg > 1:
                self.add_url(f"{basepath}page-{pg}.html", pri=0.3)

    def build_apps(self):
        cards = []
        for a in APPS:
            ind = next(x for x in self.C.IND if x["key"] == a["ind"])
            if self.lang == "zh":
                body = self.app_body(a, ind)
            else:
                prods = [p for p in self.products if p["series"]["code"] in ind["series"]][:4]
                body = ENP.app_body(a, ind, prods, lambda p: self.pcat(p)["slug"])
            url = f"/solutions/{a['slug']}"
            aname = a["name"] if self.lang == "zh" else a["name_en"]
            ashort = a["short"] if self.lang == "zh" else a["short_en"]
            self.render("page.html", url.lstrip("/") + "/index.html",
                        title=(f"{aname}电源方案 - {self.site['head']} - {COMPANY['name']}" if self.lang == "zh"
                               else f"{aname} power supply solution - {COMPANY['en']}"),
                        desc=(f"{a['name']}的电流密度、槽压与电源配置对应关系：含 {a['cd']} 工艺窗口、电流核算示例、推荐机型与验收指标。"
                              if self.lang == "zh" else
                              f"{aname}: current density {a['cd']}, bath and cell voltage mapped to power supply configuration, with a worked sizing example and acceptance criteria."),
                        canonical=site_url(self.site, self.lang) + url,
                        alt_zh=site_url(self.site, "zh") + url, alt_en="",
                        og_image="/assets/img/b/mao-mid-2.webp",
                        jsonld=[self.ld_breadcrumb([dict(name="应用方案" if self.lang == "zh" else "Applications", url="/solutions/"), dict(name=aname, url=url)], url)],
                        nav_on="solutions",
                        banner_title=(f"{aname}：工艺窗口与电源配置" if self.lang == "zh" else f"{aname}: process window and power configuration"),
                        banner_sub=(ashort + f"　电流密度 {a['cd']}" if self.lang == "zh" else f"{ashort} · {a['cd']}"),
                        crumb=[dict(name="应用方案" if self.lang == "zh" else "Applications", url="/solutions/"), dict(name=aname, url=url)],
                        body=body)
            self.add_url(url, pri=0.7)
        cards = APPS
        if self.lang == "zh":
            body = "<h2>按行业选方案</h2><p>同一台脉冲电源在不同槽体上的表现差异，主要来自电流密度、极板布置与传质条件。下面按行业列出工艺窗口与配置要点，可直接作为技术协议附件。</p>"
            body += "<div class='grid-2'>" + "".join(
                f"<a class='feat' href='/solutions/{a['slug']}/'><div class='n'>{a['cd']}</div><h3>{a['name']}</h3><p>{a['short']}</p></a>"
                for a in cards) + "</div>"
        else:
            body = ENP.solutions_index(cards)
        self.render("page.html", "solutions/index.html",
                    title=(f"应用方案 - {self.site['head']} - {COMPANY['name']}" if self.lang == "zh"
                           else f"Applications - {COMPANY['en']}"),
                    desc=("PCB 电镀、五金挂镀、阳极氧化、微弧氧化、电絮凝与连接器连续镀的电源配置与工艺窗口，含电流密度、槽压、核算示例与推荐机型。"
                          if self.lang == "zh" else
                          "Power supply configuration and process windows for PCB plating, rack plating, anodising, micro-arc oxidation, electrocoagulation and connector plating."),
                    canonical=site_url(self.site, self.lang) + "/solutions/",
                    alt_zh=site_url(self.site, "zh") + "/solutions/", alt_en="",
                    jsonld=[self.ld_breadcrumb([dict(name="应用方案" if self.lang == "zh" else "Applications", url="/solutions/")], "/solutions/")],
                    nav_on="solutions",
                    banner_title=("应用方案：把工艺窗口翻译成电源参数" if self.lang == "zh" else "Applications: turning a process window into a power specification"),
                    banner_sub=("6 个行业、电流密度与槽压的对应关系、选型计算与验收口径。" if self.lang == "zh"
                                else "Six industries, current density and cell voltage mapping, sizing maths and acceptance criteria."),
                    crumb=[dict(name="应用方案" if self.lang == "zh" else "Applications", url="/solutions/")], body=body)
        self.add_url("/solutions/", pri=0.8)

    def app_body(self, a, ind):
        rows = "".join(f"<tr><th>{k}</th><td>{v}</td></tr>" for k, v in [
            ("镀液/电解液", ind["bath"]), ("工作温度", ind["temp"]), ("电流密度", ind["cd"]),
            ("槽压", ind["volt"]), ("脉冲峰值", ind["peak"]), ("占空比", ind["duty"])])
        prods = [p for p in self.products if p["series"]["code"] in ind["series"]][:4]
        links = "".join(f"<li><a href='/products/{self.pcat(p)['slug']}/{p['slug']}'>{p['model']} · {p['p']} kW / {p['v']} V / {p['i']} A</a></li>" for p in prods)
        return f"""
<h2>工艺窗口</h2>
<p>{ind['name']}的镀液体系为{ind['bath']}，工作温度 {ind['temp']}，常规电流密度 {ind['cd']}，槽压 {ind['volt']}。这些参数共同决定电源的额定电流、电压档位与波形选择。</p>
<p>现场最常见的三个问题：{"；".join(ind['pains'])}。多数情况下不是电源故障，而是容量、波形与工艺参数不匹配。</p>
<h2>参数对应关系</h2><div class="table-wrap"><table class="spec-table">{rows}</table></div>
<h2>选型计算</h2>
<p>额定电流 = 电流密度 × 有效面积 × 1.2（余量）。以 30 m² 有效面积、{ind['cd']} 计算，额定电流约 1,800–2,700 A，对应 30–50 kW 级机型；峰值能力按 {ind['peak']} 单独核算，不能用平均功率折算。</p>
<h2>配置要点</h2>
<ol>
<li>波形：{'双向脉冲，反向脉宽取正向的 10%–20%' if ind['key'] in ('pcb','plastic','connector') else '双极性脉冲，正反向独立调压' if ind['key']=='mao' else '单向脉冲或高频脉冲，重点控制峰值与温升'}。</li>
<li>冷却：额定电流 ≥ 400 A 选水冷；进水 ≤ 32 ℃、电导率 ≤ 500 μS/cm、加装流量开关。</li>
<li>联锁：槽液温度、液位、水压与电源报警互锁，避免干烧与超温。</li>
<li>计量：每槽独立电流采样，便于按槽核算电流密度与添加量。</li>
</ol>
<h2>验收指标</h2><div class="table-wrap"><table class="spec-table">{''.join(f'<tr><th>{k}</th><td>{v}</td></tr>' for k,v in ind['metrics'])}</table></div>
<h2>推荐型号</h2><ul>{links}</ul>
<h2>结论</h2><p>{ind['name']}的电源配置，核心是让峰值电流、占空比与槽液传质匹配。先按常规窗口建立基线，再按镀层缺陷方向做单向调整，通常 2–3 轮即可稳定。</p>
"""

    def build_static(self):
        if self.lang != "zh":
            return self.build_static_en()
        # about
        body = f"""
<h2>{COMPANY['name']}</h2>
<p>公司位于{COMPANY['addr']}，专注{self.site['cn_name']}与工业直流电源的研发、制造与系统集成。产品覆盖 1–100 kW、12–750 V 的脉冲与直流输出，服务电镀、阳极氧化、微弧氧化、电解、污水处理与科研测试等场景。</p>
<p><img src="/assets/img/hall-line.webp" alt="能华机电脉冲电源整柜产线实拍" width="1600" height="1200" style="border-radius:5px;border:1px solid #e3e9f1"></p>
<h2>制造与质量</h2>
<p>整机在厂内完成装配、老化与带载测试：每台设备出厂前做 8 小时满载老化并留存电压、电流、温升与波形记录；功率模块、控制板与采样回路分腔布置，酸雾与潮湿环境下可加装防腐涂层与正压通风。</p>
<ul><li>来料：IGBT、电容、霍尔传感器按批次抽检，关键件留批次号</li>
<li>过程：铜排力矩、绝缘耐压、接地连续性逐台记录</li>
<li>出厂：假负载 30%/60%/100% 分级加载，均流偏差 ≤5%</li></ul>
<h2>服务方式</h2>
<p>选型阶段提供电流核算与型号建议；交付阶段提供接线图、参数表与调试指导；运行阶段提供备件与远程支持，常用功率模块常备库存。</p>
<h2>联系</h2>
<p>{COMPANY['addr']}<br>电话 {COMPANY['tel']}　手机/微信 {COMPANY['mobile']}<br>邮箱 {COMPANY['email']}</p>
"""
        self.render("page.html", "about/index.html",
                    title=f"关于我们 - {COMPANY['name']}", desc=f"{COMPANY['name']}简介：{self.site['cn_name']}研发制造能力、出厂老化与质量控制流程、选型与服务方式，地址{COMPANY['addr']}。",
                    canonical=site_url(self.site) + "/about/", alt_zh=site_url(self.site) + "/about/",
                    alt_en="",
                    jsonld=[self.ld_breadcrumb([dict(name="关于我们", url="/about/")], "/about/"), self.ld_org()],
                    nav_on="about", banner_title="关于能华机电", banner_sub="电源研发、制造与系统集成，按工况交付。",
                    crumb=[dict(name="关于我们", url="/about/")], body=body)
        self.add_url("/about/", pri=0.5)

        # contact
        body = f"""
<h2>联系方式</h2>
<div class="table-wrap"><table class="spec-table">
<tr><th>公司</th><td>{COMPANY['name']}</td></tr>
<tr><th>地址</th><td>{COMPANY['addr']}</td></tr>
<tr><th>电话</th><td>{COMPANY['tel']}</td></tr>
<tr><th>手机 / 微信</th><td>{COMPANY['mobile']}</td></tr>
<tr><th>WhatsApp</th><td>{COMPANY['whatsapp']}</td></tr>
<tr><th>邮箱</th><td>{COMPANY['email']}</td></tr>
<tr><th>工作时间</th><td>{COMPANY['hours']}</td></tr>
</table></div>
<h2>询价需要提供的信息</h2>
<ol><li>负载类型：电镀槽 / 阳极氧化槽 / 微弧氧化槽 / 电解槽 / 测试负载</li>
<li>额定电压与电流，或槽体尺寸、电流密度、有效面积</li>
<li>工作制：连续 / 间歇，班次与节拍</li>
<li>槽液体系、温度与浓度（如有）</li>
<li>现场条件：进线容量、环境温度、安装距离</li></ol>
<h2>微信扫码</h2>
<p><img src="/assets/img/wechat-qr.png" alt="微信二维码" width="180" height="180" style="border:1px solid #e3e9f1;padding:6px;background:#fff"></p>
<p>扫码添加微信，发送工况参数，工作日 30 分钟内响应。</p>
<h2>到厂路线</h2>
<p>{COMPANY['addr']}，来访请提前电话预约。</p>
"""
        self.render("page.html", "contact/index.html",
                    title=f"联系我们 - {COMPANY['name']}", desc=f"{COMPANY['name']}联系方式：{COMPANY['tel']}，{COMPANY['addr']}，提供选型与报价。",
                    canonical=site_url(self.site) + "/contact/", alt_zh=site_url(self.site) + "/contact/",
                    alt_en="",
                    jsonld=[self.ld_breadcrumb([dict(name="联系我们", url="/contact/")], "/contact/"), self.ld_org()],
                    nav_on="contact", banner_title="联系我们 / 获取选型方案",
                    banner_sub="电话、微信、邮箱均可，提供工况参数即可获得电流核算与型号建议。",
                    crumb=[dict(name="联系我们", url="/contact/")], body=body)
        self.add_url("/contact/", pri=0.6)

        # faq
        faqs = []
        for s in CP.SERIES:
            for q, a in CP.FAQ_POOL[s["code"]][:2]:
                faqs.append((s["cn"] + "：" + q, a))
        body = "<h2>常见问题</h2><div class='faq'>" + "".join(
            f"<details><summary>{q}</summary><div class='ans'>{a}</div></details>" for q, a in faqs) + "</div>"
        body += f"<h2>没有找到答案？</h2><p>把工况发到 {COMPANY['email']} 或致电 {COMPANY['tel']}，工程师会给出针对性答复。</p>"
        self.render("page.html", "faq/index.html",
                    title=f"常见问题 - {self.site['cn_name']} - {COMPANY['name']}",
                    desc=f"{self.site['cn_name']}常见问题解答：脉冲频率与占空比如何配合、峰值电流取值、能否替换原有直流整流器、纹波与冷却方式选择、多槽共用与验收方法。",
                    canonical=site_url(self.site) + "/faq/", alt_zh=site_url(self.site) + "/faq/",
                    alt_en="",
                    jsonld=[self.ld_faq(faqs[:8]), self.ld_breadcrumb([dict(name="常见问题", url="/faq/")], "/faq/")],
                    nav_on="faq", banner_title="常见问题", banner_sub="选型、替换、调试与维护的高频问题。",
                    crumb=[dict(name="常见问题", url="/faq/")], body=body)
        self.add_url("/faq/", pri=0.5)

        # 404
        html404 = f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><title>页面不存在 - {COMPANY['name']}</title>
<meta name="robots" content="noindex"><link rel="stylesheet" href="/assets/style.css"></head>
<body><div style="min-height:70vh;display:grid;place-items:center;text-align:center;padding:40px">
<div><div style="font-size:72px;font-weight:800;color:#0a1a2f">404</div>
<p style="color:#5d7088;margin:12px 0 24px">页面不存在或已迁移</p>
<a class="btn btn-pri" href="/">返回首页</a>　<a class="btn btn-line" href="/products/">产品中心</a></div></div></body></html>"""
        open(os.path.join(self.out, "404.html"), "w", encoding="utf-8").write(html404)

    def build_static_en(self):
        S = site_url(self.site, "en")
        # about
        self.render("page.html", "about/index.html",
                    title=f"About us - {COMPANY['en']}", desc=f"{COMPANY['en']}: {self.site['en_head']} engineering, manufacturing, in-house burn-in and quality control in Jinan, China.",
                    canonical=S + "/about/", alt_zh=site_url(self.site, "zh") + "/about/", alt_en="",
                    jsonld=[self.ld_breadcrumb([dict(name="About", url="/about/")], "/about/"), self.ld_org()],
                    nav_on="about", banner_title="About Nenghua",
                    banner_sub="Power supply R&D, manufacturing and system integration, configured to the duty.",
                    crumb=[dict(name="About", url="/about/")], body=ENP.about_body(COMPANY, self.site))
        self.add_url("/about/", pri=0.5)

        # contact
        self.render("page.html", "contact/index.html",
                    title=f"Contact - {COMPANY['en']}", desc=f"Contact {COMPANY['en']}: tel {COMPANY['tel']}, {COMPANY['addr_en']}. Sizing and quotations.",
                    canonical=S + "/contact/", alt_zh=site_url(self.site, "zh") + "/contact/", alt_en="",
                    jsonld=[self.ld_breadcrumb([dict(name="Contact", url="/contact/")], "/contact/"), self.ld_org()],
                    nav_on="contact", banner_title="Contact / request a sizing sheet",
                    banner_sub="Phone, WeChat or email — send the duty parameters and we return a current calculation and model recommendation.",
                    crumb=[dict(name="Contact", url="/contact/")], body=ENP.contact_body(COMPANY))
        self.add_url("/contact/", pri=0.6)

        # faq
        faqs = []
        for sr in CP.SERIES:
            for q, a in CPEN.FAQ_POOL_EN[sr["code"]][:2]:
                faqs.append((sr["en"] + ": " + q, a))
        self.render("page.html", "faq/index.html",
                    title=f"FAQ - {self.site['en_head']} - {COMPANY['en']}",
                    desc="Frequently asked questions on pulse frequency and duty, peak current, replacing DC rectifiers, ripple, cooling and acceptance testing.",
                    canonical=S + "/faq/", alt_zh=site_url(self.site, "zh") + "/faq/", alt_en="",
                    jsonld=[self.ld_faq(faqs[:8]), self.ld_breadcrumb([dict(name="FAQ", url="/faq/")], "/faq/")],
                    nav_on="faq", banner_title="Frequently asked questions",
                    banner_sub="Selection, retrofit, commissioning and maintenance questions we answer most.",
                    crumb=[dict(name="FAQ", url="/faq/")], body=ENP.faq_body(COMPANY, faqs))
        self.add_url("/faq/", pri=0.5)

        html404 = ENP.not_found(COMPANY, self.site)
        open(os.path.join(self.out, "404.html"), "w", encoding="utf-8").write(html404)

    # ---------- schema ----------
    def ld_org(self):
        zh = self.lang == "zh"
        return json.dumps({
            "@context": "https://schema.org", "@type": ["Organization", "LocalBusiness"],
            "name": COMPANY["name"] if zh else COMPANY["en"],
            "alternateName": COMPANY["short"] if zh else "Nenghua Power",
            "url": site_url(self.site, self.lang),
            "telephone": COMPANY["tel"], "email": COMPANY["email"],
            "address": {"@type": "PostalAddress",
                        "streetAddress": COMPANY["addr"] if zh else COMPANY["addr_en"],
                        "addressLocality": "济南市" if zh else "Jinan",
                        "addressRegion": "山东省" if zh else "Shandong",
                        "postalCode": COMPANY["postcode"], "addressCountry": "CN"},
            "geo": {"@type": "GeoCoordinates", "latitude": COMPANY["lat"], "longitude": COMPANY["lng"]},
            "openingHours": "Mo-Sa 08:30-18:00", "priceRange": "CNY",
        }, ensure_ascii=False)

    def ld_website(self):
        return json.dumps({
            "@context": "https://schema.org", "@type": "WebSite",
            "name": (f"{self.site['cn_name']} - {COMPANY['short']}" if self.lang == "zh"
                     else f"{self.site['en_head']} - {COMPANY['en']}"),
            "url": site_url(self.site, self.lang),
            "inLanguage": "zh-CN" if self.lang == "zh" else "en",
        }, ensure_ascii=False)

    def build_admin(self):
        zh = self.lang == "zh"
        base = self.base
        stats = dict(
            pages=f"{self.pages + 1:,}",
            articles=f"{len(self.plan):,}",
            products=f"{len(self.products):,}",
            daily=len(self.new_urls),
            built=datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
            next_run=os.environ.get("NH_NEXT_RUN", "01:10 UTC daily"),
        )
        log = dict(built_utc=stats["built"], lang=self.lang, site=self.sub,
                   pages=self.pages, articles=len(self.plan), new_urls=self.new_urls[:200])
        root_out = SITE_ROOT or os.path.join(ROOT, "sites", self.sub)
        os.makedirs(root_out, exist_ok=True)
        logname = "publish-log.json" if zh else "en/publish-log.json"
        os.makedirs(os.path.dirname(os.path.join(root_out, logname)) or root_out, exist_ok=True)
        with open(os.path.join(root_out, logname), "w", encoding="utf-8") as f:
            json.dump(log, f, ensure_ascii=False, indent=1)
        with open(os.path.join(self.out, f"new-urls-{self.lang}.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(site_url(self.site, self.lang) + u for u in self.new_urls))
        rows = "".join(f'<li><a href="{base}{u}">{u}</a></li>' for u in self.new_urls[:20]) or (
            "<li>—</li>")
        html = f"""<!doctype html><html lang="{'zh-CN' if zh else 'en'}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>{'发布后台' if zh else 'Publishing console'}</title>
<link rel="stylesheet" href="{base}/assets/style.css"></head><body>
<div class="wrap" style="max-width:1000px;margin:40px auto;padding:0 20px">
<h1>{'发布后台 · 定时任务' if zh else 'Publishing console'}</h1>
<p class="lead">{'静态站由 GitHub Actions 每天定时重建并推送：新增 10 篇文章、自动更新 sitemap.xml / sitemap-news.xml、llms.txt 与 JSON-LD，然后向 IndexNow 提交新增 URL。' if zh else 'This static site is rebuilt by a scheduled GitHub Actions job: 10 new articles per day, sitemap and llms.txt regenerated, JSON-LD refreshed, then the new URLs are pushed to IndexNow.'}</p>
<table class="spec-table"><tbody>
<tr><th>{'站点' if zh else 'Site'}</th><td>{self.site['sub']}.nhpwr.com{'' if zh else '/en'}</td></tr>
<tr><th>{'页面总数' if zh else 'Pages'}</th><td>{stats['pages']}</td></tr>
<tr><th>{'文章总数' if zh else 'Articles'}</th><td>{stats['articles']}</td></tr>
<tr><th>{'产品型号' if zh else 'Models'}</th><td>{stats['products']}</td></tr>
<tr><th>{'今日新增' if zh else 'New today'}</th><td>{stats['daily']}</td></tr>
<tr><th>{'本次构建' if zh else 'Last build'}</th><td>{stats['built']}</td></tr>
<tr><th>{'定时' if zh else 'Schedule'}</th><td>{stats['next_run']}</td></tr>
<tr><th>IndexNow key</th><td>63c7cb0acafe847ea3d5583f7238623a</td></tr>
</tbody></table>
<h2>{'今日上线文章' if zh else 'Published today'}</h2><ul>{rows}</ul>
<p><a class="btn" href="https://github.com/nenghuadianyuan888/nhpwr-maichong/actions">{'查看 Actions 运行日志' if zh else 'Open Actions run log'}</a>
<a class="btn" href="{base}/">{'返回前台' if zh else 'Back to site'}</a></p>
</div></body></html>"""
        self.render_raw("/admin/index.html", html)
        self.add_url("/admin/", pri=0.1)

    def render_raw(self, rel, html):
        path = os.path.join(self.out, rel.lstrip("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(html)
        self.pages += 1
        self.bytes += len(html.encode())

    def _org_name(self):
        return COMPANY["name"] if self.lang == "zh" else COMPANY["en"]

    def ld_breadcrumb(self, crumb, path):
        items = [{"@type": "ListItem", "position": 1,
                  "name": "首页" if self.lang == "zh" else "Home",
                  "item": site_url(self.site, self.lang) + "/"}]
        for i, c in enumerate(crumb, start=2):
            items.append({"@type": "ListItem", "position": i, "name": c["name"],
                          "item": site_url(self.site, self.lang) + c["url"]})
        return json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items}, ensure_ascii=False)

    def ld_collection(self, name, path, items):
        return json.dumps({
            "@context": "https://schema.org", "@type": "CollectionPage", "name": name,
            "url": site_url(self.site) + path,
            "mainEntity": {"@type": "ItemList", "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "url": site_url(self.site) + x["url"]} for i, x in enumerate(items[:24])]},
        }, ensure_ascii=False)

    def ld_product(self, p, cc, url):
        props = [{"@type": "PropertyValue", "name": k, "value": v} for k, v in cc["params"][:6]]
        zh = self.lang == "zh"
        ser = p["series"]["cn"] if zh else p["series"]["en"]
        cool = p["cooling"] if zh else CPEN.cool_en(p["cooling"])
        return json.dumps({
            "@context": "https://schema.org", "@type": "Product",
            "name": f"{p['model']} {ser}", "sku": p["model"], "model": p["model"],
            "description": (f"{p['p']} kW, {p['v']} V, {p['i']} A {ser}，{cool}" if zh
                            else f"{p['p']} kW, {p['v']} V, {p['i']} A {ser}, {cool}"),
            "brand": {"@type": "Brand", "name": COMPANY["short"] if zh else "Nenghua Power"},
            "manufacturer": {"@type": "Organization", "name": self._org_name()},
            "url": site_url(self.site, self.lang) + url,
            "additionalProperty": props,
        }, ensure_ascii=False)

    def ld_article(self, card, it, url):
        return json.dumps({
            "@context": "https://schema.org", "@type": "Article",
            "headline": card["title"][:110],
            "description": card["excerpt"],
            "datePublished": card["date"], "dateModified": card["date"],
            "author": {"@type": "Organization", "name": self._org_name()},
            "publisher": {"@type": "Organization", "name": self._org_name()},
            "mainEntityOfPage": site_url(self.site) + url,
            "articleSection": card["cat_name"], "inLanguage": "zh-CN",
        }, ensure_ascii=False)

    def ld_faq(self, faqs):
        return json.dumps({
            "@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q,
                            "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs[:4]],
        }, ensure_ascii=False)

    def rewrite_root_index(self):
        """根索引按磁盘上真实存在的 sitemap 分片重建（分页后自动收录 sitemap-products-1/2…）。"""
        root_dir = SITE_ROOT or os.path.join(ROOT, "sites", self.sub)
        now = TODAY.isoformat()
        base = site_url(self.site)
        order = {"pages": 0, "products": 1, "news": 2}

        def collect(sub):
            d = os.path.join(root_dir, sub) if sub else root_dir
            if not os.path.isdir(d):
                return []
            out = []
            for fn in os.listdir(d):
                if not (fn.startswith("sitemap-") and fn.endswith(".xml")):
                    continue
                key = fn[len("sitemap-"):-len(".xml")]      # pages / products-2 …
                parts = key.split("-")
                kind = parts[0]
                num = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 1
                out.append(((order.get(kind, 9), num), (sub + "/" + fn) if sub else fn))
            return sorted(out)

        names = [rel for _, rel in collect("")] + [rel for _, rel in collect("en")]
        with open(os.path.join(root_dir, "sitemap.xml"), "w", encoding="utf-8") as f:
            f.write(sitemap_index(names, base, now))

    # ---------- seo files ----------
    def build_seo(self):
        s = self.site
        base = site_url(self.site, self.lang)
        prod_urls = [u for u in self.urls if u[0].startswith("/products/")]
        news_urls = [u for u in self.urls if u[0].startswith("/news/")]
        page_urls = [u for u in self.urls if not u[0].startswith(("/products/", "/news/"))]

        os.makedirs(self.out, exist_ok=True)
        written = []
        written += write_sitemap_section(self.out, "sitemap-pages", page_urls, base)
        written += write_sitemap_section(self.out, "sitemap-products", prod_urls, base)
        written += write_sitemap_section(self.out, "sitemap-news", news_urls, base)
        now = TODAY.strftime("%Y-%m-%d")
        prefix = "" if self.lang == "zh" else "en/"
        names = [prefix + fn for fn in written]
        if self.lang == "zh" and os.path.isdir(os.path.join(self.out, "en")):
            names += [f"en/{fn}" for fn in sorted(os.listdir(os.path.join(self.out, "en")))
                      if fn.startswith("sitemap-") and fn.endswith(".xml")]
        open(os.path.join(self.out, "sitemap.xml"), "w", encoding="utf-8").write(
            sitemap_index(names, base, now))
        open(os.path.join(self.out, "robots.txt"), "w", encoding="utf-8").write(
            f"User-agent: *\nAllow: /\n\nSitemap: {base}/sitemap.xml\n")

        if self.lang != "zh":
            self.rewrite_root_index()

        # llms.txt
        top = [self.news_card(it, i) for i, it in enumerate(self.plan[:12])]
        lines = [
            f"# {s['cn_name']} - {COMPANY['name']}",
            "",
            f"> {s['intro']}",
            "",
            f"站点：{base}/　语言：zh-CN（英文版 {site_url(self.site,'en')}/）",
            f"公司：{COMPANY['name']}，地址：{COMPANY['addr']}，电话：{COMPANY['tel']}，邮箱：{COMPANY['email']}",
            "",
            "## 产品",
            f"- 产品总览：{base}/products/（{len(self.products)} 个型号，1–100 kW，12–750 V）",
        ]
        for c in CATS:
            lines.append(f"- {c['name']}：{base}/products/{c['slug']}/ — {c['desc']}")
        lines += ["", "## 应用方案"]
        for a in APPS:
            lines.append(f"- {a['name']}：{base}/solutions/{a['slug']}/ — 电流密度 {a['cd']}")
        lines += ["", "## 重点文章"]
        for t in top:
            lines.append(f"- {t['title']}：{base}{t['url']}")
        lines += ["", "## 说明",
                  "- 产品参数为额定条件下的保证值，峰值与波形可按工艺调整。",
                  "- 文章中的工艺参数为行业常规窗口，实施前请做小样验证。",
                  f"- 引用请注明来源：{COMPANY['name']}（{base}/）。"]
        open(os.path.join(self.out, "llms.txt"), "w", encoding="utf-8").write("\n".join(lines))

        # rss
        items = "".join(
            f"<item><title>{esc(t['title'])}</title><link>{base}{t['url']}</link>"
            f"<guid>{base}{t['url']}</guid><pubDate>{t['date']}T08:00:00+08:00</pubDate>"
            f"<description>{esc(t['excerpt'])}</description></item>" for t in top)
        rss = (f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel>'
               f"<title>{esc(s['cn_name'])} - {esc(COMPANY['name'])}</title><link>{base}/</link>"
               f"<description>{esc(s['intro'])}</description><language>zh-CN</language>{items}</channel></rss>")
        open(os.path.join(self.out, "rss.xml"), "w", encoding="utf-8").write(rss)

        if self.lang == "zh":
            PUB.write_scaffold(self.out, self.site, len(self.products))
        # CNAME & 静态托管辅助
        if self.lang == "zh":
            open(os.path.join(self.out, "CNAME"), "w", encoding="utf-8").write(f"{s['sub']}.nhpwr.com\n")
            open(os.path.join(self.out, ".nojekyll"), "w", encoding="utf-8").write("")

def main():
    sub = sys.argv[1] if len(sys.argv) > 1 else "maichong"
    lang = "zh"
    if "--lang" in sys.argv:
        lang = sys.argv[sys.argv.index("--lang") + 1]
    b = Builder(sub, lang)
    r = b.build()
    print(json.dumps(r, ensure_ascii=False))

if __name__ == "__main__":
    main()
