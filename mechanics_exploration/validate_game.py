#!/usr/bin/env python3
"""Validate a chain-game content file.

Usage: python3 validate_game.py GAME.json [--schema game-schema.json] [-v]

Three kinds of error are reported, each with its location:
  STRUCTURE  the file does not match game-schema.json (checking stops here)
  SEMANTIC   references, types and operators are wrong
  CHAIN      an example chain breaks or does not give the expected result
Exit code 0 = valid, 1 = errors, 2 = file could not be read.
"""
import argparse
import copy
import json
import math
import re
import sys
from pathlib import Path

try:
    from jsonschema import Draft202012Validator
except ImportError:
    sys.exit("Missing library: pip install jsonschema")

NUMERIC = {"number", "integer"}
ARITH = {"add", "subtract", "multiply", "divide"}
ORDER_OPS = {"above", "at_least", "below", "at_most"}
BUILTIN = {"parts"}  # pseudo-property: the entity's list of parts
TEMPLATE = re.compile(r"\{([a-z][a-z0-9_]*)\}")


def where(path):
    return "/" + "/".join(str(p) for p in path) if path else "/"


def value_ok(ptype, prop, v):
    """Does literal v fit property definition prop?"""
    if ptype == "number":
        return isinstance(v, (int, float)) and not isinstance(v, bool)
    if ptype == "integer":
        return isinstance(v, int) and not isinstance(v, bool)
    if ptype == "boolean":
        return isinstance(v, bool)
    if ptype == "text":
        return isinstance(v, str)
    if ptype == "choice":
        return isinstance(v, str) and v in prop.get("choices", [])
    return False


