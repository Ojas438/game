"""Draw a picture of the whole tri-fold display board, to plan the layout.

Usage:
    python board/make_board_mockup.py

Uses the real graphs from board/. Writes board/board_mockup.png.
A standard tri-fold board is 48 x 36 inches: two 12-inch side panels and a
24-inch middle panel. This picture is drawn at 60 pixels per inch.
"""

import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
PPI = 60
W, H = 48 * PPI, 36 * PPI
LEFT, MID = 12 * PPI, 24 * PPI
PAD = int(0.5 * PPI)

BOARD = "#f4f1ea"
CARD = "#ffffff"
BLUE = "#1f5fa8"
ORANGE = "#d9730d"
INK = "#1d1d1d"
GRAY = "#6b6b6b"

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(size, bold=False):
    return ImageFont.truetype(BOLD if bold else FONT, size)


img = Image.new("RGB", (W, H), BOARD)
draw = ImageDraw.Draw(img)

# Folds between the panels.
for x in (LEFT, LEFT + MID):
    draw.line([(x, 0), (x, H)], fill="#cfc8b8", width=4)


def card(x, y, w, title, lines, color=BLUE, size=22, bullets=False, measure=False):
    """A white card with a colored heading bar and wrapped text. Returns its bottom y."""
    head = font(34, True)
    body = font(size)
    chars = int(w / (size * 0.6))
    wrapped = []
    for line in lines:
        prefix = "\u2022 " if bullets else ""
        parts = textwrap.wrap(line, chars - len(prefix)) or [""]
        wrapped.append(prefix + parts[0])
        wrapped += ["  " + p if bullets else p for p in parts[1:]]
        wrapped.append("")
    wrapped = wrapped[:-1]
    line_h = int(size * 1.35)
    h = 78 + len(wrapped) * line_h + 24
    if measure:
        return y + h
    draw.rectangle([x, y, x + w, y + h], fill=CARD, outline="#d8d2c4", width=2)
    draw.rectangle([x, y, x + w, y + 62], fill=color)
    draw.text((x + 18, y + 11), title, font=head, fill="white")
    ty = y + 80
    for line in wrapped:
        draw.text((x + 18, ty), line, font=body, fill=INK)
        ty += line_h
    return y + h


def picture(path, x, y, w, label=None):
    """Paste a graph scaled to width w. Returns its bottom y."""
    g = Image.open(os.path.join(HERE, path)).convert("RGB")
    h = int(g.height * w / g.width)
    g = g.resize((w, h), Image.LANCZOS)
    draw.rectangle([x - 8, y - 8, x + w + 8, y + h + 8], fill=CARD, outline="#d8d2c4", width=2)
    img.paste(g, (x, y))
    if label:
        draw.text((x, y + h + 14), label, font=font(18), fill=GRAY)
        return y + h + 44
    return y + h + 16


