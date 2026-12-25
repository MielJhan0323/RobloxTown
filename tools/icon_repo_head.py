"""Head-only icon: rounded capsule robot head, big googly eyes, elf hat. Lines on white.
python tools/icon_repo_head.py -> output/icons/repo_head_{lines,blue}_{1024,512}.png"""
from pathlib import Path
import cairosvg

W = 1024
OUT = Path(__file__).resolve().parent.parent / "output" / "icons"

def svg(fill, hat, fur):
    L = 'stroke="#111" stroke-width="16" stroke-linecap="round" stroke-linejoin="round"'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{W}" viewBox="0 0 {W} {W}">
<rect width="{W}" height="{W}" fill="#fff"/>
<g {L}>
  <!-- capsule head: tall dome, flat-ish bottom, neck ring -->
  <path d="M300 560 Q300 300 512 300 Q724 300 724 560 L724 800 Q724 840 684 840 L340 840 Q300 840 300 800 Z" fill="{fill}"/>
  <path d="M300 760 Q512 790 724 760" fill="none"/>
  <path d="M430 840 L430 900 L594 900 L594 840" fill="{fill}"/>
  <!-- googly eyes, pupils looking different ways -->
  <circle cx="430" cy="520" r="92" fill="#fff"/>
  <circle cx="606" cy="510" r="80" fill="#fff"/>
  <circle cx="452" cy="548" r="34" fill="#111"/>
  <circle cx="580" cy="488" r="30" fill="#111"/>
</g>
<circle cx="464" cy="536" r="10" fill="#fff"/><circle cx="590" cy="478" r="9" fill="#fff"/>
<g {L}>
  <!-- elf hat, tilted, tip flopping right with a bell -->
  <path d="M300 372 Q380 170 560 70 Q700 120 800 300 Q760 260 720 290 Q700 330 712 360" fill="{hat}"/>
  <path d="M282 360 Q512 300 742 360 Q752 400 740 414 Q512 356 290 414 Q276 400 282 360 Z" fill="{fur}"/>
  <circle cx="808" cy="330" r="34" fill="{fur}"/>
</g>
</svg>'''

OUT.mkdir(parents=True, exist_ok=True)
for name, args in {"lines": ("#fff", "#fff", "#fff"),
                   "blue": ("#3d7fd6", "#2f9e44", "#fff")}.items():
    s = svg(*args)
    for size in (1024, 512):
        cairosvg.svg2png(bytestring=s.encode(), write_to=str(OUT / f"repo_head_{name}_{size}.png"),
                         output_width=size, output_height=size)
print("ok")
