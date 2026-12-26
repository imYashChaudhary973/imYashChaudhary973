# /// script
# dependencies = ["fonttools", "resvg-py"]
# ///
"""Draw the JetBrains Mono sections and the model cards. Edit the text here, then run from the repo root:

    uv run .github/sections.py path/to/JetBrainsMono[wght].ttf

Font (SIL OFL 1.1): https://github.com/google/fonts/tree/main/ofl/jetbrainsmono
"""
from base64 import b64encode
from pathlib import Path
import sys
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
import resvg_py
from cards import gray, lime, orange, purple, rect, text, white

out = Path("assets")
panel, border, soft = "#0b0c10", "#262a33", "#d5d7e0"
green, violet = "#7fa83a", "#8f6fe0"  # Benchmark bars: Nano, full size
mid = {lime: "#648a28", purple: "#8465d6", orange: "#bd6227"}
dark = {lime: "#4d7c0f", purple: "#6d4fc4", orange: "#b4540a"}
fonts = {w: instantiateVariableFont(TTFont(sys.argv[1]), {"wght": w}) for w in (400, 700)}
upm = fonts[400]["head"].unitsPerEm
advance = fonts[400]["hmtx"]["a"][0] / upm


class Mono:
    """Text drawn as outlines, because GitHub does not load custom fonts."""
    def __init__(self):
        self.defs, self.body = {}, []

    def line(self, x, y, words, size, color, weight=400, spacing=0):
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
            uses.append(f'<use href="#{key}" x="{i * (advance + spacing) * upm:.0f}"/>')
        self.body.append(f'<g fill="{color}" transform="translate({x} {y}) scale({scale:.5f} {-scale:.5f})">{"".join(uses)}</g>')

    def save(self, name, width, height):
        write(name, width, height, [f'<defs>{"".join(self.defs.values())}</defs>', *self.body])

    def save_png(self, name, width, height):
        self.save(name, width, height)
        svg = out / f"{name}.svg"
        svg.with_suffix(".png").write_bytes(bytes(resvg_py.svg_to_bytes(svg_string=svg.read_text(encoding="utf8"), width=width * 3)))
        svg.unlink()


def write(name, width, height, body):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" font-family="Arial,sans-serif">'
    (out / f"{name}.svg").write_text("\n".join([svg, *body, "</svg>\n"]), encoding="utf8")


def box(width, height):
    return f'<rect x="0.5" y=".5" width="{width - 1}" height="{height - 1}" rx="14" fill="{panel}" stroke="{border}"/>'


def wrap(words, limit):
    lines = [""]
    for word in words.split():
        if len(lines[-1]) + len(word) + 1 > limit and lines[-1]:
            lines.append("")
        lines[-1] = f"{lines[-1]} {word}".strip()
    return lines


def prose(m, paragraphs, x, y, limit, size, lead, color):
    """Draw wrapped paragraphs with *highlights*, returning the last baseline."""
    bold = False
    for paragraph in paragraphs:
        for line in wrap(paragraph, limit):
            column = 0
            for i, part in enumerate(line.split("*")):
                bold ^= i > 0
                m.line(round(x + column * size * advance, 2), y, part, size, color if bold else soft, 700 if bold else 400)
                column += len(part)
            y += lead
        y += 12
    return y - lead - 12


def rows(m, items, x, width, size, lead, label_width):
    """Draw labeled rows, with labels above the text when label_width is 0. Returns the height."""
    y = 0
    for i, (label, color, words) in enumerate(items):
        if i:
            m.body.append(rect(x, y, width, 1, border, 0))
        y += 17 + size
        m.line(x, y, label, size, color, 700)
        if not label_width:
            y += lead
        for line in wrap(words, int((width - label_width) / (size * advance))):
            m.line(x + label_width, y, line, size, soft)
            y += lead
        y += 22 - lead
    return y


