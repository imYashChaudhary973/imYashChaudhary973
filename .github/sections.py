# /// script
# dependencies = ["fonttools"]
# ///
"""Draw the JetBrains Mono sections and the model cards. Edit the text here, then run from the repo root:

    uv run .github/sections.py path/to/JetBrainsMono[wght].ttf

Font (SIL OFL 1.1): https://github.com/google/fonts/tree/main/ofl/jetbrainsmono
"""
from pathlib import Path
import sys
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from cards import gray, lime, orange, purple, rect, text, white

out = Path("assets")
panel, border, soft = "#0b0c10", "#262a33", "#d5d7e0"
green, violet = "#7fa83a", "#8f6fe0"  # Benchmark bars: Nano, full size
fonts = {w: instantiateVariableFont(TTFont(sys.argv[1]), {"wght": w}) for w in (400, 700)}
upm = fonts[400]["head"].unitsPerEm
advance = fonts[400]["hmtx"]["a"][0] / upm


class Mono:
    """Text drawn as outlines, because GitHub does not load custom fonts."""
    def __init__(self):
        self.defs, self.body = {}, []

    def line(self, x, y, words, size, color, weight=400):
        font = fonts[weight]
        cmap, glyphs = font.getBestCmap(), font.getGlyphSet()
        scale = size / upm
        uses = []
        for i, char in enumerate(words):
            if char == " ":
                continue
            key = f"g{weight}-{ord(char)}"
            if key not in self.defs:
                pen = SVGPathPen(glyphs, ntos=lambda n: f"{n:.0f}")
                glyphs[cmap[ord(char)]].draw(pen)
                self.defs[key] = f'<path id="{key}" d="{pen.getCommands()}"/>'
            uses.append(f'<use href="#{key}" x="{i * advance * upm:.0f}"/>')
        self.body.append(f'<g fill="{color}" transform="translate({x} {y}) scale({scale:.5f} {-scale:.5f})">{"".join(uses)}</g>')

    def save(self, name, width, height):
        write(name, width, height, [f'<defs>{"".join(self.defs.values())}</defs>', *self.body])


def write(name, width, height, body):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" font-family="Arial,sans-serif">'
    (out / f"{name}.svg").write_text("\n".join([svg, *body, "</svg>\n"]), encoding="utf8")


def box(width, height):
    return f'<rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="14" fill="{panel}" stroke="{border}"/>'


def wrap(words, limit):
    lines = [""]
    for word in words.split():
        if len(lines[-1]) + len(word) + 1 > limit and lines[-1]:
            lines.append("")
        lines[-1] = f"{lines[-1]} {word}".strip()
    return lines


# Headings, for dark and light pages
for name, title in [("about", "About me"), ("engineering", "Engineering focus"), ("focus", "Current focus")]:
    for suffix, color in [("", "#f0f6fc"), ("-light", "#1f2328")]:
        m = Mono()
        m.line(0, 21, title, 22, color, 700)
        m.save(f"title-{name}{suffix}", round(len(title) * advance * 22) + 1, 28)

about = [
    "I’m a student and indie developer in New Delhi. I build ZenVoice, a dictation app for Mac, and work on speech recognition at BuilderHelm. Most days I’m somewhere between a Python training run, a Metal kernel and a native app.",
    "The problem I keep coming back to is what happens *between the last word you say and the first line you see.* A speech model has to hear you in a noisy room. The app has to tell a pause from the end of a sentence. Then a text model has to clean up the result without changing what you meant. I want all three steps to run on the device in your hand.",
]
questions = [
    ("speech", "Speech recognition", lime, "Can a second pass through the same layers catch more words?"),
    ("inference", "On-device inference", purple, "When should speech run on the GPU?"),
    ("dictation", "Dictation", orange, "How much should a model edit what you said?"),
    ("streaming", "Streaming audio", lime, "How do you know when someone has finished speaking?"),
]
focus = [
    ("Shipping", lime, "Improving the Mac dictation experience and bringing ZenVoice to iPhone and Android."),
    ("Building", purple, "Making it easier to switch speech models without rewriting the audio capture, streaming and captioning code in an app."),
    ("Testing", orange, "Measuring how accents, background noise and long pauses affect multilingual transcription."),
    ("Exploring next", lime, "Trying smaller models and fewer inference steps to shorten the wait for a finished sentence on mobile hardware."),
]

