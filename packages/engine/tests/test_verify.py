"""Pure verifier tests — no skidl/symbols needed, so these run in CI."""

from volta.verify import erc


def test_check_banned_rejects_handmade_parts():
    assert erc.check_banned('Part(tool=SKIDL, name="X")')
    assert erc.check_banned("p = Pin(num=1, name='A')")
    assert erc.check_banned("foo = SchLib('x')")
    assert erc.check_banned("Part(dest=TEMPLATE)")


def test_check_banned_allows_real_parts():
    assert erc.check_banned('Part("Device", "R", value="10k")') == ""
    assert erc.check_banned('u = Part("Regulator_Linear", "LD1117S33TR_SOT223")') == ""


def test_evaluate_clean_message():
    raw = "ERC INFO: No errors or warnings found while running ERC.\nVOLTA_BUILD_DONE\n"
    r = erc.evaluate(raw, netlist_excerpt="(netlist)")
    assert r.ok and not r.crashed
    assert r.erc_errors == 0 and r.erc_warnings == 0


def test_evaluate_counts_with_warnings_pass():
    raw = (
        "ERC INFO: 5 warnings found while running ERC.\n"
        "ERC INFO: 0 errors found while running ERC.\n"
        "VOLTA_BUILD_DONE\n"
    )
    r = erc.evaluate(raw)
    assert r.ok and r.erc_errors == 0 and r.erc_warnings == 5


def test_evaluate_erc_errors_fail():
    raw = (
        "ERC INFO: 1 warnings found while running ERC.\n"
        "ERC INFO: 2 errors found while running ERC.\n"
        "VOLTA_BUILD_DONE\n"
    )
    r = erc.evaluate(raw)
    assert not r.ok and not r.crashed and r.erc_errors == 2


def test_evaluate_ignores_netlist_generation_errors():
    # Netlist-generation errors (missing footprints) must NOT fail the ERC gate.
    raw = (
        "ERC INFO: No errors or warnings found while running ERC.\n"
        "INFO: 2 errors found while generating netlist.\n"
        "VOLTA_BUILD_DONE\n"
    )
    r = erc.evaluate(raw)
    assert r.ok and r.erc_errors == 0


def test_evaluate_crash_when_marker_absent():
    r = erc.evaluate("Traceback ...\nValueError: boom\n")
    assert r.crashed and not r.ok


def test_strip_noise_removes_benign_lines():
    raw = (
        "WARNING: KICAD6_SYMBOL_DIR environment variable is missing\n"
        "ERROR: Can't open file: /tmp/workspace/Device.\n"
        "real error here\n"
    )
    out = erc.strip_noise(raw)
    assert "SYMBOL_DIR" not in out
    assert "real error here" in out
