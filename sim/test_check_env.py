#!/usr/bin/env python3
"""Partition-contract test for sim/check_env.sh (issue #412).

Run: python3 -I sim/test_check_env.py

Standard library only -- no simulator, no PDK, no `klt`: every tool is a stub script in a
temporary directory and the PDK is a temporary skeleton, so the suite runs on a host (and a CI
runner) that has none of the pinned toolchain, and its result never depends on what happens to
be on PATH.

Why this exists
---------------
`sim/check_env.sh [analog|digital]` lets an entry point check only the tools it runs. The
analog benches (`sim/smoke/run.sh`, `sim/osc_bank/run.sh`, the negative controls) pass `analog`
and so no longer refuse to run because cocotb, Icarus, Yosys or Verilator is off-pin: cocotb is
not provisioned on fleet workers, and demanding it for an analog run cost a venv on every item-9
re-attestation. Called with no argument the script still checks every tool in
`sim/toolchain.json`.

The contract has three parts, and each one fails silently if broken:

1. a partition checks exactly its own tools -- one that quietly stopped checking a tool it
   names (a renamed pin) passes with that tool absent;
2. the PDK revision and file checks are unconditional, in every mode;
3. the no-argument call keeps checking every tool -- the negative-control baseline and the
   digital cold start (`verification/readout/Makefile`) rely on it.

The repo's own negative controls (`sim/negative_controls.sh`) cover check_env.sh's failure
diagnostics, but they need the real PDK and ngspice and so run only on a provisioned worker.
This suite is the part CI can run.

How the environment is faked
----------------------------
`PATH` holds two temporary directories and nothing else: `stubbin/`, with one stub per tool a
test wants present, and `sysbin/`, with symlinks to the three real executables check_env.sh
needs in order to run at all (`bash`, `dirname`, `python3`). Nothing else resolves, so a tool
is absent whenever a test omits its stub, on any host. Every case starts from an empty
`stubbin/`, so a tool left by an earlier case can never stand in for an absent one.

A stub prints the version line its real tool prints. The expected value is read from
`sim/toolchain.json` (`expect`, or the `min` floor, which a floor tool passes), and every line
is asserted to match the pin's own regex and capture exactly that value -- so a regex edit that
stops matching the stub fails here rather than somewhere in the suite.

The PDK is a temporary directory holding the three files `sim/pdk.json` names and a `SOURCES`
file with the pinned open_pdks revision, reached through `PDK_ROOT_SKY130A`.

Not covered here
----------------
Which tools a partition names is asserted, not derived: `PARTITIONS` below is the issued
contract (analog: ngspice and xschem; digital: Icarus, Yosys, Verilator and cocotb) and is
deliberately not parsed out of the script, so a membership edit in check_env.sh is a
deliberate edit in two places. Whether each flow really runs its partition's tools is read
from the callers, not measured.

Docstring conventions follow `sim/solve/test_records_reproduce.py`.
"""
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "check_env.sh")

# The partition contract: the pins each argument checks.
PARTITIONS = {
    "analog": ("ngspice", "xschem"),
    "digital": ("iverilog", "yosys", "verilator", "cocotb"),
}

# What a stub prints for its version command: the real tool's line, with the version where
# sim/toolchain.json's regex captures it. A new pin needs a line here.
VERSION_LINES = {
    "ngspice": "****** ** ngspice-{v} : Circuit level simulation program",
    "iverilog": "Icarus Verilog version {v} (stable) (v13_0)",
    "yosys": "Yosys {v} (git sha1 b8e7da6f40ae8f552c116bf6c359b07c6533e159)",
    "verilator": "Verilator {v} 2026-07-01 rev vUNKNOWN",
    "cocotb": "{v}",
    "xschem": "XSCHEM V{v}",
}

# check_env.sh resolves these by name before and after its own work; a symlink to each is
# the only real executable the faked PATH carries.
SYSTEM_TOOLS = ("bash", "dirname", "python3")

WRONG = "0.0.0"  # below every floor and unequal to every exact pin


def _load(name):
    """Parse a JSON file beside check_env.sh."""
    with open(os.path.join(HERE, name), encoding="utf-8") as fh:
        return json.load(fh)


TOOLCHAIN = _load("toolchain.json")["tools"]
PDK = _load("pdk.json")


def _pinned_version(tool):
    """The version at which a tool satisfies its pin: `expect`, or the `min` floor."""
    return TOOLCHAIN[tool].get("expect") or TOOLCHAIN[tool]["min"]


def _command(tool):
    """The executable a pin runs: toolchain.json keys a tool by name, not by its command."""
    return TOOLCHAIN[tool]["cmd"][0]


def _others(partition):
    """Every tool named by a partition other than `partition`."""
    return sorted(set().union(*PARTITIONS.values()) - set(PARTITIONS[partition]))


