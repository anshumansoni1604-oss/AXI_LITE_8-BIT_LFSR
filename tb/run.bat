@echo off
echo.
echo ========================================
echo   LFSR AXI-Lite Simulation Pipeline
echo ========================================
echo.

echo [1/3] Compiling Verilog...
iverilog -o lfsr_sim.vvp -I ../rtl ../rtl/lfsr_core.v ../rtl/axil_regs.v ../rtl/top_module.v lfsr_tb.v
if errorlevel 1 (
    echo ERROR: Compilation failed!
    pause
    exit /b 1
)
echo       OK

echo [2/3] Running simulation...
vvp lfsr_sim.vvp
if errorlevel 1 (
    echo ERROR: Simulation failed!
    pause
    exit /b 1
)
echo       OK

echo [3/3] Displaying results...
echo.
python display_lfsr.py lfsr_output.hex

echo.
echo ========================================
echo   Done! Waveform: lfsr_tb.vcd
echo ========================================
pause
