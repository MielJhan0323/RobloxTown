"""2D game icon: elf repo man sneaking into a cozy room. Pure SVG -> PNG (cairosvg).
python tools/icon_elf.py  ->  output/icons/elf_repo_1024.png + _512.png"""
import random
from pathlib import Path
import cairosvg

random.seed(7)
W = 1024
OUT = Path(__file__).resolve().parent.parent / "output" / "icons"

def snow():
    s = []
    for _ in range(26):
        x, y, r = random.uniform(600, 760), random.uniform(250, 420), random.uniform(2, 4.5)
        s.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="#fff" opacity=".85"/>')
    return "\n".join(s)

def tree_lights():
    cols = ["#ff4d4d", "#ffd84d", "#4dc3ff", "#7dff6a", "#ff8bf0"]
    s = []
    for i in range(22):
        t = random.uniform(0.12, 0.95)
        y = 300 + t * 380
        half = 18 + t * 115
        x = 748 + random.uniform(-half * 0.85, half * 0.85)
        c = random.choice(cols)
        s.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="13" fill="{c}" opacity=".35"/>'
                 f'<circle cx="{x:.0f}" cy="{y:.0f}" r="6" fill="{c}"/>')
    return "\n".join(s)

def knit(x0, y0, x1, y1, step=22):
    s = []
    for x in range(x0, x1, step):
        for y in range(y0, y1, step):
            s.append(f'<path d="M{x} {y} l{step/2} {step*0.55} l{step/2} {-step*0.55}" '
                     f'stroke="#2f6b2a" stroke-width="3" fill="none" stroke-linecap="round" opacity=".55"/>')
    return "\n".join(s)

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{W}" viewBox="0 0 {W} {W}">
<defs>
  <linearGradient id="hall" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#26346e"/><stop offset="1" stop-color="#0c1230"/></linearGradient>
  <linearGradient id="room" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#ffb867"/><stop offset=".7" stop-color="#f08a3e"/><stop offset="1" stop-color="#c45a28"/></linearGradient>
  <linearGradient id="spill" x1="1" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#ffc56b" stop-opacity=".75"/><stop offset="1" stop-color="#ffc56b" stop-opacity="0"/></linearGradient>
  <linearGradient id="beam" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#fff6b0" stop-opacity=".9"/><stop offset="1" stop-color="#fff6b0" stop-opacity="0"/></linearGradient>
  <radialGradient id="glow" cx=".5" cy=".5" r=".5">
    <stop offset="0" stop-color="#ffe3a0" stop-opacity=".9"/><stop offset="1" stop-color="#ffe3a0" stop-opacity="0"/></radialGradient>
  <linearGradient id="skin" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#e8b48c"/><stop offset="1" stop-color="#ffd7b0"/></linearGradient>
  <linearGradient id="sweater" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#3f8a36"/><stop offset="1" stop-color="#6cc04f"/></linearGradient>
  <linearGradient id="vig" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".35"/></linearGradient>
</defs>

<!-- hallway -->
<rect width="{W}" height="{W}" fill="url(#hall)"/>
<rect y="860" width="{W}" height="164" fill="#0a0f26"/>
<g opacity=".25" stroke="#3b4c94" stroke-width="4">
  <line x1="0" y1="860" x2="{W}" y2="860"/>
  <line x1="60" y1="120" x2="60" y2="860"/><line x1="200" y1="120" x2="200" y2="860"/>
</g>
<rect x="40" y="250" width="150" height="190" rx="10" fill="#1a2552" stroke="#3a4a8f" stroke-width="8"/>

