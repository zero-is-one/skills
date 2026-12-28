"""Compile an arranged Coover JSON chart into a self-contained score and player."""
import argparse
import base64
import html
from planning import audit, route, solve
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
    meter = chart.get("meter", str(chart.get("beats",4))+"/4")
    numerator, denominator = map(int, meter.split("/"))
    key = chart.get("key", "C")
    bpm = chart.get("bpm", 84)
    pickup = chart.get("pickup", 0)
    rows = chart.get("per_line", 4)
    bars = chart["bars"]
    require(meter in ("2/4","3/4","4/4","6/8","9/8","12/8"), "Unsupported meter")
    require(key in ("C", "G"), "Use C or G major signature")
    require(type(bpm) is int and 45 <= bpm <= 175, "Tempo outside 45–175")
    require(type(rows) is int and 1 <= rows <= 4, "Use 1–4 bars per line")
    width = numerator*8//denominator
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
                require(1 <= len(buttons) <= 4, tag)
                limit = pickup if pickup and not i else width
                require(type(start) is int and type(length) is int and
                        0 <= start < start + length <= limit, tag + " crosses bar")
                t = i * width + start + (0 if i else offset)
                for button in buttons:
                    if type(button) is int:
                        events.append([2*t,2*length,button,int(lead)])
                        continue
                    name = button.removeprefix("-")
                    require(name in layout and (lead or not name.startswith("R")), tag + " invalid " + button)
                    note = layout[name][button.startswith("-")]
                    require(not lead or note in scale, f"{tag}: unsupported staff pitch {note}")
                    events.append([2*t, 2*length, button, int(lead)])
    events.sort(key=lambda e:e[0])
    require(any(e[3] for e in events), "Missing melody")
    order, marks = route(len(bars), chart.get("repeats", []))
    require(not pickup or not marks.get(0), "Start repeats after the pickup")
    events = solve(events, layout, scale, bpm, chart.get("allow_lower",False))
    # Joining is opt-in: some repeated attacks are rhythmic accents.
    merged = []
    tails = {}
    for e in events:
        x, length, k, lead = e
        prev = tails.get(k)
        join = bars[x//(2*width)].get("join_backing", chart.get("join_backing", False))
        if join and not lead and prev and prev[0]+prev[1] == x and x % (2*width):
            prev[1] += length
        else:
            merged.append(e)
            if not lead:
                tails[k] = e
    events = merged
    report = audit(events, order, width, offset, bpm, layout, chart.get("air_budget",12))
    report["backing_attacks"] = sum(not e[3] for e in events)
    print(json.dumps(report))
    if chart.get("strict_air") and report["longest_beats"] > 4:
        raise ValueError("Run exceeds four beats")
    options = "".join(f'<option value="{n}">{html.escape(label)}</option>' for n, label in sections.items())
    systems = (len(bars) + rows - 1) // rows
    starts = [round(i * len(bars) / systems) * width * 2 for i in range(systems+1)]
    per_page = 5 if systems > 6 and systems % 6 in (1, 2) else 6
    print_width = 174 if systems <= 4 else (145 if per_page == 5 else 129)
    values = dict(PRINT=print_width, PAGE=per_page, TITLE=html.escape(chart["title"]), CREDIT=html.escape(chart.get("credit", "C/G Anglo")),
                  KEY=key, SIGN="mus(32,63,'E262')" if key == "G" else "''",
                  BPM=bpm, BEATS=meter.split("/")[0], DEN=denominator,
                  WIDTH=width*2, GROUP=6 if denominator==8 else 4,
                  ORDER=json.dumps(order), MARKS=json.dumps(marks), OPTIONS=options, OFFSET=offset*2, FIRST=int(not pickup),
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
