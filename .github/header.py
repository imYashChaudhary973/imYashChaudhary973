# /// script
# dependencies = ["fonttools", "uharfbuzz"]
# ///
"""Draw the animated header. Edit the text here, then run from the repo root:

    uv run .github/header.py path/to/SpaceGrotesk[wght].ttf

Font (SIL OFL 1.1): https://github.com/google/fonts/tree/main/ofl/spacegrotesk
"""
from io import BytesIO
from pathlib import Path
import sys
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
import uharfbuzz as hb
from cards import lime, orange, purple, rect

name = "Yash Chaudhary"
work = [("Speech models", lime), ("Metal inference", purple), ("Dictation apps", orange), ("Swift SDKs", lime)]
colors = [lime, purple, orange]
sides = {lime: "#5f7a33", purple: "#5a4b86", orange: "#8a5a38"}

fonts = {}
for weight in (500, 700):
    font = instantiateVariableFont(TTFont(sys.argv[1]), {"wght": weight})
    data = BytesIO()
    font.save(data)
    fonts[weight] = font, hb.Font(hb.Face(data.getvalue()))


def words(x, y, text, size, color, weight, tracking=0):
    """Text as one outline, with kerning, because GitHub does not load custom fonts."""
    font, shaper = fonts[weight]
    buffer = hb.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    hb.shape(shaper, buffer)
    scale, glyphs, order = size / font["head"].unitsPerEm, font.getGlyphSet(), font.getGlyphOrder()
    parts, pen_x = [], 0
    for info, position in zip(buffer.glyph_infos, buffer.glyph_positions):
        pen = SVGPathPen(glyphs, ntos=lambda n: f"{n:.0f}")
        glyphs[order[info.codepoint]].draw(pen)
        parts.append(f'<path transform="translate({pen_x + position.x_offset:.0f})" d="{pen.getCommands()}"/>')
        pen_x += position.x_advance + tracking / scale
    return f'<g fill="{color}" transform="translate({x} {y}) scale({scale:.5f} {-scale:.5f})">{"".join(parts)}</g>'


def iso(x, y, z=0):
    return f"{(x - y) * .9:.1f} {(x + y) * .45 - z:.1f}"


def poly(points, fill, edge=None, width=1.5):
    stroke = f' stroke="{edge}" stroke-width="{width}" stroke-linejoin="round"' if edge else ""
    return f'<path d="M{"L".join(iso(*p) for p in points)}Z" fill="{fill}"{stroke}/>'


def block(x0, y0, x1, y1, z0, z1, top, side, edge, width):
    return (poly([(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)], side, edge, width)
            + poly([(x1, y0, z1), (x1, y1, z1), (x1, y1, z0), (x1, y0, z0)], side, edge, width)
            + poly([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], top, edge, width))


def chip():
    body, count = [], 0

    def signal(points, color):
        nonlocal count
        count += 1
        path = "M" + "L".join(iso(*p) for p in points)
        body.append(f'<path d="{path}" fill="none" stroke="#2c303a" stroke-width="2"/>'
                    f'<path class="run" pathLength="100" d="{path}" stroke="{color}" style="animation-duration:{1.7 + count * 7 % 5 * .3:.1f}s;animation-delay:-{count * .41 % 3:.2f}s"/>')

    for k, q in enumerate((-44, -22, 0, 22, 44)):
        far, turn = q * 1.45, 80 + abs(q) * .25
        bend = turn + abs(far - q)
        signal([(-66, q), (-turn, q), (-bend, far), (-122, far)], colors[k % 3])
        signal([(q, -66), (q, -turn), (far, -bend), (far, -122)], colors[(k + 1) % 3])
        signal([(66, q), (turn, q), (bend, far), (122, far)], colors[(k + 2) % 3])
        signal([(q, 66), (q, turn), (far, bend), (far, 122)], colors[k % 3])
    for near, color in ((-1, "#5c6170"), (1, "#8a90a0")):
        for q in range(-56, 60, 14):
            a, b = near * 64, near * 78
            body.append(poly([(a, q - 3), (b, q - 3), (b, q + 3), (a, q + 3)], color))
            body.append(poly([(q - 3, a), (q + 3, a), (q + 3, b), (q - 3, b)], color))
    body.append(block(-66, -66, 66, 66, -2, 12, "#0e1015", "#101319", "#4a505f", 2))
    body.append(poly([(-56, -56, 12), (56, -56, 12), (56, 56, 12), (-56, 56, 12)], "#0b0d11", lime, 2))
    for i, j in sorted(((i, j) for i in range(5) for j in range(5)), key=sum):
        x, y, w = -52 + i * 21, -52 + j * 21, 17
        height = (46, 30, 38, 22, 34)[(i * 2 + j * 3) % 5] - 8 * (abs(i - 2) + abs(j - 2) == 4)
        color = colors[(i + j * 2) % 3]
        # Hide the part of each core that is below the chip's surface
        opening = "L".join(iso(*p) for p in [(x - 1, y + w + 1, 12), (x + w + 1, y + w + 1, 12), (x + w + 1, y - 1, 12), (x + w + 1, y - 1, 112), (x - 1, y + w + 1, 112)])
        body.append(f'<clipPath id="c{i}{j}"><path d="M{opening}Z"/></clipPath><g clip-path="url(#c{i}{j})">'
                    f'<g class="core" style="--h:{height - 5}px;animation-duration:{2.6 + (i * 3 + j) % 4 * .5:.1f}s;animation-delay:-{i * .35 + j * .5:.2f}s">'
                    f'{block(x, y, x + w, y + w, 12, 12 + height, color, sides[color], "#0b0d11", 1)}</g></g>')
    return "\n".join(body)


def save(file, width, height, body):
    style = """<style>
.run{fill:none;stroke-width:3;stroke-linecap:round;stroke-dasharray:12 88;animation:run 2s linear infinite}
.core{animation:rise 3s ease-in-out infinite}
@keyframes run{to{stroke-dashoffset:-100}}
@keyframes rise{0%,100%{transform:translateY(var(--h))}50%{transform:translateY(0)}}
@media(prefers-reduced-motion:reduce){.run,.core{animation:none}}
</style>"""
    Path(f"assets/{file}.svg").write_text("\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">', style,
        f'<rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="18" fill="#0b0c10" stroke="#292a32"/>', *body, "</svg>\n"]), encoding="utf8")


def items(x, y, column, row, size):
    result = []
    for k, (label, color) in enumerate(work):
        a, b = x + k % 2 * column, y + k // 2 * row
        result += [rect(a, b - size * .75, 3.5, size * .9, color, 1.7), words(a + 14, b, label, size, "#c8cad5", 500)]
    return result


save("header-cores", 960, 248, [f'<g transform="translate(752 140) scale(1.02)">{chip()}</g>',
                                words(40, 110, name, 61, "#fafafa", 700, -1.2), *items(43, 160, 197, 36, 20)])
save("header-cores-small", 360, 338, [words(22, 62, name, 41, "#fafafa", 700, -.8), *items(24, 98, 164, 28, 15.5),
                                      f'<g transform="translate(180 238) scale(.86)">{chip()}</g>'])
