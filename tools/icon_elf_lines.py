"""Simple line-art icon: repo man with an elf hat, black lines on white.
python tools/icon_elf_lines.py -> output/icons/elf_repo_lines_1024.png + _512.png"""
from pathlib import Path
import cairosvg

W = 1024
OUT = Path(__file__).resolve().parent.parent / "output" / "icons"
L = 'fill="none" stroke="#111" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"'
T = 'fill="none" stroke="#111" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"'

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{W}" viewBox="0 0 {W} {W}">
<rect width="{W}" height="{W}" fill="#fff"/>
<g {L}>
  <!-- elf hat: floppy cone, tip falling to the right, fur band, bell -->
  <path d="M332 300 Q400 150 590 60 Q700 110 786 252"/>
  <path d="M690 300 Q680 190 590 60"/>
  <path d="M310 300 Q512 262 714 300 Q726 340 714 350 Q512 312 310 350 Q298 340 310 300 Z" fill="#fff"/>
  <circle cx="800" cy="282" r="30" fill="#fff"/>
  <!-- ears -->
  <path d="M318 400 L230 340 L300 460"/>
  <path d="M706 400 L794 340 L724 460"/>
  <!-- head: rounded block -->
  <rect x="310" y="330" width="404" height="300" rx="70" fill="#fff"/>
  <!-- eyes: sly, half-lidded -->
  <path d="M400 455 Q432 432 466 455"/><path d="M558 455 Q590 432 624 455"/>
  <circle cx="436" cy="470" r="12" fill="#111"/><circle cx="594" cy="470" r="12" fill="#111"/>
  <!-- brows: one raised -->
  <path d="M392 410 L470 420"/><path d="M552 418 L628 398"/>
  <!-- smirk -->
  <path d="M450 555 Q512 585 590 545"/>
  <!-- neck + work jacket (repo man) -->
  <path d="M440 630 L440 660 M584 630 L584 660"/>
  <path d="M300 690 Q300 660 340 660 L684 660 Q724 660 724 690 L740 930 L284 930 Z" fill="#fff"/>
  <!-- collar + zip -->
  <path d="M440 660 L512 730 L584 660"/>
  <path d="M512 730 L512 930"/>
  <!-- chest patch + pocket -->
  <rect x="560" y="760" width="120" height="70" rx="12"/>
  <path d="M340 760 L440 760 L440 840 L340 840 Z"/>
</g>
<g {T}>
  <!-- fur band dots -->
  <path d="M360 318 l0 0 M420 310 l0 0 M480 306 l0 0 M540 306 l0 0 M600 310 l0 0 M660 318 l0 0" stroke-width="12"/>
  <!-- bell slit -->
  <path d="M786 292 Q800 300 814 292"/>
  <!-- hat fold line -->
</g>
<!-- patch text -->
<text x="620" y="808" text-anchor="middle" font-family="DejaVu Sans" font-weight="bold" font-size="34" fill="#111">REPO</text>
</svg>'''

OUT.mkdir(parents=True, exist_ok=True)
(OUT / "elf_repo_lines.svg").write_text(svg)
for size in (1024, 512):
    cairosvg.svg2png(bytestring=svg.encode(), write_to=str(OUT / f"elf_repo_lines_{size}.png"),
                     output_width=size, output_height=size)
print("ok")
