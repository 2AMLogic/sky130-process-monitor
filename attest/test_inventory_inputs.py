#!/usr/bin/env python3
"""Inventory-inputs check for the T1 item-9 and item-2 (analog) attestation
inventories (issues #218 and #362).

Run: python3 -I attest/test_inventory_inputs.py

Standard library only -- no simulator, no PDK, no `klt`, nothing simulated and nothing
regenerated. This module reads the `attest/item9_*.json` inventories and
`attest/item2_analog.json`, the bytes of the files they list and of the scripts their
declared commands run, and the repository tree. It also checks the item-9
inventory digests cited by the manifest, envelopes and signoff record.

Why this exists
---------------
Item 9 is graded per partition, and each partition's envelope stands alone as evidence:
it asserts that a named cold start exited 0 over a set of files the inventory pins by
content hash. That assertion is only as good as the inventory's file list -- an envelope
attesting an outcome whose inputs it does not pin is precisely the defect issue #201
found in the analog partition (fixed by #215) and issue #218 then found again in the
digital partition: `attest/item9_digital.json` attested `make -C verification/readout`,
whose first target runs `sim/check_env.sh`, which loads `sim/pdk.json` and
`sim/toolchain.json` on every invocation -- and none of the three was pinned. An edit to
any of them changed what the attested bench computes without a single hashed byte moving
anywhere, so the `klt signoff` gate stayed green.

The rule this test encodes (issue #218, "Scope decision"): an item-9 inventory pins every
repo file its own declared cold start reads. This test turns a violation into a red CI
run instead of a silently-stale envelope.

The same defect in the analog item-2 inventory (issue #362)
------------------------------------------------------------
`attest/item2_analog.json` backs `layout/osc_bank.gds` with two declared commands,
`regenerate-byte-identical` and `connectivity-sanity`, and both are `local_only`: CI's
`klt signoff --attest 2 --check` never re-runs them, it carries their committed outcome
and re-hashes what the inventory pins. Until #362 that was the stream and the inventory
alone -- none of the files the generator read (`gen_osc_bank.py` itself,
`osc_subth_divider.json`, `pdk_cells.json`, `sim/pdk.json`, and the `SPECS` table in
`design/osc_bank/gen_schematics.py` it loads by path, #359). An edit to any of them
changed what the attested regeneration would compute with every gate green. The
inventory now lists them under `inputs` (klt 0.10.0 hashes each into the envelope's
`provenance.input.paths` set digest), and the rule here is: an item-2 inventory pins
under `inputs` every repo file its own declared commands read.

What it checks
--------------
1. For each `attest/item9_*.json`: if any inventoried `.sh`/`Makefile`/`.mk` member's
   bytes mention `check_env`, then the check-env script and the JSON files it loads must
   all be inventoried in that same file. Per-partition grading means "the other
   partition pins it" is not a property of this envelope, so the requirement is
   enforced per inventory -- duplication across the two inventories is the accurate
   signal, not redundancy.
2. The rule is not vacuous: at least one inventory actually triggers it (an entrypoint
   reaches `check_env`), and the check-env script is found exactly once in the tree.
   Drop both triggers and this test fails rather than passing silently.
3. Every inventoried path exists at HEAD -- the cheap check that catches a typo'd path
   before an attestation run spends minutes on it.
4. For `attest/item2_analog.json`: every repo file its declared commands read -- each
   `python3 ... .py` entrypoint in a check's argv, and every file that script opens or
   loads by path through a repository anchor -- is under `inputs`.
5. That item-2 rule is not vacuous and bites per file: the derivation must find the real
   pins (both entrypoints and the files they load, pinned by shape), and an inventory
   with any one required path dropped from `inputs` must be reported as missing exactly
   that path.
6. Each item-9 inventory's digest matches the manifest pin, envelope and signoff citation.

How the required set is derived
-------------------------------
No hardcoded triple: a hardcoded list that drifts from `check_env.sh` is a weaker guard
than none. The test walks the repository for a file named `check_env.sh` (exactly one
must exist -- ambiguous or absent is a failure), then reads the `json.load` targets out
of its bytes (`os.path.join(here, "pdk.json")` and `os.path.join(here,
"toolchain.json")` today), so a later edit that makes the script load a third pin file
is picked up without touching this test.

For item 2 no list is hardcoded either: the test parses each entrypoint with `ast` and
follows the two read shapes these scripts use -- `open(os.path.join(<anchor>, ...))`
in read mode (including `open(path or os.path.join(...))`), and
`importlib.util.spec_from_file_location(..., os.path.join(<anchor>, ...))` -- where `<anchor>` is a name the module builds from `__file__` through
`os.path.dirname` / `os.path.abspath` (`HERE`, `REPO`) or such an expression inline. A
join on any other base (the external PDK root the generator resolves from `sim/pdk.json`,
an argv path) is not a repository file and is skipped; a module loaded by path is walked
too, since it runs as part of the command. A read shape outside these two (pathlib, a
`yaml.load` over something other than `open`) is not seen -- extend `_read_kind` and
`_joined_repo_path` if a script adopts one.

Docstring conventions follow `characterization/test_citations.py`.
"""
import ast
import hashlib
import json
import os
import re
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Directory names the tree walk must never descend into: VCS metadata, the Loom
# worktree/scratch area (which contains a second full copy of this repository), virtual
# environments, dependency trees. All hidden directories are pruned, not just `.git`.
PRUNED_DIRS = {".loom", "node_modules", "sim/build", "target", "__pycache__"}

