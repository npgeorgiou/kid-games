#!/usr/bin/env python3
# Build the game and run its flow tests: python3 tools/harness.py flows [names]
import sys, subprocess, pathlib
if subprocess.run(['git', 'config', 'core.hooksPath'], capture_output=True, text=True).stdout.strip() != '.githooks': sys.exit('tests refused: the commit gate is off in this copy; run: git config core.hooksPath .githooks')
here = pathlib.Path(__file__).resolve().parent.parent
subprocess.run([sys.executable, str(here / "build.py")], check=True, stdout=subprocess.DEVNULL)
if len(sys.argv) > 1 and sys.argv[1] == "flows":
    sys.path.insert(0, str(here / "tools"))
    import flows
    names = sys.argv[2:]
    if names: flows.run(names)
    else:  # the whole set: one process per flow, side by side, so the run stays short
        procs = [subprocess.Popen([sys.executable, __file__, 'flows', n], stdout=subprocess.PIPE, text=True) for n in flows.FLOWS]
        for pr in procs: sys.stdout.write(pr.communicate()[0])
