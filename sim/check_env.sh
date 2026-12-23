#!/usr/bin/env bash
# Refuse to proceed unless the PDK revision and tool versions match the pins
# in sim/pdk.json and sim/toolchain.json (exact "expect" pins; ngspice uses a
# ">= min" floor and prints the measured version). Prints the resolved PDK root on
# stdout's last line (PDK_ROOT=...) so callers can reuse it.
#
# Usage: sim/check_env.sh [analog|digital]
#   no argument  every tool in sim/toolchain.json
#   analog       ngspice and xschem, the tools the sim/ benches run
#   digital      iverilog, yosys, verilator and cocotb, the tools the readout bench runs
# The PDK revision and file checks run in every mode; any other argument is refused.
set -u
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec python3 -I - "$HERE" "$@" <<'PY'
import json, os, re, shutil, subprocess, sys
here = sys.argv[1]
pdk = json.load(open(os.path.join(here, "pdk.json")))
tc = json.load(open(os.path.join(here, "toolchain.json")))
errs = []

PARTITIONS = {
    "analog": ("ngspice", "xschem"),
    "digital": ("iverilog", "yosys", "verilator", "cocotb"),
}
args = sys.argv[2:]
if len(args) > 1 or (args and args[0] not in PARTITIONS):
    print(f"check_env: FAIL: usage: sim/check_env.sh [analog|digital] -- unexpected {' '.join(args)!r}", file=sys.stderr)
    sys.exit(1)
checked = PARTITIONS[args[0]] if args else tc["tools"]

root = os.path.realpath(os.path.expanduser(
    os.environ.get(pdk["root_override_env"], pdk["default_root"])))
if not os.path.isdir(root):
    errs.append(f"PDK root not found: {root} (set {pdk['root_override_env']})")
else:
    try:
        src = open(os.path.join(root, "SOURCES")).read()
        m = re.search(r"open_pdks\s+([0-9a-f]{40})", src)
        got = m.group(1) if m else None
        if got != pdk["open_pdks"]:
            errs.append(f"open_pdks revision {got} != pinned {pdk['open_pdks']}")
    except OSError as e:
        errs.append(f"cannot read PDK SOURCES: {e}")
    for key in ("model_lib", "cell_spice", "liberty_tt"):
        if not os.path.isfile(os.path.join(root, pdk[key])):
            errs.append(f"missing PDK file ({key}): {os.path.join(root, pdk[key])}")

for name in checked:
    if name not in tc["tools"]:
        errs.append(f"{name}: named by the '{args[0]}' partition but not in sim/toolchain.json")
for name, t in tc["tools"].items():
    if name not in checked:
        continue
    try:
        out = subprocess.run(t["cmd"], capture_output=True, text=True, timeout=30)
        text = out.stdout + out.stderr
    except (OSError, subprocess.TimeoutExpired) as e:
        errs.append(f"{name}: cannot run {t['cmd'][0]}: {e} (provisioned tools live in ~/.local/bin; put it on PATH)")
        continue
    m = re.search(t["regex"], text)
    got = m.group(1) if m else None
    where = shutil.which(t["cmd"][0]) or "not on PATH"
    hint = "the provisioned tools live in ~/.local/bin, which must precede /usr/bin on PATH"
    if "min" in t:
        # Floor (operator ruling 2026-10-29): any version >= min passes; the
        # measured version is always printed so it can be recorded.
        def vt(v):
            return tuple(int(x) for x in v.split(".") if x.isdigit())
        if got is None or vt(got) < vt(t["min"]):
            errs.append(f"{name}: version {got} < floor {t['min']} (resolved {where}; {hint})")
        else:
            print(f"check_env: {name} {got} (floor >= {t['min']})")
    elif got != t["expect"]:
        errs.append(f"{name}: version {got} != pinned {t['expect']} (resolved {where}; {hint})")

if errs:
    for e in errs:
        print(f"check_env: FAIL: {e}", file=sys.stderr)
    sys.exit(1)
print("check_env: OK")
print(f"PDK_ROOT={root}")
PY
