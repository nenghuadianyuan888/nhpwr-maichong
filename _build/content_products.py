# -*- coding: utf-8 -*-
"""产品内容引擎：参数矩阵 + 工程化文案拼装（每页唯一参数、可核验规格）。"""
import hashlib, math, random

def h(s):
    return int(hashlib.md5(str(s).encode()).hexdigest()[:8], 16)

SERIES = [
    dict(code="PS", cn="单脉冲电源", en="Single-Pulse Power Supply",
         freq=(100, 10000), duty=(10, 90), rise=20, rev=False,
         volt=[12, 15, 18, 24, 36, 48, 60, 80, 100, 150],
         principle="将三相交流经整流、滤波后，由 IGBT 全桥逆变为设定频率的方波，再经高频变压器与快恢复整流输出单向脉冲。脉冲频率、占空比与峰值电流三参数独立可调。",
         apps=["五金挂镀", "PCB 电镀", "铝件阳极氧化", "电解抛光"],
         cat="pulse-plating"),
    dict(code="DPS", cn="双脉冲电源", en="Dual-Pulse (Bipolar) Power Supply",
         freq=(100, 20000), duty=(10, 90), rise=15, rev=True,
         volt=[12, 15, 18, 24, 36, 48, 60, 80, 100, 150],
         principle="在单向脉冲基础上增加 H 桥换向单元，正向脉冲与反向脉冲的幅值、宽度、周期分别设定。反向脉冲用于整平镀层、退除工件尖角处的过量沉积，并活化电极表面。",
         apps=["PCB 高纵横比通孔", "精密连接器", "塑料电镀", "贵金属镀层"],
         cat="dual-pulse"),
    dict(code="HPS", cn="高频脉冲电源", en="High-Frequency Pulse Power Supply",
         freq=(1000, 100000), duty=(5, 95), rise=5, rev=False,
         volt=[12, 15, 18, 24, 36, 48, 60, 80, 100, 150],
         principle="采用软开关移相全桥拓扑，开关频率提升至 20–100 kHz，输出滤波电感与电容显著减小，脉冲边沿更陡、纹波更低，适合对镀层致密度和沉积速率同时要求较高的场合。",
         apps=["电子连接器连续镀", "精密蚀刻", "薄膜沉积", "实验室研究"],
         cat="high-frequency"),
    dict(code="MAO", cn="微弧氧化电源", en="Micro-Arc Oxidation Power Supply",
         freq=(50, 2000), duty=(5, 60), rise=50, rev=True,
         volt=[300, 350, 400, 450, 500, 550, 600, 650, 700, 750],
         principle="输出双极性高压脉冲，在铝、镁、钛表面引发电弧放电，原位生长陶瓷氧化膜。正向电压建立膜层，反向电压抑制局部烧蚀并改善膜层致密度。",
         apps=["铝合金耐磨件", "镁合金壳体", "钛合金医疗件", "航空航天结构件"],
         cat="micro-arc"),
    dict(code="PE", cn="脉冲电解电源", en="Pulse Electrolysis Power Supply",
         freq=(10, 5000), duty=(10, 95), rise=30, rev=True,
         volt=[24, 36, 48, 60, 80, 100, 150, 200, 250, 300],
         principle="以脉冲方式向电解槽供电，间歇期让电极表面离子浓度恢复，降低浓差极化；换向功能可剥离电极钝化膜，适用于电絮凝、电解氧化与金属回收。",
         apps=["电絮凝污水处理", "电解氧化", "金属回收", "次氯酸钠制备"],
         cat="pulse-electrolysis"),
]

POWERS = [1, 2, 3, 5, 10, 15, 20, 30, 50, 100]

def current_of(p_kw, v):
    i = p_kw * 1000.0 / v
    if i >= 1000:
        return int(round(i / 100) * 100), "int100"
    if i >= 100:
        return int(round(i / 10) * 10), "int10"
    return int(round(i)), "int1"

def cooling_of(i):
    return "水冷" if i >= 400 else "风冷"

def structure_of(p_kw, i):
    if p_kw <= 3 and i < 200:
        return "19 英寸机架式（3U）"
    if p_kw <= 15:
        return "落地式机柜（带脚轮）"
    return "落地式动力柜（前后开门）"

def tier_of(p_kw):
    if p_kw <= 3:
        return ("小功率", "实验室、打样线与小批量槽体")
    if p_kw <= 20:
        return ("中功率", "单槽量产线、维修与测试台")
    return ("大功率", "整线集中供电、多槽并联与连续生产")

