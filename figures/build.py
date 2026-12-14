"""Reproduce the four README figures from the public examples, offline."""

import argparse
import json
import math
import runpy
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
INK, MUTED, GRID = "#f1f7fc", "#acc4d7", "#2c465c"
SEA, GOLD = "#53e0ce", "#ffbe62"


class Plot:
    def __init__(self, title, note):
        self.svg = [
            '<svg xmlns="http://www.w3.org/2000/svg" width="600" height="390" '
            'viewBox="0 0 600 390" font-family="DejaVu Sans, sans-serif">',
            f"<title>{title}</title><desc>{note}</desc>",
            '<rect width="600" height="390" rx="12" fill="#0c1e30"/>',
        ]
        self.label(26, 40, title, INK, 26)
        self.label(26, 72, note)

    def label(self, x, y, text, color=MUTED, size=19, anchor="start"):
        self.svg.append(f'<text x="{x:.1f}" y="{y:.1f}" fill="{color}" '
                        f'font-size="{size}" text-anchor="{anchor}">{text}</text>')

    def line(self, points, color=GRID, width=1, dashed=False):
        coords = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
        dash = ' stroke-dasharray="10 7"' if dashed else ""
        self.svg.append(f'<polyline points="{coords}" fill="none" stroke="{color}" '
                        f'stroke-width="{width}" stroke-linejoin="round"{dash}/>')

    def dot(self, x, y, color):
        self.svg.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="6" fill="{color}" '
                        'stroke="#0c1e30" stroke-width="2"/>')

    def axes(self, xs, ys, xlabel):
        def x(v):
            return 60 + 504 * (v - xs[0]) / (xs[-1] - xs[0])

        def y(v):
            return 302 - 200 * v / ys[-1]

        for v in xs:
            self.line([(x(v), 95), (x(v), 302)])
            self.label(x(v), 330, v, anchor="middle")
        for v in ys:
            self.line([(60, y(v)), (564, y(v))])
            self.label(46, y(v) + 6, v, anchor="end")
        self.label(312, 368, xlabel, INK, anchor="middle")
        return x, y

    def render(self):
        return "\n".join(self.svg + ["</svg>", ""])


def power():
    folder = ROOT / "ship-performance/reduced/template"
    model = runpy.run_path(str(folder / "verify.py"))
    cases = model["read_table"](folder / "inputs.csv", model["INPUTS"])
    calm = cases["calm"]

    def demand(speed):
        row = dict(calm, stw_kn=speed, sog_kn=speed)
        return model["example"](row)["required_kw"] / 1000

    cap = model["example"](cases["ceiling"])["applied_kw"] / 1000
    chart = Plot("Power demand (MW)", f'Synthetic hull  ·  Calm water  ·  {calm["draught_m"]} m draught')
    x, y = chart.axes(range(4, 14), range(8), "Speed through water (kn)")
    chart.line([(x(4), y(cap)), (x(13), y(cap))], GOLD, 3, True)
    chart.label(74, y(cap) - 10, f"{cap:g} MW limit", GOLD)
    speeds = [4 + i / 10 for i in range(91)]
    chart.line([(x(v), y(demand(v))) for v in speeds], SEA, 5)
    chart.dot(x(10), y(demand(10)), SEA)
    chart.label(x(10) - 12, y(demand(10)) - 10, f"{demand(10):g} MW", SEA, 21, "end")
    return chart


def roll():
    params = json.loads((ROOT / "rolling-model/synchronous/example.json").read_text())["parameters"]
    natural, damping = params["natural_period_s"], params["damping_ratio"]
    chart = Plot("Roll amplification", f"Linear response  ·  Natural period {natural:g} s")
    x, y = chart.axes(range(6, 21, 2), range(0, 11, 2), "Encounter period (s)")
    for zeta, color, dashed in [(damping, SEA, False), (2 * damping, GOLD, True)]:
        points = []
        for i in range(281):
            period = 6 + i / 20
            r = natural / period
            gain = 1 / math.hypot(1 - r * r, 2 * zeta * r)
            points.append((x(period), y(gain)))
        chart.line(points, color, 4, dashed)
        gain = 1 / (2 * zeta)
        chart.dot(x(natural), y(gain), color)
        chart.label(x(natural) + 83, y(gain) + 6, f"{zeta:.0%} damping", color)
    return chart


