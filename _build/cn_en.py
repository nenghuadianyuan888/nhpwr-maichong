# -*- coding: utf-8 -*-
"""English article engine: 12 industries × 6 editorial angles.

Mirrors the Chinese engine in content_news.py but writes English copy.
Numbers come from the shared calc() so product links and tables stay consistent.
"""
import hashlib
from content_news import calc, _stable

# ---------------------------------------------------------------- industries
IND = [
    dict(key="pcb", name="PCB copper plating", series=["DPS", "HPS", "PS"],
         bath="CuSO4·5H2O 60–90 g/L, H2SO4 180–220 g/L, Cl- 40–80 mg/L with proprietary brightener and leveller",
         temp="22–28 °C", cd="2–5 A/dm² on panel, 1–2 A/dm² in holes", volt="12–24 V",
         peak="4–10 A/dm² peak", duty="20%–60%",
         metrics=[("Through-hole throwing power (TP)", "≥ 80%"), ("Panel thickness uniformity", "±10%"), ("Deposition rate", "0.3–0.5 µm/min")],
         pains=["At aspect ratios above 8:1 ion exchange inside the hole lags and the mid-hole deposit thins",
                "Panel-to-hole current density differs by 2–3×, giving rough panels and voided holes",
                "Additive consumption is fast, so bath analysis has to run frequently"],
         subs=["through-hole panel plating", "HDI blind-via fill", "flexible circuit reel-to-reel plating"]),
    dict(key="zinc", name="acid and alkaline zinc plating", series=["PS", "DPS", "PE"],
         bath="Acid chloride: ZnCl2 60–90 g/L, KCl 180–220 g/L, H3BO3 25–35 g/L, pH 4.8–5.4; alkaline: ZnO 10–14 g/L, NaOH 110–140 g/L",
         temp="20–32 °C", cd="0.8–3.0 A/dm²", volt="6–14 V",
         peak="2–4 A/dm² peak", duty="30%–80%",
         metrics=[("Coating thickness distribution", "±12%"), ("Salt-spray hours (white rust)", "≥ 48 h"), ("Brightener consumption", "≤ 0.15 mL/Ah")],
         pains=["High-current edges burn and need post-polishing",
                "Barrel plating suffers poor contact and uneven deposit on small parts",
                "Iron contamination builds up and dulls the deposit"],
         subs=["barrel zinc plating of fasteners", "rack zinc on stampings", "zinc-nickel alloy plating"]),
    dict(key="hardware", name="hardware rack plating", series=["PS", "DPS", "HPS"],
         bath="Watts nickel 250–300 g/L NiSO4·6H2O, 45–60 g/L NiCl2, 35–45 g/L H3BO3 at pH 3.8–4.4; hard chrome 230–270 g/L CrO3",
         temp="nickel 50–58 °C, hard chrome 50–55 °C", cd="nickel 2–6 A/dm², hard chrome 30–60 A/dm²", volt="8–18 V",
         peak="up to 3× the DC value", duty="30%–70%",
         metrics=[("Coating porosity", "≤ 2 pores/cm²"), ("Hardness (hard chrome)", "900–1100 HV"), ("Top-to-bottom thickness spread", "≤ 15%")],
         pains=["Current distribution along the rack leaves the bottom end burnt",
                "Deep recesses and blind holes receive almost no deposit",
                "High-current-density areas roughen and need a second polishing pass"],
         subs=["sanitaryware nickel-chrome", "hydraulic rod hard chrome", "fastener barrel plating"]),
    dict(key="plastic", name="plating on plastics", series=["PS", "DPS", "HPS"],
         bath="8–12 µm electroless nickel seed, then pyrophosphate copper at 20–25 °C and acid copper 180–220 g/L CuSO4 with 40–60 g/L H2SO4",
         temp="acid copper 22–26 °C", cd="0.5–3.0 A/dm², ramped", volt="6–15 V",
         peak="start at 0.5 A/dm² and ramp linearly within 5 min", duty="40%–80%",
         metrics=[("Adhesion", "≥ 8 N/cm"), ("Blister rate", "≤ 0.5%"), ("Visual yield", "≥ 97%")],
         pains=["The electroless seed is thin, so an inrush current causes blistering",
                "Complex ABS geometry shadows recesses",
                "Bath temperature drift changes deposit stress"],
         subs=["automotive interior trim plating", "sanitary plastic components", "consumer electronics shells"]),
    dict(key="anodizing", name="aluminium anodising", series=["PS", "HPS", "DPS"],
         bath="H2SO4 160–200 g/L with 5–15 g/L Al3+; oxalic and hard-anodising systems use separate formulations",
         temp="18–22 °C (hard anodising 0–5 °C)", cd="1.2–1.8 A/dm²", volt="15–20 V (hard 40–80 V)",
         peak="2.0–2.5 A/dm²", duty="50%–90%",
         metrics=[("Film thickness", "10–25 µm"), ("Thickness uniformity", "±2 µm"), ("Seal weight loss", "≤ 30 mg/dm²")],
         pains=["Film growth releases heat and local hot spots thin the coating",
                "Large racks carry uneven current and show colour banding",
                "Hard anodising is hard to keep cool and prone to burning"],
         subs=["architectural profile anodising", "hard anodising of cylinders", "colour anodising"]),
    dict(key="mao", name="micro-arc oxidation", series=["MAO", "DPS"],
         bath="8–15 g/L sodium silicate or a phosphate system, pH 11–13, conductivity 2–6 mS/cm",
         temp="20–40 °C with forced cooling", cd="5–20 A/dm²", volt="forward 400–600 V, reverse 0.6–0.9×",
         peak="20–30 A/dm² during ignition", duty="10%–30%",
         metrics=[("Coating thickness", "20–60 µm"), ("Microhardness", "800–1500 HV"), ("Roughness Ra", "0.8–2.0 µm")],
         pains=["Ignition inrush burns sharp corners",
                "Bath temperature rises quickly and coating colour drifts",
                "Large parts see uneven current distribution"],
         subs=["wear parts in aluminium alloy", "magnesium housings", "titanium functional coatings"]),
    dict(key="polishing", name="electrolytic polishing", series=["PS", "HPS", "PE"],
         bath="60%–70% phosphoric acid with 15%–25% sulphuric acid, or a stainless-specific mixed acid",
         temp="60–80 °C", cd="20–50 A/dm²", volt="6–12 V",
         peak="50–60 A/dm² short-time", duty="40%–80%",
         metrics=[("Surface roughness", "Ra ≤ 0.1 µm"), ("Gloss", "≥ 600 GU"), ("Material removal", "5–15 µm")],
         pains=["Edges over-dissolve at high current density",
                "Bath ageing raises viscosity and kills the finish",
                "Temperature and current density must move together"],
         subs=["stainless tube polishing", "medical instrument polishing", "aluminium bright dipping"]),
    dict(key="ecoat", name="electrophoretic coating (e-coat)", series=["PE", "PS"],
         bath="Cathodic epoxy or acrylic emulsion, 18%–22% solids, pH 5.6–6.4, conductivity 1200–1800 µS/cm",
         temp="28–32 °C", cd="0.1–0.3 A/dm² (deposition)", volt="150–350 V",
         peak="0.4 A/dm² in the first 30 s", duty="continuous DC with optional pulse",
         metrics=[("Film thickness", "18–25 µm"), ("Throw power into cavities", "≥ 60%"), ("Cure adhesion (cross-hatch)", "0 classes lost")],
         pains=["Thin films form where current density is high (edge build-up)",
                "Cavities and box sections receive almost no coating",
                "Bath solids drift and film thickness becomes unstable"],
         subs=["automotive body e-coat", "appliance housing e-coat", "aluminium profile e-coat"]),
    dict(key="ec", name="electrocoagulation wastewater treatment", series=["PE", "DPS"],
         bath="Aluminium or iron plates at 10–20 mm spacing, pH 6–8, conductivity ≥ 1 mS/cm",
         temp="10–40 °C", cd="10–30 mA/cm² on plate area", volt="10–30 V",
         peak="+20% for peak loading", duty="60%–95%",
         metrics=[("COD removal", "60%–85%"), ("Turbidity removal", "≥ 90%"), ("Energy per m³", "0.6–1.5 kWh/m³")],
         pains=["Plate passivation raises cell voltage and energy use",
                "High-silica or hard water sludge settles slowly",
                "Uneven current density wears plates out locally"],
         subs=["textile wastewater treatment", "heavy-metal wastewater", "oily wastewater treatment"]),
    dict(key="h2", name="hydrogen and hypochlorite electrolysis", series=["HPS", "PE"],
         bath="30% KOH at 80–90 °C for alkaline water electrolysis; 3%–5% NaCl for hypochlorite",
         temp="80–90 °C for alkaline electrolysis", cd="2–10 kA/m²", volt="1.8–2.4 V per cell (3–4.5 V for hypochlorite)",
         peak="1.1× rated short-time", duty="95%–100%",
         metrics=[("Specific energy", "4.3–4.8 kWh/Nm³ H2"), ("Current efficiency", "≥ 95%"), ("Cell voltage variation", "≤ ±1%")],
         pains=["Large stacks need very low ripple and tight current regulation",
                "Parallel cells share current poorly and single cells overload",
                "24-hour duty places high demands on cooling and protection"],
         subs=["alkaline water electrolysis for hydrogen", "hypochlorite generator supply", "chlor-alkali electrolysis"]),
    dict(key="connector", name="connector reel-to-reel plating", series=["HPS", "DPS", "PS"],
         bath="Gold, palladium or tin systems with high-speed electrolyte at 1–3 m/s",
         temp="40–60 °C", cd="5–30 A/dm² (up to 50 A/dm² locally)", volt="6–15 V",
         peak="50 A/dm² locally, short-time", duty="20%–70%",
         metrics=[("Thickness deviation", "±0.05 µm"), ("Porosity", "≤ 1 pore/cm²"), ("Head-to-tail thickness spread", "≤ 8%")],
         pains=["Thickness tracks line speed and drifts at high speed",
                "Local high current density burns the tip",
                "Precious-metal consumption competes with thickness specs"],
         subs=["connector gold plating", "terminal tin plating", "lead-frame silver plating"]),
    dict(key="recycling", name="precious metal recovery and refining", series=["PE", "PS", "DPS"],
         bath="Hydrochloric or nitric systems at 5–20 g/L gold; copper electrolyte 150–200 g/L CuSO4 with 150–180 g/L H2SO4",
         temp="40–60 °C", cd="2–8 A/dm² (silver 5–15 A/dm²)", volt="3–12 V",
         peak="+50% on cathode area, short-time", duty="50%–90%",
         metrics=[("Cathode purity", "≥ 99.95%"), ("Current efficiency", "≥ 92%"), ("Residual metal in solution", "≤ 0.5 g/L")],
         pains=["Dilute tail liquors deposit slowly and inefficiently",
                "Nodules on the cathode cause short circuits",
                "Impurity co-deposition lowers purity"],
         subs=["gold recovery from scrap plating", "electrolytic copper refining", "silver electrorefining"]),
]

