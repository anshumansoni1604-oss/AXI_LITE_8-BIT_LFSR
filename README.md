# AXI-Lite 8-bit LFSR(Linear Feedback Shift Register)
<img width="1693" height="929" alt="blk_dgm" src="https://github.com/user-attachments/assets/87d0eae0-96de-4d9a-9db1-545b6d8df807" />

## 📌 Overview

This repository is about an 8-bit Linear Feedback Shift Register (LFSR) IP core with an AXI-Lite slave interface . It also allows a host processor to dynamically configure the LFSR's seed , tap polynomial and execution state via memory-mapped register.

The code files include the synthesizable RTL , a Verilog testbench for simulation and a Python based terminal visualizer to analyze the generated pseudo-random bit sequence.

## ✨ Features

 - AXI-Lite Integration: Memory-mapped control and status registers.
 
 - Programmable LFSR Engine:
 
   - Dynamic Seed: Set the starting 8-bit value.
  
   - Dynamic Taps (Polynomial): Configure the feedback taps for different maximal        or varying sequence lengths.
  
   - Start/Stop Control: Granular start, stop, and enable flow control via the AXI         interface.
  
 - Terminal-based Visualizer: A stunning Python script powered by rich to analyze        uniformity, calculate the period, graph distributions, and display                  simulation output.

## 🛠️ Personal Additions

 - Self checking Test Bench: Compares the 255 consecutive values obtained from the     LFSR after simulation against calculated expected values and prints PASS/FAIL

 - Timing Analysis: Added a 100 MHz clock constraint and checked setup (WNS), hold     (WHS) and pulse width (WPWS) slack.

 - An aware Handshake: Only drops the valid signal once the ready signals are true.    Helps avoid race conditions in simulation.
 
 - Period counter: Checks that the LFSR returns to its SEED value after 255            consecutive clock cycles which is the maximum for an 8-Bit LFSR.

## 📂 Directory Structure

```
LFSR_AXI/
├── README.md
├── img/                  # Schematics, waveforms and result screenshots
├── rtl/                  # RTL source files
│   ├── top_module.v      # Top-level wrapper (connects AXI and LFSR)
│   ├── axil_regs.v       # AXI-Lite slave interface and register bank
│   └── lfsr_core.v       # Parameterizable 8-bit LFSR shifting logic
├── constraints/
│   └── timing.xdc        # 100 MHz clock constraint
└── tb/                   # Testbench and analysis
    ├── lfsr_tb.v         # Self-checking testbench, exports lfsr_output.hex
    └── display_lfsr.py   # Terminal script to analyze the LFSR output
```

## 🧠 Hardware Architecture
The design is split into two primary components connected within the top_module.v:

 1. AXI-Lite Slave (axil_regs.v): Decodes standard AXI-Lite transactions, handling      aw, w, b, ar, and r channels. Maps processor reads and writes to physical flip-     flops.

 2. LFSR Core (lfsr_core.v): Consists of an 8-bit register that shifts on every         clock cycle (when enabled) and feeds back bits XORed with the polynomial taps       mask.

## 🗺️ Register Map (Base Address + Offset)

| Offset | Register Name | Access | Width | Description |
|---|---|---|---|---|
| `0x00` | `start_reg` | R/W | 1-bit | Write `1` to load the seed and start the LFSR. |
| `0x04` | `stop_reg` | R/W | 1-bit | Write `1` to stop the LFSR. |
| `0x08` | `seed_reg` | R/W | 8-bit | Starting value, e.g. `0xA5`. Must not be 0. |
| `0x0C` | `taps_reg` | R/W | 8-bit | Feedback taps, e.g. `0xE1` for maximum length. |
| `0x10` | `lfsr_val` | R/O | 8-bit | Current LFSR value. |

## 🧪 Simulation and Visualization
 - The testbench (`lfsr_tb.v`) stimulates the AXI bus and initiates a sequence         generation using a seed of `0xA5` and a maximal-length polynomial tap of `0xE1`.    It lets the design run, captures 255 clock cycles (2^8 - 1), and dumps this         memory log to `lfsr_output.hex`. It also compares the 255 outputs with the          calculated expected outputs and generates a PASS/FAIL output in the TCL console.
  - The SEED and TAPS are configurable and defined once at the top of the test          bench.
  - The Period Counter also checks that the SEED returns after exactly 255 cycles
<img width="1680" height="981" alt="AXI WRITE" src="https://github.com/user-attachments/assets/b4f8e7b0-0209-4b85-b11b-138e739f938d" />

*(Vivado Simulation Waveform depicting AXI initialization and shifting)*

<img width="1657" height="615" alt="LFSR SIGNALS WAVEFORM" src="https://github.com/user-attachments/assets/798b67b0-99bb-4469-9bf0-63a7c8b6334b" />

*(Seed `0xA5` is loaded, then the LFSR advances once per clock.)*

## 🏗️ Synthesis and Implementation

Tool: Vivado 2025.2 | Device: Spartan-7 `xc7s6ftgb196-1`

<img width="1685" height="522" alt="image" src="https://github.com/user-attachments/assets/f3638f14-be7b-4bb0-bd08-44f930908e6b" />

*(RTL Schematic)*

<img width="941" height="615" alt="Screenshot 2026-12-29 121618" src="https://github.com/user-attachments/assets/8c5f8d7e-c78c-4935-8bc9-169035e91b1e" />

*(Synthesis Schematic)*

| Resource (post-synthesis) | Used | Available |
|---|---|---|
| Slice LUTs | 31 | 3750 |
| Slice Registers | 41 | 7500 |
| Bonded IOB | 62 | 100 |
| BUFGCTRL | 1 | 16 |

| Timing (post-implementation, 100 MHz) | Value |
|---|---|
| Setup slack (WNS) | 7.308 ns |
| Hold slack (WHS) | 0.142 ns |
| Pulse width slack (WPWS) | 4.500 ns |

## 🐍 Python Visualizer Analyzer

To verify the output realistically, you can process the dumped hex through the included beautiful Python script.

## Configuration output:
<img width="1880" height="688" alt="image" src="https://github.com/user-attachments/assets/1a25ad3f-2f8c-4679-a553-31eb07006a52" />

## Sequence Visualization:
<img width="875" height="840" alt="image" src="https://github.com/user-attachments/assets/560609e3-c00e-44e1-bda7-10a75e0af530" />

## Execution Period and Statistics Verification:
<img width="873" height="502" alt="image" src="https://github.com/user-attachments/assets/66906361-1d04-4122-bdb7-da16183e3bba" />

## Sequence Distribution (Histogram):
<img width="1886" height="685" alt="image" src="https://github.com/user-attachments/assets/7d35996c-3507-447f-a7d1-67066363e88e" />

## 🚀 How to Run

### 1️⃣ Run the Verilog Simulation
Simulate `lfsr_tb.v` in your preferred tool (Vivado, ModelSim, Iverilog).
The testbench will report:
```text
Done! Wrote 255 values to lfsr_output.hex
```

*(You can verify completion in your console — see `img/vivado_console.png` for reference).*

### 2️⃣ Analyze with the Python Script
Ensure you have Python installed, then install the `rich` UI library. You can optionally do this in a virtual environment:

```bash
cd tb
python -m venv .venv
# On Windows
.venv\Scripts\activate
# On Linux/Mac
# source .venv/bin/activate

pip install rich
python display_lfsr.py lfsr_output.hex
```
Enjoy the rich aesthetic tables verifying your hardware's pseudo-randomness!

