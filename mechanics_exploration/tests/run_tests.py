#!/usr/bin/env python3
"""Build the test game files in tests/cases/ and check validate_game.py accepts or rejects each.
Usage: python3 tests/run_tests.py"""
import copy
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent
CASES = HERE / "cases"

# Small base game. The partial rule on "cut" is a toy rule for testing the format only.
BASE = {
    "format_version": 2,
    "properties": {
        "size": {"type": "number", "min": 0, "description": "How big it is."},
        "colour": {"type": "text", "description": "Its colour."},
        "cuttable": {"type": "boolean", "description": "Can a knife cut it?"},
        "joinable": {"type": "boolean", "description": "Can glue join it?"},
    },
    "entities": {
        "apple": {"name": "Apple", "properties": {"size": 5, "colour": "red", "cuttable": True}},
        "seed": {"name": "Seed", "properties": {"size": 1, "cuttable": True}},
        "stone": {"name": "Stone", "properties": {"size": 7, "colour": "grey", "joinable": True}},
        "wood": {"name": "Wood", "properties": {"size": 8, "colour": "brown", "joinable": True, "cuttable": True}},
        "blue_paint": {"name": "Blue paint", "properties": {"colour": "blue"}},
        "magnifying_glass": {"name": "Magnifying glass", "properties": {}, "operation": "scale_size", "settings": {"factor": 2}},
        "knife": {"name": "Knife", "properties": {}, "operation": "cut", "settings": {"pieces": 2}},
        "glue": {"name": "Glue", "properties": {}, "operation": "join"},
        "paintbrush": {"name": "Paintbrush", "properties": {}, "operation": "paint"},
    },
    "operations": {
        "scale_size": {"name": "Change size", "inputs": [{"name": "target", "from": "chain"}],
                       "settings": {"factor": {"type": "number"}},
                       "requires": [{"input": "target", "property": "size", "is": "present", "else": "incompatible"}],
                       "effects": [{"do": "multiply", "target": "target", "property": "size", "value": {"setting": "factor"}}],
                       "output": ["target"]},
        "cut": {"name": "Cut", "inputs": [{"name": "target", "from": "chain"}],
                "settings": {"pieces": {"type": "integer"}},
                "requires": [{"input": "target", "property": "cuttable", "is": "equal", "value": True, "else": "incompatible"},
                             {"input": "target", "property": "size", "is": "at_least", "value": 2, "else": "partial"}],
                "effects": [{"do": "split", "target": "target", "count": {"setting": "pieces"}, "share": ["size"], "as": "pieces", "name": "{target} piece"}],
                "partial_effects": [{"do": "split", "target": "target", "count": 1, "as": "pieces", "name": "Scratched {target}"}],
                "output": ["pieces"]},
        "join": {"name": "Join", "inputs": [{"name": "first", "from": "chain"}, {"name": "second", "from": "slot"}],
                 "requires": [{"input": "first", "property": "joinable", "is": "equal", "value": True, "else": "incompatible"},
                              {"input": "second", "property": "joinable", "is": "equal", "value": True, "else": "incompatible"}],
                 "effects": [{"do": "combine", "inputs": ["first", "second"], "sum": ["size"], "as": "joined", "name": "{first} and {second}"}],
                 "output": ["joined"]},
        "paint": {"name": "Paint", "inputs": [{"name": "target", "from": "chain"}, {"name": "paint", "from": "slot"}],
                  "requires": [{"input": "paint", "property": "colour", "is": "present", "else": "incompatible"}],
                  "effects": [{"do": "set", "target": "target", "property": "colour", "value": {"input": "paint", "property": "colour"}}],
                  "output": ["target"]},
    },
    "chains": [],
}


def case(chains=None, change=None):
    g = copy.deepcopy(BASE)
    g["chains"] = chains or []
    if change:
        change(g)
    return g


def step(entity, expect=None, **slots):
    s = {"entity": entity}
    if slots:
        s["slots"] = slots
    if expect:
        s["expect"] = expect
    return s


SIMPLE = [{"name": "Big apple pieces", "start": "apple", "steps": [step("magnifying_glass", "works"), step("knife", "works")]}]

# name: (game, should_pass, text that must appear in the output)
TESTS = {
    "valid_simple_chain": (case(SIMPLE), True, "valid"),
    "valid_multi_input": (case([{"name": "Blue glued block", "start": "wood",
                                 "steps": [step("glue", "works", second="stone"), step("paintbrush", "works", paint="blue_paint")]}]), True, "valid"),
    "valid_partial": (case([{"name": "Cut a seed", "start": "seed", "steps": [step("knife", "partial")]}]), True, "valid"),
    "valid_incompatible": (case([{"name": "Cut a stone", "start": "stone", "steps": [step("knife", "incompatible")]}]), True, "valid"),
    "invalid_structure": (case(change=lambda g: g["operations"]["paint"].pop("effects")), False, "STRUCTURE"),
    "invalid_entity_ref": (case([{"name": "x", "start": "banana", "steps": [step("knife")]}]), False, "unknown entity 'banana'"),
    "invalid_operation_ref": (case(change=lambda g: g["entities"]["knife"].update(operation="slice")), False, "unknown operation 'slice'"),
    "invalid_property_ref": (case(change=lambda g: g["entities"]["apple"]["properties"].update(weight=3)), False, "unknown property 'weight'"),
    "invalid_property_type": (case(change=lambda g: g["entities"]["apple"]["properties"].update(size="big")), False, "is wrong for 'size'"),
    "invalid_requirement": (case(change=lambda g: g["operations"]["paint"]["requires"].append(
        {"input": "paint", "property": "colour", "is": "above", "value": 3, "else": "incompatible"})), False, "needs a number property"),
    "invalid_requirement_input": (case(change=lambda g: g["operations"]["paint"]["requires"].append(
        {"input": "brush", "property": "colour", "is": "present", "else": "incompatible"})), False, "unknown input 'brush'"),
    "invalid_missing_setting": (case(change=lambda g: g["entities"]["knife"].pop("settings")), False, "missing setting 'pieces'"),
    "invalid_unfilled_slot": (case([{"name": "x", "start": "wood", "steps": [step("glue")]}]), False, "slot 'second' is not filled"),
    "invalid_chain_output": (case([{"name": "Glue an apple", "start": "apple", "steps": [step("glue", second="stone")]}]), False, "cannot accept"),
    "invalid_wrong_expectation": (case([{"name": "x", "start": "apple", "steps": [step("knife", "partial")]}]), False, "expected 'partial', got 'works'"),
}


def main():
    CASES.mkdir(exist_ok=True)
    failed = 0
    for name, (game, should_pass, text) in TESTS.items():
        path = CASES / f"{name}.json"
        path.write_text(json.dumps(game, indent=2), encoding="utf-8")
        r = subprocess.run([sys.executable, str(ROOT / "validate_game.py"), str(path)], capture_output=True, text=True)
        ok = (r.returncode == 0) == should_pass and text in r.stdout
        failed += not ok
        print(f"{'PASS' if ok else 'FAIL'}  {name}")
        if not ok:
            print("      " + r.stdout.replace("\n", "\n      ") + r.stderr)
    print(f"{len(TESTS) - failed}/{len(TESTS)} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