ANGLES = [("case", "Case study"), ("guide", "Selection guide"), ("qa", "Q&A"),
          ("maint", "Faults & maintenance"), ("process", "Process & standards"), ("buying", "Purchasing")]

VIEWS = [("a full-line retrofit", 50), ("a single-tank addition", 10),
         ("a capacity ramp-up", 30), ("an energy-saving replacement", 5)]

GUIDE_FOCUS = [
    "current density", "output voltage window", "pulse frequency", "duty cycle",
    "power headroom", "cooling method", "control interface", "tanks sharing one unit",
    "peak current", "ripple and accuracy", "current rise time", "reverse pulse ratio",
    "bath temperature rise", "busbar and cabling", "efficiency and harmonics",
    "redundancy and derating", "protection settings", "recipe management",
    "commissioning sequence", "spare parts", "noise and ventilation",
    "remote monitoring", "multi-module current sharing", "voltage drop to the tank",
    "double-layer capacitance effects", "shielding and earthing practice", "upgrade path for a second tank",
]

QA_Q = [
    "how frequency and duty cycle should be balanced",
    "how many times the DC rating the peak current should be",
    "whether a pulse supply can replace an existing rectifier directly",
    "what to watch when several tanks share one supply",
    "how the current rise time affects the deposit",
    "why average current stalls at a low duty cycle",
    "how much ripple is acceptable",
    "whether to choose water or air cooling",
    "whether a reversing unit is needed",
    "how much headroom to leave over the tank current",
    "how pulsed output changes bath temperature",
    "whether pulsed plating shortens plating time",
    "how to verify the real output on site",
    "what happens if the busbar is undersized",
    "how to keep current sharing between modules",
    "whether an isolation transformer is required",
    "how to set over-current protection",
    "how often the DC link capacitors should be replaced",
    "whether the supply can run from a generator",
    "how to connect the supply to a line PLC",
    "what the IP rating should be in a plating shop",
    "how to avoid corrosion of the control board",
    "whether the unit can run at 60 °C ambient",
    "how to measure peak current correctly",
    "what causes current drift over a shift",
    "how to handle a brown-out on the incoming supply",
    "whether pulsed output reduces additive consumption",
    "how to keep recipes consistent between shifts",
    "what documentation to request with the unit",
    "how to plan a staged capacity expansion",
    "how to compare two quotes on equal duty",
    "whether the supply needs its own transformer",
    "how to extend an existing line without stopping it",
    "what spare capacity the next tank should leave",
]