# `json.load(open(os.path.join(here, "pdk.json")))` in sim/check_env.sh: the loaded
# file's name, resolved against the script's own directory (`here`).
_JSON_TARGET = re.compile(r"""json\.load\(open\(os\.path\.join\(here,\s*["']([^"']+)["']\)\)\)""")

# The analog item-2 inventory (issue #362): its declared commands are the generator
# and the connectivity check, both local_only, so what the inventory pins is all CI
# ever re-hashes.
ITEM2_ANALOG_INV = "attest/item2_analog.json"

# `python3 [-I] path/to/script.py` in a declared command's argv: the entrypoint of a
# check, whether a bare argv (`["python3", "x.py", ...]`) or inside a `sh -c` string.
_PY_SCRIPT = re.compile(r"\bpython3?(?:\s+-[A-Za-z]+)*\s+((?:[\w.-]+/)*[\w.-]+\.py)\b")

# An `open()` mode that writes: the file is the script's output, not an input.
_WRITE_MODE = re.compile(r"[wax+]")


def _load(inv_rel):
    """Parse a repo-relative JSON file (an absolute path is taken as is)."""
    with open(os.path.join(REPO, inv_rel), encoding="utf-8") as fh:
        return json.load(fh)


def _is_trigger_candidate(rel_path):
    """True for an inventoried member whose bytes plausibly invoke check_env: a
    shell script, a Makefile or a make include. Decks, requests and Python
    modules are excluded -- their mentioning the string does not mean their
    cold start runs it."""
    base = os.path.basename(rel_path)
    return base.endswith(".sh") or base.endswith(".mk") or base == "Makefile"


def _read(rel_path):
    """Read a repo-relative file as text. Context-managed so a warning never
    buries a real failure."""
    with open(os.path.join(REPO, rel_path), encoding="utf-8") as fh:
        return fh.read()


def _inventories():
    """The item-9 inventory paths, sorted, repo-relative."""
    attest_dir = os.path.join(REPO, "attest")
    return sorted(
        os.path.join("attest", name)
        for name in os.listdir(attest_dir)
        if name.startswith("item9_") and name.endswith(".json")
    )


def _member_paths(inv_rel):
    """Paths an inventory pins, repo-relative, in listed order. Handles both member
    shapes: bare strings (digital) and {"path": ...} objects (analog)."""
    with open(os.path.join(REPO, inv_rel), encoding="utf-8") as fh:
        inv = json.load(fh)
    out = []
    for m in inv.get("testbenches", []):
        out.append(m["path"] if isinstance(m, dict) else m)
    return out


def _find_check_env_script():
    """The repo-relative path of check_env.sh, found by walking the tree.

    Returns a list so the caller can insist on exactly one: zero means the script
    moved or was deleted (every trigger is now dangling); more than one means the
    walk's pruning failed to keep copies out and the anchor is ambiguous.
    """
    hits = []
    for dirpath, dirnames, filenames in os.walk(REPO):
        dirnames[:] = [
            d for d in dirnames if d not in PRUNED_DIRS and not d.startswith(".")
        ]
        if "check_env.sh" in filenames:
            hits.append(os.path.relpath(os.path.join(dirpath, "check_env.sh"), REPO))
    return sorted(hits)