def volt_class(v):
    if v <= 36:
        return "低压大电流"
    if v <= 150:
        return "中压常规"
    return "高压输出"

POWERS_BIG = [1, 2, 3, 5, 8, 10, 12, 15, 20, 25, 30, 40, 50, 60, 75, 100,
              125, 150, 200, 250, 300, 350, 400, 450, 500]

_VLOW = list(range(6, 121, 2)) + list(range(125, 401, 5))
_VHIGH = list(range(250, 801, 5))
_VMID = list(range(12, 241, 2)) + list(range(245, 601, 5))

VOLTS_BIG = {"PS": _VLOW, "DPS": _VLOW, "HPS": _VLOW, "MAO": _VHIGH, "PE": _VMID}

TARGET_PRODUCTS = 9500


PER_SERIES = TARGET_PRODUCTS // len(SERIES)


def build_products(site, limit=None):
    """参数矩阵：5 个系列各 1900 个型号（功率档 × 电压档，按电流可行性筛选）。"""
    out, idx = [], 0
    for s in SERIES:
        rows = []
        for p in POWERS_BIG:
            for v in VOLTS_BIG[s["code"]]:
                i, _ = current_of(p, v)
                if not (3 <= i <= 6000):
                    continue
                rows.append((p, v, i))
        rows = rows[:PER_SERIES]
        for p, v, i in rows:
            idx += 1
            model = f"NH-{s['code']}{p:03d}-{v}"
            out.append(dict(
                id=idx, series=s, p=p, v=v, i=i, model=model,
                cooling=cooling_of(i) if s["code"] != "MAO" else ("水冷" if p >= 30 else "风冷"),
                structure=structure_of(p, i),
                cat=s["cat"],
                slug=f"{model.lower()}.html",
            ))
    return out[:limit] if limit else out

# ---------------- 文案片段 ----------------
OVERVIEW = [
    "{model} 是 {p}kW / {v}V / {i}A 的{cn}，隶属 {company} {series}系列。整机采用{topo}，输出{wave}，频率 {freq}、占空比 {duty} 连续可调，适用于{app1}、{app2}等工艺。",
    "{company} {model} 为 {p}kW 级{cn}，额定输出 {v}V / {i}A，峰值电流可按 1.2 倍短时输出。设备面向{app1}与{app2}工况设计，支持本地数字面板与 RS485 远程设定，{cool}散热，{struct}结构。",
    "{v}V / {i}A / {p}kW 的{cn} —— {model}，由{company}按{vc}工况配置。输出级采用{topo}，具备恒流、恒压与恒功率三种工作模式，脉冲参数掉电保存，可直接接入产线 PLC。",
]

TOPO = {
    "PS": "IGBT 全桥逆变 + 高频变压器隔离 + 快恢复二极管整流",
    "DPS": "双级拓扑：前级 IGBT 全桥调压，后级 H 桥换向",
    "HPS": "移相全桥软开关（ZVS）+ 同步整流",
    "MAO": "双极性高压脉冲拓扑，正反向独立调压",
    "PE": "IGBT 斩波 + 换向单元 + 输出滤波电抗",
}
WAVE = {
    "PS": "单向方波脉冲",
    "DPS": "正负交替的双向脉冲",
    "HPS": "高边沿速率方波脉冲",
    "MAO": "双极性衰减振荡脉冲",
    "PE": "单向或换向脉冲",
}

PRINCIPLE_EXTRA = {
    "PS": [
        "在电镀工况下，脉冲间歇期让阴极附近的金属离子浓度回升，允许使用高于直流 2–5 倍的峰值电流密度，从而细化晶粒、降低孔隙率。",
        "对于阳极氧化，脉冲输出可抑制局部温升，膜层生长更均匀，硬质氧化场景可将槽液温升控制在 ±1 ℃ 内。",
    ],
    "DPS": [
        "反向脉冲幅值通常取正向的 1.0–3.0 倍，宽度取正向的 5%–20%。反向电流剥离尖角处的过量镀层，是提高通孔深镀能力（TP）的关键手段。",
        "换向死区时间可在 0.1–5 ms 内设定，避免正反向直通；换向单元采用 IGBT 反并联结构，换向过程无机械触点、寿命不受动作次数限制。",
    ],
    "HPS": [
        "开关频率提高后，输出纹波可压到 0.3% 以下，配合多路并联均流，适合连续镀与卷对卷产线对稳定性的要求。",
        "软开关使开关损耗下降，整机效率可达 93%–95%，在 24 小时连续工况下电费差异明显。",
    ],
    "MAO": [
        "起弧阶段采用恒流控制，电压随膜层增厚自然上升；进入稳态后转为恒压控制，避免局部持续放电造成烧蚀。",
        "双极性输出中反向电压通常取正向的 0.6–0.9 倍，反向占空比 10%–30%，可显著降低膜层粗糙度。",
    ],
    "PE": [
        "脉冲间歇使电极表面浓差极化衰减，电絮凝过程中可减少钝化、降低槽压 10%–20%，同等去除率下电耗下降。",
        "换向运行能自动清理阴极结垢，减少人工倒极与停机清洗频次。",
    ],
}

