# -*- coding: utf-8 -*-
"""English product copy engine (mirrors content_products.product_content)."""
import math
from content_products import (SERIES, POWERS, h, tier_of, volt_class,
                              current_of)

TOPO_EN = {
    "PS": "IGBT full-bridge inversion, high-frequency transformer isolation and fast-recovery rectification",
    "DPS": "two-stage topology: IGBT full-bridge regulation followed by an H-bridge reversing stage",
    "HPS": "phase-shifted full-bridge soft switching (ZVS) with synchronous rectification",
    "MAO": "bipolar high-voltage pulse topology with independent forward and reverse regulation",
    "PE": "IGBT chopping with a reversing stage and output filter reactor",
}

WAVE_EN = {
    "PS": "unipolar square-wave pulse",
    "DPS": "bipolar alternating pulse",
    "HPS": "high-slew-rate square pulse",
    "MAO": "bipolar damped-oscillation pulse",
    "PE": "unipolar or reversing pulse",
}

TIER_USE_EN = {"小功率": "laboratory, pilot-line and small-batch tanks",
               "中功率": "single-tank production lines, repair and test benches",
               "大功率": "central supply for full lines, multi-tank parallel operation and continuous production"}

PRINCIPLE_EXTRA_EN = {
    "PS": [
        "In plating service the pulse-off interval lets metal ions replenish at the cathode surface, so peak current densities two to five times the DC value can be used; the result is finer grain size and lower porosity.",
        "In anodising the pulsed output suppresses local heating, giving more uniform film growth; in hard anodising the bath temperature can be held within ±1 °C.",
    ],
    "DPS": [
        "The reverse pulse is normally set to 1.0–3.0 times the forward amplitude and 5%–20% of the forward width. It strips excess deposit from edges and is the key lever for through-hole throwing power.",
        "Commutation dead time is settable from 0.1 to 5 ms to prevent shoot-through. The reversing stage uses anti-parallel IGBTs, so there are no mechanical contacts and no action-count limit.",
    ],
    "HPS": [
        "A higher switching frequency brings output ripple below 0.3%, and with multi-module current sharing this suits reel-to-reel and continuous plating lines.",
        "Soft switching reduces switching loss; overall efficiency reaches 93%–95%, which is decisive for 24-hour operation.",
    ],
    "MAO": [
        "During arc ignition the unit runs in constant-current mode and voltage rises as the coating grows; once stable it switches to constant voltage to avoid sustained local discharge and burn marks.",
        "In bipolar output the reverse voltage is typically 0.6–0.9 of the forward value with 10%–30% reverse duty, which markedly reduces coating roughness.",
    ],
    "PE": [
        "The pulse-off interval lets concentration polarisation decay at the electrode; in electrocoagulation this reduces passivation and lowers cell voltage by 10%–20% at the same removal rate.",
        "Reversing operation clears cathode scaling automatically, cutting manual polarity changes and downtime for cleaning.",
    ],
}

OVERVIEW_EN = [
    "{model} is a {p} kW / {v} V / {i} A {series} from {company}. The output stage uses {topo} and delivers {wave} with frequency {freq} and duty {duty} continuously adjustable, suited to {app1} and {app2}.",
    "{company} {model} is a {p} kW-class {series} rated {v} V / {i} A, with a 1.2× short-time peak capability. It is engineered for {app1} and {app2}, offers local digital control plus RS485 remote setting, and is {cool} cooled in a {struct}.",
    "{v} V / {i} A / {p} kW {series} — {model}, configured by {company} for {vc} duty. The output stage uses {topo} with constant-current, constant-voltage and constant-power modes; pulse parameters survive power loss and the unit connects directly to a line PLC.",
]

DESIGN_EN = [
    "Power stages are modular: the {p} kW frame uses {n} parallel modules, so a single module fault allows derated operation with an alarm instead of stopping the line.",
    "A DC reactor and snubber capacitor at the output suppress commutation spikes; the {cool}-cooled frame uses separate intake and exhaust ducts and holds internal temperature rise below 15 K.",
    "Control and power boards sit in separate compartments with galvanic isolation; analogue input is 0–10 V or 4–20 mA and communication is RS485 (Modbus-RTU), with Profinet optional.",
]

