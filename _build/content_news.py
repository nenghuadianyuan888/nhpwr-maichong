import hashlib
# -*- coding: utf-8 -*-
"""资讯内容引擎：10 个行业 × 6 类选题，每篇含行业实测参数、结论段与 FAQ。"""

IND = [
    dict(key="pcb", name="PCB 电镀铜", en="PCB copper plating",
         bath="CuSO₄·5H₂O 60–90 g/L、H₂SO₄ 180–220 g/L、Cl⁻ 40–80 mg/L，光亮剂与整平剂按供应商开缸",
         temp="22–28 ℃", cd="板面 2–5 A/dm²、孔内 1–2 A/dm²", volt="12–24 V",
         peak="峰值 4–10 A/dm²", duty="20%–60%",
         metrics=[("深镀能力 TP", "≥ 80%"), ("板面镀层均匀性", "±10%"), ("沉积速率", "0.3–0.5 μm/min")],
         pains=["高纵横比（>8:1）孔内离子交换不足，孔中镀层偏薄", "板面与孔内电流密度差 2–3 倍，易出现板面粗糙、孔内空洞", "添加剂消耗快，镀液分析频次高"],
         sub=["通孔板电镀铜", "HDI 盲孔填铜", "柔性板卷对卷镀铜"],
         series=["DPS", "HPS", "PS"]),
    dict(key="hardware", name="五金挂镀", en="hardware rack plating",
         bath="瓦特镍 NiSO₄·6H₂O 250–300 g/L、NiCl₂ 45–60 g/L、H₃BO₃ 35–45 g/L，pH 3.8–4.4；硬铬 CrO₃ 230–270 g/L",
         temp="镍 50–58 ℃、硬铬 50–55 ℃", cd="镍 2–6 A/dm²、硬铬 30–60 A/dm²", volt="8–18 V",
         peak="峰值可达直流 3 倍", duty="30%–70%",
         metrics=[("镀层孔隙率", "≤ 2 个/cm²"), ("硬度（硬铬）", "900–1100 HV"), ("挂具上下端厚度差", "≤ 15%")],
         pains=["挂具上下端电流分布不均，下端易烧焦", "深孔、盲孔内镀层覆盖差", "高电流密度区粗糙、需二次抛光"],
         sub=["卫浴件挂镀镍铬", "液压杆硬铬", "紧固件滚镀"],
         series=["PS", "DPS", "HPS"]),
    dict(key="plastic", name="塑料电镀", en="plating on plastics",
         bath="化学镍 8–12 μm 打底，焦磷酸铜 20–25 ℃，酸铜 CuSO₄ 180–220 g/L、H₂SO₄ 40–60 g/L",
         temp="酸铜 22–26 ℃", cd="0.5–3 A/dm²（逐步爬升）", volt="6–15 V",
         peak="起始 0.5 A/dm²，5 min 内线性升至设定值", duty="40%–80%",
         metrics=[("镀层结合力", "≥ 8 N/cm"), ("起泡率", "≤ 0.5%"), ("外观合格率", "≥ 97%")],
         pains=["化学镀层薄，起始电流冲击易起泡", "ABS 件几何形状复杂，凹位覆盖差", "温度敏感，槽液温升影响沉积应力"],
         sub=["汽车内饰件电镀", "卫浴塑料件电镀", "3C 外壳电镀"],
         series=["PS", "DPS", "HPS"]),
    dict(key="anodizing", name="铝型材阳极氧化", en="aluminium anodizing",
         bath="H₂SO₄ 160–200 g/L、Al³⁺ 5–15 g/L，草酸/硬质氧化体系另配",
         temp="18–22 ℃（硬质 0–5 ℃）", cd="1.2–1.8 A/dm²", volt="15–20 V（硬质 40–80 V）",
         peak="2.0–2.5 A/dm²", duty="50%–90%",
         metrics=[("膜厚", "10–25 μm"), ("膜厚均匀性", "±2 μm"), ("封孔失重", "≤ 30 mg/dm²")],
         pains=["膜层生长放热，局部温升导致膜厚不均", "大件挂具电流分布差，色差明显", "硬质氧化槽温控制难，易烧蚀"],
         sub=["建筑型材氧化", "硬质氧化", "着色阳极氧化"],
         series=["PS", "HPS", "DPS"]),
    dict(key="mao", name="微弧氧化", en="micro-arc oxidation",
         bath="硅酸钠 8–15 g/L 或磷酸盐体系，pH 11–13，电导率 2–6 mS/cm",
         temp="20–40 ℃（需强制冷却）", cd="5–20 A/dm²", volt="正向 400–600 V、反向 0.6–0.9 倍",
         peak="20–30 A/dm²（起弧段限流）", duty="10%–30%",
         metrics=[("膜厚", "20–60 μm"), ("显微硬度", "800–1500 HV"), ("粗糙度 Ra", "0.8–2.0 μm")],
         pains=["起弧瞬间电流冲击大，工件尖角易烧蚀", "槽液温升快，膜层颜色与致密度漂移", "大面积工件电流分布不均"],
         sub=["铝合金耐磨件处理", "镁合金壳体处理", "钛合金功能膜层"],
         series=["MAO", "DPS"]),
    dict(key="polishing", name="电解抛光", en="electrolytic polishing",
         bath="磷酸 60%–70% + 硫酸 15%–25%，或不锈钢专用混酸体系",
         temp="60–80 ℃", cd="20–50 A/dm²", volt="6–12 V",
         peak="50–60 A/dm²（短时）", duty="40%–80%",
         metrics=[("表面粗糙度", "Ra ≤ 0.1 μm"), ("光泽度", "≥ 600 GU"), ("材料去除量", "5–15 μm")],
         pains=["高电流密度下工件边缘过腐蚀", "槽液老化快，黏度上升影响抛光效果", "温度与电流密度需同步控制"],
         sub=["不锈钢管件抛光", "医疗器械抛光", "铝件化学抛光"],
         series=["PS", "HPS", "PE"]),
    dict(key="ec", name="电絮凝污水处理", en="electrocoagulation wastewater treatment",
         bath="铝/铁极板，极板间距 10–20 mm，pH 6–8，电导率 ≥ 1 mS/cm",
         temp="10–40 ℃", cd="10–30 mA/cm²（按极板面积）", volt="10–30 V",
         peak="按去除负荷短时提升 20%", duty="60%–95%",
         metrics=[("COD 去除率", "60%–85%"), ("浊度去除率", "≥ 90%"), ("吨水电耗", "0.6–1.5 kWh/m³")],
         pains=["极板钝化导致槽压上升、电耗增加", "高硅高硬度废水絮体沉降慢", "电流密度不均，极板局部消耗过快"],
         sub=["印染废水处理", "含重金属废水处理", "含油废水处理"],
         series=["PE", "DPS"]),
    dict(key="h2", name="电解制氢与次氯酸钠", en="hydrogen & hypochlorite electrolysis",
         bath="碱性电解 30% KOH、80–90 ℃；次氯酸钠 3%–5% NaCl 溶液",
         temp="碱性电解 80–90 ℃", cd="2–10 kA/m²", volt="单槽 1.8–2.4 V（次氯酸钠 3–4.5 V）",
         peak="1.1 倍额定（短时）", duty="95%–100%",
         metrics=[("直流电耗", "4.3–4.8 kWh/Nm³ H₂"), ("电流效率", "≥ 95%"), ("槽压波动", "≤ ±1%")],
         pains=["大规模电解对电流纹波与稳流精度要求高", "多槽并联均流难，单槽过载", "24 小时连续运行对散热与保护要求高"],
         sub=["碱性水电解制氢", "次氯酸钠发生器供电", "氯碱电解"],
         series=["HPS", "PE", "PE"]),
    dict(key="connector", name="电子连接器连续镀", en="connector reel-to-reel plating",
         bath="镀金/镀钯/镀锡体系，高速镀液流速 1–3 m/s",
         temp="40–60 ℃", cd="5–30 A/dm²（局部 50 A/dm²）", volt="6–15 V",
         peak="局部 50 A/dm² 短时", duty="20%–70%",
         metrics=[("镀层厚度偏差", "±0.05 μm"), ("孔隙率", "≤ 1 个/cm²"), ("端子头尾厚度差", "≤ 8%")],
         pains=["高速走带下镀层厚度随速度波动", "局部高电流密度导致烧焦", "贵金属用量与厚度控制矛盾"],
         sub=["连接器镀金", "端子连续镀锡", "引线框架镀银"],
         series=["HPS", "DPS", "PS"]),
    dict(key="recycling", name="贵金属回收与电解提纯", en="precious metal recovery",
         bath="盐酸/硝酸体系，金 5–20 g/L，铜电解 CuSO₄ 150–200 g/L + H₂SO₄ 150–180 g/L",
         temp="40–60 ℃", cd="2–8 A/dm²（银 5–15 A/dm²）", volt="3–12 V",
         peak="按阴极面积短时提升 50%", duty="50%–90%",
         metrics=[("阴极纯度", "≥ 99.95%"), ("电流效率", "≥ 92%"), ("残液金属浓度", "≤ 0.5 g/L")],
         pains=["低浓度尾液沉积慢、效率低", "阴极结瘤导致短路", "杂质共沉积影响纯度"],
         sub=["废镀件金回收", "电解铜提纯", "银电解精炼"],
         series=["PE", "PS", "DPS"]),
]