def turn():
    case = json.loads((ROOT / "ship-dynamics/mmg/example.json").read_text())["case"]
    speed = case["surge_mps"]
    east, north = case["current_en_mps"]
    if north or case["sway_mps"] or case["heading_rad"]:
        raise ValueError("This illustration assumes eastward current, zero sway and a northward start")
    duration = 600
    radius = speed * duration / math.tau
    chart = Plot("Prescribed starboard turn", f"{speed:g} m/s through water  ·  {east:g} m/s current east")
    # Equal scales on both axes. Positive north points up the page.
    scale = 0.60
    for drift, color, dashed in [(0, GOLD, True), (east, SEA, False)]:
        track = []
        for t in range(0, duration + 1, 3):
            angle = math.tau * t / duration
            e = radius * (1 - math.cos(angle)) + drift * t
            n = radius * math.sin(angle)
            track.append((62 + scale * e, 217 - scale * n))
        chart.line(track, color, 4, dashed)
        chart.dot(*track[-1], color)
    chart.label(77, 208, "Start", INK)
    chart.label(222, 225, "10 min", SEA, anchor="end")
    chart.label(440, 145, "N ↑", INK, 23)
    chart.label(440, 196, "Water track", GOLD)
    chart.label(440, 235, "Ground track", SEA)
    chart.line([(440, 287), (440 + 100 * scale, 287)], INK, 4)
    chart.label(440, 314, "100 m")
    chart.label(26, 372, f"Drift after one turn   +{east * duration:g} m east", INK, 21)
    return chart


def pressure():
    output = subprocess.check_output(
        ["cargo", "run", "--offline", "--locked", "--release", "--quiet", "--example", "loads"],
        cwd=ROOT / "sailing-ship-dynamics/sail-aerodynamics/solver", text=True,
    ).splitlines()
    chart = Plot("Sail pressure difference (Pa)", "Rust loads example  ·  48 samples per sail")
    # Use discrete bins so a change of sign is visible even at thumbnail size.
    limits = [-30, 0, 20, 40, 60, 80, 100, 130, 160]
    colors = ["#6965d9", "#327ccd", "#18b5c8", "#56d9b1",
              "#c4de79", "#ffd064", "#ff884d", "#ed5147"]
    for i, color in enumerate(colors):
        chart.svg.append(f'<rect x="454" y="{310-i*26}" width="28" height="26" fill="{color}"/>')
    for i, value in enumerate(limits):
        chart.label(494, 342 - i * 26, value)
    for sail, offset in [("Genoa", 26), ("Main", 233)]:
        start = output.index(f"{sail} pressure difference (Pa), head first") + 1
        rows = [list(map(float, line.split())) for line in output[start:start+8]]
        if len(rows) != 8 or any(len(row) != 6 for row in rows):
            raise ValueError(f"Unexpected {sail} pressure grid")

        def corner(row, col):
            h = 1 - row / 8
            if sail == "Genoa":
                x = 176 * h + 190 * (1 - h) * col / 6
            else:
                x = 166 * (1 - h) * (1 + 0.4 * h) * col / 6
            return f"{offset + x:.2f},{100 + row * 29}"

        for r, row in enumerate(rows):
            for c, value in enumerate(row):
                if not limits[0] <= value <= limits[-1]:
                    raise ValueError(f"Pressure outside the colour scale: {value}")
                color = colors[sum(value >= edge for edge in limits[1:-1])]
                points = [corner(r, c), corner(r, c+1), corner(r+1, c+1), corner(r+1, c)]
                chart.svg.append(f'<polygon points="{" ".join(points)}" fill="{color}" '
                                 f'stroke="#0c1e30" stroke-width="0.8"><title>{value:.2f} Pa</title></polygon>')
        chart.label(offset + 90, 366, sail, INK, 20, "middle")
    return chart


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare without writing")
    args = parser.parse_args()
    for draw in (power, roll, turn, pressure):
        path = HERE / f"{draw.__name__}.svg"
        data = draw().render().encode()
        if args.check:
            if not path.exists() or path.read_bytes() != data:
                raise SystemExit(f"Regenerate {path.name} with python3 figures/build.py")
        else:
            path.write_bytes(data)
        print(path.name)