MAINT_FAULT = [
    "output current will not rise", "cell voltage climbs abnormally", "deposit turns dark and peels",
    "the unit trips on over-current repeatedly", "water chiller reports high temperature",
    "current display disagrees with a clamp meter", "reversing faults and shoot-through alarms",
    "pulse waveform is distorted", "fans are noisy and dust-loaded", "current sharing between modules is poor",
    "the unit derates after two hours", "output voltage oscillates", "earth-leakage trips on start-up",
    "the touchscreen is unresponsive", "parameters reset after a power cut", "busbar joints overheat",
    "the supply trips when the rectifier starts", "ripple increases over time",
    "the unit will not start in cold weather", "alarm log shows spurious over-temperature",
    "remote setpoint has no effect", "the cabinet interior corrodes",
]

PROCESS_FOCUS = [
    "current density versus coating thickness", "bath temperature versus deposition rate",
    "plate and rack geometry", "pulse parameters versus grain structure",
    "rectifier headroom versus grid harmonics", "throwing power inside holes",
    "coating stress control", "edge build-up control", "duty cycle versus throughput",
    "bath agitation and mass transfer", "film growth versus charge density",
    "energy per unit area", "quality control sampling plans", "recipe development from coupons",
    "scale-up from coupon to production", "water and energy accounting",
    "filtration and bath cleanliness", "drag-out and rinse losses",
    "recess coverage versus pulse shaping", "thickness distribution mapping",
]

BUYING_FOCUS = [
    "technical agreement essentials", "factory acceptance and burn-in", "spares and service response",
    "warranty and exclusions", "documentation and drawings", "delivery and commissioning plan",
    "price comparison beyond cost per kW", "safety and CE/GB compliance",
    "training and handover", "payment, shipping and duties",
]

TITLE_CASE = [
    "{name} — {sub}: a {p} kW pulsed configuration",
    "{name} {sub}: why the line moved to {peak} pulsed output",
    "Sizing a supply for {sub}: a {p} kW worked example",
]
TITLE_GUIDE = [
    "{name} power supply selection: how to fix {focus}",
    "Choosing a pulsed supply for {name} ({focus})",
    "{focus} and the right frame size for {name}",
]
TITLE_MAINT = [
    "{name}: {fault} — causes and step-by-step checks",
    "{fault} on a {name} line: a five-point checklist",
    "When {name} output misbehaves: start with {fault}",
]
TITLE_PROCESS = [
    "{focus} in {name}: matching the process window to the supply",
    "How {focus} shapes {name} results",
]
TITLE_BUYING = [
    "Buying {art} {name} supply: {focus}",
    "What to put in the contract for {name}: {focus}",
]
TITLE_QA = ["{q}? A practical answer for {name}", "{name}: {q}"]


def _pick(pool, seed):
    return pool[seed % len(pool)]


VARIANTS_EN = [
    "",
    " - single-tank job shop",
    " - multi-tank production line",
    " - retrofit of an ageing rectifier",
    " - humid, acid-mist plant",
    " - reel-to-reel continuous line",
    " - deep holes and blind vias",
    " - thick deposits on long cycles",
    " - three-shift operation",
    " - unstable incoming chemistry",
    " - energy-cost sensitive plant",
    " - export order with acceptance file",
    " - first commissioning of a new line",
    " - high-mix low-volume switching",
    " - short high-current surges",
    " - thin precision deposits",
    " - unstable bath temperature",
    " - integration with line automation",
    " - spares and service response",
]

TARGET_ARTICLES = 9500


def build_news_plan(per_site=None):
    items = []
    for q in VARIANTS_EN:
        items += _plan_one(q)
    return items[:per_site] if per_site else items[:TARGET_ARTICLES]


def _plan_one(q):
    items = []
    for ind in IND:
        for sub in ind["subs"]:
            for view, p in VIEWS:
                items.append(dict(cat="case", ind=ind, focus=sub + q, view=view, p=p))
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
    return items


def slugify(item, i):
    tag = str(_stable(item["focus"]) % 10000)
    return f"{item['cat']}-{item['ind']['key']}-{i:04d}-{tag}.html"