def _required_paths(script_rel):
    """check_env.sh itself plus the JSON files its bytes load, repo-relative.

    The load targets are read out of the script (os.path.join(here, "X") under a
    json.load), so the required set tracks the script instead of duplicating it here.
    """
    required = {script_rel}
    script_dir = os.path.dirname(script_rel)
    for name in _JSON_TARGET.findall(_read(script_rel)):
        required.add(os.path.normpath(os.path.join(script_dir, name)))
    return required


def _missing_required(inv_rel, script_rel):
    """Required paths the inventory fails to pin, sorted."""
    required = _required_paths(script_rel)
    pinned = set(_member_paths(inv_rel))
    return sorted(required - pinned)


# --- item 2, analog partition (issue #362) --------------------------------------
# The inventory's declared commands are local_only, so CI carries their outcome and
# re-hashes only what the inventory pins: every repo file those commands read has to
# be under `inputs`. Nothing below names a file; the set is read out of the scripts.

def _dotted(node):
    """`a.b.c` for a chain of attribute accesses on a bare name, else None."""
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        parts.append(node.id)
        return ".".join(reversed(parts))
    return None


def _module_anchors(tree, script_rel):
    """A resolver: name/expression -> the repo-relative path a script builds from
    `__file__` through `os.path.dirname` / `os.path.abspath` (`HERE`, `REPO`, or
    the same expression inline), or None when it is anything else. Anchors are
    evaluated on demand because a later one is usually defined from an earlier
    one (`REPO = os.path.dirname(os.path.dirname(HERE))`)."""
    assigned = {
        node.targets[0].id: node.value
        for node in tree.body
        if isinstance(node, ast.Assign)
        and len(node.targets) == 1
        and isinstance(node.targets[0], ast.Name)
    }
    memo = {}

    def resolve(expr):
        if isinstance(expr, ast.Call):
            dotted = _dotted(expr.func)
            if dotted == "os.path.abspath" and len(expr.args) == 1:
                return resolve(expr.args[0])
            if dotted == "os.path.dirname" and len(expr.args) == 1:
                inner = resolve(expr.args[0])
                return os.path.dirname(inner) if inner is not None else None
            return None
        if isinstance(expr, ast.Name):
            if expr.id == "__file__":
                return script_rel
            if expr.id in assigned and expr.id not in memo:
                memo[expr.id] = None  # a self-reference resolves to nothing rather than looping
                memo[expr.id] = resolve(assigned[expr.id])
            return memo.get(expr.id)
        return None

    return resolve


def _joined_repo_path(expr, anchors):
    """The normalized repo-relative path of `os.path.join(<anchor>, "seg", ...)`, or
    None when the base is not a repository anchor (a runtime variable, an external
    root), a segment is not a string literal, or the result leaves the repository."""
    if not (
        isinstance(expr, ast.Call)
        and _dotted(expr.func) == "os.path.join"
        and len(expr.args) >= 2
    ):
        return None
    base = anchors(expr.args[0])
    if base is None:
        return None
    segments = []
    for seg in expr.args[1:]:
        if not (isinstance(seg, ast.Constant) and isinstance(seg.value, str)):
            return None
        segments.append(seg.value)
    path = os.path.normpath(os.path.join(base, *segments))
    if os.path.isabs(path) or path == ".." or path.startswith(".." + os.sep):
        return None
    return path


def _read_kind(call):
    """"import" for importlib.util.spec_from_file_location(...), "read" for an
    open() that is not in a write mode, else None (not a file read this test
    recognises)."""
    dotted = _dotted(call.func)
    if dotted is None:
        return None
    if dotted.endswith("spec_from_file_location"):
        return "import"
    if dotted == "open":
        mode = (
            call.args[1]
            if len(call.args) > 1
            else next((k.value for k in call.keywords if k.arg == "mode"), None)
        )
        if (
            isinstance(mode, ast.Constant)
            and isinstance(mode.value, str)
            and _WRITE_MODE.search(mode.value)
        ):
            return None
        return "read"
    return None


def _script_reads(script_rel):
    """{repo-relative path: "import" | "read"} for every repository file
    `script_rel` opens or loads by path (import wins if a file is both)."""
    tree = ast.parse(_read(script_rel), filename=script_rel)
    anchors = _module_anchors(tree, script_rel)
    reads = {}
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        kind = _read_kind(node)
        if kind is None:
            continue
        for arg in node.args:
            # A caller-supplied path can fall back to a repository input.
            candidates = [arg]
            if isinstance(arg, ast.BoolOp) and isinstance(arg.op, ast.Or):
                candidates = arg.values
            for candidate in candidates:
                path = _joined_repo_path(candidate, anchors)
                if path and path != script_rel and (kind == "import" or path not in reads):
                    reads[path] = kind
    return reads