<!-- room seen through the doorway -->
<g>
  <clipPath id="door"><rect x="500" y="150" width="400" height="712"/></clipPath>
  <g clip-path="url(#door)">
    <rect x="500" y="150" width="400" height="712" fill="url(#room)"/>
    <rect x="500" y="720" width="400" height="142" fill="#8c4a26"/>
    <!-- window with snowy night -->
    <rect x="590" y="235" width="190" height="200" rx="8" fill="#22306a" stroke="#fff1d6" stroke-width="12"/>
    <line x1="685" y1="235" x2="685" y2="435" stroke="#fff1d6" stroke-width="8"/>
    <line x1="590" y1="335" x2="780" y2="335" stroke="#fff1d6" stroke-width="8"/>
    <circle cx="740" cy="275" r="18" fill="#fff8d0"/>
    {snow()}
    <!-- tree -->
    <circle cx="748" cy="520" r="210" fill="url(#glow)" opacity=".7"/>
    <polygon points="748,290 650,470 690,470 610,610 670,610 590,700 906,700 826,610 886,610 806,470 846,470" fill="#1f7a3c"/>
    <polygon points="748,290 650,470 690,470 610,610 670,610 590,700 640,700 748,320" fill="#155c2b"/>
    <rect x="730" y="700" width="36" height="36" fill="#6b3a1c"/>
    <polygon points="748,262 757,286 782,286 762,301 770,326 748,311 726,326 734,301 714,286 739,286" fill="#ffd84d"/>
    {tree_lights()}
    <!-- presents -->
    <rect x="610" y="700" width="90" height="78" rx="6" fill="#d8323a"/><rect x="648" y="700" width="14" height="78" fill="#ffd84d"/>
    <rect x="800" y="710" width="80" height="68" rx="6" fill="#3a7bd5"/><rect x="833" y="710" width="14" height="68" fill="#fff"/>
    <rect x="700" y="735" width="70" height="50" rx="6" fill="#9b4fd8"/><rect x="728" y="735" width="12" height="50" fill="#7dff6a"/>
    <!-- repo sticky notes on the presents -->
    <rect x="618" y="712" width="34" height="30" fill="#fff36b" transform="rotate(-8 635 727)"/>
    <rect x="812" y="722" width="30" height="27" fill="#fff36b" transform="rotate(7 827 735)"/>
  </g>
  <!-- the door, swung open into the room -->
  <polygon points="860,150 935,110 935,900 860,862" fill="#7a4524"/>
  <polygon points="872,190 922,166 922,520 872,530" fill="#683a1e"/>
  <polygon points="872,570 922,562 922,860 872,840" fill="#683a1e"/>
  <circle cx="880" cy="530" r="9" fill="#ffd84d"/>
  <!-- door frame -->
  <path d="M478 870 V128 H922 V150 H500 V870 Z" fill="#a0612f"/>
  <rect x="478" y="128" width="444" height="22" fill="#b97440"/>
</g>

<!-- warm light spilling into the hallway -->
<polygon points="500,862 860,862 520,1024 0,1024 0,980" fill="url(#spill)"/>