# Headings, for dark and light pages. Each level shares one canvas width, so phones shrink them equally.
headings = [
    (28, 510, 38, ["About me", "Technical stack", "Featured engineering work", "Engineering focus",
                   "Models and benchmarks", "GitHub analytics", "Current focus", "Find me online"]),
    (16, 320, 24, ["Languages and repositories", "Contribution activity"]),
]
spacing = .12
for size, width, height, titles in headings:
    for title in titles:
        length = (len(title) * (advance + spacing) - spacing) * size
        for suffix, color in [("", "#f0f6fc"), ("-light", "#1f2328")]:
            m = Mono()
            m.line(round((width - length) / 2, 2), round(height / 2 + size * .365, 2), title.upper(), size, color, 700, spacing)
            m.save(f"heading-{title.lower().replace(' ', '-')}{suffix}", width, height)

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
answers = {
    "speech": "I tried feeding an encoder’s early predictions back through a group of layers. On our 25-language test, the experimental model ran *18–25% slower* on the M5 Neural Engine. Its average word error rate was *0.10 percentage points lower* than V2’s, a difference small enough to be noise.",
    "inference": "I write Metal kernels and test Core ML models on the Neural Engine. I measure *how long a short utterance takes,* how much memory the model uses, and whether the transcript still matches the original implementation.",
    "dictation": "I train small models to punctuate speech, restore capitalization and remove false starts. The tricky part is *preserving names, numbers and deliberate repetition.*",
    "streaming": "A pause can mean *“I’m done”* or *“I’m thinking.”* I’m exploring how voice activity detection and an end-of-utterance model can work together so the keyboard responds quickly without cutting off the next phrase.",
}
buttons = [
    ("speech", "Read the experiment", lime),
    ("inference", "See the GPU benchmarks", purple),
    ("dictation", "See before and after", orange),
    ("voice", "Voice detection", lime),
    ("utterance", "End of utterance", lime),
]
stack = [
    ("Apple apps", lime, "SwiftUI and AppKit for interfaces, AVFoundation for capture and playback, Swift concurrency for streaming audio."),
    ("Android", purple, "Kotlin, input methods, C++ and LiteRT for local inference."),
    ("Model training", orange, "PyTorch and NeMo for speech, Hugging Face for checkpoints and evaluations."),
    ("Deployment", lime, "Core ML on the Neural Engine, Metal on the GPU, MLX and GGUF for local models."),
    ("Evaluation", purple, "Word error rate by language, latency percentiles, peak memory and tests with added noise."),
]
focus = [
    ("Shipping", lime, "Improving the Mac dictation experience and bringing ZenVoice to iPhone and Android."),
    ("Building", purple, "Making it easier to switch speech models without rewriting the audio capture, streaming and captioning code in an app."),
    ("Testing", orange, "Measuring how accents, background noise and long pauses affect multilingual transcription."),
    ("Exploring next", lime, "Trying smaller models and fewer inference steps to shorten the wait for a finished sentence on mobile hardware."),
]

for suffix, width, pad, size, lead in [("", 846, 22, 15, 25), ("-small", 360, 18, 14, 22)]:
    limit = int((width - 2 * pad) / (size * advance))

    m = Mono()
    height = prose(m, about, pad, pad + size, limit, size, lead, lime) + pad
    m.body.insert(0, box(width, height))
    m.save(f"about{suffix}", width, height)

    # Questions sit beside GitHub's arrow, which is about 13px wide. Adding that to the positions here
    # lines the text up with the stack card: 22px for the labels, 209px for the icon column.
    # Phones get one set of mid-tones that reads on both dark and light pages.
    for name, label, color, question in [*questions, ("stack", "Inside the stack", lime, "Frameworks, model formats and hardware")]:
        if suffix:
            m = Mono()
            m.line(5, 17, label, 14, mid[color], 700)
            lines = wrap(question, int((338 - 6) / (13 * advance)))
            for i, line in enumerate(lines):
                m.line(5, 39 + 20 * i, line, 13, "#767e89")
            m.save(f"row-{name}-small", 338, 32 + 20 * len(lines))
            continue
        for theme, tint, ink in [("", color, soft), ("-light", dark[color], "#1f2328")]:
            m = Mono()
            m.line(9, 17, label, 15, tint, 700)
            m.line(196, 17, question, 15, ink)
            m.save(f"row-{name}{theme}", 794, 30)

    for name, _, color, _ in questions:
        m = Mono()
        size_a, lead_a = (14, 24) if not suffix else (13, 21)
        height = prose(m, [answers[name]], pad, 32, int((width - 2 * pad) / (size_a * advance)), size_a, lead_a, color) + 22
        m.body.insert(0, box(width, height))
        m.save(f"detail-{name}{suffix}", width, height)

    m = Mono()
    height = rows(m, focus, pad, width - 2 * pad, size, lead, 0 if suffix else 187)
    m.body.insert(0, box(width, height))
    m.save(f"focus{suffix}", width, height)

    m = Mono()
    height = rows(m, stack, pad, width - 2 * pad, *((13, 21, 0) if suffix else (14, 24, 187)))
    m.body.insert(0, box(width, height))
    m.save(f"detail-stack{suffix}", width, height)