def _passing_stdout(tools, root):
    """check_env.sh's stdout on success over `tools`: each floor tool's measured version,
    then OK, then the PDK root as the last line."""
    out = "".join(
        f"check_env: {t} {_pinned_version(t)} (floor >= {TOOLCHAIN[t]['min']})\n"
        for t in tools
        if "min" in TOOLCHAIN[t]
    )
    return out + f"check_env: OK\nPDK_ROOT={os.path.realpath(root)}\n"


class _Sandbox:
    """One fake environment: a stub directory, a system directory and a PDK skeleton."""

    def __init__(self, root):
        self.root = root
        self.pdk = os.path.join(root, "pdk")
        self.stubbin = os.path.join(root, "stubbin")
        self.sysbin = os.path.join(root, "sysbin")
        for d in (self.pdk, self.stubbin, self.sysbin):
            os.mkdir(d)
        for tool in SYSTEM_TOOLS:
            real = os.path.realpath(shutil.which(tool) or "")
            if not os.path.exists(real):
                raise RuntimeError(f"{tool} not found on PATH; the sandbox needs it")
            os.symlink(real, os.path.join(self.sysbin, tool))
        self.write_pdk()

    def write_pdk(self, revision=None, files=("model_lib", "cell_spice", "liberty_tt")):
        """(Re)write the PDK skeleton: SOURCES naming `revision` (the pinned one by
        default) and the files `sim/pdk.json` names, less those left out of `files`."""
        shutil.rmtree(self.pdk, ignore_errors=True)
        os.mkdir(self.pdk)
        with open(os.path.join(self.pdk, "SOURCES"), "w", encoding="utf-8") as fh:
            fh.write(f"open_pdks {revision or PDK['open_pdks']}\n")
        for key in files:
            path = os.path.join(self.pdk, PDK[key])
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8"):
                pass

    def stub_only(self, *tools):
        """Make exactly `tools` present, each reporting its pin."""
        shutil.rmtree(self.stubbin)
        os.mkdir(self.stubbin)
        for tool in tools:
            self.stub(tool)

    def stub(self, tool, version=None):
        """Make `tool` present, reporting `version` (its pinned one by default)."""
        line = VERSION_LINES[tool].format(v=version or _pinned_version(tool))
        path = os.path.join(self.stubbin, _command(tool))
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(f'#!/bin/sh\nprintf \'%s\\n\' "{line}"\n')
        os.chmod(path, 0o755)

    def unstub(self, tool):
        """Make `tool` absent."""
        os.remove(os.path.join(self.stubbin, _command(tool)))

    def run(self, *args, script=SCRIPT, pdk_root=None):
        """Run a check_env.sh with `args` inside the sandbox, from an unrelated cwd.
        An empty argument stands for no argument at all."""
        argv = [arg for arg in args if arg]
        env = {
            "PATH": self.stubbin + os.pathsep + self.sysbin,
            "PDK_ROOT_SKY130A": pdk_root or self.pdk,
        }
        return subprocess.run(
            [os.path.join(self.sysbin, "bash"), script, *argv],
            cwd=self.root,
            env=env,
            capture_output=True,
            text=True,
            timeout=60,
        )