SELECT_EN = [
    "Size by bath current: single-tank current = current density × active workpiece area, multiplied by 1.2–1.25 headroom. For multiple tanks sharing one unit use a 0.7–0.8 simultaneity factor rather than simple addition.",
    "Size by cell voltage: the rated voltage must cover bath resistive drop, polarisation and cabling drop. Common plating runs 12–24 V, anodising 20–80 V and micro-arc oxidation 400–750 V.",
    "Size by duty: choose 100% rated output for continuous production; for intermittent work a 60% continuous rating plus short-time peak is acceptable, provided the peak duration is written into the contract.",
]

INSTALL_EN = [
    "Provide a breaker and fast fuse of matching rating at the incoming supply, and fit a line reactor to keep harmonics away from PLCs and sensors on the same bus.",
    "Keep output busbar runs to the tank short; beyond 3 m allow 0.5–1 V per metre of drop and, if needed, step up one voltage class.",
    "Water-cooled units require inlet water ≤ 32 °C, design flow, conductivity ≤ 500 µS/cm, plus a filter and flow switch on the inlet.",
    "On first power-up verify setpoints against the display at no load, then run 30 minutes at 30% on a resistive load before connecting the tank.",
    "Clean the air duct filter quarterly and re-torque busbar joints; verify current sampling against a reference every six months and recalibrate if deviation exceeds 1%.",
]

FAQ_POOL_EN = {
    "PS": [
        ("How should pulse frequency and duty cycle be adjusted together?",
         "Start at 50% duty and a mid-range frequency such as 1 kHz, then watch coating appearance and deposition rate. Burn marks call for lower peak current or a shorter on-time; poor levelling calls for higher frequency and lower duty. Change one parameter at a time and sample after 5–10 minutes."),
        ("Can a pulse supply directly replace an existing DC rectifier?",
         "Yes, provided you check three things: the rated current covers the pulse peak, busbars and jigs can carry the peak, and the line PLC accepts the signal. Peak current is typically 2–5 times DC, so busbars and connectors must be sized for the peak."),
        ("Why does average current stay low at very low duty cycle?",
         "Usually peak-current limiting or insufficient bath conductivity. Confirm the peak setpoint is reached, then check bath temperature and main-salt concentration; at low duty the average equals peak × duty, so a limited peak keeps the average low."),
    ],
    "DPS": [
        ("Will the reverse pulse strip the deposit?",
         "Reverse width is normally only 5%–20% of forward width and acts to level and activate; net deposition stays positive. Excessive reverse ratio dulls the deposit and slows plating, so start at 5% and increase only as throwing power requires."),
        ("Is a clicking noise during commutation normal?",
         "An IGBT reversing stage has no mechanical contacts and should only hum faintly. Repeated loud clicks usually mean the dead time is too short and shoot-through protection is tripping; set dead time above 0.5 ms and inspect the driver board."),
        ("What frequency can a bipolar supply reach?",
         "Forward and reverse frequencies are set independently, typically 100 Hz–20 kHz. Above 10 kHz the usable reverse width narrows, so specify actual frequency and width with the order."),
    ],
    "HPS": [
        ("Switching supply or thyristor rectifier — which should I choose?",
         "Below roughly 300 kW, where low ripple, small footprint and high efficiency matter, choose switching. For very high currents above 10 kA, weak grids or tight budgets a thyristor unit is more forgiving, though it needs harmonic mitigation."),
        ("What causes high output ripple on a switching unit?",
         "Aged output capacitors, poor current sharing between parallel modules or disturbed sensing leads. Compare module currents first, then check capacitance and ESR, then look for sensing leads routed alongside power cables."),
        ("Can EMI from the supply disturb shop-floor instruments?",
         "Compliant units meet the relevant GB/T 17799 limits. If interference appears, check for single-point earthing, shielded or twisted output cables and a line reactor at the input."),
    ],
    "MAO": [
        ("Why must micro-arc oxidation use a bipolar supply?",
         "Sustained unipolar discharge concentrates on weak spots and burns through the coating. Reverse pulses interrupt the discharge channel and redistribute the arcs, giving a denser coating, lower roughness and less local melting."),
        ("What ignition voltage should be set?",
         "For aluminium in a silicate bath ignition usually occurs at 260–320 V and rises to 450–600 V as the coating grows. Limit current during ignition and ramp at 5–10 V/s to avoid breakdown."),
        ("How does coating thickness relate to charge?",
         "Thickness is roughly proportional to charge per unit area: about 1.2–1.8 C/cm² per micron, depending on substrate and electrolyte. Establish a charge-versus-thickness curve on coupons before scaling up."),
    ],
    "PE": [
        ("Why use pulsed rather than DC current in electrocoagulation?",
         "DC passivates the electrodes quickly, raising cell voltage and energy use. Pulse-off intervals reactivate the plate surface, cutting cell voltage by 10%–20% and reducing metal-oxide inclusions in the sludge."),
        ("How often should polarity be reversed?",
         "For hard or high-silica wastewater every 5–15 minutes; for ordinary wastewater 30–60 minutes is enough. Too frequent reversing wears electrodes, too slow allows passivation."),
        ("Can a pulsed electrolysis supply feed a hypochlorite generator?",
         "Yes, but recalculate cell voltage and current, and confirm ripple will not shorten electrode life. Generators typically require current stability within ±1%, so state this in the specification."),
    ],
}