for suffix, width, pad, size, lead in [("", 846, 24, 15, 25), ("-small", 360, 18, 14, 22)]:
    limit = int((width - 2 * pad) / (size * advance))

    m, y, bold = Mono(), pad + size, False
    for paragraph in about:
        for line in wrap(paragraph, limit):
            x = 0
            for i, part in enumerate(line.split("*")):
                bold ^= i > 0
                m.line(round(pad + x * size * advance, 2), y, part, size, lime if bold else soft, 700 if bold else 400)
                x += len(part)
            y += lead
        y += 12
    height = y - lead - 12 + pad
    m.body.insert(0, box(width, height))
    m.save(f"about{suffix}", width, height)

    for name, label, color, question in questions:
        m = Mono()
        w = 794 if not suffix else 338
        if suffix:
            lines = wrap(question, int((w - 32) / (13 * advance)))
            height = 48 + 20 * len(lines)
            m.line(16, 28, label, 14, color, 700)
            for i, line in enumerate(lines):
                m.line(16, 52 + 20 * i, line, 13, soft)
        else:
            height = 48
            m.line(18, 29, label, 14, color, 700)
            m.line(204, 29, question, 14, soft)
        m.body.insert(0, box(w, height))
        m.save(f"ask-{name}{suffix}", w, height + 8)  # Space above the opened answer

    m, y = Mono(), 0
    for i, (label, color, words) in enumerate(focus):
        if i:
            m.body.append(rect(pad, y, width - 2 * pad, 1, border, 0))
        y += 20 + size - 3
        m.line(pad, y, label, size, color, 700)
        x = pad
        if suffix:
            y += lead
        else:
            x += 156
        for line in wrap(words, int((width - pad - x) / (size * advance))):
            m.line(x, y, line, size, soft)
            y += lead
        y += 18 - lead + 4
    m.body.insert(0, box(width, y))
    m.save(f"focus{suffix}", width, y)

# Model cards
for name, kind, color, value, unit, title, lines in [
    ("cadence", "FINE-TUNING", lime, "104.3 h", "of multilingual speech", "Cadence Masubi V2",
     ["Fine-tuned, then exported as", "FP16 and INT8 from the same", "checkpoint."]),
    ("fude", "TEXT CLEANUP", purple, "212,545", "training examples", "Llama Kanso Fude",
     ["Turns raw transcripts into", "punctuated text and removes", "disfluencies."]),
    ("cohere", "GPU RUNTIME", orange, "26 ms", "per clip, Nano median", "Cohere Transcribe 2",
     ["Two Metal builds on an Apple M5", "across 14 languages. The larger", "one takes 71 ms."]),
]:
    write(f"model-{name}", 274, 262, [
        box(274, 262), text(18, 31, kind, 12, color, 700), text(18, 83, value, 35, white, 700),
        text(18, 107, unit, 14, gray), rect(18, 126, 238, 1, border, 0), text(18, 158, title, 18, white, 700),
        *[text(18, 184 + 21 * i, line, 14.5, gray) for i, line in enumerate(lines)]])

benchmark = [
    ("Speed vs real time", "higher is better", ("360×", 360), ("127×", 127)),
    ("Word error rate", "lower is better", ("5.28%", 5.28), ("3.70%", 3.70)),
    ("GPU memory", "lower is better", ("0.49 GB", .49), ("2.18 GB", 2.18)),
    ("Download", "lower is better", ("427 MB", 427), ("2.09 GB", 2090)),
]
for suffix, width, pad in [("", 846, 22), ("-small", 360, 18)]:
    small = bool(suffix)
    ly = 58 if small else 34
    lx = pad if small else 220
    body = [text(pad, 34, "Apple M5 benchmark", 16, white, 700),
            rect(lx, ly - 10, 11, 11, green, 3), text(lx + 18, ly, "Nano", 14, gray),
            rect(lx + 72, ly - 10, 11, 11, violet, 3), text(lx + 90, ly, "Full size", 14, gray)]
    y = ly + 20
    x, bar = (pad, 240) if small else (220, 510)
    for label, hint, *values in benchmark:
        body += [rect(pad, y, width - 2 * pad, 1, border, 0), text(pad, y + 29, label, 16, white, 700)]
        body.append(text(width - pad, y + 29, hint, 13, gray, 500, "end") if small else text(pad, y + 50, hint, 13, gray))
        top = y + (50 if small else 25)
        for i, ((value, n), color) in enumerate(zip(values, (green, violet))):
            w, cy = round(bar * n / max(v for _, v in values)), top + 24 * i
            body += [f'<path d="M{x} {cy - 5}H{x + w - 4}a4 4 0 0 1 4 4v2a4 4 0 0 1-4 4H{x}Z" fill="{color}"/>',
                     text(x + bar + 14, cy + 5, value, 15, white, 600)]
        y = top + 24 + 23
    body.insert(0, box(width, y))
    write(f"benchmark{suffix}", width, y, body)
