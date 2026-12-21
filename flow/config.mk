# SPDX-License-Identifier: Apache-2.0
export DESIGN_NICKNAME = uart
export DESIGN_NAME     = uart
export PLATFORM        = sky130hd

export VERILOG_FILES = $(DESIGN_HOME)/src/uart/uart.v \
                       $(DESIGN_HOME)/src/uart/uart_tx.v \
                       $(DESIGN_HOME)/src/uart/uart_rx.v

export SDC_FILE = $(DESIGN_HOME)/$(PLATFORM)/uart/constraint.sdc

export CORE_UTILIZATION  ?= 45
export CORE_ASPECT_RATIO ?= 1
export CORE_MARGIN       ?= 2