ANGLES = [
    ("case", "应用案例"), ("guide", "选型指南"), ("qa", "技术问答"),
    ("maint", "故障与维护"), ("process", "工艺与标准"), ("buying", "采购参考"),
]

GUIDE_FOCUS = ["电流密度", "输出电压", "脉冲频率", "占空比", "功率余量", "冷却方式", "控制接口", "多槽共用", "峰值电流", "纹波与精度"]
MAINT_FAULT = ["输出电流上不去", "槽压异常升高", "镀层发黑起皮", "电源频繁过流保护", "水冷机高温告警", "电流显示与实测不符", "换向异常与直通报警", "脉冲波形畸变", "风机噪声与积尘"]
PROCESS_FOCUS = ["电流密度与膜厚关系", "槽液温度与沉积速率", "极板与挂具布置", "脉冲参数与镀层结晶", "整流余量与电网谐波"]
BUYING_FOCUS = ["技术协议要点", "验收与老化试验", "备件与售后响应"]
QA_Q = [
    "脉冲电源的频率和占空比怎么配合调节",
    "峰值电流应该按直流额定值的几倍取",
    "脉冲电源能不能直接替换原有直流整流器",
    "多槽共用一台脉冲电源要注意什么",
    "脉冲电源的电流上升沿对镀层有什么影响",
    "低占空比下平均电流为什么上不去",
    "脉冲电源的纹波要控制在多少",
    "水冷和风冷怎么选",
    "脉冲电源要不要配换向单元",
    "电源容量按槽体总电流的多少倍留余量",
    "脉冲供电对槽液温度有什么影响",
]

