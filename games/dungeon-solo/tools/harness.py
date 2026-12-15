#!/usr/bin/env python3
# Run the flow tests: python3 tools/harness.py flows [names]
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flows
if len(sys.argv) > 1 and sys.argv[1] == 'flows': flows.run(sys.argv[2:])
