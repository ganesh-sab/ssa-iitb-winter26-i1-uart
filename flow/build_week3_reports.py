# SPDX-License-Identifier: Apache-2.0
import csv
import json
import os
import re


def load_csv(path):
    with open(path, "r", encoding="utf-8") as f:
        return {r["run_id"]: r for r in csv.DictReader(f)}


def parse_excerpt(path):
    if not os.path.isfile(path):
        return {}
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        lines = f.read().splitlines()
    start = next((l.strip() for l in lines if l.strip().startswith("Startpoint:")), "")
    end = next((l.strip() for l in lines if l.strip().startswith("Endpoint:")), "")
    slack = next((l.strip() for l in lines if "slack (" in l), "")
    sp = start.split(":", 1)[1].split()[0] if ":" in start else ""
    ep = end.split(":", 1)[1].split()[0] if ":" in end else ""
    launch_pin = ""
    capture_pin = ""
    for l in lines:
        s = l.strip()
        if "data arrival time" in s:
            break
        if re.search(r"\s[\^v]\s+", l):
            if sp and (sp + "/" in s or sp + " " in s) and "/CLK" not in s and not launch_pin:
                launch_pin = s
            if ep and (ep + "/" in s or ep + " " in s):
                capture_pin = s
    return {"start": start, "end": end, "slack": slack, "launch_pin": launch_pin, "capture_pin": capture_pin}

