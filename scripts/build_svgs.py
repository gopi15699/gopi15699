#!/usr/bin/env python3
"""Generates the animated SVGs used in README.md. Run: python3 scripts/build_svgs.py"""
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets"
OUT.mkdir(exist_ok=True)

NIGHT, PANEL, LINE = "#070A18", "#0D1328", "#1C2547"
CYAN, BLUE, VIOLET, MAGENTA, EMBER, GREEN = "#22D3EE", "#3B82F6", "#8B5CF6", "#EC4899", "#FB923C", "#34D399"
TEXT, SOFT, MUTED = "#E6EAF5", "#C9D1E8", "#8A93B2"

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "'SF Mono', SFMono-Regular, ui-monospace, Menlo, Consolas, 'Liberation Mono', monospace"

BASE_STYLE = f"""
  .sans {{ font-family: {SANS}; }}
  .mono {{ font-family: {MONO}; }}
  @keyframes sweep {{ from {{ stroke-dashoffset: 1000; }} to {{ stroke-dashoffset: 0; }} }}
  @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
  .sweep {{ stroke-dasharray: 140 860; animation: sweep 9s linear infinite; }}
  .pulse {{ stroke-dasharray: 70 930; animation: sweep 5s linear infinite; }}
  .blink {{ animation: blink 1s step-end infinite; }}
  @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} .sweep, .pulse {{ stroke-dasharray: none; opacity: .25; }} }}
"""


def rr_path(x, y, w, h, r):
    """Rounded-rect outline as a path, so pathLength works everywhere."""
    return (f"M{x + r},{y} H{x + w - r} A{r},{r} 0 0 1 {x + w},{y + r} V{y + h - r} "
            f"A{r},{r} 0 0 1 {x + w - r},{y + h} H{x + r} A{r},{r} 0 0 1 {x},{y + h - r} "
            f"V{y + r} A{r},{r} 0 0 1 {x + r},{y} Z")


def svg(w, h, body, defs="", style="", label=""):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">
<style>{BASE_STYLE}{style}</style>
<defs>
  <linearGradient id="brand" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{CYAN}"/><stop offset=".3" stop-color="{BLUE}"/>
    <stop offset=".55" stop-color="{VIOLET}"/><stop offset=".8" stop-color="{MAGENTA}"/>
    <stop offset="1" stop-color="{EMBER}"/>
  </linearGradient>
  <pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="{LINE}"/></pattern>
  <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  {defs}
</defs>
{body}
</svg>
"""


def frame(w, h, r=18, delay=0.0, bg=PANEL):
    path = rr_path(0.75, 0.75, w - 1.5, h - 1.5, r)
    return f"""<rect x="0" y="0" width="{w}" height="{h}" rx="{r}" fill="{bg}"/>
<path d="{path}" fill="none" stroke="{LINE}" stroke-width="1.5"/>
<path d="{path}" pathLength="1000" fill="none" stroke="url(#brand)" stroke-width="1.5" stroke-linecap="round" class="sweep" style="animation-delay:-{delay}s"/>"""


# ---------------------------------------------------------------- hero
def hero():
    W, H = 1280, 400
    traces = [
        ("M0,334 H170 L206,370 H470", CYAN, 0.0),
        ("M330,400 V388 L352,366 H640 L676,330 H760", VIOLET, 1.6),
        ("M800,0 V118 L812,130 V400", MAGENTA, 0.8),
        ("M1280,382 H1120 L1102,400", EMBER, 2.4),
        ("M520,0 V14 L540,34 H720 L742,12 V0", BLUE, 3.2),
    ]
    trace_svg = ""
    for d, color, delay in traces:
        trace_svg += f'<path d="{d}" fill="none" stroke="{LINE}" stroke-width="2"/>\n'
        trace_svg += (f'<path d="{d}" pathLength="1000" fill="none" stroke="{color}" stroke-width="2.5" '
                      f'stroke-linecap="round" class="pulse" filter="url(#glow)" style="animation-delay:-{delay}s"/>\n')
    for x, y in [(470, 370), (760, 330), (1102, 400), (170, 334), (352, 366)]:
        trace_svg += f'<circle cx="{x}" cy="{y}" r="4" fill="{NIGHT}" stroke="{LINE}" stroke-width="2"/>\n'

    # typing line
    phrases = [
        "building payment rails on Razorpay and PayU",
        "designing a double-entry wallet ledger",
        "running a code-review agent in CI",
        "shipping MCP servers for coding agents",
        "scaling React to millions of records",
        "rebuilding a web app on Next.js 16",
    ]
    slot = 4
    cycle = slot * len(phrases)
    k = lambda t: f"{t / cycle:.4f}"
    kt = f"0;{k(1.3)};{k(3.2)};{k(3.7)};1"
    cw = 19 * 0.602
    tx, ty = 112, 292
    typing, clips = "", ""
    for i, p in enumerate(phrases):
        width = round(len(p) * cw + 2, 1)
        anim = (f'values="0;{width};{width};0;0" keyTimes="{kt}" dur="{cycle}s" '
                f'begin="{i * slot}s" repeatCount="indefinite"')
        clips += f"""<clipPath id="type{i}"><rect x="{tx}" y="{ty - 22}" width="0" height="30">
  <animate attributeName="width" {anim}/></rect></clipPath>\n"""
        typing += f"""<text x="{tx}" y="{ty}" class="mono" font-size="19" fill="{SOFT}" clip-path="url(#type{i})">{escape(p)}</text>