def _item2_entrypoints(inv_rel):
    """The `.py` scripts the inventory's declared check commands run -- every
    `python3 ... x.py` in a check's argv, bare or inside a `sh -c` string --
    repo-relative, in declaration order."""
    out = []
    for check in _load(inv_rel).get("checks", []):
        cwd = check.get("cwd", ".")
        for match in _PY_SCRIPT.findall(" ".join(check.get("argv", []))):
            path = os.path.normpath(os.path.join(cwd, match))
            if path not in out:
                out.append(path)
    return out


def _item2_inputs(inv_rel):
    """The inventory's declared `inputs`, repo-relative, in listed order (empty
    when it declares none)."""
    return list(_load(inv_rel).get("inputs", []))


def _item2_required_paths(inv_rel):
    """Everything the declared commands make the attested stream depend on: each
    entrypoint script, every repository file it reads, and -- because a module
    loaded by path runs as part of the command -- the same for every module so
    loaded, transitively. Sorted."""
    required = set()
    walked = set()
    todo = _item2_entrypoints(inv_rel)
    while todo:
        script = todo.pop()
        if script in walked:
            continue
        walked.add(script)
        required.add(script)
        for path, kind in sorted(_script_reads(script).items()):
            required.add(path)
            if kind == "import" and path not in walked:
                todo.append(path)
    return sorted(required)


def _missing_item2_inputs(inv_rel):
    """Required paths the item-2 inventory fails to pin under `inputs`, sorted."""
    return sorted(set(_item2_required_paths(inv_rel)) - set(_item2_inputs(inv_rel)))


class TestRuleEnforced(unittest.TestCase):
    """The scope-decision rule, per inventory: reach check_env -> pin its inputs."""

    def test_each_triggering_inventory_pins_the_check_env_inputs(self):
        scripts = _find_check_env_script()
        self.assertEqual(
            1,
            len(scripts),
            f"expected exactly one check_env.sh in the tree, found {scripts}",
        )
        script = scripts[0]
        for inv in _inventories():
            with self.subTest(inventory=inv):
                members = _member_paths(inv)
                triggers = [
                    m
                    for m in members
                    if _is_trigger_candidate(m) and "check_env" in _read(m)
                ]
                missing = _missing_required(inv, script)
                self.assertEqual(
                    [],
                    missing,
                    f"{inv} reaches check_env (through {triggers}) but does not pin: "
                    f"{missing}. An item-9 inventory pins every repo file its own "
                    "declared cold start reads; without the pin, an edit to the file "
                    "changes what the attested bench computes without moving any "
                    "hashed byte, and the klt signoff gate stays green.",
                )


class TestGuardNotVacuous(unittest.TestCase):
    """The rule must actually bite somewhere, and its anchor must be unambiguous."""

    def test_at_least_one_inventory_triggers_the_rule(self):
        scripts = _find_check_env_script()
        self.assertEqual(1, len(scripts), f"check_env.sh not found uniquely: {scripts}")
        triggered = []
        for inv in _inventories():
            members = _member_paths(inv)
            if any(
                _is_trigger_candidate(m) and "check_env" in _read(m) for m in members
            ):
                triggered.append(inv)
        self.assertTrue(
            triggered,
            "no item-9 inventory reaches check_env, so the inventory-inputs rule "
            "enforces nothing; either the cold starts changed (update this test's "
            "rule) or the inventories lost the entrypoints",
        )

    def test_required_set_covers_the_script_and_its_json_loads(self):
        """Smoke check that the derivation found the real pins, not an empty set."""
        (script,) = _find_check_env_script()
        required = _required_paths(script)
        self.assertIn(script, required)
        self.assertGreaterEqual(
            len(required),
            3,
            f"check_env.sh loads {len(required) - 1} JSON file(s); if the script "
            "stopped loading pins, update this test",
        )
        self.assertEqual(
            {"sim/check_env.sh", "sim/pdk.json", "sim/toolchain.json"},
            required,
            "check_env.sh's derived input set changed; the rule is path-independent "
            "but this smoke check pins the shape",
        )