<!-- ELF -->
<g>
  <!-- shadow on floor -->
  <ellipse cx="380" cy="905" rx="190" ry="28" fill="#000" opacity=".4"/>
  <!-- flashlight beam into the room -->
  <polygon points="560,600 900,470 900,760" fill="url(#beam)" opacity=".75"/>
  <!-- back leg -->
  <rect x="300" y="710" width="70" height="170" rx="14" fill="#5a3a22"/>
  <path d="M290 860 h90 q30 0 40 -25 l10 18 q-5 40 -50 40 h-90 z" fill="#2b1a10"/>
  <!-- front leg -->
  <rect x="390" y="710" width="70" height="170" rx="14" fill="#6a4628"/>
  <path d="M385 860 h90 q35 0 48 -32 l12 20 q-8 45 -60 45 h-90 z" fill="#3a2414"/>
  <!-- torso: knit sweater -->
  <rect x="270" y="455" width="230" height="280" rx="34" fill="url(#sweater)"/>
  {knit(285, 470, 485, 720)}
  <rect x="270" y="690" width="230" height="45" rx="14" fill="#2f6b2a"/>
  <rect x="270" y="455" width="230" height="280" rx="34" fill="none" stroke="#ffc56b" stroke-width="8" stroke-dasharray="0 230 280 1000" opacity=".9"/>
  <!-- back arm with clipboard -->
  <rect x="215" y="480" width="70" height="200" rx="26" fill="#3f8a36" transform="rotate(14 250 480)"/>
  <rect x="150" y="575" width="120" height="155" rx="10" fill="#c68a4c" transform="rotate(-10 210 650)"/>
  <rect x="165" y="595" width="92" height="118" rx="4" fill="#fffaf0" transform="rotate(-10 210 650)"/>
  <rect x="186" y="567" width="50" height="22" rx="6" fill="#8a8f9a" transform="rotate(-10 210 650)"/>
  <g transform="rotate(-10 210 650)" stroke="#9aa3b5" stroke-width="5" stroke-linecap="round">
    <line x1="180" y1="625" x2="240" y2="625"/><line x1="180" y1="650" x2="240" y2="650"/><line x1="180" y1="675" x2="225" y2="675"/>
  </g>
  <text x="172" y="703" font-family="DejaVu Sans" font-weight="bold" font-size="19" letter-spacing="1" fill="#d8323a" transform="rotate(-10 210 650)">REPO</text>
  <rect x="238" y="665" width="56" height="46" rx="18" fill="url(#skin)"/>
  <!-- front arm with flashlight -->
  <rect x="440" y="500" width="150" height="66" rx="28" fill="#4f9e42" transform="rotate(-18 450 530)"/>
  <rect x="540" y="540" width="56" height="52" rx="18" fill="url(#skin)" transform="rotate(-18 450 530)"/>
  <rect x="560" y="532" width="90" height="38" rx="8" fill="#30343f" transform="rotate(-18 450 530)"/>
  <rect x="640" y="526" width="22" height="50" rx="6" fill="#fff6b0" transform="rotate(-18 450 530)"/>
  <!-- scarf -->
  <rect x="255" y="430" width="260" height="62" rx="28" fill="#e23b3b"/>
  <g clip-path="url(#scarfclip)">
    <clipPath id="scarfclip"><rect x="255" y="430" width="260" height="62" rx="28"/></clipPath>
    <path d="M270 430 l30 62 M320 430 l30 62 M370 430 l30 62 M420 430 l30 62 M470 430 l30 62" stroke="#fff" stroke-width="16"/>
  </g>
  <rect x="300" y="470" width="58" height="150" rx="20" fill="#e23b3b" transform="rotate(8 330 470)"/>
  <path d="M305 500 h58 M305 540 h58 M305 580 h58" stroke="#fff" stroke-width="14" transform="rotate(8 330 470)"/>
  <!-- head -->
  <path d="M255 300 l-75 -70 l40 110 z" fill="url(#skin)"/>
  <path d="M520 300 l85 -60 l-50 112 z" fill="#ffd7b0"/>
  <rect x="245" y="235" width="285" height="215" rx="58" fill="url(#skin)"/>
  <rect x="440" y="250" width="80" height="190" rx="40" fill="#ffe2c2" opacity=".55"/>
  <!-- face -->
  <ellipse cx="342" cy="345" rx="30" ry="34" fill="#fff"/><ellipse cx="445" cy="345" rx="30" ry="34" fill="#fff"/>
  <circle cx="355" cy="350" r="19" fill="#2e8f5a"/><circle cx="458" cy="350" r="19" fill="#2e8f5a"/>
  <circle cx="358" cy="352" r="10" fill="#10161f"/><circle cx="461" cy="352" r="10" fill="#10161f"/>
  <circle cx="364" cy="342" r="6" fill="#fff"/><circle cx="467" cy="342" r="6" fill="#fff"/>
  <path d="M310 322 q30 -16 62 -2" stroke="#10161f" stroke-width="6" fill="none" stroke-linecap="round"/>
  <path d="M414 322 q30 -16 62 -2" stroke="#10161f" stroke-width="6" fill="none" stroke-linecap="round"/>
  <path d="M308 300 q32 -12 64 6" stroke="#7a3a1c" stroke-width="12" fill="none" stroke-linecap="round"/>
  <path d="M414 292 q34 -16 66 -2" stroke="#7a3a1c" stroke-width="12" fill="none" stroke-linecap="round"/>
  <ellipse cx="312" cy="395" rx="22" ry="12" fill="#ff8a8a" opacity=".55"/><ellipse cx="482" cy="395" rx="22" ry="12" fill="#ff8a8a" opacity=".55"/>
  <path d="M360 405 q45 32 92 -8" stroke="#10161f" stroke-width="7" fill="none" stroke-linecap="round"/>
  <path d="M452 397 l10 -8" stroke="#10161f" stroke-width="7" stroke-linecap="round"/>
  <!-- hat -->
  <path d="M232 262 q30 -150 175 -175 q120 -20 205 60 q-80 -15 -120 20 q-30 30 -18 95 z" fill="#d8323a"/>
  <path d="M232 262 q30 -150 175 -175 q-80 50 -95 175 z" fill="#b5242c"/>
  <circle cx="620" cy="148" r="30" fill="#ffd84d"/><circle cx="620" cy="160" r="8" fill="#a07a10"/>
  <circle cx="610" cy="138" r="9" fill="#fff6c0"/>
  <rect x="222" y="232" width="335" height="48" rx="24" fill="#fff6ec"/>
</g>

<rect width="{W}" height="{W}" fill="url(#vig)"/>
</svg>'''

OUT.mkdir(parents=True, exist_ok=True)
(OUT / "elf_repo.svg").write_text(svg)
for size in (1024, 512):
    cairosvg.svg2png(bytestring=svg.encode(), write_to=str(OUT / f"elf_repo_{size}.png"),
                     output_width=size, output_height=size)
print("ok", OUT)