def stack(x, w, cards, top, bottom):
    """Draw cards top to bottom, spreading the spare space evenly between them."""
    heights = [card(x, 0, w, *c[0], **c[1], measure=True) for c in cards]
    gap = max(30, (bottom - top - sum(heights)) // max(1, len(cards) - 1))
    y = top
    for (args, kwargs), h in zip(cards, heights):
        card(x, y, w, *args, **kwargs)
        y += h + gap


# ---- Left panel: why, question, hypothesis ----
x, w = PAD, LEFT - 2 * PAD
stack(x, w, [
    (("Why it matters", [
        "AI models learn from data. More data means more computing, and data centers use water to stay cool.",
        "Training GPT-3 may have used about 700,000 liters of fresh water (Li et al., 2023).",
        "If extra data doesn't make AI more accurate, that water is wasted.",
    ]), {"size": 27}),
    (("Question", [
        "How much training data does an NFL game prediction algorithm need before adding more data stops making a difference in its accuracy?",
    ]), {"size": 30}),
    (("Hypothesis", [
        "Once the algorithm learns from about 80% of the games, the last 20% will change its accuracy by less than 1 percentage point, because the extra games will mostly repeat patterns it already learned.",
    ]), {"size": 28}),
    (("Background", [
        "Old data can mislead a model when things change. This is called concept drift (Gama et al., 2014).",
        "Using only the most useful data can work as well as using more (Sorscher et al., 2022).",
        "No study I found compared identical NFL predictors trained on different amounts of data.",
    ]), {"size": 26, "bullets": True}),
], PAD, H - PAD)

# ---- Middle panel: title, main graph, live test ----
mx, mw = LEFT + PAD, MID - 2 * PAD
draw.rectangle([mx, PAD, mx + mw, PAD + 190], fill=BLUE)
title = "How Much Data Does an AI Model Need?"
sub = "Testing 100 NFL Game Predictors"
tf, sf = font(58, True), font(42)
draw.text((mx + mw // 2, PAD + 62), title, font=tf, fill="white", anchor="mm")
draw.text((mx + mw // 2, PAD + 140), sub, font=sf, fill="white", anchor="mm")
draw.text((mx + mw // 2, PAD + 222), "[Your name]  \u2022  [School]  \u2022  Grade 7", font=font(26), fill=GRAY, anchor="mm")

y = PAD + 270
y = picture("graph1_accuracy.png", mx + 20, y, mw - 40) + 10
# Key finding banner.
draw.rectangle([mx, y, mx + mw, y + 120], fill=ORANGE)
draw.text((mx + mw // 2, y + 38), "KEY FINDING: accuracy stopped improving at about 900 games.",
          font=font(34, True), fill="white", anchor="mm")
draw.text((mx + mw // 2, y + 86), "Using all 1,604 games was no more accurate, and took about twice as long to train.",
          font=font(26), fill="white", anchor="mm")
y += 150
picture("graph3_live_season.png", mx + 40, y, mw - 80,
        label="Live test: picks were locked before every game, starting in week 11.")

# ---- Right panel: methods, which data, conclusion ----
rx, rw = LEFT + MID + PAD, LEFT - 2 * PAD
methods = (("Methods", [
    "Used public NFL data (nflverse): games, draft picks, trades and player playing time.",
    "Made 100 copies of one algorithm. The only difference: how many past games each learned from (0 to 1,604).",
    "Each predicts the score margin from team ratings, home field, record, trend, draft, trades and roster.",
    "Tested on 1,420 games (2021-2025), then live during the 2026 season.",
]), {"bullets": True, "size": 23})
conclusion = (("Conclusion", [
    "My hypothesis was partly right: accuracy leveled off at about 55-60% of the data, not 80%.",
    "Old data made version 1 worse. The right data mattered more than more data.",
    "Choosing the right data could save computing and water.",
]), {"color": ORANGE, "size": 23})
limits = (("Limitations & next steps", [
    "Margin of error about \u00b12.6 points; small model; measured time, not water.",
    "Weeks 8-10 were redone after the games.",
    "Next: test more seasons and use one version all season.",
]), {"bullets": True, "size": 22})
g = Image.open(os.path.join(HERE, "graph2_which_data.png"))
graph_h = int(g.height * (rw - 16) / g.width) + 16
note_h = 60
parts = [card(rx, 0, rw, *c[0], **c[1], measure=True) for c in (methods, conclusion, limits)]
gap = max(26, (H - 2 * PAD - sum(parts) - graph_h - note_h) // 4)
y = PAD
y = card(rx, y, rw, *methods[0], **methods[1]) + gap
y = picture("graph2_which_data.png", rx + 8, y, rw - 16) + gap
y = card(rx, y, rw, *conclusion[0], **conclusion[1]) + gap
y = card(rx, y, rw, *limits[0], **limits[1]) + gap
for i, line in enumerate(["AI help: an AI assistant (Claude) wrote the code",
                          "and ran the experiments. I designed the project",
                          "and wrote the paper."]):
    draw.text((rx, y + i * 26), line, font=font(19), fill=GRAY)

img.save(os.path.join(HERE, "board_mockup.png"))
print("Wrote board/board_mockup.png", img.size)
