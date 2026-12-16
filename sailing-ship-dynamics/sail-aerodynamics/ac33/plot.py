"""Generate the tunnel-scale field comparison from the same external input as compare.py."""
import argparse
from pathlib import Path

import numpy as np
from compare import ROOT, pressure, read_iges, readings


def colour(value):
    rgb = [(114, 55, 144), (39, 72, 111), (23, 154, 164),
           (156, 207, 135), (255, 207, 89), (226, 95, 56)]
    levels = [-0.5, 0, 0.75, 1.5, 2.25, 3]
    return "#" + "".join(f"{round(np.interp(value, levels, channel)):02x}"
                         for channel in zip(*rgb))


def plot(iges, exe):
    grid = np.stack(list(read_iges(iges)))
    fields = [None] + [pressure(exe, grid, 1, mode)[0] for mode in (0, 3)]
    sail, h, x, obs = readings()
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="574" viewBox="0 0 1200 574">',
           '<title>AC33 pressure differences at tunnel dimensions</title>',
           '<rect width="1200" height="574" fill="#102536"/>',
           '<g font-family="DejaVu Sans, sans-serif" fill="#f3f6f7">']

    def label(u, v, text, size=17, anchor="middle"):
        svg.append(f'<text x="{u}" y="{v}" font-size="{size}" text-anchor="{anchor}">{text}</text>')

    label(26, 42, "AC33   /   G3M2      •      Wind tunnel and Rust predictions", 26, "start")
    label(1172, 41, "19° apparent wind     /     q = 32.5 Pa", 16, "end")
    for col, field in enumerate(fields):
        ox = 400 * col
        label(ox + 200, 94, ["Tunnel taps", "Original model", "Revised model"][col], 22)
        label(ox + 200, 121, ["82 measured pairs", "ΔCp RMSE  1.063", "ΔCp RMSE  0.733"][col])
        for k, name in enumerate(("Main", "Genoa")):
            left = ox + 32 + 180 * k
            label(left + 77, 449, name)
            svg.append(f'<rect x="{left}" y="148" width="155" height="278" fill="#233b4d"/>')
            if field is None:
                for t, f, v in zip(h[sail == k], x[sail == k], obs[sail == k]):
                    svg.append(f'<circle cx="{left + 155*f:.2f}" cy="{426-278*t:.2f}" r="3.9" '
                               f'fill="{colour(v)}" stroke="white" stroke-width="0.7"/>')
            else:
                for (i, j), val in np.ndenumerate(field[k]):
                    svg.append(f'<rect x="{left+j*155/6:.2f}" y="{148+(7-i)*278/8:.2f}" '
                               f'width="25.83" height="34.75" fill="{colour(val)}" '
                               'stroke="#102536" stroke-width="0.65"/>')
    label(30, 504, "ΔCp", 21, "start")
    for j in range(350):
        svg.append(f'<rect x="{106+2*j}" y="487" width="2.1" height="18" fill="{colour(j/100-.5)}"/>')
    for j in range(8):
        label(106+100*j, 529, f"{j/2-.5:g}", 15)
    label(844, 494, "Horizontal    luff to leech", 16, "start")
    label(844, 519, "Vertical        foot to head", 16, "start")
    label(30, 558, "Normalised sail coordinates   /   Colour limits −0.5 to 3   /   Reference points digitised from Viola, Pilate &amp; Flay (2011), Fig. 8", 15, "start")
    return "\n".join(svg + ["</g></svg>"]) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("iges", type=Path)
    parser.add_argument("--grid", type=Path, default=ROOT.parent / "solver/target/release/examples/grid")
    args = parser.parse_args()
    (ROOT / "pressure-field.svg").write_text(plot(args.iges, args.grid), encoding="utf-8")