def make_title(item, i):
    ind = item["ind"]
    f = item["focus"]
    k = _stable(f + ind["key"] + str(i))
    if item["cat"] == "case":
        t = _pick(TITLE_CASE, k).format(name=ind["name"], sub=f, view=item["view"], p=item["p"], peak=ind["peak"])
    elif item["cat"] == "guide":
        t = _pick(TITLE_GUIDE, k).format(name=ind["name"], focus=f)
    elif item["cat"] == "qa":
        t = _pick(TITLE_QA, k).format(name=ind["name"], q=f.capitalize())
    elif item["cat"] == "maint":
        t = _pick(TITLE_MAINT, k).format(name=ind["name"], fault=f)
    elif item["cat"] == "process":
        t = _pick(TITLE_PROCESS, k).format(name=ind["name"], focus=f)
    else:
        t = _pick(TITLE_BUYING, k).format(
            name=ind["name"], focus=f,
            art="an" if ind["name"][:1].lower() in "aeiou" else "a")
    return t[:1].upper() + t[1:]


def _p(t):
    return "<p>" + t + "</p>"


def _table(title, rows):
    body = "".join(f"<tr><th>{k}</th><td>{v}</td></tr>" for k, v in rows)
    return f"<h2>{title}</h2><div class=\"table-wrap\"><table class=\"spec-table\">{body}</table></div>"


def _lead(ind, item, c):
    art = "An" if ind["name"][:1].lower() in "aeiou" else "A"
    return (f"{art} {ind['name']} bath typically runs {ind['bath']}, at {ind['temp']} and about "
            f"{c['cd']} A/dm² with a cell voltage around {ind['volt']}. Taking a {c['area']} dm² tank as the worked "
            f"example, this note converts the process window into current, voltage and power, and sets out a selection "
            f"and commissioning path that can be reused on the next tank.")


def _calc_block(ind, c):
    return _table("Duty calculation", [
        ("Active area", f"{c['area']} dm² (≈ {c['area']/100:.1f} m²)"),
        ("Current density", f"{c['cd']} A/dm²"),
        ("Rated current", f"{c['cur']} A"),
        ("Peak current", f"{c['peak']} A (1.2×, ≤ 60 s)"),
        ("Cell voltage", f"{c['v']} V"),
        ("Calculated power", f"{c['kw']} kW"),
        ("Recommended frame", f"{c['model_kw']} kW class"),
        ("Energy per 8 h shift", f"{c['kwh']} kWh at {c['eff']}% efficiency"),
    ]) + _p(f"Current density {c['cd']} A/dm² over {c['area']} dm² with 1.2× headroom gives about {c['cur']} A; "
            f"multiplied by {c['v']} V that is {c['kw']} kW, so a {c['model_kw']} kW frame covers the {c['peak']} A peak.")


def _industry_block(ind, i, c):
    pain = ind["pains"]
    v = i % 4
    if v == 0:
        p1 = (f"{ind['name']} is a strongly non-linear electrochemical load: bath resistance moves with concentration, "
              f"temperature and plate condition. In this example the window is {ind['temp']}, {c['cd']} A/dm² and {ind['volt']}.")
        p2 = f"The three problems we see most are: {pain[0].lower()}; {pain[1].lower()}; and {pain[2].lower()}. Rarely is the supply itself faulty — it is capacity, waveform or process settings that do not match."
    elif v == 1:
        p1 = (f"It is more accurate to treat {ind['name']} as a load line whose resistance keeps moving: change the "
              f"{ind['temp']} window, the {c['cd']} A/dm² density or the {ind['volt']} cell voltage and the external characteristic changes with it.")
        p2 = f"In practice the symptoms are {pain[1].lower()}, {pain[2].lower()} and {pain[0].lower()}. Diagnose the load first, the supply second."
    elif v == 2:
        p1 = (f"The load characteristic of {ind['name']} comes from the electrolyte: {ind['bath']}. Hold {ind['temp']}, "
              f"{c['cd']} A/dm² and {ind['volt']} and the supply has a reference point to be sized against.")
        p2 = f"If you see {pain[2].lower()} or {pain[0].lower()}, check plates, racks and bath condition before blaming the power unit."
    else:
        p1 = (f"Before discussing hardware, fix three numbers for {ind['name']}: {ind['temp']}, {c['cd']} A/dm² and "
              f"{ind['volt']}. All three come from the bath recipe and part specification, not from the power supply.")
        p2 = f"What the supply then has to solve is the rest: {pain[0].lower()}, {pain[1].lower()} and {pain[2].lower()}."
    return ["<h2>Load characteristics</h2>", _p(p1), _p(p2)]


def _params_table(ind):
    return _table("Key process parameters", [
        ("Bath / electrolyte", ind["bath"]), ("Operating temperature", ind["temp"]),
        ("Current density", ind["cd"]), ("Cell voltage", ind["volt"]),
        ("Pulse peak", ind["peak"]), ("Typical duty cycle", ind["duty"]),
    ])


def _metrics_table(ind, c):
    rows = list(ind["metrics"]) + [("Current in this example", f"{c['cur']} A (peak {c['peak']} A)")]
    return _table("Acceptance criteria", rows) + _p(
        "These are conventional industry figures; the contract should also define test methods, sampling positions and pass/fail rules.")


VIEW_NOTE = {
    "a full-line retrofit": "A full-line retrofit usually means central supply for several tanks. Size the total on a 0.75 simultaneity "
                            "factor, meter and protect each tank individually, and size the busbar for peak current. A {p} kW frame can be the "
                            "master with one or two slaves in parallel, with power factor and harmonics handled on the incoming side.",
    "a single-tank addition": "A single-tank addition is about wiring and commissioning: {sub} at {cur} A rated and {v} V cell voltage "
                              "takes a {p} kW frame, a dedicated breaker and fast fuse, and an output run kept under 3 m so cable drop does "
                              "not eat the process margin.",
    "a capacity ramp-up": "When ramping capacity the bottleneck is peak capability, not average power. Once the {sub} takt is compressed, "
                          "peak is drawn at 1.2× the {p} kW frame; bath circulation has to rise with it or mass transfer becomes the limit.",
    "an energy-saving replacement": "Do the whole energy sum: replacing DC with pulsed output on {sub} lowers average current at equal "
                                    "coating thickness. At {p} kW and 92% efficiency a shift can use 8%–15% less energy, but current density "
                                    "must be re-characterised or you save power and lose throughput.",
}

