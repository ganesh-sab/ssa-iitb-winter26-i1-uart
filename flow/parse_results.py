# SPDX-License-Identifier: Apache-2.0
import csv
import glob
import json
import os
import re
import sys

def load_metrics(logs_dir):
    metrics = {}
    for path in sorted(glob.glob(os.path.join(logs_dir, "*.json"))):
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                data = json.load(f)
            if isinstance(data, dict):
                metrics.update(data)
        except Exception:
            pass
    return metrics

def pick(metrics, keys):
    for k in keys:
        if k in metrics and metrics[k] is not None:
            return metrics[k]
    return ""

def to_float(val):
    try:
        return float(val) if val != "" else None
    except (TypeError, ValueError):
        return None

def read_text(path):
    if not os.path.isfile(path):
        return ""
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()

def first_match(text, pattern):
    m = re.search(pattern, text, re.MULTILINE)
    return m.group(1).strip() if m else ""

def extract_fail_reason(run_dir, fallback):
    text = read_text(os.path.join(run_dir, "make.log"))
    stages = re.findall(r"\[Makefile:\d+:\s*(do-[0-9a-zA-Z_]+)\]", text)
    stage = stages[-1].replace("do-", "", 1) if stages else ""
    errs = re.findall(r"\[ERROR[^\r\n]*", text)
    if errs:
        msg = errs[-1].strip()
        return f"{stage}: {msg}" if stage else msg
    return fallback

def extract_worst_setup_path(run_dir):
    candidates = [
        os.path.join(run_dir, "reports", "6_finish.rpt"),
        os.path.join(run_dir, "logs", "6_report.log"),
        os.path.join(run_dir, "make.log"),
    ]
    for path in candidates:
        text = read_text(path)
        blocks = re.split(r"(?=Startpoint:)", text)
        chosen = ""
        for b in blocks:
            if b.startswith("Startpoint:") and re.search(r"Path Type:\s*max", b):
                chosen = b
                break
        if not chosen:
            for b in blocks:
                if b.startswith("Startpoint:"):
                    chosen = b
                    break
        if chosen:
            end_m = re.search(r"^\s*-?\d+\.\d+\s+slack\s*\([^)]+\).*$", chosen, re.MULTILINE)
            excerpt = chosen[:end_m.end()] if end_m else chosen[:4000]
            with open(os.path.join(run_dir, "critical_path.txt"), "w", encoding="utf-8") as out:
                out.write(excerpt + "\n")
            start = first_match(excerpt, r"Startpoint:\s*(\S+)")
            end = first_match(excerpt, r"Endpoint:\s*(\S+)")
            s_low = (start + " " + end).lower()
            if "uart_tx" in s_low or "tx_inst" in s_low:
                mod = "uart_tx"
            elif "uart_rx" in s_low or "rx_inst" in s_low:
                mod = "uart_rx"
            else:
                mod = "check_excerpt"
            return start, end, mod
    return "", "", ""