CASE_VIEWS = [("整线改造", 50), ("单槽新增", 10), ("产能爬坡", 30), ("节能替换", 5)]

TITLE_CASE = [
    "{name}{sub}{view}：{p} kW 级脉冲电源配置",
    "{name}{sub}{view}，为什么改成峰值 {peak} 的脉冲供电",
    "{sub}{view}的电源选型——{name} {p} kW 算例",
]
TITLE_GUIDE = [
    "{name}脉冲电源选型：{focus}到底怎么定",
    "{name}脉冲电源怎么选（{focus}篇）",
    "从{focus}看{name}脉冲电源的容量与型号选择",
]
TITLE_MAINT = [
    "{name}脉冲电源{fault}：原因排查与处理步骤",
    "{fault}怎么处理——{name}现场排查清单",
    "{name}产线{fault}，先查这五处",
]
TITLE_PROCESS = [
    "{name}中的{focus}：工艺窗口与电源参数匹配",
    "{focus}对{name}的影响与参数设定",
]
TITLE_BUYING = [
    "{name}脉冲电源采购：{focus}",
    "买{name}脉冲电源前，{focus}要写进合同",
]
TITLE_QA = ["{q}？——{name}工况下的实用答案", "{name}：{q}"]

def _pick(pool, seed):
    return pool[seed % len(pool)]

# 态势变体：同一主题在不同产线条件下展开，用于内容扩量与长尾覆盖
VARIANTS_ZH = [
    "",
    "（单槽小批量）",
    "（多槽并联产线）",
    "（老旧整流柜改造）",
    "（高湿酸雾车间）",
    "（连续镀与卷对卷）",
    "（深孔与盲孔工件）",
    "（厚镀层长周期）",
    "（三班连续生产）",
    "（来料批次波动大）",
    "（能耗与电费敏感）",
    "（出口订单与验收文件）",
    "（新建产线首调）",
    "（小批量多品种切换）",
    "（大电流短时冲击）",
    "（精密薄镀层）",
    "（槽液温度波动）",
    "（自动化产线集成）",
    "（备件与售后响应）",
]


def build_news_plan(per_site=None):
    """生成 9500 条选题：19 个态势变体 × 行业 × 类别。"""
    items = []
    for q in VARIANTS_ZH:
        for ind in IND:
            for sub in ind["sub"]:
                for vi, (view, p_kw) in enumerate(CASE_VIEWS):
                    items.append(dict(cat="case", ind=ind, focus=sub + q, view=view, p=p_kw))
            for f in GUIDE_FOCUS:
                items.append(dict(cat="guide", ind=ind, focus=f + q))
            for qq in QA_Q:
                items.append(dict(cat="qa", ind=ind, focus=qq + q))
            for f in MAINT_FAULT:
                items.append(dict(cat="maint", ind=ind, focus=f + q))
            for f in PROCESS_FOCUS:
                items.append(dict(cat="process", ind=ind, focus=f + q))
            for f in BUYING_FOCUS:
                items.append(dict(cat="buying", ind=ind, focus=f + q))
    return items[:per_site] if per_site else items

def _stable(t):
    return int(hashlib.md5(str(t).encode('utf-8')).hexdigest(), 16)

def slugify(item, i):
    base = item["cat"]
    key = item["ind"]["key"]
    tag = str(_stable(item["focus"]) % 10000)
    return f"{base}-{key}-{i:04d}-{tag}.html"

def make_title(item, i):
    ind = item["ind"]; f = item["focus"]
    k = _stable(f + ind["key"] + str(i))
    if item["cat"] == "case":
        t = _pick(TITLE_CASE, k).format(name=ind["name"], sub=f, view=item.get("view", ""), p=item["p"], peak=ind["peak"])
    elif item["cat"] == "guide":
        t = _pick(TITLE_GUIDE, k).format(name=ind["name"], focus=f)
    elif item["cat"] == "qa":
        t = _pick(TITLE_QA, k).format(name=ind["name"], q=f)
    elif item["cat"] == "maint":
        t = _pick(TITLE_MAINT, k).format(name=ind["name"], fault=f)
    elif item["cat"] == "process":
        t = _pick(TITLE_PROCESS, k).format(name=ind["name"], focus=f)
    else:
        t = _pick(TITLE_BUYING, k).format(name=ind["name"], focus=f)
    return t