<g opacity="0"><animate attributeName="opacity" values="1;1;0;0" keyTimes="0;{k(3.7)};{k(3.72)};1" dur="{cycle}s" begin="{i * slot}s" repeatCount="indefinite"/>
  <rect x="{tx + 2}" y="{ty - 17}" width="10" height="21" fill="{CYAN}" class="blink">
    <animate attributeName="x" values="{tx + 2};{tx + width + 2};{tx + width + 2};{tx + 2};{tx + 2}" keyTimes="{kt}" dur="{cycle}s" begin="{i * slot}s" repeatCount="indefinite"/>
  </rect></g>\n"""

    # ledger panel
    px, py, pw, ph = 840, 48, 384, 304
    rows = [
        ("charge.captured", "₹4,999.00", CYAN),
        ("ledger.debit wallet", "−₹4,999.00", MAGENTA),
        ("ledger.credit merchant", "+₹4,999.00", GREEN),
        ("webhook.retry 2/5", "202", VIOLET),
        ("refund.created", "₹1,250.00", EMBER),
        ("idempotency.replay", "cached", CYAN),
        ("fx.lock USD→INR", "83.42", VIOLET),
        ("subscription.renewed", "$29.00", GREEN),
    ]
    rh = 34
    set_h = rh * len(rows)
    body_top = py + 58
    row_svg = ""
    for rep in range(2):
        for i, (ev, amt, color) in enumerate(rows):
            y = body_top + rep * set_h + i * rh
            row_svg += (f'<circle cx="{px + 26}" cy="{y + 16}" r="3.5" fill="{color}"/>'
                        f'<text x="{px + 42}" y="{y + 21}" class="mono" font-size="14" fill="{SOFT}">{escape(ev)}</text>'
                        f'<text x="{px + pw - 24}" y="{y + 21}" text-anchor="end" class="mono" font-size="14" fill="{color}">{escape(amt)}</text>\n')
    ledger = f"""<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="16" fill="{PANEL}" fill-opacity=".9" stroke="{LINE}" stroke-width="1.5"/>
<text x="{px + 24}" y="{py + 33}" class="mono" font-size="13" fill="{MUTED}">wallet-service / ledger</text>
<circle cx="{px + pw - 92}" cy="{py + 28}" r="4" fill="{GREEN}"><animate attributeName="opacity" values="1;.3;1" dur="1.6s" repeatCount="indefinite"/></circle>
<text x="{px + pw - 24}" y="{py + 33}" text-anchor="end" class="mono" font-size="13" fill="{MUTED}">balanced</text>
<line x1="{px}" y1="{py + 50}" x2="{px + pw}" y2="{py + 50}" stroke="{LINE}" stroke-width="1.5"/>
<g clip-path="url(#ledgerClip)" mask="url(#ledgerFade)">
  <g class="scroll">{row_svg}</g>