DESIGN = [
    "功率单元采用模块化设计，{p}kW 机型由 {n} 个功率模块并联组成，单模块故障时可降额运行并输出告警，不影响整线生产。",
    "输出端配置直流电抗与吸收电容，抑制换向尖峰；{cool}机型进出风口独立风道，櫃内温升控制在 15 K 以内。",
    "控制板与功率板分腔布置，强弱电隔离，模拟量输入 0–10 V / 4–20 mA 可选，通信支持 RS485（Modbus-RTU），可扩展 Profinet。",
]

SELECT = [
    "按槽体总电流选型：单槽电流 = 电流密度 × 有效镀件面积，再乘 1.2–1.25 的余量；多槽共用时按同时使用系数 0.7–0.8 折算，不建议简单相加。",
    "按槽压选型：额定电压需覆盖槽液电阻压降、极化压降与线路压降之和，常规电镀取 12–24 V，阳极氧化取 20–80 V，微弧氧化取 400–750 V。",
    "按工作制选型：连续生产选 100% 额定输出机型；间歇生产可按 60% 连续 + 短时峰值配置，但需在合同中注明峰值持续时间。",
]

INSTALL = [
    "进线需配同等容量的断路器与快熔，建议加装进线电抗器，抑制电网谐波对同一母线上 PLC、传感器的干扰。",
    "输出铜排与槽体之间的距离尽量缩短，超过 3 m 时按每米 0.5–1 V 估算线路压降，必要时提高一档额定电压。",
    "水冷机型要求进水温度 ≤ 32 ℃、流量 ≥ 设计值、水质电导率 ≤ 500 μS/cm，进水管加装过滤器与流量开关。",
    "首次上电先空载核对设定值与显示值，再带 30% 假负载运行 30 min，确认温升与均流正常后接入槽体。",
    "每季度清理风道滤网、检查铜排紧固力矩；每半年校验电流采样与显示偏差，偏差超过 1% 时重新标定。",
]