APP_NOTES_EN = {
    "五金挂镀": "Rack plating: current from total part area × current density; nickel 2–6 A/dm², hard chrome 30–60 A/dm².",
    "PCB 电镀": "Panel and hole currents differ widely; size peak current from a 2–5 A/dm² panel value.",
    "铝件阳极氧化": "Sulphuric bath 160–200 g/L at 18–22 °C, 15–20 V, film 10–25 µm.",
    "电解抛光": "Phosphoric–sulphuric bath at 60–80 °C, 20–50 A/dm².",
    "PCB 高纵横比通孔": "Above 8:1 aspect ratio, reverse pulses are what improve hole exchange.",
    "精密连接器": "Line speed must match the pulse period to avoid head-to-tail thickness drift.",
    "塑料电镀": "The electroless seed layer is thin; excessive peak current causes blistering.",
    "贵金属镀层": "Thin gold or palladium layers: pulsing lowers porosity and metal consumption.",
    "电子连接器连续镀": "Reel-to-reel lines need low ripple and fast response.",
    "精密蚀刻": "Pulsing reduces undercut and improves line-width uniformity.",
    "薄膜沉积": "Laboratory-scale, low-current, high-precision work.",
    "实验室研究": "Requires programmable control and data logging.",
    "铝合金耐磨件": "Coating 20–60 µm, hardness up to 800–1500 HV.",
    "镁合金壳体": "Reverse voltage must be limited to prevent over-burning.",
    "钛合金医疗件": "Biocompatibility depends on coating density.",
    "航空航天结构件": "Large parts demand uniform current distribution.",
    "电絮凝污水处理": "10–30 V, 10–30 mA/cm² on plate area.",
    "电解氧化": "Oxidant generation depends on a stable current density.",
    "金属回收": "Low voltage, high current; uniform cathode deposition is critical.",
    "次氯酸钠制备": "3–4 V per cell, tight current regulation.",
}


APP_NAME_EN = {
    "五金挂镀": "hardware rack plating", "PCB 电镀": "PCB copper plating",
    "铝件阳极氧化": "aluminium anodising", "电解抛光": "electrolytic polishing",
    "PCB 高纵横比通孔": "high-aspect-ratio through holes", "精密连接器": "precision connectors",
    "塑料电镀": "plating on plastics", "贵金属镀层": "precious-metal deposits",
    "电子连接器连续镀": "connector reel-to-reel plating", "精密蚀刻": "precision etching",
    "薄膜沉积": "thin-film deposition", "实验室研究": "laboratory research",
    "铝合金耐磨件": "aluminium wear parts", "镁合金壳体": "magnesium housings",
    "钛合金医疗件": "titanium medical parts", "航空航天结构件": "aerospace structures",
    "电絮凝污水处理": "electrocoagulation wastewater treatment", "电解氧化": "electrolytic oxidation",
    "金属回收": "metal recovery", "次氯酸钠制备": "sodium hypochlorite generation",
}


def app_name(a):
    return APP_NAME_EN.get(a, a)


COOL_EN = {"水冷": "water-cooled", "风冷": "air-cooled"}
STRUCT_EN = {"19 英寸机架式（3U）": "19-inch rack (3U)",
             "落地式机柜（带脚轮）": "floor-standing cabinet with castors",
             "落地式动力柜（前后开门）": "floor-standing power cabinet, front and rear doors"}


def cool_en(x):
    return COOL_EN.get(x, x)


def struct_en(x):
    return STRUCT_EN.get(x, x)


def app_note_en(a):
    return APP_NOTES_EN.get(a, "Size by current density and cell voltage to your process.")