class TestItem2AnalogInputsPinWhatTheGeneratorReads(unittest.TestCase):
    """The item-2 rule (issue #362): the declared commands are local_only, so
    CI never re-runs them -- it carries their outcome and re-hashes what the
    inventory pins. Every repo file those commands read must be under `inputs`."""

    def test_every_file_the_declared_commands_read_is_an_input(self):
        missing = _missing_item2_inputs(ITEM2_ANALOG_INV)
        self.assertEqual(
            [],
            missing,
            f"{ITEM2_ANALOG_INV}: its declared commands read {missing}, which `inputs` "
            "does not pin. Both checks are local_only, so CI carries their committed "
            "outcome without re-running them: an edit to an unpinned input changes "
            "what regenerate-byte-identical would compute while the klt signoff gate "
            "stays green. List the file under `inputs` and re-attest item 2.",
        )

    def test_removing_a_required_input_is_reported(self):
        """The rule bites, per file: an inventory with any one required path
        dropped from `inputs` is reported as missing exactly that path."""
        inputs = _item2_inputs(ITEM2_ANALOG_INV)
        required = _item2_required_paths(ITEM2_ANALOG_INV)
        self.assertEqual(
            [],
            sorted(set(required) - set(inputs)),
            "precondition: the committed inventory is complete",
        )
        inventory = _load(ITEM2_ANALOG_INV)
        for drop in required:
            with self.subTest(drop=drop):
                inventory["inputs"] = [p for p in inputs if p != drop]
                with tempfile.TemporaryDirectory() as tmp:
                    trimmed = os.path.join(tmp, "item2_analog.json")
                    with open(trimmed, "w", encoding="utf-8") as fh:
                        json.dump(inventory, fh)
                    self.assertEqual([drop], _missing_item2_inputs(trimmed))

    def test_derivation_found_the_real_pins(self):
        """Smoke check that pins the shape, as the item-9 rule does: the walk
        reads the real scripts and finds both entrypoints and the files they
        load -- not an empty or entrypoint-only set, which would let a dropped
        data file pass the rule above unnoticed."""
        self.assertEqual(
            {
                "layout/gen/gen_osc_bank.py",
                "layout/gen/check_connectivity.py",
                "layout/gen/osc_subth_divider.json",
                "layout/gen/mim_cap.py",
                "layout/gen/osc_wire_load_model.json",
                "layout/gen/pdk_cells.json",
                "sim/pdk.json",
                "design/osc_bank/gen_schematics.py",
            },
            set(_item2_required_paths(ITEM2_ANALOG_INV)),
            "the generator scripts' repository reads changed: add the new file to "
            "`inputs` in attest/item2_analog.json, re-attest item 2, and update this shape",
        )


class TestInventoriedPathsExist(unittest.TestCase):
    """Every inventoried path must exist at HEAD -- the cheap typo check."""

    def test_all_inventoried_paths_exist(self):
        pinned = [(inv, path) for inv in _inventories() for path in _member_paths(inv)]
        pinned += [(ITEM2_ANALOG_INV, path) for path in _item2_inputs(ITEM2_ANALOG_INV)]
        for inv, path in pinned:
            with self.subTest(inventory=inv, path=path):
                self.assertTrue(
                    os.path.exists(os.path.join(REPO, path)),
                    f"{inv} pins '{path}', which does not exist at HEAD: a typo "
                    "would make the attestation hash nothing while appearing to "
                    "pin the file",
                )


class TestItem9EvidencePins(unittest.TestCase):
    def test_item9_inventory_digest_matches_all_citations(self):
        manifest = _load("manifests/sky130-process-monitor.json")["evidence"]
        signoff = _load("manifests/sky130-process-monitor.signoff.json")
        signoff_items = {
            item["partition"]: item for item in signoff["items"] if item["id"] == 9
        }

        for inventory in _inventories():
            partition = os.path.basename(inventory).removeprefix("item9_").removesuffix(".json")
            evidence = manifest[f"9.{partition}"]
            envelope = _load(evidence["file"])["provenance"]["input"]
            citation = signoff_items[partition]["citation"] or {}
            with open(os.path.join(REPO, inventory), "rb") as fh:
                digest = "sha256:" + hashlib.sha256(fh.read()).hexdigest()

            pins = {
                "manifest": evidence["content_hash"],
                "envelope": envelope["content_hash"],
                "signoff record": citation.get("content_hash"),
            }
            for source, pin in pins.items():
                with self.subTest(partition=partition, source=source):
                    self.assertEqual(
                        digest, pin,
                        f"{source} has a stale {inventory} digest. "
                        f"Run attest/regen-item9.sh {partition} and sync the manifest and signoff record.",
                    )


if __name__ == "__main__":
    unittest.main(verbosity=2)
