"""Support script for the sky130A_mr.drc run on the readout stream (issue #461).

  rules DECK GDS [--report R]  count the deck's rule categories from its source,
                               list the groups left off and the rules that read
                               an empty layer; with --report, require the run's
                               category set to equal the source-derived one
  plant GDS OUTDIR             write the two planted-error scratch copies

Needs the `klayout` Python module. It reads the deck as text and does not run it.
"""
import argparse
import ast
import json
import pathlib
import re
import sys

import klayout.db as db

# The switch set of the committed run (drc/README.md states every variable).
SWITCHES = {"FEOL": True, "BEOL": True, "OFFGRID": True, "SEAL": True,
            "FLOATING_MET": False, "SRAM_EXCLUDE": False,
            "backend_flow = AL": True}
# Rules that fire only on an edge crossing the areaid:ce (81/2) boundary. With
# no marker they cannot fire, which the layer-emptiness walk below cannot see.
CROSS_CE = {"difftap.1", "difftap.1_b"}


def statements(source):
    """Yield (gates, statement) with Ruby continuation lines joined."""
    stack, buf, depth = [], [], 0
    for raw in source.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip())
        if depth == 0:
            if buf and (line.startswith(".") or buf[-1].endswith(("=", "."))):
                pass
            else:
                if buf:
                    yield [g[1:] for g in stack], " ".join(buf)
                    buf = []
                opening = re.match(r"if (.+)$", line)
                if opening:
                    stack.append((indent, opening[1].strip(), True))
                    continue
                if stack and indent == stack[-1][0] and line == "else":
                    stack[-1] = (indent, stack[-1][1], False)
                    continue
                if stack and indent == stack[-1][0] and re.match(r"end\b", line):
                    stack.pop()
                    continue
        buf.append(line)
        bare = re.sub(r'"[^"]*"', '""', line)
        depth += sum(bare.count(c) for c in "([") - sum(bare.count(c) for c in ")]")
    if buf:
        yield [g[1:] for g in stack], " ".join(buf)


def parse(statement):
    text = re.sub(r"\.(and|or|not)\b", r".\1_", statement)
    text = re.sub(r"(\d)\.(um|dbu)\b", r"\1", text)
    text = re.sub(r"(\d)\.\.(\d)", r"\1, \2", text)
    try:
        return ast.parse(text).body[0]
    except SyntaxError:
        return None


def evaluate(node, env, drawn):
    """True when the expression's layer is necessarily empty on this stream."""
    if isinstance(node, ast.Name):
        return env.get(node.id, False)
    if isinstance(node, ast.Attribute):
        return evaluate(node.value, env, drawn)
    if not isinstance(node, ast.Call):
        return False
    func, args = node.func, node.args
    name = func.id if isinstance(func, ast.Name) else func.attr
    if name in ("input", "polygons") and args:
        spec = args[0]
        if len(args) == 2:
            return (args[0].value, args[1].value) not in drawn
        if isinstance(spec, ast.Name) and isinstance(env.get("$" + spec.id), tuple):
            return env["$" + spec.id] not in drawn
    if not isinstance(func, ast.Attribute):
        return False
    receiver = evaluate(func.value, env, drawn)
    if name == "or_":
        return receiver and evaluate(args[0], env, drawn)
    if name in ("and_", "inside", "inside_part", "interacting", "enclosing",
                "separation"):
        return receiver or evaluate(args[0], env, drawn)
    return receiver