FAQ_POOL = {
    "PS": [
        ("脉冲电源的频率和占空比怎么配合着调？",
         "先固定占空比 50%、频率从中段（如 1 kHz）试起，观察镀层外观与沉积速率；出现烧焦或发黑时降峰值电流或缩短脉宽，出现整平不良时提高频率并降低占空比。每次只改一个参数，稳定 5–10 分钟后取样。"),
        ("脉冲电源可以直接替换原有直流整流器吗？",
         "可以，但需核对三点：槽体额定电流是否覆盖脉冲峰值电流、铜排与挂具能否承受峰值、产线 PLC 是否只接受直流信号。峰值电流通常是直流的 2–5 倍，母线与接插件要按峰值选型。"),
        ("占空比很低时，平均电流上不去是什么原因？",
         "多为电源峰值电流限幅或槽液导电性不足。先确认峰值电流设定是否达到要求，再检查槽液温度与主盐浓度；低占空比下平均电流 = 峰值 × 占空比，若峰值被限幅，平均值自然偏低。"),
    ],
    "DPS": [
        ("双脉冲的反向电流会不会把镀层退掉？",
         "反向脉宽通常只占正向的 5%–20%，其作用是整平与活化，净沉积仍为正。若反向比例过高会出现镀层发暗、沉积速率明显下降，建议从 5% 起步，按深镀能力逐步增加。"),
        ("换向时听到继电器响声正常吗？",
         "IGBT 换向单元无机械触点，正常只有轻微电磁声。若出现明显“嗒嗒”声，多为换向死区设置过短导致直通保护反复动作，应把死区调到 0.5 ms 以上并检查驱动板。"),
        ("双脉冲能做多高的频率？",
         "常规机型正反向频率独立可设，范围 100 Hz–20 kHz；超过 10 kHz 时反向脉宽受限，实际可用占空比会变窄，选型时需按工艺给出具体频率与脉宽。"),
    ],
    "HPS": [
        ("高频开关电源和可控硅整流器怎么选？",
         "功率 ≤ 300 kW、要求纹波小、体积小、效率高时选高频开关；超大电流（>10 kA）、电网波动大、预算敏感时可控硅更稳妥。高频机对电网谐波更友好，但抗冲击过载能力弱于可控硅。"),
        ("高频机输出纹波大是什么原因？",
         "常见原因是输出滤波电容衰减、并联模块均流不良或采样线受干扰。先测各模块电流是否一致，再检查电容容值与 ESR，最后排查采样线是否与动力线并行敷设。"),
        ("高频电源的电磁干扰会影响车间仪表吗？",
         "合格机型传导与辐射骚扰满足 GB/T 17799 相关限值。现场若干扰明显，优先检查接地是否单点、输出线是否使用屏蔽或双绞、进线是否装电抗器。"),
    ],
    "MAO": [
        ("微弧氧化为什么必须用双极性电源？",
         "单向高压持续放电会在膜层薄弱处集中烧蚀，双极性通过反向脉冲打断放电通道、重新分布电弧，膜层更致密、粗糙度更低，同时减少工件局部熔损。"),
        ("起弧电压一般设多少？",
         "铝合金在硅酸盐体系下起弧电压通常 260–320 V，随膜厚增加升至 450–600 V。建议起弧阶段限流、升压斜率控制在 5–10 V/s，避免瞬间大电流击穿。"),
        ("膜层厚度和电量是什么关系？",
         "膜厚近似与单位面积电量成正比，常规工艺约 1 μm 对应 1.2–1.8 C/cm²，具体随基材与电解液变化，建议先用小样建立电量—膜厚曲线再放大生产。"),
    ],
    "PE": [
        ("电絮凝为什么用脉冲而不用直流？",
         "直流运行电极钝化快、槽压上升、能耗高；脉冲间歇让极板表面重新活化，槽压可降低 10%–20%，同时减少污泥中的金属氧化物夹杂。"),
        ("换向周期设多长合适？",
         "处理高硬度或高硅废水时建议 5–15 min 换向一次；一般废水 30–60 min 即可。换向过频会增加电极损耗，过疏则钝化明显。"),
        ("脉冲电解电源能用于次氯酸钠发生器的供电吗？",
         "可以，但需按电解槽的槽压与电流重新核算，并确认电源输出纹波不会影响电极寿命；发生器通常要求稳流精度 ≤1%，选型时需注明。"),
    ],
}

RELATED_NEWS_TOPICS = {
    "PS": ["pulse-plating-parameters", "pulse-frequency-duty", "pulse-vs-dc"],
    "DPS": ["dual-pulse-reverse", "through-hole-throwing", "dual-pulse-fault"],
    "HPS": ["hf-vs-scr", "ripple-control", "efficiency-compare"],
    "MAO": ["mao-voltage", "mao-coating-thickness", "mao-cooling"],
    "PE": ["electrocoagulation-power", "electrolysis-energy", "electrode-passivation"],
}