</g>"""

    defs = f"""
  <radialGradient id="glowV" cx=".12" cy=".05" r=".7"><stop offset="0" stop-color="{VIOLET}" stop-opacity=".38"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient>
  <radialGradient id="glowC" cx=".95" cy="1" r=".6"><stop offset="0" stop-color="{CYAN}" stop-opacity=".2"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>
  <linearGradient id="nameGrad" gradientUnits="userSpaceOnUse" x1="72" y1="0" x2="740" y2="0">
    <stop offset="0" stop-color="{CYAN}"/><stop offset=".3" stop-color="{BLUE}"/>
    <stop offset=".58" stop-color="{VIOLET}"/><stop offset=".82" stop-color="{MAGENTA}"/><stop offset="1" stop-color="{EMBER}"/>
  </linearGradient>
  <linearGradient id="sheen" gradientUnits="userSpaceOnUse" x1="-260" y1="0" x2="0" y2="0">
    <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".75"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
    <animateTransform attributeName="gradientTransform" type="translate" values="0 0;1100 0;1100 0" keyTimes="0;0.35;1" dur="7s" repeatCount="indefinite"/>
  </linearGradient>
  <clipPath id="card"><rect width="{W}" height="{H}" rx="24"/></clipPath>
  <clipPath id="ledgerClip"><rect x="{px}" y="{body_top - 4}" width="{pw}" height="{py + ph - body_top}"/></clipPath>
  <linearGradient id="fadeV" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".15" stop-color="#fff"/><stop offset=".8" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </linearGradient>
  <mask id="ledgerFade" maskUnits="userSpaceOnUse" x="{px}" y="{body_top - 4}" width="{pw}" height="{py + ph - body_top}">
    <rect x="{px}" y="{body_top - 4}" width="{pw}" height="{py + ph - body_top}" fill="url(#fadeV)"/>
  </mask>
  {clips}"""

    style = f"""
  @keyframes scroll {{ from {{ transform: translateY(0); }} to {{ transform: translateY(-{set_h}px); }} }}
  .scroll {{ animation: scroll 18s linear infinite; }}
"""
    body = f"""<g clip-path="url(#card)">
<rect width="{W}" height="{H}" fill="{NIGHT}"/>
<rect width="{W}" height="{H}" fill="url(#dots)" opacity=".8"/>
<rect width="{W}" height="{H}" fill="url(#glowV)"/>
<rect width="{W}" height="{H}" fill="url(#glowC)"/>
{trace_svg}
<rect x="72" y="58" width="214" height="34" rx="17" fill="{GREEN}" fill-opacity=".08" stroke="{GREEN}" stroke-opacity=".4"/>
<circle cx="92" cy="75" r="5" fill="{GREEN}"/>
<circle cx="92" cy="75" r="5" fill="none" stroke="{GREEN}" stroke-width="2">
  <animate attributeName="r" values="5;13" dur="2s" repeatCount="indefinite"/>
  <animate attributeName="opacity" values=".8;0" dur="2s" repeatCount="indefinite"/>