def _p(t):
    return "<p>" + t + "</p>"

def nums(s):
    import re
    return [float(x) for x in re.findall(r"\d+(?:\.\d+)?", s)]

def calc(ind, i):
    """按选题生成一组自洽的核算数据（每篇不同），用于表格与正文。"""
    cd_n = nums(ind["cd"]) or [2.0]
    v_n = nums(ind["volt"]) or [12.0]
    cd_mid = round(sum(cd_n[:2]) / len(cd_n[:2]), 1)
    v_mid = round(sum(v_n[:2]) / len(v_n[:2]), 1)
    area = 180 + (i * 37) % 1180          # dm²
    cur = int(round(cd_mid * area / 10) * 10)
    peak = int(round(cur * 1.2 / 10) * 10)
    kw = round(cur * v_mid / 1000, 1)
    model_kw = min([5, 10, 15, 20, 30, 50, 100], key=lambda x: abs(x - kw * 1.15))
    eff = 0.92 if ind["key"] not in ("ec", "mao", "h2") else 0.9
    kwh = round(model_kw * 1.0 * 8 / eff, 1)
    cyc = round((area / 100) / max(0.6, cd_mid / 3), 0)
    return dict(cd=cd_mid, v=v_mid, area=area, cur=cur, peak=peak, kw=kw, model_kw=model_kw,
                kwh=kwh, cyc=int(cyc), eff=int(eff * 100))

def _calc_table(ind, c):
    rows = [("有效面积", f"{c['area']} dm²（约 {c['area']/100:.1f} m²）"),
            ("电流密度", f"{c['cd']} A/dm²"),
            ("额定电流", f"{c['cur']} A"),
            ("峰值电流", f"{c['peak']} A（1.2 倍，≤60 s）"),
            ("槽压", f"{c['v']} V"),
            ("计算功率", f"{c['kw']} kW"),
            ("建议机型", f"{c['model_kw']} kW 级"),
            ("单班电耗估算", f"{c['kwh']} kWh（8 h，效率 {c['eff']}%）")]
    body = "".join(f"<tr><th>{k}</th><td>{v}</td></tr>" for k, v in rows)
    return ("<h2>工况核算</h2><div class=\"table-wrap\"><table class=\"spec-table\">" + body + "</table></div>"
            f"<p>按上表核算：电流密度 {c['cd']} A/dm² × 有效面积 {c['area']} dm² × 1.2 倍余量，得到额定电流约 {c['cur']} A；"
            f"再乘槽压 {c['v']} V，对应电源功率约 {c['kw']} kW，选 {c['model_kw']} kW 级机型即可覆盖峰值 {c['peak']} A 的短时需求。</p>")

def _lead(ind, item, c):
    v = c["cd"]
    return (f"{ind['name']}的工艺窗口通常是：{ind['bath']}，温度 {ind['temp']}，电流密度 {v} A/dm² 上下，槽压 {ind['volt']}。"
            f"本文以 {c['area']} dm² 有效面积的槽体为算例，从{item['focus']}入手，"
            f"把工艺参数换算成电源的电流、电压与功率，给出可复用的选型与调试路径。")

def _industry_block(ind, i, c):
    v = i % 4
    pain = ind["pains"]
    if v == 0:
        p1 = (f"{ind['name']}属于典型的电化学负载：槽液电阻随浓度、温度与极板状态变化，负载呈强非线性。"
              f"当前算例的工艺窗口为温度 {ind['temp']}、电流密度 {c['cd']} A/dm²、槽压 {ind['volt']}。")
        p2 = f"现场最常见的三个问题：{pain[0]}；{pain[1]}；{pain[2]}。它们多数不是电源本体故障，而是容量、波形与工艺参数不匹配。"
    elif v == 1:
        p1 = (f"把{ind['name']}看成一条“电阻会变的负载线”更准确：{ind['temp']} 的温度窗口、{c['cd']} A/dm² 的电流密度、"
              f"{ind['volt']} 的槽压，三者任一变化，电源看到的外特性都会变。")
        p2 = f"因此现场问题往往表现为三种：{pain[1]}；{pain[2]}；以及{pain[0]}。判断顺序应是先看负载，再看电源。"
    elif v == 2:
        p1 = (f"{ind['name']}的负载特性由槽液体系决定——{ind['bath']}。工艺上把温度控制在 {ind['temp']}，"
              f"电流密度取 {c['cd']} A/dm²，槽压落在 {ind['volt']}，电源选型才有基准。")
        p2 = f"如果出现{pain[2]}，或{pain[0]}，先别急着换电源：多数情况是极板、挂具或槽液状态变了。"
    else:
        p1 = (f"谈{ind['name']}的电源选型，先固定三个量：温度 {ind['temp']}、电流密度 {c['cd']} A/dm²、槽压 {ind['volt']}。"
              f"这三项来自槽液配方与工件要求，不由电源决定。")
        p2 = f"剩下的问题才是电源要解决的：{pain[0]}、{pain[1]}，以及{pain[2]}。"
    return ["<h2>工况特点</h2>", _p(p1), _p(p2)]

