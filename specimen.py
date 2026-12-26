"""Run with PYTHONPATH=src python specimen.py. Requires CairoSVG."""
from pathlib import Path
import cairosvg
from nada.geometry import to_d
from nada.layout import line_strokes
from nada.shaping import shape_line

page = ['''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="800">
<rect width="1200" height="800" fill="#faf6eb"/>
<rect width="310" height="800" fill="#123e42"/>
<g font-family="DejaVu Sans" font-size="16" fill="#e1bd88">
<text x="56" y="76">N A D A   /   1 . 1</text>
<text x="56" y="735">P E N   S T U D Y</text>
<text x="388" y="76" fill="#a35737">A   N O T E   I N   A R A B I C</text>
</g>''']

def write(words, center, baseline, size, color='#143c43'):
    strokes,w = line_strokes(shape_line(words),dots='dash')
    k = min(size,735/w)
    page.append(f'<g transform="translate({center-w*k/2} {baseline}) scale({k} {-k})" fill="none" stroke="{color}" stroke-width="28" stroke-linecap="round" stroke-linejoin="round">')
    for stroke in strokes:
        page.append(f'<path d="{to_d(stroke.path)}"/>')
    page.append('</g>')

write('ندى',155,397,.164,'#f5dda9')
for y in [250,415,580,745]:
    page.append(f'<path d="M388 {y}H1122" stroke="#dfd8c8"/>')
write('صباح الخير',755,202,.145)
write('تركت لك قهوتك على الطاولة',755,381,.089)
write('لا تنس أن تسقي الورد',755,546,.098)
write('مع حبي',755,695,.112,'#af5736')
page.append('</svg>')
svg=''.join(page)
Path('docs/specimen.svg').write_text(svg)
cairosvg.svg2png(bytestring=svg.encode(),write_to='docs/specimen.png',scale=2)