for name, label, color in buttons:
    m = Mono()
    w = round(len(label) * advance * 13) + 50
    m.body.append(f'<rect x=".5" y=".5" width="{w - 1}" height="33" rx="9" fill="#171a21" stroke="#353841"/>')
    m.line(14, 22, label, 13, color, 700)
    x = w - 24
    m.body.append(f'<path d="M{x} 21l8-8m-6.5 0h6.5v6.5" fill="none" stroke="{color}" stroke-width="1.7"/>')
    m.save(f"go-{name}", w, 34)

# Link cards, saved as PNG because they contain logo images
link_cards = [
    [274, ("models", "huggingface", lime, "Explore our models", "On Hugging Face, ready for Core ML, Metal and GGUF."),
          ("sdks", "builderhelm", purple, "Browse the SDKs", "Live captions, voice detection and GPU speech for your app."),
          ("zenvoice", "zenvoice", orange, "Try ZenVoice", "Speak into any app and get clean text, all on your device.")],
    [412, ("nano", "huggingface", lime, "Get Nano", "The fast one: 360× real time, 427 MB."),
          ("full", "huggingface", purple, "Get the full-size model", "The accurate one: 3.70% word error rate, 2.09 GB.")],
]
for width, *group in link_cards:
    wrapped = [wrap(words, int((width - 36) / (12.5 * advance))) for *_, words in group]
    height = 110 + 20 * max(map(len, wrapped))
    for (name, logo, color, label, _), lines in zip(group, wrapped):
        m = Mono()
        image = b64encode(Path(f".github/logos/{logo}.png").read_bytes()).decode()
        x = width - 31
        m.body += [box(width, height), '<clipPath id="logo"><rect x="18" y="18" width="38" height="38" rx="9"/></clipPath>',
                   f'<image x="18" y="18" width="38" height="38" clip-path="url(#logo)" href="data:image/png;base64,{image}"/>',
                   f'<path d="M{x} 32l10-10m-8 0h8v8" fill="none" stroke="{color}" stroke-width="2"/>']
        m.line(18, 86, label, 15, white, 700)
        for i, line in enumerate(lines):
            m.line(18, 110 + 20 * i, line, 12.5, gray)
        m.save_png(f"link-{name}", width, height)

# Contact badges, all the same size. Four fit in a row, or two on a phone.
for name, logo, label in [("x", "x", "Personal X"), ("zenvoice", "zenvoice", "ZenVoice on X"),
                          ("huggingface", "huggingface", "Hugging Face"), ("linkedin", "linkedin", "LinkedIn")]:
    m = Mono()
    image = b64encode(Path(f".github/logos/{logo}.png").read_bytes()).decode()
    m.body += ['<rect x=".5" y=".5" width="159" height="43" rx="11" fill="#171a21" stroke="#353841"/>',
               f'<image x="14" y="11" width="22" height="22" href="data:image/png;base64,{image}"/>']
    m.line(47, 26.5, label, 13, white, 700)
    m.save_png(f"contact-{name}", 160, 44)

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
