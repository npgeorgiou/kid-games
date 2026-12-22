#!/usr/bin/env python3
# Build the game and run its flow tests: python3 tools/harness.py flows [names]
import sys, subprocess, pathlib
if subprocess.run(['git', 'config', 'core.hooksPath'], capture_output=True, text=True).stdout.strip() != '.githooks': sys.exit('tests refused: the commit gate is off in this copy; run: git config core.hooksPath .githooks')
here = pathlib.Path(__file__).resolve().parent.parent
subprocess.run([sys.executable, str(here / 'build.py')], check=True, stdout=subprocess.DEVNULL)
if sys.argv[1:2] == ['design']:   # the whole design process again, for what changed since the last push; and every way around it, when the tool itself changed
    git = lambda *a: subprocess.run(['git', *a], cwd=here, capture_output=True, text=True, env={k: v for k, v in __import__('os').environ.items() if not k.startswith('GIT_')}).stdout.strip()
    since = git('rev-parse', 'origin/main'); bad = subprocess.run([sys.executable, str(here / 'tools/design.py'), 'check', '--deep', since]).returncode
    if git('diff', '--name-only', since, '--', 'tools/design.py', 'tools/design_cards.py', 'tools/test_design.py', 'build.py', '../../.githooks'): bad |= subprocess.run([sys.executable, str(here / 'tools/test_design.py')]).returncode
    sys.exit(bad)
if sys.argv[1:2] == ['flows']:
    sys.path.insert(0, str(here / 'tools')); import flows
    flows.run(sys.argv[2:] or list(flows.FLOWS))
