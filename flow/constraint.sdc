# SPDX-License-Identifier: Apache-2.0
current_design uart

set clk_name      clk
set clk_port_name clk
set clk_period    20.0
set clk_io_pct    0.2

set clk_port [get_ports \]

create_clock -name \ -period \ \

set non_clock_inputs [lsearch -inline -all -not -exact [all_inputs] \]

set_input_delay  [expr \ * \] -clock \ \
set_output_delay [expr \ * \] -clock \ [all_outputs]
