# Makefile for cocotb + Icarus Verilog
# Run with: make

TOPLEVEL_LANG = verilog

# Verilog source files
VERILOG_SOURCES = $(PWD)/../rtl/lfsr_core.v \
                  $(PWD)/../rtl/axil_regs.v \
                  $(PWD)/../rtl/top_module.v

# Top-level module in Verilog
TOPLEVEL = top_module

# Python test module (without .py)
MODULE = test_lfsr

# Simulator
SIM ?= icarus

# Dump waveforms (optional)
EXTRA_ARGS += -DDUMP_VCD

include $(shell cocotb-config --makefiles)/Makefile.sim
