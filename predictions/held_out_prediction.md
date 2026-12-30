# Held-Out Point Prediction (Week 3) - Project I-1

- **Date:** 2026-12-30
- **Held-out point (5th clock period, 4th core utilization):** `2.5 ns` (`400 MHz`) at `40%` core utilization
- **Status when committed:** **NOT RUN YET** (committed strictly before running `p2p5_u40`)
- **Pinned image to be used:** `openroad/orfs@sha256:b63465c9acd8788a76018f786f98fe8c1d1c60ad4dc5d0d12f761b9bd10d0989`
- **Constraints:** Same `flow/config.mk` and `flow/constraint.sdc` (`0.2 * T = 0.50 ns` input/output delay at `2.5 ns`).
- **Relationship to Week 2 predictions:** `predictions/predictions.md` (commit `27ef978`, 2026-12-21 14:52 +0530) is left unmodified.

## Predictions for `p2p5_u40` (2.5 ns, 40%)
- **Flow completed & timing met:** `YES` / `YES` (`TIMING_MET`, `drc_count = 0`).
  - *Reasoning:* At `3.0 ns`, all three utilizations met timing with reg-to-reg setup WNS between `+0.537 ns` (`30%`) and `+0.580 ns` (`45%`), giving an un-pushed critical-path delay of ~`2.42-2.46 ns`. At `1.5 ns`, OpenROAD resizer/buffering pushed the effective period down to ~`2.11 ns` (`1.5 + 0.612 ns` at `45%`). A `2.5 ns` target sits comfortably above both limits.
- **Setup WNS:** `+0.02 ns` to `+0.20 ns` (likely around `+0.04 ns` to `+0.12 ns`, because OpenROAD stops setup repair once slack is non-negative).
- **Hold WNS & hold buffers:** Hold WNS `+0.35 ns` to `+0.46 ns`; `0` dedicated hold buffers (`hold_buffer_cts = 0`, `hold_buffer_grt = 0`), matching all 12 Week 2 runs.
- **Core area & die area:** Core area ~`11,000-11,450 um^2` (scaling between `15,033 um^2` at `30%` and `9,819 um^2` at `45%`, with `core_area * util ~= 4,420-4,510 um^2`); die area ~`12,200-12,700 um^2`.
- **Final standard-cell design area & utilization:** ~`5,150-5,600 um^2` (interpolating `3.0 ns` at `30%` = `5,283 um^2` and `45%` = `5,124 um^2`, plus modest gate upsizing/buffering for `2.5 ns`), yielding ~`46%-51%` final standard-cell utilization.
- **Buffering:** `0-3` setup buffers (CTS + GRT combined) and ~`58-90` `timing_repair_buffers` (much lower than the `180-182` seen at `1.5 ns`).
- **Worst setup path module:** `uart_rx` (with `uart_tx` as a close contender) on the 19-bit `prescale_reg` / `bit_cnt` datapath.
- **Note on P1 (`2.4 ns`) comparison:** Week 2 `P1 = 2.4 ns` matches the `3.0 ns` un-pushed path delay (`~2.42 ns`, `<1%` error), whereas aggressive optimization at `1.5 ns` achieves `~2.11 ns` (~`13.7%` difference from `2.4 ns`). The Week 3 scorecard will report both explicitly.