class Validator:
    def __init__(self, game):
        self.g = game
        self.errors = []
        self.props = game["properties"]
        self.ents = game["entities"]
        self.ops = game["operations"]

    def err(self, kind, path, msg):
        self.errors.append(f"{kind:9}  {where(path)}: {msg}")

    # ---------- properties ----------
    def check_properties(self):
        for pid, p in self.props.items():
            path = ["properties", pid]
            t = p["type"]
            if t not in NUMERIC and ("min" in p or "max" in p):
                self.err("SEMANTIC", path, f"min/max only allowed on number or integer, not {t}")
            if "min" in p and "max" in p and p["min"] > p["max"]:
                self.err("SEMANTIC", path, "min is larger than max")
            if "default" in p:
                self.check_literal(path + ["default"], pid, p["default"])
            if pid in BUILTIN:
                self.err("SEMANTIC", path, f"'{pid}' is reserved")

    def check_literal(self, path, pid, v):
        p = self.props[pid]
        if not value_ok(p["type"], p, v):
            want = f"one of {p['choices']}" if p["type"] == "choice" else p["type"]
            self.err("SEMANTIC", path, f"value {json.dumps(v)} is wrong for '{pid}' (expects {want})")
            return
        if p["type"] in NUMERIC:
            if "min" in p and v < p["min"]:
                self.err("SEMANTIC", path, f"value {v} is below min {p['min']} of '{pid}'")
            if "max" in p and v > p["max"]:
                self.err("SEMANTIC", path, f"value {v} is above max {p['max']} of '{pid}'")

    # ---------- entities ----------
    def check_entities(self):
        for eid, e in self.ents.items():
            path = ["entities", eid]
            for pid, v in e["properties"].items():
                if pid not in self.props:
                    self.err("SEMANTIC", path + ["properties", pid], f"unknown property '{pid}'")
                else:
                    self.check_literal(path + ["properties", pid], pid, v)
            for i, part in enumerate(e.get("parts", [])):
                if part not in self.ents:
                    self.err("SEMANTIC", path + ["parts", i], f"unknown entity '{part}'")
            op_id = e.get("operation")
            if op_id is None:
                continue
            if op_id not in self.ops:
                self.err("SEMANTIC", path + ["operation"], f"unknown operation '{op_id}'")
                continue
            self.check_entity_settings(path, e, op_id)
        self.check_part_cycles()

    def check_entity_settings(self, path, e, op_id):
        op = self.ops[op_id]
        decl = op.get("settings", {})
        given = e.get("settings", {})
        for sid, v in given.items():
            sp = path + ["settings", sid]
            if sid not in decl:
                self.err("SEMANTIC", sp, f"operation '{op_id}' has no setting '{sid}'")
                continue
            self.check_setting_value(sp, decl[sid]["type"], v)
        for sid, d in decl.items():
            if sid not in given and "default" not in d:
                self.err("SEMANTIC", path + ["settings"], f"missing setting '{sid}' needed by operation '{op_id}'")
        # settings used where a number property or a non-zero divisor is required
        merged = {k: d.get("default") for k, d in decl.items()}
        merged.update(given)
        for i, eff in enumerate(op["effects"] + op.get("partial_effects", [])):
            if eff["do"] in ARITH and isinstance(eff.get("property"), dict):
                pid = merged.get(eff["property"]["setting"])
                if pid in self.props and self.props[pid]["type"] not in NUMERIC:
                    self.err("SEMANTIC", path + ["settings", eff["property"]["setting"]],
                             f"'{pid}' is not a number property, but operation '{op_id}' does arithmetic on it")
            if eff["do"] == "divide" and isinstance(eff["value"], dict) and "setting" in eff["value"]:
                if merged.get(eff["value"]["setting"]) == 0:
                    self.err("SEMANTIC", path + ["settings", eff["value"]["setting"]], "divides by zero")

    def check_setting_value(self, path, stype, v):
        ok = {
            "number": isinstance(v, (int, float)) and not isinstance(v, bool),
            "integer": isinstance(v, int) and not isinstance(v, bool),
            "text": isinstance(v, str),
            "property": isinstance(v, str) and v in self.props,
        }[stype]
        if not ok:
            want = "an existing property id" if stype == "property" else stype
            self.err("SEMANTIC", path, f"value {json.dumps(v)} is wrong (expects {want})")

    def check_part_cycles(self):
        state = {}

        def visit(eid, trail):
            if state.get(eid) == "done" or eid not in self.ents:
                return
            if state.get(eid) == "active":
                self.err("SEMANTIC", ["entities", eid, "parts"], "parts loop back: " + " -> ".join(trail + [eid]))
                return
            state[eid] = "active"
            for p in self.ents[eid].get("parts", []):
                visit(p, trail + [eid])
            state[eid] = "done"

        for eid in self.ents:
            visit(eid, [])

    # ---------- operations ----------
    def check_operations(self):
        for oid, op in self.ops.items():
            self.check_operation(oid, op)

    def prop_type(self, path, ref, settings, allow_builtin=False):
        """Resolve a property reference; return its type or None (error already reported)."""
        if isinstance(ref, dict):
            sid = ref["setting"]
            if sid not in settings:
                self.err("SEMANTIC", path, f"unknown setting '{sid}'")
            elif settings[sid]["type"] != "property":
                self.err("SEMANTIC", path, f"setting '{sid}' must have type 'property' to name a property")
            return "any"  # actual property is checked per entity
        if allow_builtin and ref in BUILTIN:
            return "parts"
        if ref not in self.props:
            self.err("SEMANTIC", path, f"unknown property '{ref}'")
            return None
        return self.props[ref]["type"]

    def value_type(self, path, val, settings, inputs):
        """Return the type of a value expression, or None on error."""
        if isinstance(val, dict) and "setting" in val:
            sid = val["setting"]
            if sid not in settings:
                self.err("SEMANTIC", path, f"unknown setting '{sid}'")
                return None
            return settings[sid]["type"]
        if isinstance(val, dict):
            if val["input"] not in inputs:
                self.err("SEMANTIC", path, f"unknown input '{val['input']}'")
                return None
            return self.prop_type(path, val["property"], settings)
        if isinstance(val, bool):
            return "boolean"
        if isinstance(val, (int, float)):
            return "integer" if isinstance(val, int) else "number"
        return "text"

    def compatible(self, have, want):
        if None in (have, want) or "any" in (have, want):
            return True
        if want == "number":
            return have in NUMERIC
        if want == "choice":
            return have == "text"
        if want == "integer":
            return have == "integer"
        return have == want

    def check_operation(self, oid, op):
        base = ["operations", oid]
        settings = op.get("settings", {})
        for sid, s in settings.items():
            if "default" in s:
                self.check_setting_value(base + ["settings", sid, "default"], s["type"], s["default"])

        names = [i["name"] for i in op["inputs"]]
        inputs = set(names)
        for n in {n for n in names if names.count(n) > 1}:
            self.err("SEMANTIC", base + ["inputs"], f"input name '{n}' used twice")
        froms = [i["from"] for i in op["inputs"]]
        if froms.count("chain") != 1:
            self.err("SEMANTIC", base + ["inputs"], f"needs exactly one input from 'chain', found {froms.count('chain')}")
        if froms.count("self") > 1:
            self.err("SEMANTIC", base + ["inputs"], "at most one input may be 'self'")

        for i, c in enumerate(op["requires"]):
            p = base + ["requires", i]
            if c["input"] not in inputs:
                self.err("SEMANTIC", p + ["input"], f"unknown input '{c['input']}'")
            t = self.prop_type(p + ["property"], c["property"], settings, allow_builtin=True)
            if c["is"] in ORDER_OPS and t not in (None, "any") and t not in NUMERIC:
                self.err("SEMANTIC", p + ["is"], f"'{c['is']}' needs a number property, '{c['property']}' is {t}")
            if c["is"] in ("equal", "not_equal") and t == "parts":
                self.err("SEMANTIC", p + ["is"], "'parts' can only be checked with present/absent")
            if "value" in c:
                vt = self.value_type(p + ["value"], c["value"], settings, inputs)
                if t not in ("parts",) and not self.compatible(vt, t):
                    self.err("SEMANTIC", p + ["value"], f"value type {vt} does not match property type {t}")
                if t == "choice" and not isinstance(c["value"], dict) and c["value"] not in self.props[c["property"]]["choices"]:
                    self.err("SEMANTIC", p + ["value"], f"'{c['value']}' is not a choice of '{c['property']}'")

        if any(c["else"] == "partial" for c in op["requires"]) and "partial_effects" not in op:
            self.err("SEMANTIC", base, "has 'partial' checks but no partial_effects")
        if "partial_effects" in op and not any(c["else"] == "partial" for c in op["requires"]):
            self.err("SEMANTIC", base + ["partial_effects"], "never used: no check has else 'partial'")

        scope = self.check_effects(base + ["effects"], op["effects"], settings, inputs)
        if "partial_effects" in op:
            pscope = self.check_effects(base + ["partial_effects"], op["partial_effects"], settings, inputs)
            for i, n in enumerate(op["output"]):
                if n not in pscope:
                    self.err("SEMANTIC", base + ["output", i], f"'{n}' is not produced by partial_effects")
        for i, n in enumerate(op["output"]):
            if n not in scope:
                self.err("SEMANTIC", base + ["output", i], f"'{n}' is not an input or a result of the effects")
            if op["output"].count(n) > 1:
                self.err("SEMANTIC", base + ["output", i], f"'{n}' listed twice")

    def check_effects(self, base, effects, settings, inputs):
        scope = set(inputs)

        def need(path, name):
            if name not in scope:
                self.err("SEMANTIC", path, f"'{name}' is not an input or an earlier result")

        def numeric_props(path, plist):
            for j, pid in enumerate(plist):
                t = self.prop_type(path + [j], pid, settings)
                if t and t not in NUMERIC:
                    self.err("SEMANTIC", path + [j], f"'{pid}' is not a number property")

        def template(path, text):
            for name in TEMPLATE.findall(text):
                need(path, name)

        for i, e in enumerate(effects):
            p = base + [i]
            d = e["do"]
            if "target" in e:
                need(p + ["target"], e["target"])
            if d in ARITH or d == "set" or d == "unset":
                t = self.prop_type(p + ["property"], e["property"], settings)
                if d in ARITH and t not in (None, "any") and t not in NUMERIC:
                    self.err("SEMANTIC", p + ["property"], f"'{d}' needs a number property, '{e['property']}' is {t}")
                if "value" in e:
                    vt = self.value_type(p + ["value"], e["value"], settings, inputs)
                    want = "number" if d in ARITH else t
                    if not self.compatible(vt, want):
                        self.err("SEMANTIC", p + ["value"], f"value type {vt} does not match {want}")
                    if d == "set" and t == "choice" and isinstance(e["value"], str) \
                            and e["value"] not in self.props[e["property"]]["choices"]:
                        self.err("SEMANTIC", p + ["value"], f"'{e['value']}' is not a choice of '{e['property']}'")
                if d == "divide" and e["value"] == 0:
                    self.err("SEMANTIC", p + ["value"], "divides by zero")
            elif d == "split":
                vt = self.value_type(p + ["count"], e["count"], settings, inputs)
                if vt not in (None, "integer", "number", "any"):
                    self.err("SEMANTIC", p + ["count"], f"count must be a number, got {vt}")
                numeric_props(p + ["share"], e.get("share", []))
                template(p + ["name"], e.get("name", ""))
            elif d == "combine":
                for j, n in enumerate(e["inputs"]):
                    need(p + ["inputs", j], n)
                numeric_props(p + ["sum"], e.get("sum", []))
                template(p + ["name"], e["name"])
            elif d == "create":
                for pid, v in e.get("properties", {}).items():
                    t = self.prop_type(p + ["properties", pid], pid, settings)
                    vt = self.value_type(p + ["properties", pid], v, settings, inputs)
                    if t and not self.compatible(vt, t):
                        self.err("SEMANTIC", p + ["properties", pid], f"value type {vt} does not match {t}")
                    elif t == "choice" and isinstance(v, str) and v not in self.props[pid]["choices"]:
                        self.err("SEMANTIC", p + ["properties", pid], f"'{v}' is not a choice of '{pid}'")
                if "copy" in e:
                    need(p + ["copy", "from"], e["copy"]["from"])
                    for j, pid in enumerate(e["copy"]["properties"]):
                        self.prop_type(p + ["copy", "properties", j], pid, settings)
                template(p + ["name"], e["name"])
            elif d == "separate":
                numeric_props(p + ["property"], [e["property"]])
                vt = self.value_type(p + ["limit"], e["limit"], settings, inputs)
                if vt not in (None, "integer", "number", "any"):
                    self.err("SEMANTIC", p + ["limit"], f"limit must be a number, got {vt}")

            for key in ("as", "below_as", "rest_as"):
                if key in e:
                    if e[key] in scope:
                        self.err("SEMANTIC", p + [key], f"name '{e[key]}' is already used")
                    scope.add(e[key])
        return scope

    # ---------- chains ----------
    def check_chains(self):
        for ci, ch in enumerate(self.g.get("chains", [])):
            base = ["chains", ci]
            ok = True
            if ch["start"] not in self.ents:
                self.err("SEMANTIC", base + ["start"], f"unknown entity '{ch['start']}'")
                ok = False
            for si, st in enumerate(ch["steps"]):
                sp = base + ["steps", si]
                e = self.ents.get(st["entity"])
                if e is None:
                    self.err("SEMANTIC", sp + ["entity"], f"unknown entity '{st['entity']}'")
                    ok = False
                    continue
                if "operation" not in e or e["operation"] not in self.ops:
                    self.err("SEMANTIC", sp + ["entity"], f"'{st['entity']}' has no usable operation")
                    ok = False
                    continue
                slots = {i["name"] for i in self.ops[e["operation"]]["inputs"] if i["from"] == "slot"}
                given = st.get("slots", {})
                for s in slots - set(given):
                    self.err("SEMANTIC", sp + ["slots"], f"slot '{s}' is not filled")
                    ok = False
                for s, eid in given.items():
                    if s not in slots:
                        self.err("SEMANTIC", sp + ["slots", s], f"operation '{e['operation']}' has no slot '{s}'")
                        ok = False
                    if eid not in self.ents:
                        self.err("SEMANTIC", sp + ["slots", s], f"unknown entity '{eid}'")
                        ok = False
            if ok:
                Runner(self).run_chain(base, ch)

    def run(self):
        self.check_properties()
        self.check_entities()
        self.check_operations()
        if not self.errors:  # chains are only simulated on otherwise valid content
            self.check_chains()
        return self.errors