def product_content(prod, site, company):
    s = prod["series"]; p, v, i = prod["p"], prod["v"], prod["i"]
    seed = h(prod["model"])
    rnd = random.Random(seed)
    pname = s["cn"]
    freq = f"{s['freq'][0]/1000:g}–{s['freq'][1]/1000:g} kHz" if s["freq"][1] >= 1000 else f"{s['freq'][0]}–{s['freq'][1]} Hz"
    duty = f"{s['duty'][0]}–{s['duty'][1]}%"
    wave = WAVE[s["code"]]
    tier_name, tier_use = tier_of(p)
    vc = volt_class(v)
    modules = max(1, math.ceil(p / 10))
    ov = OVERVIEW[seed % len(OVERVIEW)].format(
        model=prod["model"], p=p, v=v, i=i, cn=pname, company=company["name"],
        series=f"NH-{s['code']}", topo=TOPO[s["code"]], wave=wave, freq=freq, duty=duty,
        app1=s["apps"][0], app2=s["apps"][1], cool=prod["cooling"], struct=prod["structure"],
        vc=vc)

    overview = [ov]
    overview.append(
        f"设备额定输出 {p} kW，输出电压 {v} V DC，额定电流 {i} A，峰值电流 {int(i*1.2)} A（≤60 s），"
        f"整机效率 ≥{92 if s['code']!='MAO' else 88}%，电流稳定度 ≤±1%，负载调整率 ≤±1%，"
        f"纹波（RMS）≤{0.5 if s['code']=='HPS' else 1.0}%。冷却方式为{prod['cooling']}，结构为{prod['structure']}，"
        f"防护等级 IP{21 if prod['cooling']=='风冷' else 31}，安装环境温度 −10–45 ℃。"
    )

    params = [
        ("产品型号", prod["model"]),
        ("额定功率", f"{p} kW"),
        ("输出电压", f"0–{v} V DC 连续可调"),
        ("额定电流", f"{i} A"),
        ("峰值电流", f"{int(i*1.2)} A（≤60 s，间隔 ≥5 min）"),
        ("输出波形", wave),
        ("脉冲频率", freq + "，连续可调"),
        ("占空比", duty),
        ("电流上升沿", f"≤{s['rise']} μs（额定负载 10%–90%）"),
        ("稳压/稳流精度", "≤±0.5% / ≤±1%"),
        ("输出纹波", f"≤{0.5 if s['code']=='HPS' else 1.0}%（RMS）"),
        ("整机效率", f"≥{92 if s['code']!='MAO' else 88}%"),
        ("冷却方式", prod["cooling"]),
        ("结构形式", prod["structure"]),
        ("防护等级", f"IP{21 if prod['cooling']=='风冷' else 31}"),
        ("控制接口", "本地数字面板 / RS485 Modbus-RTU / 0–10 V 或 4–20 mA（选配）"),
        ("保护功能", "过压、过流、过热、缺相、水压低（水冷机型）、换向直通保护"),
        ("执行标准", "GB/T 3859.1、GB 4943.1、JB/T 10095（参考）"),
        ("产地 / 品牌", f"山东济南 / {company['short']}"),
    ]

    principle = [s["principle"]] + PRINCIPLE_EXTRA[s["code"]]
    principle.append(
        f"本机型在 {v} V 输出下的额定电流为 {i} A，{prod['cooling']}方式可把功率器件结温控制在 125 ℃ 以内；"
        f"若现场环境温度长期高于 40 ℃，应按每升高 1 ℃ 降额 1.5% 使用，或选大一档功率。"
    )

    design = [DESIGN[0].format(p=p, n=modules, cool=prod["cooling"]).replace("櫃", "柜"),
              DESIGN[1].format(cool=prod["cooling"]), DESIGN[2]]

    apps = [f"{tier_name}机型（{p} kW）典型用于{tier_use}。"] + \
           [f"{a}：{app_note(a)}" for a in s["apps"][:3]]

    faqs = FAQ_POOL[s["code"]]
    return dict(
        overview=overview, params=params, principle=principle, design=design,
        apps=apps, select=SELECT, install=INSTALL, faqs=faqs,
        tier=tier_name, vc=vc, freq=freq, duty=duty,
    )

APP_NOTES = {
    "五金挂镀": "挂具电流按镀件总表面积 × 电流密度核算，镍 2–6 A/dm²、硬铬 30–60 A/dm²",
    "PCB 电镀": "板面与孔内电流密度差异大，需按 2–5 A/dm² 板面值配峰值电流",
    "铝件阳极氧化": "硫酸 160–200 g/L、18–22 ℃，电压 15–20 V，膜厚 10–25 μm",
    "电解抛光": "磷酸-硫酸体系 60–80 ℃，电流密度 20–50 A/dm²",
    "PCB 高纵横比通孔": "纵横比 >8:1 时依赖反向脉冲改善孔内交换",
    "精密连接器": "连续镀线速度与脉冲周期需匹配，避免头尾厚度差",
    "塑料电镀": "化学镀底层薄，峰值电流不宜过高以免起泡",
    "贵金属镀层": "金、钯镀层厚度小，脉冲可降低孔隙率与用量",
    "电子连接器连续镀": "卷对卷高速线要求纹波低、响应快",
    "精密蚀刻": "脉冲可减少侧蚀，线宽均匀性提升",
    "薄膜沉积": "实验室小电流、高精度场景",
    "实验室研究": "需要程控与数据记录接口",
    "铝合金耐磨件": "膜厚 20–60 μm，硬度可达 800–1500 HV",
    "镁合金壳体": "需控制反向电压防止过烧",
    "钛合金医疗件": "膜层生物相容性依赖致密度",
    "航空航天结构件": "大面积工件要求电流分布均匀",
    "电絮凝污水处理": "电压 10–30 V，电流密度按极板面积 10–30 mA/cm²",
    "电解氧化": "强氧化剂生成依赖稳定电流密度",
    "金属回收": "低电压大电流，阴极沉积均匀性关键",
    "次氯酸钠制备": "槽压 3–4 V/槽，稳流精度要求高",
}

def app_note(a):
    return APP_NOTES.get(a, "按工艺参数核算电流密度与槽压")
