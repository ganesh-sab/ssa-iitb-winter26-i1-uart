# Critical-Path Timing Excerpts Summary - Project I-1

Each excerpt file below is extracted directly from `reports/6_finish.rpt` (`Path Type: max`, worst setup path).

| Category | Run | Setup WNS (ns) | Module | Startpoint | Endpoint | Excerpt File |
| :--- | :--- | ---: | :--- | :--- | :--- | :--- |
| Tightest passing (overall, held-out) | `p2p5_u40` | `0.162746` | `uart_tx` | `uart_tx_inst.bit_cnt[0]$_SDFFE_PP0P_` | `uart_tx_inst.prescale_reg[13]$_SDFFE_PP0P_` | `results/excerpts/p2p5_u40_critical_path.txt` |
| Tightest passing (main 12-run sweep, 30%) | `p3p0_u30` | `0.537012` | `uart_tx` | `uart_tx_inst.bit_cnt[0]$_SDFFE_PP0P_` | `uart_tx_inst.prescale_reg[13]$_SDFFE_PP0P_` | `results/excerpts/p3p0_u30_critical_path.txt` |
| Tightest passing (main 12-run sweep, 45%) | `p3p0_u45` | `0.580199` | `uart_rx` | `uart_rx_inst.prescale_reg[9]$_SDFFE_PP0P_` | `uart_rx_inst.data_reg[3]$_SDFFCE_PP0P_` | `results/excerpts/p3p0_u45_critical_path.txt` |
| Tightest passing (main 12-run sweep, 60%) | `p3p0_u60` | `0.542772` | `uart_rx` | `uart_rx_inst.prescale_reg[9]$_SDFFE_PP0P_` | `uart_rx_inst.data_reg[3]$_SDFFCE_PP0P_` | `results/excerpts/p3p0_u60_critical_path.txt` |
| First failing (setup violation, 30%) | `p1p5_u30` | `-0.60872` | `uart_rx` | `uart_rx_inst.prescale_reg[9]$_SDFFE_PP0P_` | `uart_rx_inst.prescale_reg[15]$_SDFFE_PP0P_` | `results/excerpts/p1p5_u30_critical_path.txt` |
| First failing (setup violation, 45%) | `p1p5_u45` | `-0.611876` | `uart_rx` | `uart_rx_inst.prescale_reg[9]$_SDFFE_PP0P_` | `uart_rx_inst.prescale_reg[17]$_SDFFE_PP0P_` | `results/excerpts/p1p5_u45_critical_path.txt` |

## Exact Report Lines (Startpoint, Endpoint, Launch/Capture Pins, Slack)

### `p2p5_u40` (Tightest passing (overall, held-out))
```text
Startpoint: uart_tx_inst.bit_cnt[0]$_SDFFE_PP0P_
Endpoint: uart_tx_inst.prescale_reg[13]$_SDFFE_PP0P_
Launch pin line : 3    0.01    0.11    0.35    0.69 ^ uart_tx_inst.bit_cnt[0]$_SDFFE_PP0P_/Q (sky130_fd_sc_hd__dfxtp_1)
Capture pin line: 0.32    0.00    2.56 ^ uart_tx_inst.prescale_reg[13]$_SDFFE_PP0P_/D (sky130_fd_sc_hd__dfxtp_1)
0.16   slack (MET)
```

### `p3p0_u30` (Tightest passing (main 12-run sweep, 30%))
```text
Startpoint: uart_tx_inst.bit_cnt[0]$_SDFFE_PP0P_
Endpoint: uart_tx_inst.prescale_reg[13]$_SDFFE_PP0P_
Launch pin line : 3    0.01    0.11    0.35    0.69 ^ uart_tx_inst.bit_cnt[0]$_SDFFE_PP0P_/Q (sky130_fd_sc_hd__dfxtp_1)
Capture pin line: 0.33    0.00    2.68 ^ uart_tx_inst.prescale_reg[13]$_SDFFE_PP0P_/D (sky130_fd_sc_hd__dfxtp_1)
0.54   slack (MET)
```

### `p3p0_u45` (Tightest passing (main 12-run sweep, 45%))
```text
Startpoint: uart_rx_inst.prescale_reg[9]$_SDFFE_PP0P_
Endpoint: uart_rx_inst.data_reg[3]$_SDFFCE_PP0P_
Launch pin line : 5    0.02    0.09    0.36    0.71 v uart_rx_inst.prescale_reg[9]$_SDFFE_PP0P_/Q (sky130_fd_sc_hd__dfxtp_1)
Capture pin line: 0.11    0.00    2.49 ^ uart_rx_inst.data_reg[3]$_SDFFCE_PP0P_/DE (sky130_fd_sc_hd__edfxtp_1)
0.58   slack (MET)
```

### `p3p0_u60` (Tightest passing (main 12-run sweep, 60%))
```text
Startpoint: uart_rx_inst.prescale_reg[9]$_SDFFE_PP0P_
Endpoint: uart_rx_inst.data_reg[3]$_SDFFCE_PP0P_
Launch pin line : 5    0.02    0.09    0.36    0.70 v uart_rx_inst.prescale_reg[9]$_SDFFE_PP0P_/Q (sky130_fd_sc_hd__dfxtp_1)
Capture pin line: 0.11    0.00    2.53 ^ uart_rx_inst.data_reg[3]$_SDFFCE_PP0P_/DE (sky130_fd_sc_hd__edfxtp_1)
0.54   slack (MET)
```

### `p1p5_u30` (First failing (setup violation, 30%))
```text
Startpoint: uart_rx_inst.prescale_reg[9]$_SDFFE_PP0P_
Endpoint: uart_rx_inst.prescale_reg[15]$_SDFFE_PP0P_
Launch pin line : 2    0.01    0.04    0.31    0.64 v uart_rx_inst.prescale_reg[9]$_SDFFE_PP0P_/Q (sky130_fd_sc_hd__dfxtp_1)
Capture pin line: 0.04    0.00    2.34 v uart_rx_inst.prescale_reg[15]$_SDFFE_PP0P_/D (sky130_fd_sc_hd__dfxtp_1)
-0.61   slack (VIOLATED)
```

### `p1p5_u45` (First failing (setup violation, 45%))
```text
Startpoint: uart_rx_inst.prescale_reg[9]$_SDFFE_PP0P_
Endpoint: uart_rx_inst.prescale_reg[17]$_SDFFE_PP0P_
Launch pin line : 2    0.01    0.05    0.33    0.69 v uart_rx_inst.prescale_reg[9]$_SDFFE_PP0P_/Q (sky130_fd_sc_hd__dfxtp_1)
Capture pin line: 0.09    0.00    2.41 ^ uart_rx_inst.prescale_reg[17]$_SDFFE_PP0P_/D (sky130_fd_sc_hd__dfxtp_1)
-0.61   slack (VIOLATED)
```

### `p1p5_u60` (Flow failure at 1.5 ns / 60% util)
- **Excerpt file:** `results/excerpts/p1p5_u60_error.txt`
```text
[INFO DPL-0009] Utilization: 103.2%
[ERROR DPL-0038] Utilization greater than 100%, impossible to legalize
DPL-0038
make[1]: *** [Makefile:665: do-5_1_grt] Error 1
make: *** [Makefile:665: results/sky130hd/uart/p1p5_u60/5_1_grt.odb] Error 2
```