KEY_POINTS = [
    "Rated current {cur} A, peak {peak} A: {cd} A/dm² × {area} dm² × 1.2 headroom.",
    "Voltage at the {v} V class plus 1–2 V for cable drop; the {name} process value is {volt}.",
    "Recommended frame {model_kw} kW: 100% of rating for continuous work, 60% for intermittent.",
    "Window for {focus}: {temp} and {duty}; outside it side reactions increase.",
    "Acceptance looks at {m0} ({v0}), {m1}, and an 8 h full-load temperature rise.",
]


def _keypoints(item, ind, c, i):
    vals = [k.format(cur=c["cur"], peak=c["peak"], cd=c["cd"], area=c["area"], v=c["v"], name=ind["name"],
                     volt=ind["volt"], model_kw=c["model_kw"], focus=item["focus"], temp=ind["temp"],
                     duty=ind["duty"], m0=ind["metrics"][0][0], v0=ind["metrics"][0][1], m1=ind["metrics"][1][0]) for k in KEY_POINTS]
    sel = [vals[i % 5], vals[(i + 2) % 5], vals[(i + 4) % 5]]
    return ('<div class="keybox"><div class="kb-h">KEY POINTS</div><ul>' +
            "".join(f"<li>{x}</li>" for x in sel) + "</ul></div>")


def _concl(item, ind, c, i):
    f = item["focus"]
    v = i % 3
    if item["cat"] == "maint":
        opts = [
            f"Most cases of \u201c{f}\u201d are load or process drift, not a failed supply. Work dummy load → process settings → supply internals and average downtime stays under an hour.",
            f"With {f}, prove the supply on a resistive load first, then go back to the tank. Reversed order means parts get replaced without solving anything.",
            f"Root causes for {f} split roughly 50% load, 30% wiring, 20% supply. Start with the load.",
        ]
    elif item["cat"] == "guide":
        opts = [
            f"Sequence for {ind['name']}: fix current and voltage (process), then waveform and frequency (coating quality), then cooling, construction and interface (site). This example lands on {c['cur']} A / {c['v']} V and a {c['model_kw']} kW frame.",
            f"Putting {c['cur']} A, {c['v']} V and {c['kw']} kW into the technical agreement is worth more than comparing price per kW; {f} is only one constraint.",
            f"There is no universal optimum for {f}, only a window. Establish {c['cd']} A/dm² as the baseline and move one direction at a time.",
        ]
    elif item["cat"] == "qa":
        opts = [
            f"Short answer: it depends on the bath and the coating target. For a {c['area']} dm² tank, {c['cur']} A at {c['v']} V is a reproducible starting point.",
            f"Stabilise {c['cd']} A/dm² and {ind['temp']} first, then discuss {f}; otherwise every adjustment is noise.",
            f"Size for {c['cur']} A, check busbars at {c['peak']} A and keep 1.2× headroom. That is more useful than chasing a nominal optimum frequency.",
        ]
    else:
        opts = [
            f"The core of {ind['name']} power configuration is matching peak current and duty cycle to mass transfer. {f} only means something inside the {c['cd']} A/dm² window.",
            f"Changes around {f} still reduce to three numbers: {c['cur']} A, {c['v']} V, {c['kw']} kW.",
            f"Do not look at {f} in isolation; place it beside current density, cell voltage and temperature to see whether capacity or process is the limit.",
        ]
    return ["<h2>Conclusion</h2>", _p(_pick(opts, i))]


def _flat(x, out=None):
    if out is None:
        out = []
    for e in x:
        if isinstance(e, list):
            _flat(e, out)
        else:
            out.append(e)
    return out


GUIDE_TEXT = {
    "current density": "Start from {cd} A/dm² to size rated current; in pulsed duty the peak density follows {peak} and the average should not exceed 1.5× the baseline.",
    "output voltage window": "{volt} is the process value; add cable drop — 1–2 V within 3 m, 0.5–1 V per metre beyond, then round up to the next standard class.",
    "pulse frequency": "Higher frequency shortens each on-time and refines grain, but demands better mass transfer. Thin layers such as PCB and connectors run 5–20 kHz; thick plating and anodising 100 Hz–2 kHz.",
    "duty cycle": "The usual window is {duty}. Lower duty lifts the peak and slows deposition, which helps levelling; raising duty gains throughput but needs stronger agitation.",
    "power headroom": "Size 100% of rating for continuous work with 1.2× current headroom; 1.1× is enough for intermittent work, but peak must be calculated separately.",
    "cooling method": "Water cooling from about 400 A upward; air cooling suits ≤ 300 A or intermittent, clean environments. Water must be ≤ 32 °C and ≤ 500 µS/cm.",
    "control interface": "Line integration prefers RS485/Modbus-RTU or Profinet; laboratories keep 0–10 V analogue and a front-panel knob for fast trials.",
    "tanks sharing one unit": "Use a 0.7–0.8 simultaneity factor rather than summing tanks, and give each tank its own metering and over-current protection.",
    "peak current": "Set peak at {peak}, 1.2× rated for up to 60 s. Running at peak continuously ages modules, so state peak duration and interval in the contract.",
    "ripple and accuracy": "Plating and anodising are fine at ≤ 1% RMS; precision deposits and metal refining want ≤ 0.5% with current stability ≤ ±1%.",
    "current rise time": "Fast edges improve thin-layer uniformity but stress the modules and cabling; 50–200 µs suits most plating, ≤ 20 µs is for high-speed reel-to-reel.",
    "reverse pulse ratio": "Reverse amplitude 1.0–3.0× forward and width 5%–20% of forward is the normal starting band for bipolar output.",
    "bath temperature rise": "Pulsed current cuts average heating at equal thickness, but peak losses in busbars still heat the shop; plan for 0.5–1 °C rise per hour at full load.",
    "busbar and cabling": "Size busbars for peak, not average, and keep joints tin-plated; measure contact resistance after installation, target ≤ 20 µΩ.",
    "efficiency and harmonics": "Switching topologies reach 92%–95%; thyristor units need reactors and filters to stay within harmonic limits on a shared bus.",
    "redundancy and derating": "N+1 modular frames allow derated running after a module fault; derate 1.5% per °C above 40 °C ambient.",
    "protection settings": "Set over-current at 1.1× the peak, over-temperature at module derating point, and interlock water flow before enabling output.",
    "recipe management": "Store recipe per part family: current, voltage, frequency, duty, ramp; export to CSV so shifts can be compared.",
    "commissioning sequence": "No-load verification, 30% and 60% dummy-load runs, then tank connection and a coupon before production release.",
    "spare parts": "Keep one power module, one control board, fuses and a fan set on site; these cover most unplanned stops.",
    "noise and ventilation": "Keep 500 mm clearance for intake and exhaust, and route exhaust away from acid mist to protect the control compartment.",
    "remote monitoring": "Modbus register maps allow SCADA trends; log current, voltage, temperature and alarm codes at one-minute resolution.",
    "multi-module current sharing": "Check sharing at 30%, 60% and 100% load; deviation above 5% points to a module or a sensing error.",
    "voltage drop to the tank": "Measure at the tank terminals, not the supply; a 2 V drop on a 15 V process is 13% of the margin gone.",
}