class Runner:
    """Minimal reference evaluator. It shows the format can be run with general rules;
    it is not the game engine."""

    def __init__(self, v):
        self.v = v
        self.props = v.props
        self.trace = []

    def make(self, eid):
        e = self.v.ents[eid]
        return {"name": e["name"], "props": copy.deepcopy(e["properties"]),
                "parts": [self.make(p) for p in e.get("parts", [])]}

    def get(self, thing, pid):
        if pid == "parts":
            return thing["parts"] or None
        if pid in thing["props"]:
            return thing["props"][pid]
        return self.props.get(pid, {}).get("default")

    def resolve(self, val, settings, bound):
        if isinstance(val, dict) and "setting" in val:
            return settings[val["setting"]]
        if isinstance(val, dict):
            return self.get(bound[val["input"]], self.pid(val["property"], settings))
        return val

    def pid(self, ref, settings):
        return settings[ref["setting"]] if isinstance(ref, dict) else ref

    def store(self, thing, pid, value):
        p = self.props[pid]
        if p["type"] in NUMERIC and value is not None:
            if "min" in p:
                value = max(p["min"], value)
            if "max" in p:
                value = min(p["max"], value)
            if p["type"] == "integer":
                value = math.floor(value)
        if value is None:
            thing["props"].pop(pid, None)
        else:
            thing["props"][pid] = value

    def name(self, text, scope):
        return TEMPLATE.sub(lambda m: scope[m.group(1)]["name"] if isinstance(scope[m.group(1)], dict)
                            else scope[m.group(1)][0]["name"], text)

    def apply(self, op, settings, bound):
        """Return (result, outputs). result is works / partial / incompatible."""
        result = "works"
        for c in op["requires"]:
            have = self.get(bound[c["input"]], self.pid(c["property"], settings))
            want = self.resolve(c.get("value"), settings, bound) if "value" in c else None
            test = {
                "present": lambda: have is not None, "absent": lambda: have is None,
                "equal": lambda: have == want, "not_equal": lambda: have != want,
                "above": lambda: have > want, "at_least": lambda: have >= want,
                "below": lambda: have < want, "at_most": lambda: have <= want,
            }[c["is"]]
            ok = test() if c["is"] in ("present", "absent", "equal", "not_equal") or \
                (have is not None and want is not None) else False
            if not ok:
                if c["else"] == "incompatible":
                    return "incompatible", None
                result = "partial"
        effects = op["effects"] if result == "works" else op.get("partial_effects", [])
        scope = {k: copy.deepcopy(t) for k, t in bound.items()}
        for e in effects:
            d = e["do"]
            if d in ARITH:
                pid = self.pid(e["property"], settings)
                cur = self.get(scope[e["target"]], pid)
                x = self.resolve(e["value"], settings, scope)
                if cur is None or x is None or (d == "divide" and x == 0):
                    return "incompatible", None
                new = {"add": cur + x, "subtract": cur - x, "multiply": cur * x, "divide": cur / x}[d]
                self.store(scope[e["target"]], pid, new)
            elif d == "set":
                self.store(scope[e["target"]], self.pid(e["property"], settings),
                           self.resolve(e["value"], settings, scope))
            elif d == "unset":
                scope[e["target"]]["props"].pop(self.pid(e["property"], settings), None)
            elif d == "split":
                src = scope[e["target"]]
                n = int(self.resolve(e["count"], settings, scope))
                if n < 1:
                    return "incompatible", None
                pieces = []
                for _ in range(n):
                    piece = copy.deepcopy(src)
                    piece["name"] = self.name(e.get("name", "{" + e["target"] + "}"), scope)
                    for pid in e.get("share", []):
                        if pid in piece["props"]:
                            self.store(piece, pid, piece["props"][pid] / n)
                    pieces.append(piece)
                scope[e["as"]] = pieces
            elif d == "combine":
                things = [scope[n] for n in e["inputs"]]
                props = {}
                for pid in set().union(*(t["props"] for t in things)):
                    vals = [t["props"].get(pid) for t in things]
                    if pid in e.get("sum", []):
                        props[pid] = sum(v for v in vals if v is not None)
                    elif all(v == vals[0] for v in vals):
                        props[pid] = vals[0]  # shared value is kept; differing values are dropped
                scope[e["as"]] = {"name": self.name(e["name"], scope), "props": props,
                                  "parts": copy.deepcopy(things)}
            elif d == "create":
                new = {"name": self.name(e["name"], scope), "props": {}, "parts": []}
                if "copy" in e:
                    for pid in e["copy"]["properties"]:
                        if pid in scope[e["copy"]["from"]]["props"]:
                            new["props"][pid] = scope[e["copy"]["from"]]["props"][pid]
                for pid, v in e.get("properties", {}).items():
                    self.store(new, pid, self.resolve(v, settings, scope))
                scope[e["as"]] = new
            elif d == "separate":
                src = scope[e["target"]]
                limit = self.resolve(e["limit"], settings, scope)
                below = [p for p in src["parts"] if self.get(p, e["property"]) is not None
                         and self.get(p, e["property"]) < limit]
                rest = [p for p in src["parts"] if p not in below]
                for key, group in ((e["below_as"], below), (e["rest_as"], rest)):
                    if len(group) == 1:
                        scope[key] = group[0]
                    else:
                        scope[key] = [] if not group else {"name": src["name"], "props": copy.deepcopy(src["props"]), "parts": group}
        out = []
        for n in op["output"]:
            val = scope[n]
            out.extend(val if isinstance(val, list) else [val])
        return result, out

    def run_chain(self, base, ch):
        items = [self.make(ch["start"])]
        for si, st in enumerate(ch["steps"]):
            ent = self.v.ents[st["entity"]]
            op = self.v.ops[ent["operation"]]
            settings = {k: d.get("default") for k, d in op.get("settings", {}).items()}
            settings.update(ent.get("settings", {}))
            results, nxt = [], []
            for item in items:
                bound = {}
                for inp in op["inputs"]:
                    bound[inp["name"]] = (item if inp["from"] == "chain" else
                                          self.make(st["slots"][inp["name"]]) if inp["from"] == "slot" else
                                          self.make(st["entity"]))
                r, out = self.apply(op, settings, bound)
                results.append(r)
                nxt.extend(out if out is not None else [item])  # incompatible: thing passes through unchanged
            summary = ("works" if all(r == "works" for r in results) else
                       "incompatible" if all(r == "incompatible" for r in results) else "partial")
            self.trace.append(f"  {ch['name']} | {ent['name']}: {summary} -> " +
                              "; ".join(f"{t['name']} {t['props']}" for t in nxt))
            sp = base + ["steps", si]
            if "expect" in st and st["expect"] != summary:
                self.v.err("CHAIN", sp, f"expected '{st['expect']}', got '{summary}'")
            elif "expect" not in st and summary == "incompatible":
                self.v.err("CHAIN", sp, f"'{ent['name']}' cannot accept what the chain gives it "
                                        f"({', '.join(t['name'] for t in items)})")
            items = nxt
        self.v.traces = getattr(self.v, "traces", []) + self.trace


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("game")
    ap.add_argument("--schema", default=str(Path(__file__).with_name("game-schema.json")))
    ap.add_argument("-v", "--verbose", action="store_true", help="print what each chain step produced")
    a = ap.parse_args()
    try:
        game = json.loads(Path(a.game).read_text(encoding="utf-8"))
        schema = json.loads(Path(a.schema).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as ex:
        print(f"{a.game}: cannot read: {ex}")
        return 2

    errors = [f"{'STRUCTURE':9}  {where(e.absolute_path)}: {e.message}"
              for e in sorted(Draft202012Validator(schema).iter_errors(game), key=lambda e: list(map(str, e.absolute_path)))]
    v = None
    if not errors:
        v = Validator(game)
        errors = v.run()
    if a.verbose and v is not None:
        print("\n".join(getattr(v, "traces", [])))
    if errors:
        print(f"{a.game}: INVALID ({len(errors)} error{'s' if len(errors) > 1 else ''})")
        print("\n".join("  " + e for e in errors))
        return 1
    print(f"{a.game}: valid")
    return 0


if __name__ == "__main__":
    sys.exit(main())
