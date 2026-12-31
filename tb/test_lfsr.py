"""
Cocotb Testbench for 8-bit LFSR with AXI-Lite Interface
========================================================
Writes seed & taps via AXI-Lite, starts the LFSR, reads
output values, and prints a formatted table with polynomial.
"""

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer

# ── Register addresses ──────────────────────────────────
ADDR_START = 0x00
ADDR_STOP  = 0x04
ADDR_SEED  = 0x08
ADDR_TAPS  = 0x0C
ADDR_LFSR  = 0x10


# ── AXI-Lite helpers ────────────────────────────────────
async def axil_write(dut, addr, data):
    """Single AXI-Lite write transaction."""
    dut.s_axi_awaddr.value  = addr
    dut.s_axi_awvalid.value = 1
    dut.s_axi_wdata.value   = data
    dut.s_axi_wvalid.value  = 1
    dut.s_axi_bready.value  = 1

    # Wait for slave to accept
    for _ in range(20):
        await RisingEdge(dut.aclk)
        if dut.s_axi_awready.value == 1:
            break

    dut.s_axi_awvalid.value = 0
    dut.s_axi_wvalid.value  = 0

    # Wait for write response
    for _ in range(20):
        await RisingEdge(dut.aclk)
        if dut.s_axi_bvalid.value == 1:
            break

    await RisingEdge(dut.aclk)
    dut.s_axi_bready.value = 0
    await RisingEdge(dut.aclk)


async def axil_read(dut, addr):
    """Single AXI-Lite read transaction. Returns int."""
    dut.s_axi_araddr.value  = addr
    dut.s_axi_arvalid.value = 1
    dut.s_axi_rready.value  = 1

    # Wait for slave to accept address
    for _ in range(20):
        await RisingEdge(dut.aclk)
        if dut.s_axi_arready.value == 1:
            break

    dut.s_axi_arvalid.value = 0

    # Wait for read data
    data = 0
    for _ in range(20):
        await RisingEdge(dut.aclk)
        if dut.s_axi_rvalid.value == 1:
            data = int(dut.s_axi_rdata.value)
            break

    dut.s_axi_rready.value = 0
    await RisingEdge(dut.aclk)
    return data


# ── Polynomial string builder ───────────────────────────
def taps_to_polynomial(taps_val):
    """Convert 8-bit taps value to polynomial string."""
    terms = ["x^8"]   # always present (LFSR length)
    for i in range(7, -1, -1):
        if taps_val & (1 << i):
            exp = i + 1
            terms.append(f"x^{exp}" if exp > 1 else "x")
    terms.append("1")
    return " + ".join(terms)


def taps_positions(taps_val):
    """Return list of tapped bit positions."""
    return [i for i in range(8) if taps_val & (1 << i)]


# ── Main test ───────────────────────────────────────────
@cocotb.test()
async def test_lfsr_basic(dut):
    """Configure LFSR via AXI-Lite and display output sequence."""

    # Test parameters
    SEED  = 0xA5
    TAPS  = 0xE1      # default: bits 7,6,5,0
    N_SAMPLES = 30

    # Start clock (10 ns period → 100 MHz)
    cocotb.start_soon(Clock(dut.aclk, 10, units="ns").start())

    # ── Reset ────────────────────────────────────────
    dut.aresetn.value        = 0
    dut.s_axi_awaddr.value   = 0
    dut.s_axi_awvalid.value  = 0
    dut.s_axi_wdata.value    = 0
    dut.s_axi_wvalid.value   = 0
    dut.s_axi_bready.value   = 0
    dut.s_axi_araddr.value   = 0
    dut.s_axi_arvalid.value  = 0
    dut.s_axi_rready.value   = 0

    for _ in range(5):
        await RisingEdge(dut.aclk)
    dut.aresetn.value = 1
    for _ in range(3):
        await RisingEdge(dut.aclk)

    # ── Configure registers ──────────────────────────
    await axil_write(dut, ADDR_SEED, SEED)
    await axil_write(dut, ADDR_TAPS, TAPS)
    await axil_write(dut, ADDR_STOP, 0)       # make sure stop is cleared
    await axil_write(dut, ADDR_START, 1)       # start → loads seed & runs

    # Let LFSR run a few clocks before first read
    for _ in range(5):
        await RisingEdge(dut.aclk)

    # ── Read & collect LFSR values ───────────────────
    values = []
    for _ in range(N_SAMPLES):
        val = await axil_read(dut, ADDR_LFSR)
        values.append(val & 0xFF)
        # Small gap between reads so LFSR shifts
        for _ in range(2):
            await RisingEdge(dut.aclk)

    # ── Stop the LFSR ────────────────────────────────
    await axil_write(dut, ADDR_STOP, 1)

    # ── Pretty-print results ─────────────────────────
    poly_str = taps_to_polynomial(TAPS)
    tap_bits = taps_positions(TAPS)

    hdr = (
        "\n"
        "╔═══════════════════════════════════════════════════════╗\n"
        "║       8-bit LFSR with AXI-Lite — Test Results        ║\n"
        "╠═══════════════════════════════════════════════════════╣\n"
        f"║  Seed       : 0x{SEED:02X}  ({SEED:08b})                   ║\n"
        f"║  Taps       : 0x{TAPS:02X}  ({TAPS:08b})                   ║\n"
        f"║  Tap bits   : {tap_bits}                           ║\n"
        f"║  Polynomial : {poly_str:<40s}║\n"
        "╠═══════════════════════════════════════════════════════╣\n"
        "║  Step │  Hex  │   Binary   │ Decimal                 ║\n"
        "║───────┼───────┼────────────┼─────────                ║\n"
    )
    dut._log.info(hdr)

    for i, v in enumerate(values):
        line = f"║  {i+1:3d}  │  0x{v:02X} │  {v:08b}  │  {v:3d}                     ║"
        dut._log.info(line)

    footer = (
        "╠═══════════════════════════════════════════════════════╣\n"
        f"║  Total samples collected: {len(values):<28d}║\n"
    )

    # Check for unique values (maximal-length = 255 for 8-bit)
    unique = len(set(values))
    footer += f"║  Unique values seen    : {unique:<28d}║\n"
    footer += "╚═══════════════════════════════════════════════════════╝\n"
    dut._log.info(footer)

    # Basic sanity: after loading seed 0xA5, output should not stay 0
    assert values[0] != 0, "LFSR output is stuck at 0 — check seed loading"
    dut._log.info("✅  Test PASSED — LFSR produced non-zero pseudo-random sequence")