def _params_table(ind):
    rows = "".join(f"<tr><th>{k}</th><td>{v}</td></tr>" for k, v in [
        ("镀液/电解液", ind["bath"]), ("工作温度", ind["temp"]), ("电流密度", ind["cd"]),
        ("槽压", ind["volt"]), ("脉冲峰值", ind["peak"]), ("典型占空比", ind["duty"]),
    ])
    return f"<h2>关键工艺参数</h2><div class=\"table-wrap\"><table class=\"spec-table\">{rows}</table></div>"

def _metrics_table(ind, c):
    rows = "".join(f"<tr><th>{k}</th><td>{v}</td></tr>" for k, v in ind["metrics"])
    rows += f"<tr><th>本次核算电流</th><td>{c['cur']} A（峰值 {c['peak']} A）</td></tr>"
    return (f"<h2>验收指标</h2><div class=\"table-wrap\"><table class=\"spec-table\">{rows}</table></div>"
            "<p>以上为行业常规验收口径，具体数值以双方技术协议为准；建议在合同中同时约定测试方法、取样位置与判定规则。</p>")

VIEW_NOTE = {
    "整线改造": "整线改造通常涉及多槽集中供电：{sub}产线按同时使用系数 0.75 折算总容量，各槽独立计量与独立过流保护，"
              "母线按峰值电流选型。本次 {p} kW 机型可作为主机，配 1–2 台从机并联扩容，功率因数与谐波在进线侧统一治理。",
    "单槽新增": "单槽新增关注的是接线与调试：{sub}单槽按 {cur} A 额定、{v} V 槽压配 {p} kW 机型，"
              "进线单独配断路器与快熔，输出铜排长度控制在 3 m 以内，避免线路压降吃掉工艺余量。",
    "产能爬坡": "产能爬坡的场景下，瓶颈常出现在峰值能力而非平均功率：{sub}节拍压缩后，峰值电流按 {p} kW 机型的 1.2 倍短时输出，"
              "需同时提高槽液循环量，否则传质跟不上，参数再高也提不起产量。",
    "节能替换": "节能替换的账要算全：{sub}原直流方案换成脉冲后，同等膜厚下平均电流下降，"
              "按 {p} kW 机型、效率 92% 估算，单班电耗可降 8%–15%，但需重新标定电流密度，避免“省电不省工”。",
}

def _concl(item, ind, c, i):
    f = item["focus"]
    v = i % 3
    if item["cat"] == "maint":
        opts = [
            f"多数“{f}”并非电源损坏，而是负载或工艺漂移。按“假负载验证 → 工艺参数核对 → 电源内部排查”三步走，平均停机时间可压到 1 小时以内。",
            f"处理{f}时，先用假负载把电源本体摘出来，再回到槽体找原因；顺序反了，往往换件也解决不了问题。",
            f"{f}的根因分布大致是：负载 5 成、接线 3 成、电源 2 成。先查负载，效率最高。",
        ]
    elif item["cat"] == "guide":
        opts = [
            f"{ind['name']}选型的顺序是：先定电流与电压（工艺决定），再定波形与频率（镀层质量决定），最后定冷却、结构与接口（现场决定）。本算例对应 {c['cur']} A、{c['v']} V，可选 {c['model_kw']} kW 级机型。",
            f"把 {c['cur']} A / {c['v']} V / {c['kw']} kW 这三个数写进技术协议，比比较每千瓦单价更有意义；{f}只是其中一个约束。",
            f"{f}没有通用最优值，只有工艺窗口内的最优区间。建议先按 {c['cd']} A/dm² 建立基线，再按镀层缺陷方向单向调整。",
        ]
    elif item["cat"] == "qa":
        opts = [
            f"结论：这个问题取决于槽液与镀层目标，不存在通用答案。以 {c['area']} dm² 槽体为例，{c['cur']} A 的额定电流、{c['v']} V 的槽压是可复现的起点。",
            f"一句话：先把 {c['cd']} A/dm² 的电流密度和 {ind['temp']} 的温度稳定住，再谈{f}，否则参数调来调去都是噪声。",
            f"实操上按 {c['cur']} A 配电源、按 {c['peak']} A 核铜排，再留 1.2 倍余量；这比追求某个“最佳频率”更有效。",
        ]
    else:
        opts = [
            f"{ind['name']}的电源配置，核心是让峰值电流、占空比与槽液传质匹配。{f}只有在 {c['cd']} A/dm² 的窗口内才有意义。",
            f"围绕{f}的调整，最终都要落回三个数：{c['cur']} A、{c['v']} V、{c['kw']} kW。参数表能对上，方案才站得住。",
            f"不要孤立地看{f}。把它和电流密度、槽压、温度放在一张表里，才能判断是电源能力不足还是工艺窗口没打开。",
        ]
    return ["<h2>结论</h2>", _p(_pick(opts, i))]