class _Contract(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.box = _Sandbox(self._tmp.name)

    def assert_passes(self, cp, tools, pdk=None):
        """exit 0, and exactly the success output over `tools`, the PDK root last."""
        self.assertEqual(0, cp.returncode, cp.stderr)
        self.assertEqual(_passing_stdout(tools, pdk or self.box.pdk), cp.stdout)

    def assert_refuses(self, cp, *diagnostics):
        """exit 1, no `check_env: OK`, and every diagnostic among the FAIL lines."""
        self.assertEqual(1, cp.returncode, (cp.stdout, cp.stderr))
        self.assertNotIn("check_env: OK", cp.stdout)
        for d in diagnostics:
            self.assertIn(f"check_env: FAIL: {d}", cp.stderr)


class TestNoArgument(_Contract):
    """No argument checks every tool: the baseline the negative controls and the
    digital cold start depend on."""

    def test_passes_with_every_tool_on_its_pin(self):
        self.box.stub_only(*TOOLCHAIN)
        self.assert_passes(self.box.run(), TOOLCHAIN)

    def test_fails_naming_each_absent_tool(self):
        for absent in TOOLCHAIN:
            with self.subTest(absent=absent):
                self.box.stub_only(*(t for t in TOOLCHAIN if t != absent))
                self.assert_refuses(
                    self.box.run(), f"{absent}: cannot run {_command(absent)}"
                )

    def test_fails_naming_each_tool_off_its_pin(self):
        for off in TOOLCHAIN:
            with self.subTest(off=off):
                self.box.stub_only(*TOOLCHAIN)
                self.box.stub(off, WRONG)
                self.assert_refuses(self.box.run(), f"{off}: version {WRONG}")


class TestPartitions(_Contract):
    """A partition checks exactly its own tools."""

    def test_passes_with_only_its_own_tools(self):
        for part, tools in PARTITIONS.items():
            with self.subTest(partition=part):
                self.box.stub_only(*tools)
                self.assert_passes(self.box.run(part), tools)

    def test_fails_naming_each_of_its_own_tools_when_absent(self):
        for part, tools in PARTITIONS.items():
            for absent in tools:
                with self.subTest(partition=part, absent=absent):
                    self.box.stub_only(*(t for t in tools if t != absent))
                    self.assert_refuses(
                        self.box.run(part), f"{absent}: cannot run {_command(absent)}"
                    )

    def test_fails_naming_each_of_its_own_tools_when_off_its_pin(self):
        for part, tools in PARTITIONS.items():
            for off in tools:
                with self.subTest(partition=part, off=off):
                    self.box.stub_only(*tools)
                    self.box.stub(off, WRONG)
                    self.assert_refuses(self.box.run(part), f"{off}: version {WRONG}")

    def test_ignores_the_other_partitions_tools(self):
        """Absent or wrong, the tools of every other partition change nothing."""
        for part in PARTITIONS:
            tools, others = PARTITIONS[part], _others(part)
            with self.subTest(partition=part, others="absent"):
                self.box.stub_only(*tools)
                self.assert_passes(self.box.run(part), tools)
            with self.subTest(partition=part, others="wrong"):
                self.box.stub_only(*tools, *others)
                for off in others:
                    self.box.stub(off, WRONG)
                self.assert_passes(self.box.run(part), tools)

    def test_every_pin_belongs_to_a_partition(self):
        """A pin in neither partition would be checked by the no-argument call alone, so
        no bench entry point would refuse without it."""
        self.assertEqual(set(TOOLCHAIN), set().union(*PARTITIONS.values()))


class TestPdkChecksAreUnconditional(_Contract):
    """The PDK revision and file checks run in every mode."""

    MODES = ("", "analog", "digital")
    BREAKAGES = (
        ("edited revision", dict(revision="0" * 40), "open_pdks revision {z} != pinned {p}"),
        ("missing file", dict(files=("model_lib", "liberty_tt")), "missing PDK file (cell_spice)"),
        ("absent root", None, "PDK root not found: {n}"),
    )

    def test_each_breakage_fails_in_every_mode(self):
        self.box.stub_only(*TOOLCHAIN)
        nowhere = os.path.join(self.box.root, "nonexistent")
        zeros = "0" * 40
        for mode in self.MODES:
            for name, write, diagnostic in self.BREAKAGES:
                with self.subTest(mode=mode or "<none>", breakage=name):
                    if write is None:
                        cp = self.box.run(mode, pdk_root=nowhere)
                        text = diagnostic.format(n=nowhere)
                    else:
                        self.box.write_pdk(**write)
                        cp = self.box.run(mode)
                        text = diagnostic.format(z=zeros, p=PDK["open_pdks"])
                    self.assert_refuses(cp, text)


class TestArgumentHandling(_Contract):
    def test_unknown_or_extra_argument_is_a_usage_error(self):
        """A typo must refuse rather than fall back to the no-argument check."""
        self.box.stub_only(*TOOLCHAIN)
        for args in (("bogus",), ("analog", "digital"), ("ANALOG",), ("--analog",)):
            with self.subTest(args=args):
                self.assert_refuses(self.box.run(*args), "usage: sim/check_env.sh [analog|digital]")

    def test_partition_naming_an_unpinned_tool_fails(self):
        """A pin renamed in sim/toolchain.json leaves a partition naming a tool that is
        no longer checked: that must refuse, not pass with the tool unchecked. The pins
        are edited in a temp copy, the way sim/negative_controls.sh edits them."""
        for part, tools in PARTITIONS.items():
            renamed = tools[0]
            with self.subTest(partition=part, renamed=renamed):
                copy = os.path.join(self.box.root, part)
                os.mkdir(copy)
                for name in ("check_env.sh", "pdk.json"):
                    shutil.copy(os.path.join(HERE, name), copy)
                pins = {t: p for t, p in TOOLCHAIN.items() if t != renamed}
                with open(os.path.join(copy, "toolchain.json"), "w", encoding="utf-8") as fh:
                    json.dump({"tools": pins}, fh)
                self.box.stub_only(*pins)
                script = os.path.join(copy, "check_env.sh")
                self.assert_passes(self.box.run(script=script), pins)
                self.assert_refuses(self.box.run(part, script=script), renamed)


class TestFakes(_Contract):
    """The suite is only as good as its stubs."""

    def test_stub_lines_match_their_pins(self):
        for tool, line in VERSION_LINES.items():
            with self.subTest(tool=tool):
                for v in (_pinned_version(tool), WRONG):
                    m = re.search(TOOLCHAIN[tool]["regex"], line.format(v=v))
                    self.assertEqual(v, m and m.group(1))

    def test_every_pin_has_a_stub_line(self):
        self.assertEqual(set(TOOLCHAIN), set(VERSION_LINES))


if __name__ == "__main__":
    unittest.main(verbosity=2)