def product_content_en(prod, site, company):
    s = prod["series"]
    p, v, i = prod["p"], prod["v"], prod["i"]
    seed = h(prod["model"])
    freq = (f"{s['freq'][0]/1000:g}–{s['freq'][1]/1000:g} kHz" if s["freq"][1] >= 1000
            else f"{s['freq'][0]}–{s['freq'][1]} Hz")
    duty = f"{s['duty'][0]}–{s['duty'][1]}%"
    wave = WAVE_EN[s["code"]]
    tier_cn, tier_use = tier_of(p)
    tier = {"小功率": "low-power", "中功率": "mid-power", "大功率": "high-power"}[tier_cn]
    WATER = prod["cooling"] == "水冷"
    vc_cn = volt_class(v)
    vc = {"低压大电流": "low-voltage high-current", "中压常规": "standard medium-voltage",
          "高压输出": "high-voltage"}[vc_cn]
    modules = max(1, math.ceil(p / 10))
    eff = 88 if s["code"] == "MAO" else 92

    ov = OVERVIEW_EN[seed % len(OVERVIEW_EN)].format(
        model=prod["model"], p=p, v=v, i=i, series=f"NH-{s['code']} {s['en']}",
        company=company["en"].rstrip("."), topo=TOPO_EN[s["code"]], wave=wave, freq=freq, duty=duty,
        app1=app_name(s["apps"][0]), app2=app_name(s["apps"][1]), cool=prod["cooling"], struct=prod["structure"], vc=vc)

    overview = [ov,
        f"Rated output is {p} kW at {v} V DC and {i} A, with peak current {int(i*1.2)} A for up to 60 s. "
        f"Overall efficiency ≥ {eff}%, current stability ≤ ±1%, load regulation ≤ ±1%, ripple (RMS) "
        f"≤ {0.5 if s['code'] == 'HPS' else 1.0}%. Cooling is {cool_en(prod['cooling'])}, the frame is {struct_en(prod['structure'])}, "
        f"protection is IP{31 if WATER else 21} and the ambient range is −10 to 45 °C."]

    params = [
        ("Model", prod["model"]),
        ("Rated power", f"{p} kW"),
        ("Output voltage", f"0–{v} V DC, continuously adjustable"),
        ("Rated current", f"{i} A"),
        ("Peak current", f"{int(i*1.2)} A (≤ 60 s, ≥ 5 min interval)"),
        ("Output waveform", wave),
        ("Pulse frequency", f"{freq}, continuously adjustable"),
        ("Duty cycle", duty),
        ("Current rise time", f"≤ {s['rise']} µs (10%–90% at rated load)"),
        ("Voltage / current accuracy", "≤ ±0.5% / ≤ ±1%"),
        ("Output ripple", f"≤ {0.5 if s['code'] == 'HPS' else 1.0}% (RMS)"),
        ("Efficiency", f"≥ {eff}%"),
        ("Cooling", cool_en(prod["cooling"])),
        ("Construction", struct_en(prod["structure"])),
        ("Protection class", f"IP{31 if WATER else 21}"),
        ("Control interface", "Local digital panel / RS485 Modbus-RTU / 0–10 V or 4–20 mA (optional)"),
        ("Protections", "Over-voltage, over-current, over-temperature, phase loss, low water pressure (water-cooled), shoot-through"),
        ("Standards", "GB/T 3859.1, GB 4943.1, JB/T 10095 (reference)"),
        ("Origin / brand", "Jinan, Shandong / Nenghua Power"),
    ]

    principle = [
        "The output stage converts three-phase AC to a regulated DC link and then switches it through an IGBT bridge, "
        "so pulse frequency, duty cycle and peak current are independent settings rather than fixed by the mains.",
    ] + PRINCIPLE_EXTRA_EN[s["code"]] + [
        f"At {v} V the frame delivers {i} A with junction temperatures held below 125 °C by {cool_en(prod['cooling'])} cooling. "
        f"If ambient temperature stays above 40 °C, derate 1.5% per additional degree or select one size up.",
    ]

    design = [DESIGN_EN[0].format(p=p, n=modules, cool=cool_en(prod["cooling"])),
              DESIGN_EN[1].format(cool=cool_en(prod["cooling"])), DESIGN_EN[2]]

    apps = [f"The {p} kW frame is typically applied to {TIER_USE_EN[tier_cn]}."] + \
           [f"{app_name(a)}: {app_note_en(a)}" for a in s["apps"][:3]]

    return dict(overview=overview, params=params, principle=principle, design=design,
                apps=apps, select=SELECT_EN, install=INSTALL_EN, faqs=FAQ_POOL_EN[s["code"]],
                tier=tier, vc=vc, freq=freq, duty=duty)
