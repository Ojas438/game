"""Make print-ready pages for every piece of the 40 x 28 inch display board.

Writes board/print/board_pieces.html, then board/print/board_pieces.pdf
(letter size) using the pre-installed Chromium. Print each page, trim along
the dotted line, back it with colored paper and glue it where the board
mockup (board_mockup.png) shows.
"""
import base64, html, os, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "print")
BLUE, ORANGE = "#1f5fa8", "#d9730d"
NAME_LINE = os.environ.get("BOARD_NAME", "[Your name] \u2022 Grade 7")


def img(name):
    with open(os.path.join(HERE, name), "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode()


def card(title, lines, color=BLUE, bullets=False, size=20, width="8in"):
    body = "".join(f"<li>{html.escape(t)}</li>" if bullets else f"<p>{html.escape(t)}</p>" for t in lines)
    body = f"<ul>{body}</ul>" if bullets else body
    return (f'<div class="cut" style="width:{width}"><div class="head" style="background:{color}">'
            f'{html.escape(title)}</div><div class="body" style="font-size:{size}pt">{body}</div></div>')


def graph(name, width):
    return f'<div class="cut" style="width:{width}"><img src="{img(name)}" style="width:100%"></div>'


pages = []  # pieces: (orientation, label, content); grouped onto pages below
P, L = "portrait", "landscape"

pages.append((L, "MIDDLE PANEL, top: title banner (about 10 in wide)",
    f'<div class="cut banner" style="width:10in"><div class="t">How Much Data Does an AI Model Need?</div>'
    f'<div class="s">Testing 100 NFL Game Predictors</div></div>'
    f'<div class="cut" style="width:6in;margin-top:.5in;text-align:center;font-size:24pt;padding:.15in">{html.escape(NAME_LINE)}</div>'))
pages.append((L, "MIDDLE PANEL: Graph 1 (the biggest piece, under the title)", graph("graph1_accuracy.png", "10in")))
pages.append((L, "MIDDLE PANEL: key finding banner (under Graph 1)",
    f'<div class="cut banner" style="width:10in;background:{ORANGE}">'
    '<div class="t" style="font-size:26pt">KEY FINDING: accuracy stopped improving at about 900 games.</div>'
    '<div class="s" style="font-size:18pt">Using all 1,604 games was no more accurate, and took about twice as long to train.</div></div>'))
pages.append((L, "MIDDLE PANEL: Graph 3, live test (under the key finding)",
    graph("graph3_live_season.png", "9.5in") +
    '<div style="font-size:13pt;color:#555;margin-top:.1in">Live test: picks were locked before every game, starting in week 11.</div>'))
pages.append((L, "MIDDLE PANEL, bottom: how a predictor makes a pick",
    card("How a predictor makes a pick", [
        "predicted margin = home rating \u2212 away rating + home-field bonus + w\u2081\u00d7record + w\u2082\u00d7trend + w\u2083\u00d7draft + w\u2084\u00d7trades + w\u2085\u00d7roster",
        "Each stat is the home team's value minus the away team's. Above 0: pick the home team. Below 0: pick the away team. With no data, it flips a coin.",
        "To learn, it adjusts the ratings and weights 30 times until its predictions match the real scores of the games it learned from.",
    ], size=18, width="10in")))

left = [
    ("Why it matters", ["AI models learn from data. More data means more computing, and data centers use water to stay cool.",
                        "Training GPT-3 may have used about 700,000 liters of fresh water (Li et al., 2023).",
                        "If extra data doesn't make AI more accurate, that water is wasted."], {}),
    ("Question", ["How much training data does an NFL game prediction algorithm need before adding more data stops making a difference in its accuracy?"], {"size": 24}),
    ("Hypothesis", ["Once the algorithm learns from about 80% of the games, the last 20% will change its accuracy by less than 1 percentage point, because the extra games will mostly repeat patterns it already learned."], {"size": 22}),
    ("Background", ["Massey (1997) rated teams so rating differences predict the score margin, like my algorithm.",
                    "Old data can mislead a model when things change: concept drift (Gama et al., 2014).",
                    "The most useful data can work as well as more data (Sorscher et al., 2022)."], {"bullets": True}),
    ("Key words", ["Training data: the past games a predictor learns from.",
                   "Accuracy: the percent of games picked correctly.",
                   "Margin of error: how far a result could be off just by luck."], {"bullets": True}),
]
for i, (t, lines, kw) in enumerate(left, 1):
    pages.append((P, f"LEFT PANEL, piece {i} of 5 (top to bottom): {t}", card(t, lines, **kw)))

right = [
    ("Methods", ["Used public NFL data (nflverse): games, draft picks, trades and player playing time.",
                 "Made 100 copies of one algorithm. The only difference: how many past games each learned from (0 to 1,604).",
                 "Each predicts the score margin from team ratings, home field, record, trend, draft, trades and roster.",
                 "Tested on 1,420 games (2021-2025), then live during the 2026 season."], {"bullets": True, "size": 18}),
    ("Results in numbers", ["No data (coin flip): 50.4%", "Best: 62.5% with 947 games", "All 1,604 games: 62.3%",
                            "Version 1, all 5,852 games: 60.9%", "Live 2026 test: best predictors 72%"], {"bullets": True}),
    None,  # graph 2
    ("Conclusion", ["My hypothesis was partly right: accuracy leveled off at about 55-60% of the data, not 80%.",
                    "Old data made version 1 worse. The right data mattered more than more data.",
                    "Choosing the right data could save computing and water."], {"color": ORANGE}),
    ("Limitations & next steps", ["Margin of error about \u00b12.6 points; small model; measured time, not water.",
                                  "Weeks 8-10 were redone after the games.",
                                  "Next: test more seasons and use one version all season."], {"bullets": True, "size": 18}),
]
for i, item in enumerate(right, 1):
    if item is None:
        pages.append((P, f"RIGHT PANEL, piece {i} of 6: Graph 2 (which data mattered)", graph("graph2_which_data.png", "8in")))
    else:
        t, lines, kw = item
        pages.append((P, f"RIGHT PANEL, piece {i} of 6 (top to bottom): {t}", card(t, lines, **kw)))
pages.append((P, "RIGHT PANEL, piece 6 of 6: small note at the very bottom",
    '<div class="cut" style="width:8in;font-size:14pt;color:#444;padding:.15in">Thanks to my dad and brother for proofreading. '
    'AI help: Claude wrote the code and ran the experiments. I designed the project and wrote the paper.</div>'))

css = f"""
@page portrait-page {{ size: letter portrait; margin: .25in; }}
@page landscape-page {{ size: letter landscape; margin: .25in; }}
.portrait {{ page: portrait-page; }} .landscape {{ page: landscape-page; }}
body {{ margin:0; font-family: 'DejaVu Sans', Arial, sans-serif; color:#1d1d1d; }}
.page {{ break-after: page; }} .page:last-child {{ break-after: auto; }}
.label {{ font-size:9pt; color:#888; margin-bottom:.12in; }} .pagenum {{ font-size:9pt; color:#aaa; text-align:right; }}\n.piece {{ margin-bottom:.3in; break-inside: avoid; }}
.cut {{ outline: 1.5px dashed #aaa; outline-offset: .12in; background:#fff; margin-left:.12in; margin-top:.12in; }}
.head {{ color:#fff; font-weight:bold; font-size:28pt; padding:.1in .18in; }}
.body {{ padding:.1in .2in .15in; line-height:1.3; }}
.body p {{ margin:.08in 0 .16in; }} .body ul {{ margin:.05in 0; padding-left:.3in; }} .body li {{ margin-bottom:.14in; }}
.banner {{ background:{BLUE}; color:#fff; text-align:center; padding:.25in .2in; }}
.banner .t {{ font-weight:bold; font-size:34pt; }} .banner .s {{ font-size:24pt; margin-top:.1in; }}
"""

# Two pieces to a page wherever they fit (indexes into the piece list above).
GROUPS = [[0], [1], [3], [2, 4],            # middle panel (landscape)
          [5, 6], [7, 8], [9, 10],          # left panel, then Methods
          [11, 12], [13, 14, 15]]           # rest of the right panel
doc = ["<!DOCTYPE html><html><head><meta charset='utf-8'><style>", css, "</style></head><body>"]
for n, idx in enumerate(GROUPS, 1):
    orient = pages[idx[0]][0]
    doc.append(f'<div class="page {orient}"><div class="pagenum">Page {n} of {len(GROUPS)}</div>')
    for i in idx:
        _, label, content = pages[i]
        doc.append(f'<div class="piece"><div class="label">{html.escape(label)} \u2022 cut along the dotted line</div>{content}</div>')
    doc.append("</div>")
assert sorted(i for g in GROUPS for i in g) == list(range(len(pages)))
doc.append("</body></html>")
os.makedirs(OUT, exist_ok=True)
src = os.path.join(OUT, "board_pieces.html")
open(src, "w").write("".join(doc))
pdf = os.path.join(OUT, "board_pieces.pdf")
subprocess.run(["node", "-e", f"""
const {{chromium}} = require('playwright');
(async () => {{ const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://{src}'); await p.pdf({{path: '{pdf}', preferCSSPageSize: true, printBackground: true}});
  await b.close(); }})();"""], check=True)
print("Wrote", pdf, len(GROUPS), "pages")
