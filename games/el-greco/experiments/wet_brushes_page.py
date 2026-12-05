# Builds the wet-brushes test page (owner 4 Dec): the candidates page with only the wet brushes, nothing painted on tapping a brush, the left half of the
# paper painted blue. Usage: python3 wet_brushes_page.py OUT.html (the page is about 80 MB, so it is written outside the repo).
import sys, pathlib
here = pathlib.Path(__file__).resolve().parent
new = (here / 'src' / 'brush-core.js').read_text(encoding='utf-8')
code = (here / 'build.py').read_text(encoding='utf-8')
code = code.replace("here = pathlib.Path(__file__).resolve().parent", "here = pathlib.Path(%r)" % str(here))
code = code.replace("cand_assets = {}", "cands = [dict(f, presets=[p for p in f['presets'] if re.search(r'^engine = colorsmudge$', p['text'], re.M) or f['name'] == 'Watercolour']) for f in cands]\ncand_assets = {}", 1)
code = code.replace(".replace('/*%BRUSH_CORE%*/', (here / 'src' / 'brush-core.js').read_text(encoding='utf-8'))", ".replace('/*%BRUSH_CORE%*/', (here / 'src' / 'brush-core.js').read_text(encoding='utf-8'))")
code = code.replace("('brushes.html', fams, assets, False), ('candidates.html', cands, cand_assets, True)", "(sys.argv[1], cands, cand_assets, True)")
code = code.replace("(here / page).write_text", "pathlib.Path(page).write_text")
src_patch = """src = src.replace('() => { markAlike(q); drawings(q); }', '() => choose(q)')
src = src.replace('paperColour = rgb; fill([...rgb, 0]);', 'paperColour = rgb; fill([...rgb, 0]); for (let y = 0; y < layer.height; y++) for (let x = 0; x < layer.width / 2; x++) layer.data.set([0x1e, 0x88, 0xe5, 255], (y * layer.width + x) * 4); present(layer);  /* test page: the left half painted blue */')

src = src.replace('const CANDIDATES = /*%CANDIDATES%*/false;', '''const CANDIDATES = /*%CANDIDATES%*/false;
addEventListener('DOMContentLoaded', () => {
  let runs = 0; const hide = setInterval(() => { if (++runs > 40) clearInterval(hide); for (const f of FAMILIES) if (!shownIn(f).length) for (const x of document.querySelectorAll('#families button')) if (x.textContent === f.name) x.style.display = 'none'; }, 250); });''')
"""
code = code.replace("for page, families, page_assets, candidates in", src_patch + "for page, families, page_assets, candidates in", 1)
exec(compile(code, 'build', 'exec'), {'__file__': str(here / 'build.py'), '__name__': '__main__', 'sys': sys})
