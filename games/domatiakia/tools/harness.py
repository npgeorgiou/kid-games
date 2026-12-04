#!/usr/bin/env python3
# Build the game and run its flow tests: python3 tools/harness.py flows [names]
import sys, subprocess, pathlib, os
if subprocess.run(['git', 'config', 'core.hooksPath'], capture_output=True, text=True).stdout.strip() != '.githooks': sys.exit('tests refused: the commit gate is off in this copy; run: git config core.hooksPath .githooks')
here = pathlib.Path(__file__).resolve().parent.parent
if not os.environ.get("BUILT"): subprocess.run([sys.executable, str(here / "build.py")], check=True, stdout=subprocess.DEVNULL)   # once: the side-by-side runs share it (two builds at once spoil the page)
if len(sys.argv) > 1 and sys.argv[1] == "flows":
    sys.path.insert(0, str(here / "tools"))
    import flows
    names = sys.argv[2:]
    if names: flows.run(names)
    else:  # the whole set: one process per flow, side by side, so the run stays short; at most SIDE_BY_SIDE browsers at once, as many more crash
        from concurrent.futures import ThreadPoolExecutor   # the machine (each loads the whole game)
        SIDE_BY_SIDE = 4
        run = lambda n: subprocess.run([sys.executable, __file__, 'flows', n], stdout=subprocess.PIPE, text=True, env={**os.environ, 'BUILT': '1'}).stdout
        names = sorted(flows.FLOWS, key=lambda n: n != 'whole_game')   # the longest first
        with ThreadPoolExecutor(SIDE_BY_SIDE) as pool:
            for out in pool.map(run, names): sys.stdout.write(out)