</circle>
<text x="108" y="80" class="sans" font-size="15" font-weight="600" fill="{GREEN}">Open to remote roles</text>
<text x="70" y="172" class="sans" font-size="66" font-weight="800" letter-spacing="-2" fill="url(#nameGrad)">Gopinath Natarajan</text>
<text x="70" y="172" class="sans" font-size="66" font-weight="800" letter-spacing="-2" fill="url(#sheen)">Gopinath Natarajan</text>
<text x="74" y="218" class="sans" font-size="21" fill="{MUTED}">Tech lead and senior full-stack engineer, Chennai</text>
<rect x="72" y="258" width="696" height="50" rx="12" fill="{PANEL}" fill-opacity=".75" stroke="{LINE}" stroke-width="1.5"/>
<text x="88" y="{ty}" class="mono" font-size="19" fill="{CYAN}">$</text>
{typing}
{ledger}
</g>
<path d="{rr_path(0.75, 0.75, W - 1.5, H - 1.5, 24)}" fill="none" stroke="{LINE}" stroke-width="1.5"/>"""
    return svg(W, H, body, defs, style,
               "Gopinath Natarajan, tech lead and senior full-stack engineer in Chennai, India. Open to remote roles.")


# ---------------------------------------------------------------- cards
def pills(x, y, tags, size=14):
    out = ""
    for t in tags:
        w = round(len(t) * size * 0.52 + 26)
        out += (f'<rect x="{x}" y="{y}" width="{w}" height="28" rx="14" fill="none" stroke="{LINE}" stroke-width="1.5"/>'
                f'<text x="{x + w / 2}" y="{y + 19}" text-anchor="middle" class="sans" font-size="{size}" fill="{MUTED}">{escape(t)}</text>')
        x += w + 8
    return out


def card(slug, title, lines, tags, motif, delay, w=600, h=210, label=""):
    text = f'<text x="32" y="58" class="sans" font-size="28" font-weight="700" fill="{TEXT}">{escape(title)}</text>'
    for i, ln in enumerate(lines):
        text += f'<text x="32" y="{100 + i * 27}" class="sans" font-size="18" fill="{MUTED}">{escape(ln)}</text>'
    body = frame(w, h, delay=delay) + text + pills(32, h - 52, tags) + motif
    (OUT / f"card-{slug}.svg").write_text(svg(w, h, body, label=label or f"{title}: {' '.join(lines)}"))


def motif_radar(cx=524, cy=76):
    rings = "".join(
        f'<circle cx="{cx}" cy="{cy}" r="8" fill="none" stroke="{CYAN}" stroke-width="1.5" opacity="0">'
        f'<animate attributeName="r" values="8;46" dur="3s" begin="{i}s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values=".7;0" dur="3s" begin="{i}s" repeatCount="indefinite"/></circle>'
        for i in range(3))
    return (f'<circle cx="{cx}" cy="{cy}" r="46" fill="none" stroke="{LINE}" stroke-width="1.5"/>'
            f'<circle cx="{cx}" cy="{cy}" r="28" fill="none" stroke="{LINE}" stroke-width="1.5"/>'
            f'{rings}<circle cx="{cx}" cy="{cy}" r="6" fill="{CYAN}" filter="url(#glow)"/>')


def motif_shield(cx=524, cy=76):
    d = f"M{cx},{cy - 42} L{cx + 34},{cy - 30} V{cy + 2} C{cx + 34},{cy + 24} {cx + 18},{cy + 38} {cx},{cy + 46} C{cx - 18},{cy + 38} {cx - 34},{cy + 24} {cx - 34},{cy + 2} V{cy - 30} Z"
    check = f"M{cx - 14},{cy + 2} L{cx - 3},{cy + 13} L{cx + 16},{cy - 10}"
    style = ("<style>@keyframes draw { 0% { stroke-dashoffset: 1; } 25%, 80% { stroke-dashoffset: 0; } 100% { stroke-dashoffset: 1; } }"
             ".check { stroke-dasharray: 1; animation: draw 4s ease-in-out infinite; }</style>")
    return (style + f'<path d="{d}" fill="{GREEN}" fill-opacity=".06" stroke="{LINE}" stroke-width="2"/>'
            f'<path d="{d}" pathLength="1000" fill="none" stroke="{GREEN}" stroke-width="2" class="pulse" style="animation-duration:4s"/>'
            f'<path d="{check}" pathLength="1" fill="none" stroke="{GREEN}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" class="check" filter="url(#glow)"/>')


def motif_spark():
    pts = [(446, 96), (462, 90), (478, 94), (494, 84), (508, 88), (520, 40), (532, 92), (548, 86), (564, 90), (576, 82)]
    d = "M" + " L".join(f"{x},{y}" for x, y in pts)
    return (f'<line x1="446" y1="112" x2="576" y2="112" stroke="{LINE}" stroke-width="1.5"/>'
            f'<path d="{d}" fill="none" stroke="{LINE}" stroke-width="2" stroke-linejoin="round"/>'
            f'<path d="{d}" pathLength="1000" fill="none" stroke="{VIOLET}" stroke-width="2.5" stroke-linejoin="round" class="pulse" style="animation-duration:3.5s" filter="url(#glow)"/>'
            f'<circle cx="520" cy="40" r="5" fill="{MAGENTA}"/>'
            f'<circle cx="520" cy="40" r="5" fill="none" stroke="{MAGENTA}" stroke-width="2">'
            f'<animate attributeName="r" values="5;16" dur="1.8s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values=".9;0" dur="1.8s" repeatCount="indefinite"/></circle>')


def motif_rollout():
    xs = [448, 490, 532, 574]
    labels = ["1%", "10%", "50%", "100%"]
    out = f'<line x1="448" y1="70" x2="574" y2="70" stroke="{LINE}" stroke-width="4" stroke-linecap="round"/>'
    out += (f'<rect x="448" y="68" height="4" rx="2" width="0" fill="url(#brand)">'
            f'<animate attributeName="width" values="0;42;84;84;126;126;0" keyTimes="0;.12;.25;.6;.72;.92;1" dur="8s" repeatCount="indefinite"/></rect>')
    for x, lab in zip(xs, labels):
        out += f'<circle cx="{x}" cy="70" r="6" fill="{PANEL}" stroke="{MUTED}" stroke-width="2"/>'
        out += f'<text x="{x}" y="98" text-anchor="middle" class="mono" font-size="11" fill="{MUTED}">{lab}</text>'
    # approval gate at 50%
    out += (f'<circle cx="532" cy="70" r="11" fill="none" stroke="{EMBER}" stroke-width="2" opacity="0">'
            f'<animate attributeName="opacity" values="0;0;1;.2;1;0;0" keyTimes="0;.25;.32;.42;.52;.6;1" dur="8s" repeatCount="indefinite"/></circle>'
            f'<text x="532" y="44" text-anchor="middle" class="sans" font-size="12" font-weight="600" fill="{EMBER}" opacity="0">approve?'
            f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;.25;.3;.56;.6;1" dur="8s" repeatCount="indefinite"/></text>')
    return out


def motif_solar(cx=950, cy=100):
    out = (f'<radialGradient id="sun"><stop offset="0" stop-color="#FFE7B0"/><stop offset=".5" stop-color="{EMBER}"/>'
           f'<stop offset="1" stop-color="{MAGENTA}" stop-opacity="0"/></radialGradient>')
    orbits = [(60, 18, 6, CYAN, 7), (110, 32, 8, VIOLET, 13), (160, 46, 5, MAGENTA, 21), (205, 60, 4, BLUE, 32)]
    for rx, ry, r, color, dur in orbits:
        e = f"M{cx - rx},{cy} A{rx},{ry} 0 1 1 {cx + rx},{cy} A{rx},{ry} 0 1 1 {cx - rx},{cy}"
        out += f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="{LINE}" stroke-width="1.5"/>'
        out += (f'<circle r="{r}" fill="{color}" filter="url(#glow)"><animateMotion path="{e}" dur="{dur}s" '
                f'begin="-{dur * 0.37:.1f}s" repeatCount="indefinite"/></circle>')
    out += f'<circle cx="{cx}" cy="{cy}" r="30" fill="url(#sun)"/><circle cx="{cx}" cy="{cy}" r="12" fill="#FFD58A"/>'
    return out


def cards():
    card("device-signal-kit", "device-signal-kit",
         ["Browser fingerprinting, risk scoring", "and bot detection with zero dependencies."],
         ["npm", "TypeScript", "90 tests"], motif_radar(), 0)
    card("envaegis", "envaegis",
         ["Schema-based env var validation for", "Node.js with full TypeScript inference."],
         ["npm", "Node.js", "Fails fast at startup"], motif_shield(), 3)
    card("api-insight-sdk", "api-insight-sdk",
         ["Self-hosted API failure monitoring: two", "lines of middleware, root-cause hints."],
         ["Node.js", "Error grouping", "Live dashboard"], motif_spark(), 6)
    card("rollout-room", "rollout-room",
         ["People and AI agents handle a bad staged", "rollout, with a human approving each step."],
         ["AI agents", "Mobile releases", "Human in the loop"], motif_rollout(), 1.5)
    card("solar-system-3d", "solar-system-3d",
         ["React Three Fiber solar system with custom GLSL shaders", "and NASA textures. Runs in the browser."],
         ["React Three Fiber", "GLSL shaders", "Live demo"], motif_solar(), 4.5, w=1220, h=210)


# ---------------------------------------------------------------- stack strip
def stack():
    W, H = 1280, 136
    rows = [
        ["TypeScript", "JavaScript", "Python", "React 19", "Next.js 16", "React Native", "Redux Toolkit",
         "Tailwind CSS", "Three.js", "React Three Fiber", "GSAP", "Framer Motion", "Node.js", "Express",
         "GraphQL", "REST", "WebSockets"],
        ["Claude Code", "Kiro", "MCP servers", "LangChain", "LangGraph", "Amazon Q", "Razorpay", "PayU",
         "MongoDB", "Redis", "AWS Lambda", "S3", "Docker", "Vercel", "GitHub Actions", "Playwright", "Jest", "Vitest"],
    ]
    colors = [CYAN, BLUE, VIOLET, MAGENTA, EMBER]
    style = ""
    lanes = ""
    for r, items in enumerate(rows):
        pills_svg, x = "", 0
        for i, t in enumerate(items):
            w = round(len(t) * 16 * 0.56 + 52)
            c = colors[(i + r * 2) % len(colors)]
            pills_svg += (f'<rect x="{x}" y="0" width="{w}" height="40" rx="20" fill="{NIGHT}" stroke="{LINE}" stroke-width="1.5"/>'
                          f'<circle cx="{x + 20}" cy="20" r="4" fill="{c}"/>'
                          f'<text x="{x + 32}" y="25.5" class="sans" font-size="16" font-weight="500" fill="{TEXT}">{escape(t)}</text>')
            x += w + 12
        frm, to = (0, -x) if r == 0 else (-x, 0)
        style += (f"@keyframes lane{r} {{ from {{ transform: translateX({frm}px); }} to {{ transform: translateX({to}px); }} }}"
                  f".lane{r} {{ animation: lane{r} {x / 40:.0f}s linear infinite; }}")
        lanes += (f'<g transform="translate(24 {22 + r * 52})"><g class="lane{r}">'
                  f'{pills_svg}<g transform="translate({x} 0)">{pills_svg}</g></g></g>')
    defs = f"""<linearGradient id="fadeH" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".08" stop-color="#fff"/><stop offset=".92" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<mask id="edge" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="url(#fadeH)"/></mask>