def analyze(deck_text, drawn):
    """Return {category: {"off": gates, "empty": bool}} for every output call."""
    env, calls = {}, []
    for gates, statement in statements(deck_text):
        active = all(SWITCHES.get(cond, True) == branch for cond, branch in gates)
        off = sorted({c for c, b in gates if SWITCHES.get(c, True) != b})
        tree = parse(statement)
        if tree is None:
            if ".output(" in statement:
                sys.exit(f"cannot parse rule: {statement}")
            continue
        value = getattr(tree, "value", None)
        if isinstance(tree, ast.Assign) and active:
            target = tree.targets[0]
            if not isinstance(target, ast.Name):
                continue
            wildcard = isinstance(value, ast.Constant) and re.fullmatch(
                r"(\d+)/(\d+)", str(value.value))
            if wildcard:
                env["$" + target.id] = (int(wildcard[1]), int(wildcard[2]))
            else:
                env[target.id] = evaluate(value, env, drawn)
        elif (isinstance(value, ast.Call) and isinstance(value.func, ast.Attribute)
              and value.func.attr == "output"):
            name = value.args[0].value
            empty = evaluate(value.func.value, env, drawn) or name in CROSS_CE
            calls.append((name, active, off, empty))
    categories = {}
    for name, active, off, empty in calls:
        if active:
            seen = categories.setdefault(name, {"calls": 0, "empty": True})
            seen["calls"] += 1
            seen["empty"] &= empty
    disabled = {name: off for name, active, off, _ in calls
                if not active and name not in categories}
    return categories, disabled


def drawn_layers(gds, top):
    layout = db.Layout()
    layout.read(gds)
    cell = layout.cell(top)
    found = set()
    for index in layout.layer_indexes():
        if not db.Region(cell.begin_shapes_rec(index)).is_empty():
            info = layout.get_info(index)
            found.add((info.layer, info.datatype))
    return found


def rules(args):
    deck = pathlib.Path(args.deck).read_text()
    drawn = drawn_layers(args.gds, "readout")
    categories, disabled = analyze(deck, drawn)
    empty = [name for name, c in categories.items() if c["empty"]]
    read = {(int(a), int(b)) for a, b in re.findall(
        r"(?:polygons|input)\((\d+), (\d+)\)", deck)}
    read |= {(int(a), int(b)) for a, b in re.findall(
        r'_wildcard = "(\d+)/(\d+)"', deck)}
    print(f"categories declared by source: {len(categories)}")
    print(f"output calls: {sum(c['calls'] for c in categories.values())}")
    print(f"categories on drawn layers: {len(categories) - len(empty)}")
    print(f"categories reading an empty layer: {len(empty)}")
    print(" ", " ".join(empty))
    print(f"categories switched off: {len(disabled)}")
    for name, off in disabled.items():
        print(f"  {name} ({', '.join(off)})")
    print("drawn layers no rule reads:",
          " ".join(f"{a}/{b}" for a, b in sorted(drawn - read)))
    if args.report:
        report = json.loads(pathlib.Path(args.report).read_text())
        run = set(report["coverage"]["rule_categories"])
        if run != set(categories):
            sys.exit(f"MISMATCH source-only={sorted(set(categories) - run)} "
                     f"run-only={sorted(run - set(categories))}")
        print(f"report category set equals source-derived set ({len(run)})")


def plant(args):
    """One spacing error (BEOL) and one width error (FEOL), one per copy.

    Both go in the bottom margin of the die, where the stream has no conductor.
    """
    out = pathlib.Path(args.outdir)
    plants = {
        # Two met1 squares 0.10 um apart; m1.2 requires 0.14 um.
        "planted-m1-spacing": (68, [(1.0, 1.0, 1.4, 1.4), (1.5, 1.0, 1.9, 1.4)]),
        # A 0.10 um wide poly bar; poly.1a requires 0.15 um.
        "planted-poly-width": (66, [(3.0, 1.0, 3.1, 2.0)]),
    }
    for stem, (layer, boxes) in plants.items():
        layout = db.Layout()
        layout.read(args.gds)
        shapes = layout.cell("readout").shapes(layout.layer(layer, 20))
        for box in boxes:
            shapes.insert(db.DBox(*box))
        layout.write(str(out / f"readout.{stem}.gds"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(required=True)
    one = sub.add_parser("rules")
    one.add_argument("deck")
    one.add_argument("gds")
    one.add_argument("--report")
    one.set_defaults(run=rules)
    two = sub.add_parser("plant")
    two.add_argument("gds")
    two.add_argument("outdir")
    two.set_defaults(run=plant)
    args = parser.parse_args()
    args.run(args)


if __name__ == "__main__":
    main()