def main():
    meta_csv, out_root, out_csv = sys.argv[1], sys.argv[2], sys.argv[3]
    fieldnames = [
        "run_id", "period", "utilization",
        "flow_completed", "timing_met", "status",
        "synth_cell_count", "synth_cell_area",
        "final_cell_count", "final_design_area", "core_area", "die_area", "final_utilization",
        "setup_wns", "setup_tns", "fmax_mhz", "hold_wns", "clock_skew_setup",
        "setup_buffer_cts", "setup_buffer_grt", "hold_buffer_cts", "hold_buffer_grt", "timing_repair_buffers",
        "total_power", "total_wirelength", "drc_count",
        "wall_clock_sec",
        "worst_setup_start", "worst_setup_end", "worst_setup_module",
    ]
    rows = []
    with open(meta_csv, "r", encoding="utf-8") as f:
        for meta in csv.DictReader(f):
            run_id = meta["run_id"]
            run_dir = os.path.join(out_root, run_id)
            metrics = load_metrics(os.path.join(run_dir, "logs"))
            rc = int(meta["exit_code"])

            setup_wns_raw = pick(metrics, ["finish__timing__setup__ws"])
            hold_wns_raw = pick(metrics, ["finish__timing__hold__ws"])
            setup_wns_f = to_float(setup_wns_raw)
            hold_wns_f = to_float(hold_wns_raw)

            if rc != 0:
                flow_completed = "NO"
                timing_met = "NO"
                status = "FAILED: " + extract_fail_reason(run_dir, meta.get("fail_reason", ""))
            else:
                flow_completed = "YES"
                if setup_wns_f is not None and hold_wns_f is not None:
                    if setup_wns_f >= 0.0 and hold_wns_f >= 0.0:
                        timing_met = "YES"
                        status = "TIMING_MET"
                    elif setup_wns_f < 0.0 and hold_wns_f < 0.0:
                        timing_met = "NO"
                        status = "SETUP_AND_HOLD_VIOLATION"
                    elif setup_wns_f < 0.0:
                        timing_met = "NO"
                        status = "SETUP_VIOLATION"
                    else:
                        timing_met = "NO"
                        status = "HOLD_VIOLATION"
                else:
                    timing_met = "UNKNOWN"
                    status = "FLOW_COMPLETED_NO_TIMING"

            fmax_raw = pick(metrics, ["finish__timing__fmax__clock:clk", "finish__timing__fmax"])
            fmax_mhz = f"{float(fmax_raw) / 1e6:.2f}" if fmax_raw != "" else ""

            drc_val = pick(metrics, ["detailedroute__route__drc_errors"])
            drc_rpt_path = os.path.join(run_dir, "reports", "5_route_drc.rpt")
            if drc_val == "" and os.path.isfile(drc_rpt_path):
                drc_txt = read_text(drc_rpt_path)
                drc_val = str(len(re.findall(r"violation type:", drc_txt, re.IGNORECASE)))

            start, end, mod = extract_worst_setup_path(run_dir)
            rows.append({
                "run_id": run_id,
                "period": meta["period"],
                "utilization": meta["utilization"],
                "flow_completed": flow_completed,
                "timing_met": timing_met,
                "status": status,
                "synth_cell_count": pick(metrics, ["synth__design__instance__count__stdcell"]),
                "synth_cell_area": pick(metrics, ["synth__design__instance__area__stdcell"]),
                "final_cell_count": pick(metrics, ["finish__design__instance__count__stdcell"]),
                "final_design_area": pick(metrics, ["finish__design__instance__area__stdcell"]),
                "core_area": pick(metrics, ["finish__design__core__area"]),
                "die_area": pick(metrics, ["finish__design__die__area"]),
                "final_utilization": pick(metrics, ["finish__design__instance__utilization__stdcell"]),
                "setup_wns": setup_wns_raw,
                "setup_tns": pick(metrics, ["finish__timing__setup__tns"]),
                "fmax_mhz": fmax_mhz,
                "hold_wns": hold_wns_raw,
                "clock_skew_setup": pick(metrics, ["finish__clock__skew__setup"]),
                "setup_buffer_cts": pick(metrics, ["cts__design__instance__count__setup_buffer"]),
                "setup_buffer_grt": pick(metrics, ["globalroute__design__instance__count__setup_buffer"]),
                "hold_buffer_cts": pick(metrics, ["cts__design__instance__count__hold_buffer"]),
                "hold_buffer_grt": pick(metrics, ["globalroute__design__instance__count__hold_buffer"]),
                "timing_repair_buffers": pick(metrics, ["finish__design__instance__count__class:timing_repair_buffer"]),
                "total_power": pick(metrics, ["finish__power__total"]),
                "total_wirelength": pick(metrics, ["detailedroute__route__wirelength"]),
                "drc_count": drc_val,
                "wall_clock_sec": meta["wall_clock_sec"],
                "worst_setup_start": start,
                "worst_setup_end": end,
                "worst_setup_module": mod,
            })

    os.makedirs(os.path.dirname(out_csv), exist_ok=True)
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

if __name__ == "__main__":
    main()