def _flat(x, out=None):
    if out is None:
        out = []
    for e in x:
        if isinstance(e, list):
            _flat(e, out)
        else:
            out.append(e)
    return out

def _keypoints(item, ind, c, i):
    pts = [
        f"<li>额定电流 {c['cur']} A、峰值 {c['peak']} A：按 {c['cd']} A/dm² × {c['area']} dm² × 1.2 倍余量核算。</li>",
        f"<li>电压取 {c['v']} V 档，并预留 1–2 V 线路压降；{ind['name']}槽压工艺值为 {ind['volt']}。</li>",
        f"<li>建议机型 {c['model_kw']} kW，连续工况按 100% 额定、间歇工况按 60% 连续配置。</li>",
        f"<li>{item['focus']}的边界：温度 {ind['temp']}、占空比 {ind['duty']}，超出窗口副反应上升。</li>",
        f"<li>验收看三项：{ind['metrics'][0][0]}（{ind['metrics'][0][1]}）、{ind['metrics'][1][0]}、以及 8 h 满载温升。</li>",
    ]
    sel = [pts[i % 5], pts[(i + 2) % 5], pts[(i + 4) % 5]]
    return ('<div class="keybox"><div class="kb-h">本文要点 / KEY POINTS</div><ul>' + "".join(sel) + "</ul></div>")

