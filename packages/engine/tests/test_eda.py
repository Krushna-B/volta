"""Integration tests against skidl + the KiCad symbol libraries.

Skipped automatically when the symbol libraries aren't present (e.g. in CI that
hasn't run scripts/setup_symbols.sh).
"""

import pytest

from volta import config
from volta.eda import build, part_pins, search_parts

pytestmark = pytest.mark.skipif(
    not config.SYMBOL_DIR.exists(),
    reason="KiCad symbol libraries not installed (run scripts/setup_symbols.sh)",
)


def test_search_parts_finds_real_parts():
    out = search_parts("LD1117")
    assert "LD1117S33TR_SOT223" in out


def test_part_pins_returns_real_pins():
    out = part_pins("Regulator_Linear", "LD1117S33TR_SOT223")
    assert "GND" in out and "VO" in out and "VI" in out


def test_build_real_design_passes_erc():
    code = """
vin = Net("+5V");  vin.drive = POWER
vout = Net("+3V3"); vout.drive = POWER
gnd = Net("GND");  gnd.drive = POWER
u1 = Part("Regulator_Linear", "LD1117S33TR_SOT223")
u1["VI"] += vin; u1["VO"] += vout; u1["GND"] += gnd
cin  = Part("Device", "C", value="10uF")
cout = Part("Device", "C", value="10uF")
cin[1]  += vin;  cin[2]  += gnd
cout[1] += vout; cout[2] += gnd
assert 5.0 - 3.3 > 1.2
"""
    r = build(code)
    assert r.ok and r.erc_errors == 0


def test_build_rejects_invented_parts():
    r = build('u = Part(tool=SKIDL, name="X", pins=[Pin(num=1, name="A")])')
    assert not r.ok and r.crashed
    assert "REJECTED" in r.output


def test_build_surfaces_failing_assertion():
    r = build('assert 1 == 2, "intentional"')
    assert not r.ok and r.crashed
