"""Compile an arranged Coover JSON chart into a self-contained score and player."""
import argparse
import base64
import html
import itertools
import json
from pathlib import Path
import re

ASSETS = Path(__file__).resolve().parents[1] / "assets"


def read(path):
    return path.read_text(encoding="utf-8-sig")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def compile_chart(chart):
    layout = json.loads(read(ASSETS / "wheatstone.json"))
    meter = chart.get("beats", 4)
    key = chart.get("key", "C")
    bpm = chart.get("bpm", 84)
    pickup = chart.get("pickup", 0)
    rows = chart.get("per_line", 4)
    bars = chart["bars"]
    require(type(meter) is int and meter in (3, 4), "Use 3/4 or 4/4")
    require(key in ("C", "G"), "Use C or G major signature")
    require(type(bpm) is int and 45 <= bpm <= 175, "Tempo outside 45–175")
    require(type(rows) is int and 1 <= rows <= 4, "Use 1–4 bars per line")
    width = meter * 2
    require(type(pickup) is int and 0 <= pickup < width, "Bad pickup length")
    require(len(bars) > int(bool(pickup)), "Need a complete measure")
    offset = width - pickup if pickup else 0
    total = width * len(bars)
    events, harmony, sections = [], {}, {0: "Start"}
    scale = {60, 62, 64, 66 if key == "G" else 65, 67, 69, 71, 72, 74, 76, 79, 81}
    if key == "C":
        scale.add(77)
    for i, bar in enumerate(bars):
        if bar.get("section"):
            sections[i] = bar["section"]
        if bar.get("chord"):
            harmony[i * width * 2] = html.escape(bar["chord"])
        for lane in ("melody", "backing"):
            for start, length, *buttons in bar.get(lane, []):
                tag = f"Entry {i+1}, eighth {start}, {lane}"
                lead = lane == "melody"
                require(len(buttons) == 1 if lead else 1 <= len(buttons) <= 3, tag)
                limit = pickup if pickup and not i else width
                require(type(start) is int and type(length) is int and
                        0 <= start < start + length <= limit, tag + " crosses bar")
                t = i * width + start + (0 if i else offset)
                for button in buttons:
                    name = button.removeprefix("-")
                    require(name in layout and (lead or not name.startswith("R")), tag + " invalid " + button)
                    note = layout[name][button.startswith("-")]
                    require(not lead or note in scale, f"{tag}: unsupported staff pitch {note}")
                    events.append([2*t, 2*length, button, int(lead)])
    events.sort()
    require(any(e[3] for e in events), "Missing melody")
    directions, balance = [], [0]
    for t in range(offset, total):
        active = [e for e in events if e[0] <= 2*t < e[0]+e[1]]
        keys = [e[2] for e in active]
        if not keys:
            continue  # A short rest does not refill the bellows.
        tag = f"Entry {t//width+1}, eighth {t%width}"
        require(len(set(keys)) == len(keys), tag + " duplicate button")
        require(sum(e[3] for e in active) <= 1, tag + " melody overlap")
        require(len({tuple(e[:2]) for e in active if not e[3]}) <= 1, tag + " overlapping backing groups")
        pull = keys[0].startswith("-")
        require(all(k.startswith("-") == pull for k in keys), tag + " conflicting bellows")
        directions.append(pull)
        balance.append(balance[-1] + len(keys) * (1 if pull else -1))
        if len(set(directions[-9:])) == 1 and len(directions) >= 9:
            raise ValueError(tag + " exceeds four beats in one direction")
    longest = max(len(list(g)) for _, g in itertools.groupby(directions))
    print(f"Longest run {longest/2:g} beats. Reed-beat estimate: net {balance[-1]/2:+g}, "
          f"range {min(balance)/2:g} to {max(balance)/2:g} (pull positive).")
    options = "".join(f'<option value="{n}">{html.escape(label)}</option>' for n, label in sections.items())
    systems = (len(bars) + rows - 1) // rows
    starts = [round(i * len(bars) / systems) * width * 2 for i in range(systems+1)]
    values = dict(PRINT=176 if systems<=4 else 134, TITLE=html.escape(chart["title"]), CREDIT=html.escape(chart.get("credit", "C/G Anglo")),
                  KEY=key, SIGN="mus(32,63,'E262')" if key == "G" else "''",
                  BPM=bpm, BEATS=meter, OPTIONS=options, OFFSET=offset*2, FIRST=int(not pickup),
                  COUNT=len(bars)-int(bool(pickup)), END=total*2, MAX=total*2-.01,
                  STARTS=json.dumps(starts),
                  DATA=json.dumps([list(layout), list(layout.values()), events]),
                  HARM=json.dumps(harmony), FONT=base64.b64encode((ASSETS/"Bravura.woff").read_bytes()).decode())
    page = re.sub(r"@([A-Z]+)@", lambda m: str(values[m[1]]), read(ASSETS/"player.html"))
    return page + "<!--" + read(ASSETS/"OFL.txt") + "-->"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("chart", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--pdf", action="store_true")
    parser.add_argument("--browser", help="Playwright channel such as msedge or chrome")
    args = parser.parse_args()
    require(args.output.suffix.lower() == ".html", "Output must end in .html")
    args.output.write_text(compile_chart(json.loads(read(args.chart))), encoding="utf-8")
    if args.pdf:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            browser = pw.chromium.launch(channel=args.browser)
            page = browser.new_page(viewport={"width": 900, "height": 850})
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(args.output.resolve().as_uri())
            page.evaluate("document.fonts.ready")
            require(not errors and page.locator("#score svg").count() and
                    not page.evaluate("document.querySelector('#score').innerHTML.includes('NaN')"),
                    f"Check score rendering: {errors}")
            page.pdf(path=str(args.output.with_suffix(".pdf")), format="Letter", print_background=True)
            page.screenshot(path=str(args.output.with_suffix(".png")))
            browser.close()