def article_body(item, i, site, products_by_series, links):
    ind = item["ind"]; f = item["focus"]; cat = item["cat"]
    c = calc(ind, i)
    blocks = [_p(_lead(ind, item, c)), _calc_table(ind, c)]

    if cat == "case":
        blocks += _industry_block(ind, i, c)
        pnote = (f"本次按 {item['p']} kW 级配置：额定 {c['cur']} A 在 {item['p']} kW 机型的覆盖范围内，"
                 f"峰值 {c['peak']} A 由 1.2 倍短时能力承担。" if item['p'] >= c['model_kw'] else
                 f"本次按 {item['p']} kW 级配置，需同时限制峰值占空比：额定 {c['cur']} A 接近该机型上限，"
                 f"峰值 {c['peak']} A 只能短时输出，连续生产建议上调一档功率。")
        blocks += [
            "<h2>方案配置</h2>",
            _p(f"以 {item['p']} kW 级脉冲电源为例：按槽体有效面积与 {c['cd']} A/dm² 核算额定电流，再乘 1.2 的容量余量；"
               f"峰值电流按 {ind['peak']} 配置，频率在 "
               f"{'1–10 kHz' if ind['key'] not in ('ec','mao') else '50–2000 Hz'} 区间内按镀层外观逐步优选。"),
            _p(pnote),
            _p(VIEW_NOTE.get(item.get("view", ""), VIEW_NOTE["单槽新增"]).format(ind=ind["name"], sub=f, p=item["p"], cur=c["cur"], v=c["v"], kw=c["kw"])),
            _p(f"波形选择上，{f}场景优先使用"
               + ("双向脉冲，反向脉宽取正向的 10%–20%，用于改善孔内与凹位覆盖。" if ind["key"] in ("pcb", "plastic", "connector") else
                  "单脉冲或高频脉冲，重点控制峰值电流密度与槽液温升。" if ind["key"] in ("anodizing", "polishing", "hardware") else
                  "双极性脉冲，正反向电压独立设定，起弧段限流升压。")),
            _keypoints(item, ind, c, i),
            "<h2>实施要点</h2><ol>" + _pick([
                "<li>先做小样：固定温度与浓度，用 3 组频率/占空比对比镀层外观与厚度分布，确定工艺窗口。</li>"
                "<li>再核容量：按峰值电流选铜排、挂具与接插件，按平均电流核整流模块与散热。</li>"
                "<li>最后联调：与产线 PLC 对接启停、报警与配方，保留手动优先权限。</li>",
                "<li>核算先行：按槽体尺寸与电流密度算出额定电流，再乘 1.2 倍余量选机型，避免“按经验拍功率”。</li>"
                "<li>接线复核：铜排截面积按峰值电流选，接头镀锡并测接触电阻，长距离输出核算压降。</li>"
                "<li>带载验收：假负载分三档加载，记录均流偏差与温升，再上槽联动。</li>",
                "<li>参数基线：以占空比 50%、频率 1 kHz 起步，建立厚度与外观的对照记录。</li>"
                "<li>单向调整：每次只改一个参数，稳定 10 分钟后再取样，避免多参数同时变化。</li>"
                "<li>留档：把最终配方、槽液分析与电源设定一并归档，作为下一批次的起点。</li>",
            ], i) + "</ol>",
            _metrics_table(ind, c),
            _concl(item, ind, c, i),
            "<p class=\"note\">说明：本文参数取自行业常规工艺窗口，案例为典型工况的工程化配置，不含客户名称与商业数据；现场实施请以实测与工艺试验为准。</p>",
        ]
    elif cat == "guide":
        blocks += _industry_block(ind, i, c)
        guides = {
            "电流密度": f"先按 {ind['cd']} 取基准，用有效面积算出额定电流；脉冲工况下峰值电流密度按 {ind['peak']} 配置，平均电流密度不超过基准的 1.5 倍。",
            "输出电压": f"槽压 {ind['volt']} 是工艺值，电源额定电压要在此基础上加线路压降：3 m 以内加 1–2 V，超过 5 m 按每米 0.5–1 V 估算，并向上取标准档位。",
            "脉冲频率": "频率越高，单脉冲沉积时间越短，晶粒越细，但对传质要求越高。PCB、连接器等薄层场景可用 5–20 kHz；电镀厚层、阳极氧化建议 100 Hz–2 kHz。",
            "占空比": f"{ind['name']}常用 {ind['duty']}。占空比降低会提高峰值、降低平均沉积速率，适合改善整平；追求效率时提高占空比，但需同步加强搅拌或喷流。",
            "功率余量": "连续生产按额定 100% 配置，并留 1.2 倍电流余量；间歇生产可留 1.1 倍，但峰值电流必须单独核算，不能只看平均功率。",
            "冷却方式": "额定电流 ≥ 400 A 建议水冷，风冷适合 ≤ 300 A 或环境洁净、间歇工况；水冷要求进水 ≤ 32 ℃、电导率 ≤ 500 μS/cm。",
            "控制接口": "产线联动优先 RS485/Modbus-RTU 或 Profinet；实验室场景保留 0–10 V 模拟量与前面板旋钮，便于快速试参数。",
            "多槽共用": "多槽共用按同时使用系数 0.7–0.8 折算，不建议简单相加；各槽需独立计量与独立过流保护，避免一槽短路拖垮整机。",
            "峰值电流": f"峰值按 {ind['peak']} 取，短时（≤60 s）可达额定 1.2 倍；长期在峰值运行会加速模块老化，合同中应写明峰值持续时间与间隔。",
            "纹波与精度": "电镀与阳极氧化纹波 ≤ 1%（RMS）即可；精密镀层、电解提纯建议 ≤ 0.5%，并同步要求稳流精度 ≤ ±1%。",
        }
        blocks += [
            "<h2>选型计算</h2>",
            _p(f"第一步算电流：单槽额定电流 = 电流密度 × 有效面积 × 1.2。本次算例为 {c['area']} dm²、"
               f"{c['cd']} A/dm²，得出 {c['cur']} A，对应 {c['model_kw']} kW 级机型。"),
            "<h2>逐项确认</h2>",
            _p(guides.get(f, guides["功率余量"])),
            _p("除上述参数外，还要确认三项现场条件：进线容量与断路器规格、槽体到电源的距离、车间环境温度与粉尘。三项任一不满足，都会表现为“电源功率不够”的假象。"),
            _metrics_table(ind, c),
            _concl(item, ind, c, i),
        ]
    elif cat == "qa":
        blocks += [
            "<h2>直接回答</h2>",
            _p(f"在{ind['name']}工况下，{f}的关键是让电源参数服从工艺窗口：{c['cd']} A/dm²、{ind['volt']}、{ind['temp']}。"
               "脱离这三个基准去调电源，很容易得出“脉冲没用”的结论。"),
            "<h2>原因与边界</h2>",
            _p("电解槽是强非线性负载，电流由槽液电导、极板面积与极化共同决定。脉冲间歇期离子浓度回升，允许更高峰值；"
               "但间歇过长会让平均沉积速率下降，形成“参数好看、产量下降”的伪优化。"),
            _p(f"实操建议：以 {c['area']} dm² 的槽体为例，先把频率固定在 1 kHz、占空比 50% 建立基线，记录 "
               f"{ind['metrics'][0][0]} 与 {ind['metrics'][1][0]}；之后每次只改一个参数（±20%），稳定 10 分钟后取样对比。"),
            "<h2>验证方法</h2>",
            "<ul><li>厚度：同一挂具取上、中、下三点，用膜厚仪或库仑法测厚。</li>"
            "<li>外观：目视 + 5 倍放大镜，重点看边缘与凹位。</li>"
            "<li>结合力：按 GB/T 5270 做弯曲或热震试验。</li>"
            "<li>电气：用示波器看峰值与上升沿，确认电源实际输出与设定一致。</li></ul>",
            _metrics_table(ind, c),
            _concl(item, ind, c, i),
        ]
    elif cat == "maint":
        causes = {
            "输出电流上不去": ["槽液电导率偏低或主盐浓度不足", "输出铜排接触电阻大、接插件氧化", "电源限流设定低于工艺需求", "整流模块降额或均流不良"],
            "槽压异常升高": ["极板钝化或阳极泥堆积", "极板间距变小、工件搭接短路", "槽液温度偏低、黏度上升", "线路压降随接头氧化增大"],
            "镀层发黑起皮": ["峰值电流密度过高、边缘烧焦", "前处理除油不彻底", "添加剂失调、光亮剂过量", "脉冲间歇不足，传质跟不上"],
            "电源频繁过流保护": ["槽内工件掉落造成短路", "挂具接触不良产生电弧", "峰值电流设定超过模块能力", "换向死区过短导致直通"],
            "水冷机高温告警": ["进水温度超过 32 ℃", "流量不足或过滤器堵塞", "水垢附着于散热器", "环境温度高、柜内风道短路"],
            "电流显示与实测不符": ["霍尔传感器零点漂移", "采样线受动力线干扰", "分流器温漂", "显示标定系数错误"],
            "换向异常与直通报警": ["换向死区设置过短", "驱动板供电异常", "反并联 IGBT 损坏", "外部干扰导致误触发"],
            "脉冲波形畸变": ["输出滤波电容衰减", "负载侧长线缆电感过大", "采样与反馈环路参数不匹配", "多模块并联均流失衡"],
            "风机噪声与积尘": ["滤网堵塞导致风量下降", "轴承磨损", "风扇固定螺栓松动", "柜内负压吸尘"],
        }.get(f, ["负载与设定不匹配", "接线与接地不规范", "器件老化"])
        blocks += [
            "<h2>先判断是工艺还是电源</h2>",
            _p(f"处理“{f}”前，先用假负载（电阻箱或水负载）验证电源本体：空载电压正常、带载 50% 时波形与显示一致，说明电源无故障，问题在槽体或接线。"
               f"以本次 {c['cur']} A / {c['v']} V 的算例，假负载可按 {c['model_kw']//2} kW 配置，分三档加载。"),
            "<h2>常见原因</h2><ul>" + "".join(f"<li>{x}</li>" for x in causes) + "</ul>",
            "<h2>处理步骤</h2><ol>"
            "<li>断电挂牌，测量进线与输出端子，确认无异常发热与松动。</li>"
            "<li>带假负载分级加载 30%/60%/100%，记录电压、电流、温升与波形。</li>"
            "<li>核对工艺参数：槽液温度、浓度、极板状态、挂具接触。</li>"
            "<li>逐项复位保护值，避免用提高保护阈值的方式“解决”问题。</li></ol>",
            _p(f"若确认是电源侧问题，优先检查功率模块、驱动板与采样回路；{ind['name']}现场湿度大、酸雾重，"
               "控制板受潮与端子腐蚀是最常见的隐性故障源，建议每季度吹扫并做绝缘检查。"),
            _concl(item, ind, c, i),
        ]
    elif cat == "process":
        blocks += _industry_block(ind, i, c)
        blocks += [
            "<h2>工艺窗口</h2>",
            _p(f"{f}的本质是电化学过程的速率控制。在 {ind['temp']} 与 {c['cd']} A/dm² 窗口内，"
               "沉积速率与电流密度近似线性；超出窗口后，副反应（析氢、钝化、烧蚀）占比上升，效率反而下降。"),
            _p(f"以本次 {c['area']} dm² 槽体测算，把电流密度从窗口下限提高 50%，沉积速率约提升 35%–45%，"
               "但镀层内应力与粗糙度同步上升；此时用脉冲间歇替代单纯提流，可以在不牺牲外观的前提下维持产量。"),
            _params_table(ind),
            _metrics_table(ind, c),
            _concl(item, ind, c, i),
        ]
    else:  # buying
        blocks += [
            "<h2>技术协议要写清的五件事</h2>",
            "<ol><li>额定与峰值：额定电流、峰值电流、峰值持续时间与间隔，三者缺一不可。</li>"
            "<li>波形指标：频率范围、占空比范围、上升沿时间、纹波（RMS）。</li>"
            "<li>精度与稳定度：稳压/稳流精度、负载调整率、时漂。</li>"
            "<li>保护与联锁：过流、过压、过热、缺相、水压、换向直通，以及报警输出形式。</li>"
            "<li>验收方法：假负载分级加载、连续 8 小时满载温升、绝缘与耐压试验。</li></ol>",
            "<h2>验收与老化</h2>",
            _p(f"本次算例为 {c['cur']} A / {c['v']} V，建议出厂前做 8 小时满载老化并留存记录，重点看功率模块温差（≤ 8 K）"
               f"与均流偏差（≤ 5%）；到场后再做 2 小时带槽运行，确认槽压与配方一致。"),
            "<h2>价格之外的账</h2>",
            _p(f"按本次 {c['model_kw']} kW 机型、单班 8 小时测算，效率每提高 2 个百分点，一年可省电约 "
               f"{round(c['kwh']*0.02*300, 0):.0f} kWh；而一次非计划停机的损失往往超过设备差价。采购时把效率、备件与响应时间写进合同，比压价更划算。"),
            _metrics_table(ind, c),
            _concl(item, ind, c, i),
        ]
    return _flat(blocks)

def excerpt_of(ind, item, i):
    c = calc(ind, i)
    return (f"{ind['name']} · {item['focus']}：以 {c['area']} dm² 槽体为例核算，额定电流 {c['cur']} A、槽压 "
            f"{c['v']} V，对应 {c['model_kw']} kW 级电源；含工艺窗口、参数配置与验收指标。")