def article_body(item, i, site, products_by_series=None, links=None):
    ind = item["ind"]
    f = item["focus"]
    cat = item["cat"]
    c = calc(ind, i)
    blocks = [_p(_lead(ind, item, c)), _calc_block(ind, c)]

    if cat == "case":
        pnote = (f"At {item['p']} kW the rated {c['cur']} A sits inside the frame envelope and the {c['peak']} A peak is carried by the 1.2× capability."
                 if item["p"] >= c["model_kw"] else
                 f"At {item['p']} kW the frame is close to its limit at {c['cur']} A, so peak duty must be restricted; for continuous production step up one power class.")
        blocks += _industry_block(ind, i, c) + [
            "<h2>Proposed configuration</h2>",
            _p(f"Take the {item['p']} kW frame: rated current comes from area × {c['cd']} A/dm² with 1.2× headroom; peak follows {ind['peak']} and frequency is optimised in "
               f"{'1–10 kHz' if ind['key'] not in ('ec', 'mao') else '50–2000 Hz'} against coating appearance."),
            _p(pnote),
            _p(VIEW_NOTE[item["view"]].format(sub=f, p=item["p"], cur=c["cur"], v=c["v"], kw=c["kw"])),
            _keypoints(item, ind, c, i),
            "<h2>Implementation notes</h2><ol>"
            "<li>Run coupons first: fix temperature and concentration, compare three frequency/duty sets, and record appearance and thickness distribution.</li>"
            "<li>Then size the hardware: busbars, jigs and connectors at peak current, modules and cooling at average current.</li>"
            "<li>Finally integrate: handshake start/stop, alarms and recipes with the line PLC, keeping manual override.</li></ol>",
            _metrics_table(ind, c),
            _concl(item, ind, c, i),
            "<p class=\"note\">Process figures are conventional industry windows. The case is an engineered configuration of a typical duty, without customer names or commercial data; on-site work should follow measurements and process trials.</p>",
        ]
    elif cat == "guide":
        blocks += _industry_block(ind, i, c) + [
            "<h2>Selection calculation</h2>",
            _p(f"Step one is current: density × active area × 1.2. Here {c['area']} dm² at {c['cd']} A/dm² gives {c['cur']} A, which points to a {c['model_kw']} kW frame."),
            "<h2>Item by item</h2>",
            _p(GUIDE_TEXT.get(f, GUIDE_TEXT["power headroom"]).format(cd=c["cd"], peak=ind["peak"], volt=ind["volt"], duty=ind["duty"])),
            _p("Three site conditions also have to be confirmed: incoming capacity and breaker rating, distance from supply to tank, and shop temperature and dust. Any one of them failing looks exactly like 'not enough power'."),
            _metrics_table(ind, c),
            _concl(item, ind, c, i),
        ]
    elif cat == "qa":
        blocks += [
            "<h2>Direct answer</h2>",
            _p(f"Under {ind['name']} conditions the answer to {f} is that the supply must follow the process window: {c['cd']} A/dm², {ind['volt']} and {ind['temp']}. Tuning hardware outside those three reference points usually ends with 'pulsing does not help'."),
            "<h2>Causes and limits</h2>",
            _p("A plating cell is a strongly non-linear load: current follows bath conductivity, plate area and polarisation. The pulse-off interval lets ion concentration recover, which allows a higher peak — but a long interval also lowers average deposition, the classic 'good numbers, lower output' trap."),
            _p(f"Practical route: on a {c['area']} dm² tank, hold 1 kHz and 50% duty to establish a baseline, record {ind['metrics'][0][0]} and {ind['metrics'][1][0]}, then change one parameter by ±20% at a time and sample after 10 minutes."),
            "<h2>How to verify</h2>",
            "<ul><li>Thickness: measure top, middle and bottom of the rack with a gauge or coulometric method.</li>"
            "<li>Appearance: visual plus 5× magnification at edges and recesses.</li>"
            "<li>Adhesion: bend or thermal shock per the applicable standard.</li>"
            "<li>Electrical: oscilloscope on peak and rise time to confirm the output matches the setpoint.</li></ul>",
            _metrics_table(ind, c),
            _concl(item, ind, c, i),
        ]
    elif cat == "maint":
        causes = {
            "output current will not rise": ["Bath conductivity or main-salt concentration is low", "Busbar joints oxidized and contact resistance high", "Current limit set below process demand", "A module is derated or not sharing"],
            "cell voltage climbs abnormally": ["Plates passivated or anode sludge built up", "Plate spacing reduced or parts shorting", "Bath temperature low and viscosity high", "Cable drop rising at oxidized joints"],
            "deposit turns dark and peels": ["Peak current density too high, edges burning", "Degreasing incomplete before plating", "Additive imbalance or excess brightener", "Insufficient pulse-off time for mass transfer"],
            "the unit trips on over-current repeatedly": ["A part fell into the tank and shorted", "Arcing at a poor rack contact", "Peak setpoint beyond module capability", "Commutation dead time too short"],
            "water chiller reports high temperature": ["Inlet water above 32 °C", "Low flow or clogged filter", "Scale on the heat exchanger", "High ambient with short-circuited cabinet airflow"],
            "current display disagrees with a clamp meter": ["Hall sensor zero drift", "Sensing lead picking up switching noise", "Shunt thermal drift", "Calibration coefficient wrong"],
            "reversing faults and shoot-through alarms": ["Dead time set too short", "Driver supply abnormal", "Anti-parallel IGBT failed", "External noise causing false triggering"],
            "pulse waveform is distorted": ["Output filter capacitors degraded", "Excessive inductance in long output cables", "Feedback loop parameters mismatched", "Poor current sharing between modules"],
            "fans are noisy and dust-loaded": ["Clogged filter reducing airflow", "Bearing wear", "Loose fan mounting bolts", "Negative pressure drawing shop dust in"],
            "current sharing between modules is poor": ["Unequal busbar impedance", "One module derated", "Sensing harness routed asymmetrically", "Firmware droop settings differ"],
            "the unit derates after two hours": ["Ambient above the derating threshold", "Dust on the heat sink", "Low water flow", "Filter clogged"],
            "output voltage oscillates": ["Feedback gain too high", "Long cable capacitance", "Load arcing", "Unstable reference"],
            "earth-leakage trips on start-up": ["Moisture in the cabinet", "Y-capacitor leakage", "Cable insulation damaged", "Common earth with welding equipment"],
            "the touchscreen is unresponsive": ["Screen firmware hung", "Loose ribbon cable", "Static discharge during dry season", "Power supply of HMI out of tolerance"],
            "parameters reset after a power cut": ["Backup battery exhausted", "EEPROM wear", "Save-on-change not enabled", "Brown-out shorter than the hold-up time"],
            "busbar joints overheat": ["Undersized busbar for peak current", "Loose bolts", "Oxidized contact surface", "Poor ventilation around joints"],
            "the supply trips when the rectifier starts": ["Inrush from a neighbouring load", "Shared supply impedance too high", "Under-voltage protection too tight", "Generator changeover without delay"],
            "ripple increases over time": ["Output capacitors ageing", "Increased inductance at joints", "Module imbalance", "Feedback sensing degraded"],
            "the unit will not start in cold weather": ["Condensation on control board", "Low-temperature protection active", "Fan bearing stiff", "LCD below operating range"],
            "alarm log shows spurious over-temperature": ["Sensor lead intermittent", "NTC drift", "Fan cycling", "Firmware threshold too close to normal"],
            "remote setpoint has no effect": ["Wrong register map", "RS485 termination missing", "Local/remote mode not switched", "Address collision on the bus"],
            "the cabinet interior corrodes": ["Acid mist ingress", "Cabinet pressurisation lost", "Filter mesh too coarse", "Condensation without drainage"],
        }.get(f, ["Load and settings mismatched", "Wiring or earthing non-compliant", "Component ageing"])
        blocks += [
            "<h2>Process or supply?</h2>",
            _p(f"Before chasing \u201c{f}\u201d, prove the supply on a resistive or water dummy load: normal open-circuit voltage and waveform matching the display at 50% load means the fault is in the tank or the wiring. For this {c['cur']} A / {c['v']} V example a {max(2, c['model_kw']//2)} kW load bank in three steps is enough."),
            "<h2>Common causes</h2><ul>" + "".join(f"<li>{x}</li>" for x in causes) + "</ul>",
            "<h2>Check sequence</h2><ol>"
            "<li>Isolate and lock off; inspect incoming and output terminals for heat and looseness.</li>"
            "<li>Load the dummy in 30%/60%/100% steps, recording voltage, current, temperature rise and waveform.</li>"
            "<li>Verify process settings: bath temperature, concentration, plate condition, rack contact.</li>"
            "<li>Reset protection values one by one instead of raising thresholds to hide the symptom.</li></ol>",
            _p(f"If the supply is at fault, check power modules, driver boards and sensing loops first. Plating shops carry acid mist and humidity, so corroded terminals and damp control boards are the usual hidden causes; clean and insulation-test quarterly."),
            _concl(item, ind, c, i),
        ]
    elif cat == "process":
        blocks += _industry_block(ind, i, c) + [
            "<h2>Process window</h2>",
            _p(f"{f.capitalize()} is fundamentally rate control of an electrochemical reaction. Inside {ind['temp']} and {c['cd']} A/dm² deposition is roughly linear with current density; outside it, side reactions such as hydrogen evolution, passivation or burning take over and efficiency falls."),
            _p(f"On a {c['area']} dm² tank, raising current density 50% above the lower window edge lifts deposition by 35%–45%, but stress and roughness rise with it. Pulsed duty can hold throughput without that penalty."),
            _params_table(ind),
            _metrics_table(ind, c),
            _concl(item, ind, c, i),
        ]
    else:
        blocks += [
            "<h2>Five things the technical agreement must state</h2>",
            "<ol><li>Rating and peak: rated current, peak current, peak duration and interval — all four.</li>"
            "<li>Waveform data: frequency range, duty range, rise time, ripple (RMS).</li>"
            "<li>Accuracy and stability: voltage/current accuracy, load regulation, drift.</li>"
            "<li>Protection and interlock: over-current, over-voltage, over-temperature, phase loss, water pressure, shoot-through and alarm output form.</li>"
            "<li>Acceptance: stepped dummy-load tests, 8 h full-load temperature rise, insulation and dielectric tests.</li></ol>",
            "<h2>Acceptance and burn-in</h2>",
            _p(f"This example is {c['cur']} A at {c['v']} V; run an 8 h full-load burn-in before shipment and keep the record, watching module temperature spread (≤ 8 K) and current sharing (≤ 5%), then two hours on the tank after delivery."),
            "<h2>Beyond the price</h2>",
            _p(f"At {c['model_kw']} kW over an eight-hour shift, every two points of efficiency saves roughly {round(c['kwh']*0.02*300,0):.0f} kWh a year; one unplanned stop usually costs more than the price difference. Put efficiency, spares and response time into the contract."),
            _metrics_table(ind, c),
            _concl(item, ind, c, i),
        ]
    return _flat(blocks)


