# SPDX-License-Identifier: Apache-2.0
"""Generate 2-panel Area vs. Clock Period figure from sweep + held-out CSVs.

Always emits results/area_vs_period.svg using only the Python standard library
so reproduction works inside the pinned ORFS Docker image with no extra installs.
Also emits results/area_vs_period.png if matplotlib is installed.
"""
import csv
import math
import os
import sys
from xml.sax.saxutils import escape


def read_rows(path):
    if not os.path.isfile(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def fnum(val):
    try:
        return float(val) if val not in (None, "") else None
    except ValueError:
        return None


def write_svg(sweep_rows, held_rows, out_svg):
    w, h = 1060, 480
    colors = {30: "#1f77b4", 45: "#2ca02c", 60: "#ff7f0e"}
    held_color = "#7b2cbf"
    fail_color = "#d62728"

    synth_area = None
    for r in sweep_rows + held_rows:
        sa = fnum(r.get("synth_cell_area"))
        if sa is not None:
            synth_area = sa
            break

    px1, py1, pw, ph = 80, 90, 400, 290
    px2, py2 = 590, 90
    y_min, y_max = 4400.0, 7600.0
    y_ticks = [4500, 5000, 5500, 6000, 6500, 7000, 7500]

    def sy(val, top):
        return top + ph - ((val - y_min) / (y_max - y_min)) * ph

    log_min, log_max = math.log10(1.25), math.log10(24.0)
    def sx1(p):
        return px1 + ((math.log10(p) - log_min) / (log_max - log_min)) * pw

    x1_ticks = [1.5, 2.5, 3.0, 6.0, 10.0, 20.0]

    ach_min, ach_max = 1.9, 6.1
    def sx2(t):
        return px2 + ((t - ach_min) / (ach_max - ach_min)) * pw

    x2_ticks = [2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0]

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        '<style>',
        '  text { font-family: Arial, Helvetica, sans-serif; fill: #1f2937; }',
        '  .title { font-size: 16px; font-weight: bold; }',
        '  .sub { font-size: 11.5px; fill: #4b5563; }',
        '  .ptitle { font-size: 13px; font-weight: bold; }',
        '  .axis { font-size: 11px; fill: #374151; }',
        '  .tick { font-size: 10.5px; fill: #4b5563; }',
        '  .note { font-size: 10px; }',
        '</style>',
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="#ffffff"/>',
        f'<text x="{w/2}" y="28" text-anchor="middle" class="title">Project I-1 UART (sky130hd): Standard-Cell Area vs. Clock Period</text>',
        f'<text x="{w/2}" y="47" text-anchor="middle" class="sub">12-run sweep (20.0, 6.0, 3.0, 1.5 ns x 30%, 45%, 60%) + held-out point p2p5_u40 (2.5 ns, 40%)</text>',
    ]

    for left, top, title, xlabel in (
        (px1, py1, "(A) Final Cell Area vs. Target Clock Period", "Target Clock Period (ns, log scale)"),
        (px2, py2, "(B) Final Cell Area vs. Achievable Period (T - setup_wns)", "Achievable Clock Period = T - WNS (ns)"),
    ):
        out.append(f'<text x="{left + pw/2}" y="{top - 12}" text-anchor="middle" class="ptitle">{escape(title)}</text>')
        for yt in y_ticks:
            yy = sy(yt, top)
            out.append(f'<line x1="{left}" y1="{yy:.1f}" x2="{left+pw}" y2="{yy:.1f}" stroke="#e5e7eb" stroke-width="1"/>')
            out.append(f'<text x="{left - 8}" y="{yy + 3.5:.1f}" text-anchor="end" class="tick">{yt}</text>')
        out.append(f'<rect x="{left}" y="{top}" width="{pw}" height="{ph}" fill="none" stroke="#9ca3af" stroke-width="1.1"/>')
        out.append(f'<text x="{left + pw/2}" y="{top + ph + 36}" text-anchor="middle" class="axis">{escape(xlabel)}</text>')
        out.append(f'<text transform="translate({left - 54},{top + ph/2}) rotate(-90)" text-anchor="middle" class="axis">Final Stdcell Area (um^2)</text>')

        if synth_area is not None:
            yy = sy(synth_area, top)
            out.append(f'<line x1="{left}" y1="{yy:.1f}" x2="{left+pw}" y2="{yy:.1f}" stroke="#6b7280" stroke-width="1.1" stroke-dasharray="5,4"/>')
            out.append(f'<text x="{left + pw - 6}" y="{yy - 4:.1f}" text-anchor="end" class="note" fill="#4b5563">Synth area ({synth_area:.0f} um^2)</text>')

    for xt in x1_ticks:
        xx = sx1(xt)
        out.append(f'<line x1="{xx:.1f}" y1="{py1}" x2="{xx:.1f}" y2="{py1+ph}" stroke="#f3f4f6" stroke-width="1"/>')
        out.append(f'<line x1="{xx:.1f}" y1="{py1+ph}" x2="{xx:.1f}" y2="{py1+ph+5}" stroke="#6b7280" stroke-width="1"/>')
        out.append(f'<text x="{xx:.1f}" y="{py1+ph+18}" text-anchor="middle" class="tick">{xt:g}</text>')

    for xt in x2_ticks:
        xx = sx2(xt)
        out.append(f'<line x1="{xx:.1f}" y1="{py2}" x2="{xx:.1f}" y2="{py2+ph}" stroke="#f3f4f6" stroke-width="1"/>')
        out.append(f'<line x1="{xx:.1f}" y1="{py2+ph}" x2="{xx:.1f}" y2="{py2+ph+5}" stroke="#6b7280" stroke-width="1"/>')
        out.append(f'<text x="{xx:.1f}" y="{py2+ph+18}" text-anchor="middle" class="tick">{xt:.1f}</text>')

    # Subtle vertical dashed line at 1.5 ns in Panel A for p1p5_u60 failure note
    ax_f = sx1(1.5)
    out.append(f'<line x1="{ax_f:.1f}" y1="{py1}" x2="{ax_f:.1f}" y2="{py1+ph}" stroke="#fdba74" stroke-width="1.2" stroke-dasharray="3,3"/>')

    # P1 = 2.4 ns vertical reference line on Panel B
    x_p1 = sx2(2.4)
    out.append(f'<line x1="{x_p1:.1f}" y1="{py2}" x2="{x_p1:.1f}" y2="{py2+ph}" stroke="#111827" stroke-width="1.2" stroke-dasharray="4,3"/>')
    out.append(f'<text x="{x_p1 + 5:.1f}" y="{py2 + 16}" class="note" fill="#111827" font-weight="bold">P1 = 2.40 ns</text>')

    for util in (30, 45, 60):
        pts_a, pts_b = [], []
        for r in sweep_rows:
            if int(r["utilization"]) != util:
                continue
            p = fnum(r["period"])
            area = fnum(r["final_design_area"])
            wns = fnum(r["setup_wns"])
            met = r.get("timing_met", "")
            if p is None or area is None:
                continue
            pts_a.append((p, area, met))
            if wns is not None:
                pts_b.append((p - wns, area, met))

        pts_a.sort(key=lambda t: t[0])
        pts_b.sort(key=lambda t: t[0])
        c = colors[util]

        if len(pts_a) >= 2:
            d = " ".join(f"{sx1(p):.1f},{sy(a, py1):.1f}" for p, a, _ in pts_a)
            out.append(f'<polyline points="{d}" fill="none" stroke="{c}" stroke-width="2.1"/>')
        if len(pts_b) >= 2:
            d = " ".join(f"{sx2(t):.1f},{sy(a, py2):.1f}" for t, a, _ in pts_b)
            out.append(f'<polyline points="{d}" fill="none" stroke="{c}" stroke-width="2.1"/>')

        for p, a, met in pts_a:
            xx, yy = sx1(p), sy(a, py1)
            if met == "YES":
                out.append(f'<circle cx="{xx:.1f}" cy="{yy:.1f}" r="4.6" fill="{c}" stroke="#ffffff" stroke-width="1"/>')
            else:
                out.append(f'<path d="M {xx-5:.1f},{yy-5:.1f} L {xx+5:.1f},{yy+5:.1f} M {xx-5:.1f},{yy+5:.1f} L {xx+5:.1f},{yy-5:.1f}" stroke="{fail_color}" stroke-width="2.2"/>')

        for t, a, met in pts_b:
            xx, yy = sx2(t), sy(a, py2)
            if met == "YES":
                out.append(f'<circle cx="{xx:.1f}" cy="{yy:.1f}" r="4.6" fill="{c}" stroke="#ffffff" stroke-width="1"/>')
            else:
                out.append(f'<path d="M {xx-5:.1f},{yy-5:.1f} L {xx+5:.1f},{yy+5:.1f} M {xx-5:.1f},{yy+5:.1f} L {xx+5:.1f},{yy-5:.1f}" stroke="{fail_color}" stroke-width="2.2"/>')

    # Clean upper-right callout box for p1p5_u60 (zero overlap with plotted lines)
    bx, by, bw, bh = px1 + 178, py1 + 18, 206, 40
    out.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="4" fill="#fff7ed" stroke="#fdba74" stroke-width="1"/>')
    out.append(f'<text x="{bx + 9}" y="{by + 16}" class="note" fill="#9a3412" font-weight="bold">p1p5_u60 (1.5 ns / 60%): FAILED</text>')
    out.append(f'<text x="{bx + 9}" y="{by + 30}" class="note" fill="#9a3412">5_1_grt DPL-0038 (103.2% util, no area)</text>')

    # Held-out point diamond on both panels
    for r in held_rows:
        p = fnum(r["period"])
        a = fnum(r["final_design_area"])
        wns = fnum(r["setup_wns"])
        if p is None or a is None:
            continue
        x1, y1 = sx1(p), sy(a, py1)
        out.append(f'<polygon points="{x1:.1f},{y1-7:.1f} {x1+7:.1f},{y1:.1f} {x1:.1f},{y1+7:.1f} {x1-7:.1f},{y1:.1f}" fill="{held_color}" stroke="#ffffff" stroke-width="1.2"/>')
        out.append(f'<line x1="{x1+6:.1f}" y1="{y1-6:.1f}" x2="{x1+46:.1f}" y2="{y1-46:.1f}" stroke="{held_color}" stroke-width="1"/>')
        out.append(f'<text x="{x1+48:.1f}" y="{y1-48:.1f}" class="note" fill="{held_color}" font-weight="bold">p2p5_u40 ({a:.0f} um^2)</text>')
        if wns is not None:
            t_ach = p - wns
            x2, y2 = sx2(t_ach), sy(a, py2)
            out.append(f'<polygon points="{x2:.1f},{y2-7:.1f} {x2+7:.1f},{y2:.1f} {x2:.1f},{y2+7:.1f} {x2-7:.1f},{y2:.1f}" fill="{held_color}" stroke="#ffffff" stroke-width="1.2"/>')
            out.append(f'<line x1="{x2+6:.1f}" y1="{y2-6:.1f}" x2="{x2+55:.1f}" y2="{y2-48:.1f}" stroke="{held_color}" stroke-width="1"/>')
            out.append(f'<text x="{x2+57:.1f}" y="{y2-50:.1f}" class="note" fill="{held_color}" font-weight="bold">p2p5_u40 ({t_ach:.2f} ns, {a:.0f} um^2)</text>')

    ly = 438
    items = [
        ("line", colors[30], "30% util (sweep)"),
        ("line", colors[45], "45% util (sweep)"),
        ("line", colors[60], "60% util (sweep)"),
        ("diamond", held_color, "40% held-out (p2p5_u40, MET)"),
        ("cross", fail_color, "Setup violation (1.5 ns)"),
    ]
    lx = 120
    for kind, col, label in items:
        if kind == "line":
            out.append(f'<line x1="{lx}" y1="{ly}" x2="{lx+20}" y2="{ly}" stroke="{col}" stroke-width="2.2"/>')
            out.append(f'<circle cx="{lx+10}" cy="{ly}" r="3.8" fill="{col}"/>')
            lx += 26
        elif kind == "diamond":
            out.append(f'<polygon points="{lx+8},{ly-6} {lx+14},{ly} {lx+8},{ly+6} {lx+2},{ly}" fill="{col}"/>')
            lx += 20
        elif kind == "cross":
            out.append(f'<path d="M {lx+3},{ly-5} L {lx+13},{ly+5} M {lx+3},{ly+5} L {lx+13},{ly-5}" stroke="{col}" stroke-width="2.2"/>')
            lx += 20
        out.append(f'<text x="{lx}" y="{ly+4}" class="tick" fill="#1f2937">{escape(label)}</text>')
        lx += len(label) * 6.3 + 28

    out.append('</svg>')
    os.makedirs(os.path.dirname(out_svg), exist_ok=True)
    with open(out_svg, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    print(f"Wrote {out_svg}")


def maybe_write_png(sweep_rows, held_rows, out_png):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except Exception:
        print("matplotlib not installed; skipped optional PNG (SVG generated cleanly)")
        return

    colors = {30: "#1f77b4", 45: "#2ca02c", 60: "#ff7f0e"}
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.8), sharey=True)
    fig.suptitle("Project I-1 UART (sky130hd): Standard-Cell Area vs. Clock Period", fontweight="bold")
    synth_area = fnum((sweep_rows + held_rows)[0].get("synth_cell_area"))
    for ax in (ax1, ax2):
        ax.grid(True, color="#e5e7eb", linewidth=0.8)
        ax.set_ylim(4400, 7600)
        if synth_area is not None:
            ax.axhline(synth_area, color="#6b7280", linestyle="--", linewidth=1.0, label=f"Synth area ({synth_area:.0f} um^2)")
    for util in (30, 45, 60):
        rows = sorted(
            [r for r in sweep_rows if int(r["utilization"]) == util and fnum(r["final_design_area"]) is not None],
            key=lambda r: float(r["period"]),
        )
        ax1.plot([float(r["period"]) for r in rows], [float(r["final_design_area"]) for r in rows], color=colors[util], linewidth=2, label=f"{util}% util")
        ax2.plot([float(r["period"]) - float(r["setup_wns"]) for r in rows if fnum(r["setup_wns"]) is not None],
                 [float(r["final_design_area"]) for r in rows if fnum(r["setup_wns"]) is not None], color=colors[util], linewidth=2)
    ax1.set_xscale("log")
    ax1.set_xlabel("Target Clock Period (ns, log scale)")
    ax1.set_ylabel("Final Stdcell Area (um^2)")
    ax2.set_xlabel("Achievable Clock Period = T - WNS (ns)")
    fig.tight_layout()
    fig.savefig(out_png, dpi=200)
    plt.close(fig)
    print(f"Wrote {out_png}")


def main():
    sweep_csv = sys.argv[1] if len(sys.argv) > 1 else "results/sweep_results.csv"
    held_csv = sys.argv[2] if len(sys.argv) > 2 else "results/held_out_results.csv"
    out_svg = sys.argv[3] if len(sys.argv) > 3 else "results/area_vs_period.svg"
    out_png = sys.argv[4] if len(sys.argv) > 4 else "results/area_vs_period.png"
    sweep_rows = read_rows(sweep_csv)
    held_rows = read_rows(held_csv)
    if not sweep_rows:
        raise SystemExit(f"No rows found in {sweep_csv}")
    write_svg(sweep_rows, held_rows, out_svg)
    maybe_write_png(sweep_rows, held_rows, out_png)


if __name__ == "__main__":
    main()