<clipPath id="inner"><rect width="{W}" height="{H}" rx="18"/></clipPath>"""
    body = frame(W, H, delay=2) + f'<g clip-path="url(#inner)" mask="url(#edge)">{lanes}</g>'
    label = "Stack: " + ", ".join(rows[0] + rows[1])
    (OUT / "stack.svg").write_text(svg(W, H, body, defs, style, label))


# ---------------------------------------------------------------- contact
def contact():
    W, H = 1280, 190
    bx, by, bw, bh = 940, 66, 268, 58
    btn = rr_path(bx, by, bw, bh, 29)
    defs = f"""<radialGradient id="glowM" cx=".85" cy=".5" r=".5"><stop offset="0" stop-color="{MAGENTA}" stop-opacity=".18"/><stop offset="1" stop-color="{MAGENTA}" stop-opacity="0"/></radialGradient>
<clipPath id="inner"><rect width="{W}" height="{H}" rx="18"/></clipPath>"""
    body = f"""{frame(W, H, delay=5, bg=NIGHT)}
<g clip-path="url(#inner)"><rect width="{W}" height="{H}" fill="url(#dots)" opacity=".8"/><rect width="{W}" height="{H}" fill="url(#glowM)"/></g>
<text x="64" y="86" class="sans" font-size="34" font-weight="700" fill="{TEXT}">Hiring for payments or AI tooling?</text>
<text x="64" y="124" class="sans" font-size="19" fill="{MUTED}">Remote contract or full-time. Case studies and contact details are on my site.</text>
<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="29" fill="{PANEL}"/>
<path d="{btn}" fill="none" stroke="url(#brand)" stroke-width="2"/>
<path d="{btn}" pathLength="1000" fill="none" stroke="#fff" stroke-width="2.5" stroke-linecap="round" class="pulse" style="animation-duration:4s" filter="url(#glow)"/>
<text x="{bx + bw / 2}" y="{by + 36}" text-anchor="middle" class="sans" font-size="21" font-weight="700" fill="{TEXT}">Visit gopinath.info</text>"""
    (OUT / "contact.svg").write_text(svg(W, H, body, defs, "",
                                         "Hiring for payments or AI tooling? Visit gopinath.info"))


if __name__ == "__main__":
    (OUT / "hero.svg").write_text(hero())
    cards()
    stack()
    contact()
    print("wrote", sorted(p.name for p in OUT.glob("*.svg")))