def excerpt_of(ind, item, i):
    c = calc(ind, i)
    lead = (f"{ind['name'][:1].upper() + ind['name'][1:]} — {item['focus']}: worked on a {c['area']} dm² tank, "
            f"{c['cur']} A rated at {c['v']} V, a {c['model_kw']} kW frame; process window, settings and "
            f"acceptance criteria included.")
    return lead


def faqs(ind, item, i):
    c = calc(ind, i)
    return [
        (f"What value should {item['focus']} take in {ind['name']}?",
         f"Typical window: {ind['cd']}, cell voltage {ind['volt']} and {ind['temp']}. Size from coating target and tank area, and keep 1.2× current headroom."),
        ("Do I need new process trials after changing the power supply?",
         "Yes. Different topologies have different edge rates and ripple; even at the same rating, appearance and thickness distribution shift, so run three comparative parameter sets."),
        (f"With a {c['cur']} A rating, how is peak current checked?",
         f"Peak is 1.2× rated, i.e. {c['peak']} A, limited to 60 s. Busbars, jigs and connectors must be sized for peak or the delivered current will fall short during peak intervals."),
        (f"How do I tell a capacity shortfall from a process drift?",
         f"Load a {max(2, c['model_kw']//2)} kW dummy in steps: if output matches the display, capacity is adequate and the tank, plates or racks are at fault; if voltage sags on load, suspect capacity or cable drop."),
    ]

