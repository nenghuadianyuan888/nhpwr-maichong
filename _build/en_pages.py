# -*- coding: utf-8 -*-
"""English static page bodies for the /en build."""


def about_body(co, site):
    return f"""
<h2>{co['en']}</h2>
<p>We are based at {co['addr_en']} and build {site['en_head'].lower()}s and industrial DC power supplies — from design and
manufacturing to cabinet integration. The range covers 1–100 kW and 12–750 V, serving plating, anodising, micro-arc
oxidation, electrolysis, wastewater treatment and laboratory test benches.</p>
<p><img src="/assets/img/hall-line.webp" alt="Nenghua power supply cabinet production line" width="1600" height="1200"
style="border-radius:5px;border:1px solid #e3e9f1"></p>
<h2>Manufacturing and quality</h2>
<p>Every unit is assembled, aged and load-tested in-house. Each cabinet runs an 8-hour full-load burn-in with voltage,
current, temperature-rise and waveform records kept with the shipment. Power modules, control boards and sensing loops sit
in separate compartments, and an anti-corrosion coating plus positive-pressure ventilation is available for acid-mist
environments.</p>
<ul><li>Incoming: IGBTs, capacitors and Hall sensors sampled by batch, batch numbers traceable</li>
<li>In process: busbar torque, dielectric withstand and earth continuity recorded per unit</li>
<li>Before shipment: resistive load bank at 30%/60%/100%, current sharing within 5%</li></ul>
<h2>How we work with customers</h2>
<p>At selection we run the current calculation and recommend a frame size. At delivery we supply wiring diagrams, the
per-unit parameter sheet and commissioning guidance. In service we keep common power modules in stock and support
troubleshooting remotely.</p>
<h2>Contact</h2>
<p>{co['addr_en']}<br>Tel {co['tel']} &nbsp; Mobile / WeChat {co['mobile']}<br>Email {co['email']}</p>
"""


def contact_body(co):
    return f"""
<h2>Contact details</h2>
<div class="table-wrap"><table class="spec-table">
<tr><th>Company</th><td>{co['en']}</td></tr>
<tr><th>Address</th><td>{co['addr_en']}</td></tr>
<tr><th>Tel</th><td>{co['tel']}</td></tr>
<tr><th>Mobile / WeChat</th><td>{co['mobile']}</td></tr>
<tr><th>WhatsApp</th><td>{co['whatsapp']}</td></tr>
<tr><th>Email</th><td>{co['email']}</td></tr>
<tr><th>Office hours</th><td>{co['hours_en']}</td></tr>
</table></div>
<h2>What to send for a quotation</h2>
<ol><li>Load type: plating tank, anodising tank, micro-arc oxidation tank, electrolysis cell or test load</li>
<li>Rated voltage and current, or tank dimensions, current density and active area</li>
<li>Duty: continuous or intermittent, shifts and takt time</li>
<li>Bath chemistry, temperature and concentration where applicable</li>
<li>Site conditions: incoming capacity, ambient temperature, distance from supply to tank</li></ol>
<h2>WeChat</h2>
<p><img src="/assets/img/wechat-qr.png" alt="WeChat QR code" width="180" height="180"
style="border:1px solid #e3e9f1;padding:6px;background:#fff"></p>
<p>Scan to reach an engineer on WeChat; send your duty parameters and we reply within 30 minutes on working days.</p>
<h2>Visiting</h2>
<p>{co['addr_en']}. Please call ahead to arrange a visit.</p>
"""


def faq_body(co, faqs):
    body = "<h2>Frequently asked questions</h2><div class='faq'>" + "".join(
        f"<details><summary>{q}</summary><div class='ans'>{a}</div></details>" for q, a in faqs) + "</div>"
    body += (f"<h2>Question not covered?</h2><p>Email {co['email']} or call {co['tel']} with your duty and an engineer "
             "will answer specifically.</p>")
    return body


def not_found(co, site):
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Page not found - {co['en']}</title>
<meta name="robots" content="noindex"><link rel="stylesheet" href="/assets/style.css"></head>
<body><div style="min-height:70vh;display:grid;place-items:center;text-align:center;padding:40px">
<div><div style="font-size:72px;font-weight:800;color:#0a1a2f">404</div>
<p style="color:#5d7088;margin:12px 0 24px">This page does not exist or has moved</p>
<a class="btn btn-pri" href="/">Back to home</a>&nbsp;&nbsp;<a class="btn btn-line" href="/products/">Products</a></div></div></body></html>"""


def solutions_index(cards):
    body = ("<h2>Choose a solution by industry</h2><p>The same power supply behaves differently on different tanks, "
            "mainly because of current density, plate geometry and mass transfer. The windows and configuration points "
            "below can be attached directly to a technical agreement.</p>")
    body += "<div class='grid-2'>" + "".join(
        f"<a class='feat' href='/solutions/{a['slug']}/'><div class='n'>{a['cd']}</div><h3>{a['name_en']}</h3><p>{a['short_en']}</p></a>"
        for a in cards) + "</div>"
    return body


def app_body(a, ind, products, cat_slug_of):
    rows = "".join(f"<tr><th>{k}</th><td>{v}</td></tr>" for k, v in [
        ("Bath / electrolyte", ind["bath"]), ("Operating temperature", ind["temp"]),
        ("Current density", ind["cd"]), ("Cell voltage", ind["volt"]),
        ("Pulse peak", ind["peak"]), ("Duty cycle", ind["duty"])])
    links = "".join(
        f"<li><a href='/products/{cat_slug_of(p)}/{p['slug']}'>{p['model']} &middot; {p['p']} kW / {p['v']} V / {p['i']} A</a></li>"
        for p in products)
    pains = "; ".join(x.lower() for x in ind["pains"])
    wave = ("bipolar pulse with 10%–20% reverse width" if ind["key"] in ("pcb", "plastic", "connector")
            else "bipolar output with independent forward and reverse regulation" if ind["key"] == "mao"
            else "unipolar or high-frequency pulse, with peak and temperature rise as the main controls")
    return f"""
<h2>Process window</h2>
<p>For {ind['name']} the bath runs {ind['bath']} at {ind['temp']}, typically {ind['cd']} at {ind['volt']}. Those figures set
the rated current, the voltage class and the waveform the supply has to deliver.</p>
<p>The three problems we meet most: {pains}. Rarely is the supply itself faulty — usually the capacity, waveform or process
settings no longer match the tank.</p>
<h2>Parameter mapping</h2><div class="table-wrap"><table class="spec-table">{rows}</table></div>
<h2>Selection calculation</h2>
<p>Rated current = current density × active area × 1.2 headroom. A 30 m² tank at {ind['cd']} needs roughly 1,800–2,700 A,
which points to a 30–50 kW frame; peak capability at {ind['peak']} is calculated separately and cannot be derived from
average power.</p>
<h2>Configuration points</h2>
<ol>
<li>Waveform: {wave}.</li>
<li>Cooling: water cooling from 400 A upward — inlet ≤ 32 °C, conductivity ≤ 500 µS/cm, with a flow switch.</li>
<li>Busbars and jigs sized for peak current, not average; joints tin-plated and contact resistance checked after installation.</li>
<li>Acceptance: an 8-hour full-load burn-in, current sharing within 5%, plus a coupon run on site before production release.</li>
</ol>
<h2>Recommended models</h2><ul>{links}</ul>
<h2>Conclusion</h2><p>Configuring {ind['name']} power is about matching peak current and duty cycle to bath mass transfer.
Establish a baseline inside the conventional window first, then adjust one parameter at a time — two or three rounds is
usually enough to stabilise.</p>
"""