def main():
    sweep = load_csv("results/sweep_results.csv")
    held = load_csv("results/held_out_results.csv")
    all_runs = dict(sweep)
    all_runs.update(held)

    p1_pred_t = 2.4
    p1_pred_f = 1000.0 / p1_pred_t

    def stats(rid):
        r = all_runs[rid]
        p = float(r["period"])
        wns = float(r["setup_wns"])
        t_ach = p - wns
        fmax = float(r["fmax_mhz"])
        err_t = (p1_pred_t - t_ach) / t_ach * 100.0
        err_f = (p1_pred_f - fmax) / fmax * 100.0
        return t_ach, fmax, err_t, err_f

    def pct(a, b):
        va = float(all_runs[a]["final_design_area"])
        vb = float(all_runs[b]["final_design_area"])
        return (va - vb) / vb * 100.0

    t_ho, f_ho, et_ho, ef_ho = stats("p2p5_u40")
    t_30, f_30, et_30, ef_30 = stats("p3p0_u45")
    t_15, f_15, et_15, ef_15 = stats("p1p5_u45")

    drc_json_path = "results/held_out/p2p5_u40/logs/5_2_route.json"
    drc_lines = ""
    if os.path.isfile(drc_json_path):
        with open(drc_json_path, "r", encoding="utf-8") as f:
            dj = json.load(f)
        drc_lines = ", ".join(f"{k}={dj[k]}" for k in sorted(dj) if "drc_errors" in k)

    sc = [
        "# Prediction Scorecard (Week 3) - Project I-1",
        "",
        "- **Pre-sweep prediction commit (`P1-P4`):** `predictions/predictions.md` (`27ef978`, `2026-12-21 14:52:10 +0530`)",
        "- **Held-out prediction commit (`p2p5_u40`):** `predictions/held_out_prediction.md` (`39badcf`, `2026-12-30 15:12:10 +0530`)",
        "- **Week 2 12-run sweep commit:** `c4ec5de` (`2026-12-21 15:33:57 +0530`)",
        "- **Held-out execution (`p2p5_u40`, 2.5 ns / 40%):** Run on pinned digest after `a9bccfc` (`2026-12-30 15:19:06 +0530`); saved in `results/held_out_results.csv`",
        "",
        "## 1. Pre-Sweep Predictions (`P1-P4`) vs. Measured Results",
        "",
        "| Prediction | What Was Predicted | Measured Evidence (CSV / Reports) | Verdict |",
        "| :--- | :--- | :--- | :--- |",
        f"| **P1** (min passing period at 45% util; 10% target) | `2.4 ns` (`{p1_pred_f:.2f} MHz`) | Held-out `p2p5_u40` (`2.5 ns / 40%`, `TIMING_MET`, `DRC=0`): `setup_wns=+0.162746 ns` -> `T_ach={t_ho:.3f} ns`, `fmax={f_ho:.2f} MHz` (**{et_ho:+.2f}%** period / **{ef_ho:+.2f}%** Fmax error). Sweep `p3p0_u45`: `setup_wns=+0.580199 ns` -> `T_ach={t_30:.3f} ns`, `fmax={f_30:.2f} MHz` (**{et_30:+.2f}%** / **{ef_30:+.2f}%**). Failing `p1p5_u45` (heavily buffered, `180` repair bufs): `setup_wns=-0.611876 ns` -> `T_ach={t_15:.3f} ns`, `fmax={f_15:.2f} MHz` (**{et_15:+.2f}%** / **{ef_15:+.2f}%**). | **RIGHT (within 10% on passing/held-out points)**; note caveat below on `p1p5_u45` aggressive repair |",
        f"| **P2a** (stdcell area vs. clock period) | Nearly flat `20->6 ns` (`0%` to `+2%`), modest growth `+5%` to `+20%` at `3.0` and `1.5 ns` | `20->6 ns`: `{pct('p6p0_u30','p20p0_u30'):+.2f}%` (30%), `{pct('p6p0_u45','p20p0_u45'):+.2f}%` (45%), `{pct('p6p0_u60','p20p0_u60'):+.2f}%` (60%). `20->3.0 ns`: `{pct('p3p0_u30','p20p0_u30'):+.2f}%` (30%), `{pct('p3p0_u45','p20p0_u45'):+.2f}%` (45%), `{pct('p3p0_u60','p20p0_u60'):+.2f}%` (60%). `20->1.5 ns`: **`{pct('p1p5_u30','p20p0_u30'):+.2f}%`** (`7213.17 um^2`, 30%), **`{pct('p1p5_u45','p20p0_u45'):+.2f}%`** (`7061.77 um^2`, 45%), and `p1p5_u60` failed `DPL-0038` (`103.2%` util). | **PARTIALLY RIGHT** (direction and `20->6 ns` flat range right; **`1.5 ns` surge underestimated by ~2x**) |",
        f"| **P2b** (area vs. core utilization) | Mainly scales core/die area (`~15,200`, `~9,800`, `~7,600 um^2`); stdcell area changes `+/-2-5%` | `synth_cell_area=4561.88 um^2` across all runs. Measured `core_area`: `15033.2` (30%), `10983` (40% held-out), `9819.42` (45%), `7291.99` (60%). Final stdcell change `30%->60%`: `{pct('p20p0_u60','p20p0_u30'):+.2f}%` (`20 ns`), `{pct('p6p0_u60','p6p0_u30'):+.2f}%` (`6 ns`), `{pct('p3p0_u60','p3p0_u30'):+.2f}%` (`3 ns`). | **RIGHT** |",
        "| **P3** (worst setup path owner at tightest period) | `uart_tx` (noting `uart_rx` as close contender); 19-bit `prescale_reg` carry-chain logic | First failing runs (`1.5 ns`): `p1p5_u30` = **`uart_rx`** (`prescale_reg[9]` -> `prescale_reg[15]`, `-0.60872 ns`); `p1p5_u45` = **`uart_rx`** (`prescale_reg[9]` -> `prescale_reg[17]`, `-0.611876 ns`). Tightest passing held-out `p2p5_u40` = **`uart_tx`** (`bit_cnt[0]` -> `prescale_reg[13]`, `+0.162746 ns`). | **WRONG on module owner at 1.5 ns (`uart_rx`, not `uart_tx`)**; **RIGHT on logic type (`prescale_reg` carry chain)** |",
        "| **P4** (hold fixing at tightest period) | `No` (`0` dedicated hold buffers) | All 12 completed runs (including `p1p5_u30`, `p1p5_u45`, `p2p5_u40`) report `hold_buffer_cts=0`, `hold_buffer_grt=0`, and positive `hold_wns` (`+0.115739 ns` worst at `p1p5_u45`, `+0.351369 ns` at `p2p5_u40`). Note: `timing_repair_buffers` rose to `180-182` at `1.5 ns` for setup/slew/cap, separate from hold fixing. | **RIGHT** |",
        "",
        "### Important Nuances on `P1`",
        "- The `P1` derivation (`2.4 ns`) assumed baseline-like light resizing and used `0.2 * T` scaling on the baseline I/O-to-register path (`prescale[0] -> prescale_reg[13]`). At `3.0 ns`, `2.5 ns`, and `1.5 ns`, the critical path moved to **internal reg-to-reg** paths.",
        "- No sweep point was placed strictly between `2.5 ns` and `1.5 ns`, so `T_ach` values above come from OpenSTA slack (`T - setup_wns`). Under light repair (`p3p0_u45`, `p2p5_u40`), error is `< 2.7%` (meets the `10%` target). Under aggressive setup repair at `1.5 ns`, OpenROAD cut `T_ach` to `2.112 ns` (`473.51 MHz`, `+12-14%` away from `P1`) at the cost of `+42.2%` cell area and `180` timing-repair buffers.",
        "",
        "## 2. Held-Out Point (`p2p5_u40`, 2.5 ns / 40%) Specific Predictions",
        "",
        "| Metric | Predicted (`predictions/held_out_prediction.md`) | Measured (`results/held_out_results.csv`) | Verdict |",
        "| :--- | :--- | :--- | :--- |",
        "| Flow & Timing / DRC | `YES / YES` (`TIMING_MET`), `drc_count=0` | `YES / YES` (`TIMING_MET`), `drc_count=0` | **RIGHT** |",
        "| Setup WNS | `+0.02 ns` to `+0.20 ns` | `+0.162746 ns` (`setup_tns=0`, `427.85 MHz`) | **RIGHT** |",
        "| Hold WNS & Hold Buffers | `+0.35 ns` to `+0.46 ns`, `0` hold buffers | `+0.351369 ns`, `hold_buffer_cts=0`, `hold_buffer_grt=0` | **RIGHT** |",
        "| Core Area / Die Area | `11,000-11,450 um^2` / `12,200-12,700 um^2` | `10,983 um^2` (`-0.15%` below lower bound) / `12,274.4 um^2` | **PARTIALLY RIGHT (core 17 um^2 low; die exact)** |",
        "| Final Stdcell Area / Util | `5,150-5,600 um^2` / `46%-51%` | `5,325.11 um^2` / `48.48%` | **RIGHT** |",
        "| Buffering | `0-3` setup bufs, `58-90` repair bufs | `0` setup bufs, `72` `timing_repair_buffers` | **RIGHT** |",
        "| Worst Setup Path Module | `uart_rx` (`uart_tx` close contender) | `uart_tx` (`bit_cnt[0]` -> `prescale_reg[13]`) | **WRONG (module flip)** |",
        "",
        "## 3. DRC & Timing Closure Check on Reported Point (`p2p5_u40`)",
        "- **Setup WNS:** `+0.162746 ns >= 0` (`setup_tns = 0`, `results/held_out_results.csv`, `6_finish.rpt`)",
        "- **Hold WNS:** `+0.351369 ns >= 0` (`results/held_out_results.csv`, `6_report.json`)",
        f"- **DRC errors:** `0` (`5_route_drc.rpt` is empty; `5_2_route.json`: `{drc_lines}`)",
        "- **External delay check:** `0.50    0.50 ^ input external delay` (`= 0.2 * 2.5 ns`, verified in `results/held_out/p2p5_u40/reports/6_finish.rpt`)",
    ]

    with open("results/scorecard.md", "w", encoding="utf-8") as f:
        f.write("\n".join(sc) + "\n")

    cp_rows = [
        ("Tightest passing (overall, held-out)", "p2p5_u40", "results/excerpts/p2p5_u40_critical_path.txt"),
        ("Tightest passing (main 12-run sweep, 30%)", "p3p0_u30", "results/excerpts/p3p0_u30_critical_path.txt"),
        ("Tightest passing (main 12-run sweep, 45%)", "p3p0_u45", "results/excerpts/p3p0_u45_critical_path.txt"),
        ("Tightest passing (main 12-run sweep, 60%)", "p3p0_u60", "results/excerpts/p3p0_u60_critical_path.txt"),
        ("First failing (setup violation, 30%)", "p1p5_u30", "results/excerpts/p1p5_u30_critical_path.txt"),
        ("First failing (setup violation, 45%)", "p1p5_u45", "results/excerpts/p1p5_u45_critical_path.txt"),
    ]

    cps = [
        "# Critical-Path Timing Excerpts Summary - Project I-1",
        "",
        "Each excerpt file below is extracted directly from `reports/6_finish.rpt` (`Path Type: max`, worst setup path).",
        "",
        "| Category | Run | Setup WNS (ns) | Module | Startpoint | Endpoint | Excerpt File |",
        "| :--- | :--- | ---: | :--- | :--- | :--- | :--- |",
    ]
    details = ["", "## Exact Report Lines (Startpoint, Endpoint, Launch/Capture Pins, Slack)", ""]
    for label, rid, path in cp_rows:
        r = all_runs[rid]
        info = parse_excerpt(path)
        cps.append(
            f"| {label} | `{rid}` | `{r['setup_wns']}` | `{r['worst_setup_module']}` | `{r['worst_setup_start']}` | `{r['worst_setup_end']}` | `{path}` |"
        )
        details += [
            f"### `{rid}` ({label})",
            "```text",
            info.get("start", ""),
            info.get("end", ""),
            f"Launch pin line : {info.get('launch_pin', '')}",
            f"Capture pin line: {info.get('capture_pin', '')}",
            info.get("slack", ""),
            "```",
            "",
        ]

    err_lines = []
    if os.path.isfile("results/excerpts/p1p5_u60_error.txt"):
        with open("results/excerpts/p1p5_u60_error.txt", "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                if any(k in line for k in ("DPL-0009", "DPL-0038", "Error 1", "Error 2")):
                    err_lines.append(line.strip())

    details += [
        "### `p1p5_u60` (Flow failure at 1.5 ns / 60% util)",
        "- **Excerpt file:** `results/excerpts/p1p5_u60_error.txt`",
        "```text",
        "\n".join(err_lines),
        "```",
    ]

    with open("results/critical_paths_summary.md", "w", encoding="utf-8") as f:
        f.write("\n".join(cps + details) + "\n")

    print("Wrote results/scorecard.md and results/critical_paths_summary.md")


if __name__ == "__main__":
    main()