# ---------------------------------------------------------------- daily stream
# 定时发布流水线用的“未来选题”：与已构建的 1500 篇不重复，按天 10 篇陆续上线。
DAILY_FOCUS = [
    "pulse output vs DC for throwing power",
    "reducing additive consumption with reverse pulses",
    "power-supply retrofits on ageing plating lines",
    "annual shutdown checklist for rectifiers",
    "harmonic distortion and line-side compliance",
    "cooling water quality and heat-exchanger sizing",
    "busbar and cable sizing for peak currents",
    "current-waveform logging during qualification",
    "handling voltage spikes on inductive loads",
    "MTBF data and spare-parts planning",
    "remote diagnostics and Modbus integration",
    "energy metering per tank",
    "parallel operation of two rectifiers",
    "load-sharing stability in multi-tank lines",
    "recovering a line after a power failure",
    "temperature-rise testing at full load",
    "insulation resistance checks before commissioning",
    "EMC filtering for sensitive analysers nearby",
    "selecting contactors for reversing pulses",
    "anode-to-cathode ratio effects on voltage",
    "ripple limits for alloy deposition",
    "duty-cycle derating above 40 C ambient",
    "cabinet layout for acid-mist environments",
    "airflow and filter maintenance intervals",
    "electrolyte drag-out and busbar corrosion",
    "calibration intervals for current shunts",
    "hall-sensor drift and zero compensation",
    "arc detection on micro-arc oxidation",
    "handling reverse-current in bipolar stacks",
    "soft-start behaviour on large transformer loads",
    "protecting the rectifier from shorted racks",
    "ground-fault monitoring on wet lines",
    "phase-loss and imbalance tolerance",
    "digital setpoint vs analogue 0-10 V control",
    "recipe management across shifts",
    "traceability logs for quality audits",
    "comparing IGBT and SCR efficiency at part load",
    "part-load behaviour below 20 percent rating",
    "oversizing versus operating cost",
    "avoiding condensation during cold starts",
    "shipping and installation checks",
    "operator training for pulse parameters",
    "safety interlocks for tank access",
    "measuring true RMS on pulsed output",
    "clamp-meter pitfalls on pulsed DC",
    "separating power faults from chemistry faults",
    "thickness-gauge cross-checks",
    "repair strategy for modular power stacks",
    "firmware updates and parameter backup",
    "upgrading a 1990s rectifier to IGBT",
    "retrofit payback calculation",
    "choosing between water and air cooling",
    "noise limits for air-cooled cabinets",
    "floor space and service clearance",
    "documentation package for acceptance",
    "acceptance test protocol template",
    "spare IGBT and capacitor stocking levels",
    "field-service response expectations",
]

DAILY_CATS = ("guide", "process", "buying")
DAILY_START = "2026-12-23"
DAILY_PER_DAY = 10


def build_daily_plan():
    """稳定顺序的未来选题队列：每 10 篇为一天。"""
    items = []
    for cat in DAILY_CATS:
        for ind in IND:
            for f in DAILY_FOCUS:
                items.append(dict(cat=cat, ind=ind, focus=f))
    for k, it in enumerate(items):
        it["day"] = k // DAILY_PER_DAY
    return items


def daily_due(today):
    """返回今天应当上线的选题（含 date 字段）。"""
    y, m, d = [int(x) for x in DAILY_START.split("-")]
    import datetime as _dt
    start = _dt.date(y, m, d)
    out = []
    for it in build_daily_plan():
        pub = start + _dt.timedelta(days=it["day"])
        if pub <= today:
            it["date"] = pub.isoformat()
            out.append(it)
    return out
