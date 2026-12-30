# Pinned Tool Versions & Environment

This file records the exact container image digest and tool versions used for Project I-1 (replaces the unpinned `openroad/orfs:latest` tag).

- **Container image (pinned digest):** `openroad/orfs@sha256:b63465c9acd8788a76018f786f98fe8c1d1c60ad4dc5d0d12f761b9bd10d0989`
- **Docker Image ID:** `sha256:b63465c9acd8788a76018f786f98fe8c1d1c60ad4dc5d0d12f761b9bd10d0989`
- **PDK / Platform:** `sky130hd` (bundled inside the pinned `openroad/orfs` image)
- **OpenROAD:** `26Q4-3723-ge545fa7c8a`
- **Yosys:** `0.68`
- **Python (container):** `3.14.4`
- **Icarus Verilog (host, RTL regression):** `Icarus Verilog 12.0 (stable) (WSL2 Ubuntu)`
- **Host OS / Fallback note:** Windows x64 with Docker Desktop (OpenROAD-flow-scripts fallback documented in `README.md` because Crucible `openroad` is unavailable on windows-x64 and the WSL2 Crucible installer hit `IGNY-UI-003`).
