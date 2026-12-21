// SECTION: BRUSH CORE -- Krita's brush engines, ported from Krita's source (GPL, see ../README.md) at the commit in tools/get_krita.sh.
// Standard technique: Krita's own freehand tool (KisToolFreehandHelper, no smoothing) and paint ops (KisBrushOp, KisColorSmudgeOp, KisSprayPaintOp).
// The model, in Krita's own parts:
// 1. A preset is numbers: the tip and options whose value follows sensors (drawing angle, random, time) through curves. No pen: the pressure
//    and tilt sensors are left out, so an option that only had those keeps its strength.
// 2. The stroke: straight lines from finger point to finger point (no smoothing); along them a dab goes where the spacing ellipse or the
//    airbrush time is reached (KisDistanceInformation); with fan corners extra dabs turn the brush round sharp corners.
// 3. A dab is the tip's 8-bit mask at its size, angle and sub-pixel place (reused while the precision allows, KisDabCache), times the paper
//    texture, laid by the painting mode: build-up straight on the layer, or wash into a stroke layer (alpha darken) that goes on the layer at the
//    end; a masking brush paints its own mask that cuts or adds to the stroke layer's alpha.
// 4. Two other engines share the dabs: spray (particles of the tip in a circle) and colour smudge (the paint under the last dab, or its average,
//    with the paint colour mixed in, worked in a precise copy of the layer). Two more paint their own way: the quick brush (round marker: a round
//    dab at full paint where it is more than what is there) and the bristle brush (hairy: every tip pixel a bristle drawing its own line).
// The game's own part (owner 30 Nov): a dye brush (the markers) darkens where it comes back over a place within a stroke: each pass of the felt
// is a layer of ink over the earlier ones.
// Not ported (no preset of these families turns them on): spikes, gradient tips, the darken and mix colour options, the bristle brush's ink
// depletion, mouse pressure and threshold, spray shapes, the stabiliser and weighted smoothing; overlay mode reads the one layer the page has.
const KritaBrush = (() => {
  // SECTION: MATHS -- angles (kis_global.h, KisAlgebra2D), erf, Krita's 8-bit arithmetic (KoIntegerMaths, KoColorSpaceMaths<quint8>)
  const TAU = 2 * Math.PI, LONG_TIME = 1e12;
  const wrap = (v, lo, hi) => { const r = hi - lo; return v - r * Math.floor((v - lo) / r); };
  const normAngle = a => { if (a < 0) a = TAU + (a % TAU); return a >= TAU ? a % TAU : a; };
  const angularDistance = (a, b) => { const d = Math.abs(a - b) % TAU; return d > Math.PI ? TAU - d : d; };
  const incrementInDirection = (a, inc, dir) => angularDistance(a + inc, dir) < angularDistance(a - inc, dir) ? a + inc : a - inc;
  const samePoint = (p, q) => Math.abs(p[0] - q[0]) <= 1e-12 * Math.max(1, Math.abs(p[0])) && Math.abs(p[1] - q[1]) <= 1e-12 * Math.max(1, Math.abs(p[1]));
  const direction = (p, q, fallback) => samePoint(p, q) ? fallback : Math.atan2(q[1] - p[1], q[0] - p[0]);
  const mul = (a, b) => { const c = a * b + 0x80; return ((c >> 8) + c) >> 8; };
  const mul3 = (a, b, c) => { const t = a * b * c + 0x7F5B; return ((t >> 7) + t) >> 16; };
  const div = (a, b) => Math.floor((a * 255 + (b >> 1)) / b);
  const lerp8 = (a, b, t) => { let c = (b - a) * t + 0x80; c = ((c >> 8) + c) >> 8; return c + a; };
  const u8 = v => Math.round(Math.min(1, Math.max(0, v)) * 255);
  function erf(x) {  // the C library's erf, to double precision: series near 0, continued fraction for erfc further out
    const ax = Math.abs(x); let r;
    if (ax < 3) { let term = ax, sum = ax; for (let n = 1; n < 80; n++) { term *= -ax * ax / n; const d = term / (2 * n + 1); sum += d; if (Math.abs(d) < 1e-17 * Math.abs(sum)) break; } r = sum * 2 / Math.sqrt(Math.PI); }
    else { let f = 0; for (let n = 60; n >= 1; n--) f = n / 2 / (ax + f); r = 1 - Math.exp(-ax * ax) / Math.sqrt(Math.PI) / (ax + f); }
    return x < 0 ? -r : r;
  }
  function erfFast(x) {  // VcExtraMath::erf, what Krita's vectorised masks use (Abramowitz-Stegun 7.1.26, 1 from 9.3 on)
    let xa = Math.abs(x); if (xa >= 9.3) return Math.sign(x) || 1;
    const t = 1 / (1 + 0.3275911 * xa);
    const y = 1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp(-xa * xa);
    return x < 0 ? -y : y;
  }
  const attrs = s => { const o = {}; for (const [, k, v] of (s || '').matchAll(/(\w+)="([^"]*)"/g)) o[k] = v; return o; };

  // SECTION: CURVE -- KisCubicCurve: a cubic per interval through the points, second derivative 0 at the ends and at corners (KisCubicSpline),
  // clamped to 0..1; sensors and tips read it through a sampled table with linear steps (floatTransfer, interpolateLinear)
  function curvePoints(str) { return (str || '0,0;1,1;').split(';').filter(Boolean).map(p => { const v = p.split(','); return { x: +v[0], y: +v[1], corner: v.slice(2).includes('is_corner') }; }).sort((a, b) => a.x - b.x); }
  function isIdentity(pts) { return pts[0].x === 0 && pts[0].y === 0 && pts.at(-1).x === 1 && pts.at(-1).y === 1 && pts.slice(1, -1).every(p => Math.abs(p.x - p.y) <= 1e-12 * Math.max(Math.abs(p.x), Math.abs(p.y))); }
  function solve(A, b) {  // Gaussian elimination with partial pivoting (Krita uses Eigen's sparse LU)
    const n = b.length;
    for (let c = 0; c < n; c++) {
      let p = c; for (let r = c + 1; r < n; r++) if (Math.abs(A[r][c]) > Math.abs(A[p][c])) p = r;
      [A[c], A[p]] = [A[p], A[c]]; [b[c], b[p]] = [b[p], b[c]];
      for (let r = c + 1; r < n; r++) { const f = A[r][c] / A[c][c]; if (!f) continue; for (let k = c; k < n; k++) A[r][k] -= f * A[c][k]; b[r] -= f * b[c]; }
    }
    const x = new Array(n).fill(0);
    for (let r = n - 1; r >= 0; r--) { let s = b[r]; for (let k = r + 1; k < n; k++) s -= A[r][k] * x[k]; x[r] = s / A[r][r]; }
    return x;
  }
  function spline(pts) {
    const n = pts.length - 1;
    if (n === 0) return () => pts[0].y;
    if (n === 1) { const c = (pts[1].y - pts[0].y) / (pts[1].x - pts[0].x), d = pts[0].y - c * pts[0].x; return x => c * x + d; }
    const N = 4 * n, A = Array.from({ length: N }, () => new Array(N).fill(0)), b = new Array(N).fill(0); let row = 0;
    const pos = (i, X, Y) => { A[row][4 * i] = X ** 3; A[row][4 * i + 1] = X * X; A[row][4 * i + 2] = X; A[row][4 * i + 3] = 1; b[row++] = Y; };
    const second = (i, X, sign = 1) => { A[row][4 * i] += sign * 6 * X; A[row][4 * i + 1] += sign * 2; };
    for (let i = 0; i < n; i++) { pos(i, pts[i].x, pts[i].y); pos(i, pts[i + 1].x, pts[i + 1].y); }
    second(0, pts[0].x); row++; second(n - 1, pts[n].x); row++;
    for (let i = 1; i < n; i++) {
      const X = pts[i].x;
      if (pts[i].corner) { second(i - 1, X); row++; second(i, X); row++; continue; }
      A[row][4 * i - 4] = 3 * X * X; A[row][4 * i - 3] = 2 * X; A[row][4 * i - 2] = 1; A[row][4 * i] = -3 * X * X; A[row][4 * i + 1] = -2 * X; A[row][4 * i + 2] = -1; row++;
      second(i - 1, X); second(i, X, -1); row++;
    }
    const k = solve(A, b);
    return x => { let i = 0; while (i < n - 1 && !(x < pts[i + 1].x)) i++; return k[4 * i] * x ** 3 + k[4 * i + 1] * x * x + k[4 * i + 2] * x + k[4 * i + 3]; };
  }
  function curveValue(pts) { const s = spline(pts); return x => Math.min(1, Math.max(0, s(Math.min(pts.at(-1).x, Math.max(pts[0].x, x))))); }
  function transfer(pts, size) { const v = curveValue(pts), out = new Float64Array(size); for (let i = 0; i < size; i++) out[i] = v(i / (size - 1)); return out; }
  function interpolateLinear(x, t) {
    const max = t.length - 1, bx = Math.min(max, Math.max(0, max * x)), lo = Math.floor(bx), hi = Math.ceil(bx), f = bx - lo;
    const v = f < 1e-6 ? t[lo] : f > 1 - 1e-6 ? t[hi] : t[lo] + f * (t[hi] - t[lo]);
    return Math.sign(x) < 0 || Object.is(x, -0) ? -Math.abs(v) : Math.abs(v);
  }

  // SECTION: PRESET -- a preset file of krita/presets/ (one "name = value" a line) into the brush's settings, as Krita's option data read them
  function parse(text) { const f = {}; for (const l of text.split('\n')) { const i = l.indexOf(' = '); if (i > 0) f[l.slice(0, i)] = l.slice(i + 3); } return f; }
  const PEN = { pressurein: 1, tangentialpressure: 1, ascension: 1, declination: 1, xtilt: 1, ytilt: 1, rotation: 1, perspective: 1 };  // sensors only a pen has (pressure comes from the page's strength setting)
  function sensorList(def) {  // KisKritaSensorPack::read: the sensors with their curves, and the common curve (the last one listed)
    if (!def) return { list: [{ id: 'pressure', curve: null }], common: null };
    const one = (tag, body) => { const m = /<curve>([^<]*)<\/curve>/.exec(body || ''); return { ...attrs(tag), curve: m ? m[1] : '0,0;1,1;' }; };
    const list = /id="sensorslist"/.test(def) ? [...def.matchAll(/<ChildSensor([^>]*?)(?:\/>|>(.*?)<\/ChildSensor>)/g)].map(m => one(m[1], m[2]))
      : (m => [one(m[1], m[2])])(/<params([^>]*?)(?:\/>|>(.*?)<\/params>)/.exec(def));
    return { list, common: list.length ? list.at(-1).curve : '0,0;1,1;' };
  }
  function option(f, id, checkable, range = [0, 1], pfx = '') {  // KisCurveOptionData: on when not checkable or checked; sensors through their curves
    const k = s => f[pfx + id + s], def = k('Sensor') || '', { list, common } = sensorList(def), same = (k('UseSameCurve') ?? 'true') === 'true';
    let commonCurve = def.includes('curve') ? common : f[pfx + 'Custom' + id] === 'true' ? f[pfx + 'Curve' + id] || '0,0;1,1;' : '0,0;1,1;';
    if (same) commonCurve = k('commonCurve') || commonCurve;
    const sensors = list.filter(s => !PEN[s.id]).map(s => {
      const pts = curvePoints(same ? commonCurve : s.curve);
      return { ...s, table: isIdentity(pts) ? null : transfer(pts, 256), angleOffset: +(s.angleOffset ?? 0), lockedAngleMode: s.lockedAngleMode === '1',
        fanCorners: s.fanCornersEnabled === '1', fanStep: +(s.fanCornersStep ?? 30), periodic: s.periodic === '1', length: +(s.duration ?? 1000), distanceLength: +(s.length ?? 1000) };
    });
    return { id, raw: list, on: !checkable || f[pfx + 'Pressure' + id] === 'true', useCurve: (k('UseCurve') ?? 'true') === 'true', value: +(k('Value') ?? 1), mode: +(k('curveMode') ?? 0), sensors, range };
  }
  function lightnessOf(t) {  // KisPredefinedBrushFactory: a colour picture used as a lightness map, with its grey adjusted (Krita 4 numbers converted)
    if (t.preserveLightness !== '1' && t.brushApplication !== '2' && t.brushApplication !== '3') return null;  // Krita 5: brushApplication 2 (lightness map); 3 (gradient map, not ported) read as one
    let mid = +(t.AdjustmentMidPoint ?? 127), bright = +(t.BrightnessAdjustment ?? 0), contrast = +(t.ContrastAdjustment ?? 0);
    if (+(t.AdjustmentVersion ?? 1) < 2 && t.AutoAdjustMidPoint == null) {
      mid = Math.max(0, Math.min(255, 127 + (mid - 127) * 2)); bright *= 2; contrast *= 2; if (contrast < 0) contrast = 1 / (1 - contrast) - 1;
    }
    return { mid, bright, contrast };
  }
  function tipOf(f, pfx) {
    const def = f[pfx + 'brush_definition'] || '', t = attrs((/<Brush([^>]*)>/.exec(def) || [])[1]), g = attrs((/<MaskGenerator([^>]*)>/.exec(def) || [])[1]);
    return { type: t.type, file: t.filename, scale: +(t.scale ?? 1), angle: +(t.angle ?? 0), colorAsMask: t.brushApplication != null ? t.brushApplication !== '1' : (t.ColorAsMask ?? '1') === '1',  // Krita 5: brushApplication 1 is the image stamp
      lightnessMap: t.brushApplication === '2' || t.brushApplication === '3',
      spacing: Math.max(0.02, +(t.spacing ?? 0.1)), useAutoSpacing: t.useAutoSpacing === '1', autoSpacingCoeff: +(t.autoSpacingCoeff ?? 1),
      randomness: +(t.randomness ?? 0), density: +(t.density ?? 1), lightness: lightnessOf(t),
      gen: { shape: g.type, id: g.id || 'default', diameter: +(g.diameter ?? 0), ratio: +(g.ratio ?? 1), hfade: +(g.hfade ?? 0), vfade: +(g.vfade ?? 0),
        antialias: g.antialiasEdges === '1', softCurve: curvePoints(g.softness_curve || '0,1;1,0;') } };
  }
  function fromPreset(text) { return settingsOf(parse(text), ''); }
  function settingsOf(f, pfx) {
    const g = k => f[pfx + k], P = 'Texture/Pattern/', paintop = g('paintop') || 'paintbrush';
    const s = {
      paintop, tip: tipOf(f, pfx), compositeOp: g('CompositeOp') || 'normal', wash: paintop !== 'colorsmudge' && (g('PaintOpAction') ?? '2') !== '1',
      size: option(f, 'Size', true, [0, 1], pfx), opacity: option(f, 'Opacity', false, [0, 1], pfx), flow: option(f, 'Flow', false, [0, 1], pfx),
      rotation: option(f, 'Rotation', true, [0, 1], pfx), ratio: option(f, 'Ratio', true, [0, 1], pfx), scatter: option(f, 'Scatter', true, [0, 5], pfx),
      mirror: option(f, 'Mirror', true, [0, 1], pfx), softness: option(f, 'Softness', true, [0.1, 1], pfx), spacing: option(f, 'Spacing', true, [0, 1], pfx),
      rate: option(f, 'Rate', true, [0, 1], pfx),
      scatterX: (g('Scattering/AxisX') ?? 'true') === 'true', scatterY: (g('Scattering/AxisY') ?? 'true') === 'true',
      mirrorH: g('HorizontalMirrorEnabled') === 'true', mirrorV: g('VerticalMirrorEnabled') === 'true', isotropic: g('Spacing/Isotropic') === 'true',
      airbrush: g('PaintOpSettings/isAirbrushing') === 'true', airbrushRate: +(g('PaintOpSettings/rate') ?? 20), ignoreSpacing: g('PaintOpSettings/ignoreSpacing') === 'true',
      spacingUpdates: g('PaintOpSettings/updateSpacingBetweenDabs') === 'true',
      precision: { level: +(g('KisPrecisionOption/precisionLevel') ?? 5), auto: g('KisPrecisionOption/AutoPrecisionEnabled') === 'true' },
      texture: g(P + 'Enabled') !== 'true' ? null : {
        pattern: g(P + 'Name'), scale: +(g(P + 'Scale') ?? 1), brightness: +(g(P + 'Brightness') ?? 0), contrast: +(g(P + 'Contrast') ?? 1),
        neutralPoint: +(g(P + 'NeutralPoint') ?? 0.5), invert: g(P + 'Invert') === 'true', autoInvertOnErase: g(P + 'AutoInvertOnErase') === 'true',
        cutoffPolicy: +(g(P + 'CutoffPolicy') ?? 0), cutoffLeft: +(g(P + 'CutoffLeft') ?? 0), cutoffRight: +(g(P + 'CutoffRight') ?? 255),
        mode: +(g(P + 'TexturingMode') ?? 0), soft: g(P + 'UseSoftTexturing') === 'true',
        offsetX: +(g(P + 'OffsetX') ?? 0), offsetY: +(g(P + 'OffsetY') ?? 0), randomX: g(P + 'isRandomOffsetX') === 'true', randomY: g(P + 'isRandomOffsetY') === 'true',
        strength: option(f, 'Texture/Strength/', true, [0, 1], pfx) },
      hue: option(f, 'h', true, [-1, 1], pfx), saturation: option(f, 's', true, [0, 1], pfx), value: option(f, 'v', true, [0, 1], pfx),  // KisHSVOption
      sharpness: option(f, 'Sharpness', true, [0, 1], pfx),  // KisSharpnessOption: the dab's opacity cut at a threshold (KisSharpnessOptionData)
      sharpSoftness: g('Sharpness/factor') != null && g('SharpnessValue') == null ? Math.trunc(+g('Sharpness/factor') * 100) : +(g('Sharpness/softness') ?? 0),
    };
    const angleSensor = s.rotation.on && s.rotation.sensors.find(x => x.id === 'drawingangle');  // KisRotationOption::applyFanCornersInfo
    s.fan = angleSensor && angleSensor.fanCorners && !angleSensor.lockedAngleMode ? angleSensor.fanStep * Math.PI / 180 : 0;
    if (paintop === 'colorsmudge') s.smudge = {
      dulling: +(g('SmudgeRateMode') ?? 0) === 1, newEngine: g('SmudgeRateUseNewEngine') === 'true', smearAlpha: (g('SmudgeRateSmearAlpha') ?? 'true') !== 'false', overlay: g('MergedPaint') === 'true',
      rate: option(f, 'SmudgeRate', true, [0, 1], pfx), colorRate: option(f, 'ColorRate', true, [0, 1], pfx),
      radius: (o => { if (+(g('SmudgeRadiusVersion') ?? 1) < 2) o.value /= 100; return o; })(option(f, 'SmudgeRadius', true, [0, 3], pfx)),
      thickness: option(f, 'PaintThickness', true, [0, 1], pfx), thicknessMode: +(g('PaintThicknessThicknessMode') ?? 2) };  // KisPaintThicknessOptionData: 1 overwrite, 2 overlay
    if (paintop === 'spraybrush') {
      const old = (g('ShapeDynamicsVersion') ?? '2.2') === '2.2', d = old ? 'SprayShape/' : 'ShapeDynamics/';
      s.spray = {  // KisSprayOpOptionData, KisSprayShapeDynamicsOptionData, KisColorOptionData; the particle is the brush tip (shapes off in every preset)
        diameter: Math.trunc(+(g('Spray/diameter') ?? 0)), aspect: +(g('Spray/aspect') ?? 0), rotation: +(g('Spray/rotation') ?? 0), scale: +(g('Spray/scale') ?? 0),
        spacing: +(g('Spray/spacing') ?? 0), jitter: g('Spray/jitterMovement') === 'true', jitterAmount: +(g('Spray/jitterMoveAmount') ?? 0),
        useDensity: g('Spray/useDensity') === 'true', coverage: +(g('Spray/coverage') ?? 0) / 100, particleCount: +(g('Spray/particleCount') ?? 0),
        angular: g('Spray/angularDistributionType') === 'curveBased' ? { curve: g('Spray/angularDistributionCurve'), repeat: +(g('Spray/angularDistributionCurveRepeat') ?? 1) } : null,
        radial: (t => t === 'uniform' || t === 'gaussian' || t === 'clusterBased' || t === 'curveBased' ? t : g('Spray/gaussianDistribution') === 'true' ? 'gaussian' : 'uniform')(g('Spray/radialDistributionType')),
        stdDev: +(g('Spray/radialDistributionStdDeviation') ?? 0.5), clustering: +(g('Spray/radialDistributionClusteringAmount') ?? 0),
        radialCurve: g('Spray/radialDistributionCurve'), radialRepeat: +(g('Spray/radialDistributionCurveRepeat') ?? 1), centerBiased: (g('Spray/radialDistributionCenterBiased') ?? 'true') === 'true',
        dyn: { enabled: old || g('ShapeDynamics/enabled') === 'true', randomSize: g(d + 'randomSize') === 'true', fixedRotation: g(d + 'fixedRotation') === 'true',
          fixedAngle: Math.trunc(+(g(d + 'fixedAngle') ?? 0)), randomRotation: g(d + 'randomRotation') === 'true', randomRotationWeight: +(g(d + 'randomRotationWeight') ?? 0),
          followCursor: g(d + 'followCursor') === 'true', followCursorWeight: +(g(d + 'followCursorWeigth') ?? 0),
          followDrawingAngle: g(d + 'followDrawingAngle') === 'true', followDrawingAngleWeight: +(g(d + 'followDrawingAngleWeigth') ?? 0) },
        col: { colorPerParticle: g('ColorOption/colorPerParticle') === 'true', useRandomHSV: g('ColorOption/useRandomHSV') === 'true', useRandomOpacity: g('ColorOption/useRandomOpacity') === 'true',
          hue: +(g('ColorOption/hue') ?? 0), saturation: +(g('ColorOption/saturation') ?? 0), value: +(g('ColorOption/value') ?? 0) } };
      const sp = s.spray; s.sprayStep = sp.diameter * 0.5 > 1 ? sp.diameter * 0.5 * sp.spacing : 1;
    }
    if (paintop === 'roundmarker') s.marker = {  // KisRoundMarkerOpOptionData
      diameter: +(g('diameter') ?? 0), spacing: +(g('spacing') ?? 0.1), useAutoSpacing: g('useAutoSpacing') === 'true', autoSpacingCoeff: +(g('autoSpacingCoeff') ?? 1) };
    if (paintop === 'hairybrush') s.hairy = {  // KisHairyBristleOptionData (ink depletion off in every preset here)
      scale: +(g('HairyBristle/scale') ?? 2), shear: +(g('HairyBristle/shear') ?? 0), random: +(g('HairyBristle/random') ?? 2), density: +(g('HairyBristle/density') ?? 100) / 100,
      connected: g('HairyBristle/isConnected') === 'true', antialias: g('HairyBristle/antialias') === 'true', compositing: g('HairyBristle/useCompositing') === 'true' };
    if (!pfx && f['MaskingBrush/Enabled'] === 'true') s.masking = {  // KisPaintOpSettings::createMaskingSettings
      settings: settingsOf(f, 'MaskingBrush/Preset/'), op: f['MaskingBrush/MaskingCompositeOp'] || 'multiply',
      useMasterSize: (f['MaskingBrush/UseMasterSize'] ?? 'true') === 'true', coeff: +(f['MaskingBrush/MasterSizeCoeff'] ?? 1) };
    return s;
  }

  // SECTION: SENSORS AND OPTIONS -- what the stroke tells each dab (KisDynamicSensor*), and the options' values (KisCurveOption)
  function sensorValue(s, info) {
    switch (s.id) {
      case 'fuzzy': return 2 * Math.random() - 1;
      case 'fuzzystroke': return info.stroke.random[s.key] ??= 2 * Math.random() - 1;
      case 'drawingangle': { let r = 0.5 + info.drawingAngle / TAU + s.angleOffset / 360; if (r > 1) r -= 1; return r; }
      case 'time': return (s.periodic ? info.time % s.length : Math.min(info.time, s.length)) / s.length;
      case 'distance': { const d = info.distance ?? 0, L = s.distanceLength; return s.periodic ? (d % L) / L : Math.min(1, d / L); }  // KisDynamicSensorDistance: how far the stroke has gone
      case 'speed': return info.speed ?? 0;  // KisPaintingInformationBuilder: the smoothed speed over maxAllowedSpeedValue (30 px a ms), at most 1
      case 'pressure': return info.pressure ?? info.stroke.pressure;  // no pen: the finger's speed (slower is harder, owner's edict 1 Dec), or the page's strength setting for the whole stroke
      default: return 1;
    }
  }
  const ADDITIVE = { fuzzy: 1, fuzzystroke: 1 }, ABSOLUTE = { drawingangle: 1 };
  function sensorParameter(s, info, optionId) {  // KisDynamicSensor::parameter
    s.key ??= optionId + 'FuzzyStroke';
    const v = sensorValue(s, info); if (!s.table || (s.id === 'pressure' && info.stroke.bySpeed)) return v;  // owner 1 Dec: pressure made from speed goes through one straight curve on every brush, not each preset's own
    const add = ADDITIVE[s.id], abs = ABSOLUTE[s.id];
    const x = interpolateLinear(add ? 0.5 * (1 + v) : abs ? wrap(v + 0.5, 0, 1) : v, s.table);
    return add ? 2 * x - 1 : abs ? wrap(x + 0.5, 0, 1) : x;
  }
  function components(o, info, useStrength = true) {  // KisCurveOption::computeValueComponents
    const c = { constant: useStrength ? o.value : 1, scaling: 1, additive: 0, hasScaling: false, hasAdditive: false, hasAbs: false, abs: 0 };
    if (!o.useCurve) return c;
    const scal = [];
    for (const s of o.sensors) {
      const v = sensorParameter(s, info, o.id);
      if (ADDITIVE[s.id]) { c.additive += v; c.hasAdditive = true; } else if (ABSOLUTE[s.id]) { c.abs = v; c.hasAbs = true; } else { scal.push(v); c.hasScaling = true; }
    }
    if (scal.length === 1) c.scaling = scal[0];
    else if (scal.length > 1) c.scaling = o.mode === 1 ? scal.reduce((a, b) => a + b) : o.mode === 2 ? Math.max(...scal) : o.mode === 3 ? Math.min(...scal)
      : o.mode === 4 ? Math.max(...scal) - Math.min(...scal) : scal.reduce((a, b) => a * b);
    return c;
  }
  function sizeLike(o, info, useStrength = true) {  // computeSizeLikeValue
    const c = components(o, info, useStrength);
    return Math.max(o.range[0], Math.min(o.range[1], c.constant * (c.hasAbs ? c.abs : 1) * (c.hasScaling ? c.scaling : 1) * (c.hasAdditive ? 0.5 * (1 + c.additive) : 1)));
  }
  const checked = (o, info, off = 1) => o.on ? sizeLike(o, info) : off;
  function rotationLike(o, info, coeff) {  // KisCurveOption::ValueComponents::rotationLikeValue, base angle 0, axes not flipped
    const c = components(o, info);
    return wrap(2 * (c.hasAbs ? c.abs : 0) + c.constant * (coeff * (c.hasScaling ? 2 * c.scaling - 1 : 0) + (c.hasAdditive ? c.additive : 0)), -1, 1);
  }
  function rotationOf(o, info) { return o.on ? normAngle((1 - rotationLike(o, info, -1)) * Math.PI) : 0; }  // KisRotationOption::apply, canvas not turned or mirrored
  function dabColor(s, info, c) {  // KisBrushOpResources: the hue, saturation and value options turn the paint colour of each dab (KisHSVOption::apply: HSV, not compatibility mode)
    if (!s.hue.on && !s.saturation.on && !s.value.on) return c;
    const sv = o => { if (!o.on) return 0; const v = sizeLike(o, info) * o.value + 0.5 - o.value * 0.5; return 2 * v - 1; };
    return hsvTransform(c, s.hue.on ? rotationLike(s.hue, info, 1) : 0, sv(s.saturation), sv(s.value));
  }
  function hsvTransform(c, dh, ds, dv) {  // HSVTransform with HSVPolicy (kis_hsv_adjustment.cpp)
    const [r, g, b] = c.map(x => x / 255), M = Math.max(r, g, b), m = Math.min(r, g, b);
    let chroma = M - m, v = M, h = 0;
    if (!(v > 1e-9)) { chroma = 0; v = dv < 0 ? v * (dv + 1) : v + dv * (1 - v); }
    else {
      if (chroma > 1e-9) {
        h = wrap((r === M ? (g - b) / chroma : g === M ? 2 + (b - r) / chroma : 4 + (r - g) / chroma) * 60 + dh * 180, 0, 360);
        chroma = ds > 0 ? Math.min(1, chroma * (1 + ds + 2 * ds * ds)) : chroma * (ds + 1);
      }
      const move = Math.abs(dv); v += move * ((dv > 0 ? 1 : 0) - v); chroma -= move * chroma;
      v = Math.max(0, Math.min(1, v)); chroma = Math.min(chroma, v);
    }
    if (v <= 1e-9) return [0, 0, 0];
    const hh = h / 60, sx = Math.trunc(hh), x = sx & 1 ? chroma - chroma * (hh - sx) : chroma * (hh - sx), lo = v - chroma;
    return [[v, x + lo, lo], [x + lo, v, lo], [lo, v, x + lo], [lo, x + lo, v], [x + lo, lo, v], [v, lo, x + lo]][sx].map(u8);
  }
  function lightnessColors(c) {  // fillGrayBrushWithColorPreserveLightnessRGB (strength 1): the paint colour at each grey 0..255 of a lightness tip, f(0) = 0, f(1) = 1, f(0.5) = its lightness
    const [r, g, b] = c.map(x => x / 255), L = (Math.max(r, g, b) + Math.min(r, g, b)) / 2, B = 4 * L - 1, A = 1 - B, out = [];
    for (let k = 0; k < 256; k++) {
      const x = k / 255, l = Math.max(0, Math.min(1, A * x * x + B * x));
      out.push(toneMapped(r + l - L, g + l - L, b + l - L).map(u8));  // setLightness<HSLType>
    }
    return out;
  }
  function toneMapped(r, g, b) {  // ToneMapping<HSLType>: back into 0..1 keeping the lightness
    const l = (Math.max(r, g, b) + Math.min(r, g, b)) / 2, n = Math.min(r, g, b), x = Math.max(r, g, b), E = 1.1920929e-7;
    if (n < 0) {
      if (l <= E || l - n < E) return [0, 0, 0];
      const k = l / (l - n); r = l + (r - l) * k; g = l + (g - l) * k; b = l + (b - l) * k;
    }
    if (x > 1) {
      if (l > 1 || x - l < E) return [Math.min(r, 1), Math.min(g, 1), Math.min(b, 1)];
      const k = (1 - l) / (x - l); r = l + (r - l) * k; g = l + (g - l) * k; b = l + (b - l) * k;
    }
    return [r, g, b];
  }
  function mirrorOf(s, info) {  // KisMirrorOption::apply
    let h = false, v = false;
    if (s.mirror.on && (s.mirrorH || s.mirrorV)) { const r = sizeLike(s.mirror, info) >= 0.5; h = r && s.mirrorH; v = r && s.mirrorV; }
    return { h, v, flipped: (h || v) && s.mirrorH !== s.mirrorV && h !== v };
  }

  // SECTION: TIPS -- the brush: auto tips computed by Krita's mask generators, picture tips scaled through Krita's image pyramid
  function hslShift(c, dh, ds, dl) {  // KisHSVAdjustment, HSL in compatibility mode: hue turned, saturation scaled, lightness towards white
    const [r, g, b] = c.map(v => v / 255), M = Math.max(r, g, b), m = Math.min(r, g, b);
    let l = (M + m) / 2, sat = M === m ? 0 : (l > 0.5 ? (M - m) / (2 - M - m) : (M - m) / (M + m)), h = 0;
    if (M !== m) h = 60 * (M === r ? (g - b) / (M - m) + (g < b ? 6 : 0) : M === g ? (b - r) / (M - m) + 2 : (r - g) / (M - m) + 4);
    h = wrap(h + dh * 180, 0, 360); sat = Math.min(1, sat * (ds + 1)); l = dl < 0 ? l * (dl + 1) : l + dl * (1 - l);
    const q = l < 0.5 ? l * (1 + sat) : l + sat - l * sat, p = 2 * l - q;
    const fn = t => { t = wrap(t, 0, 1); return t < 1 / 6 ? p + (q - p) * 6 * t : t < 1 / 2 ? q : t < 2 / 3 ? p + (q - p) * (2 / 3 - t) * 6 : p; };
    return [fn(h / 360 + 1 / 3), fn(h / 360), fn(h / 360 - 1 / 3)].map(v => Math.round(v * 255));
  }
  // A picture: { w, h, px: Float32Array premultiplied RGBA 0..255 }. Qt's smooth scaling: box averaging down, bilinear up.
  function scaleImage(img, w, h) {
    const out = new Float32Array(w * h * 4), sx = img.w / w, sy = img.h / h;
    if (sx >= 1 && sy >= 1) for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const x0 = x * sx, x1 = x0 + sx, y0 = y * sy, y1 = y0 + sy, o = (y * w + x) * 4;
      for (let j = Math.floor(y0); j < Math.ceil(y1); j++) { const wy = Math.min(y1, j + 1) - Math.max(y0, j);
        for (let i = Math.floor(x0); i < Math.ceil(x1); i++) { const k = wy * (Math.min(x1, i + 1) - Math.max(x0, i)) / (sx * sy), p = (Math.min(img.h - 1, j) * img.w + Math.min(img.w - 1, i)) * 4;
          for (let c = 0; c < 4; c++) out[o + c] += img.px[p + c] * k; } }
    } else for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) bilinear(img, (x + 0.5) * sx, (y + 0.5) * sy, out, (y * w + x) * 4, true);
    return { w, h, px: out };
  }
  const UNPREMUL = Int32Array.from({ length: 256 }, (_, a) => a ? Math.round(255 * 65536 / a) : 0);  // 8-bit premultiplied back to straight colour: (c * UNPREMUL[a] + 0x8000) >> 16
  function bilinear(img, u, v, out, o, clamp) {  // a sample at (u, v) in pixel units; outside the picture is empty unless clamped to the edge
    const x = u - 0.5, y = v - 0.5, x0 = Math.floor(x), y0 = Math.floor(y), fx = x - x0, fy = y - y0, W = img.w, H = img.h, px = img.px;
    out[o] = out[o + 1] = out[o + 2] = out[o + 3] = 0;
    for (let n = 0; n < 4; n++) {  // the four neighbours, without making arrays (this runs for every pixel of every picture dab)
      const dx = n & 1, dy = n >> 1, k = (dx ? fx : 1 - fx) * (dy ? fy : 1 - fy); if (!k) continue;
      let i = x0 + dx, j = y0 + dy;
      if (clamp) { i = i < 0 ? 0 : i >= W ? W - 1 : i; j = j < 0 ? 0 : j >= H ? H - 1 : j; } else if (i < 0 || j < 0 || i >= W || j >= H) continue;
      const p = (j * W + i) * 4; out[o] += px[p] * k; out[o + 1] += px[p + 1] * k; out[o + 2] += px[p + 2] * k; out[o + 3] += px[p + 3] * k;
    }
  }
  function pyramid(img) {  // KisQImagePyramid: levels from 8x down to a pixel, with the largest level not past 512 px; each level is made when a dab
    // first needs it (a tip of 200 pictures took 90 s to make every level of every picture when the brush was chosen)
    const sizes = []; let baseScale = 1, sc = 8;
    for (; sc > 1; sc *= 0.5) { const w = Math.round(img.w * sc), h = Math.round(img.h * sc); if (w <= 512 || h <= 512) { if (!sizes.length) baseScale = sc; sizes.push([w, h]); } }
    sizes.push(null);
    for (sc = 0.5; ; sc *= 0.5) { const w = Math.round(img.w * sc), h = Math.round(img.h * sc); if (!w || !h) break; sizes.push([w, h]); }
    const made = [];
    const level = i => made[i] ||= (l => {  // as Krita keeps them: 8-bit premultiplied (QImage ARGB32_Premultiplied); opaque when no pixel shows through
      l = { ...l }; const n = l.w * l.h, px = l.px, u8 = l.u8 = new Uint8Array(n * 4), dark = l.dark = new Uint8Array(n); l.opaque = true;  // plain loops: this runs for every level of every picture
      for (let i = 0; i < n * 4; i++) { const v = Math.round(px[i]); u8[i] = v > 255 ? 255 : v; }
      for (let i = 0; i < n; i++) { dark[i] = u8[i * 4 + 3] - u8[i * 4]; if (u8[i * 4 + 3] !== 255) l.opaque = false; }  // a grey picture as a mask: how much it covers, (255 - grey) x alpha
      return l;
    })(sizes[i] ? scaleImage(img, ...sizes[i]) : img);
    const nearest = scale => { let i = 0, ls = baseScale; while ((0.5 * ls > scale || Math.abs(0.5 * ls - scale) < 1e-6) && i < sizes.length - 1) { ls *= 0.5; i++; } return i; };  // the level a dab of this scale is drawn from
    const makeAll = () => sizes.forEach((_, i) => level(i));
    return { nearest, level, makeAll, count: sizes.length, baseScale, w: img.w, h: img.h };
  }
  // QTransform as [m11, m12, m21, m22, dx, dy]: a point maps to (m11 x + m21 y + dx, m12 x + m22 y + dy); A then B is mulT(A, B)
  const mulT = (a, b) => [a[0] * b[0] + a[1] * b[2], a[0] * b[1] + a[1] * b[3], a[2] * b[0] + a[3] * b[2], a[2] * b[1] + a[3] * b[3], a[4] * b[0] + a[5] * b[2] + b[4], a[4] * b[1] + a[5] * b[3] + b[5]];
  const mapRect = (t, w, h) => { const xs = [], ys = []; for (const [x, y] of [[0, 0], [w, 0], [0, h], [w, h]]) { xs.push(t[0] * x + t[2] * y + t[4]); ys.push(t[1] * x + t[3] * y + t[5]); }
    const x = Math.min(...xs), y = Math.min(...ys); return { x, y, w: Math.max(...xs) - x, h: Math.max(...ys) - y }; };
  function brushTransform(sx, sy, rot, subX, subY, w, h) {  // baseBrushTransform: scale, turn and move back into positive space, then the sub-pixel shift
    let t = [sx, 0, 0, sy, 0, 0];
    if (rot && !Number.isNaN(rot)) { t = mulT(t, [Math.cos(rot), Math.sin(rot), -Math.sin(rot), Math.cos(rot), 0, 0]); const r = mapRect(t, w, h); t = mulT(t, [1, 0, 0, 1, -r.x, -r.y]); }
    return mulT(t, [1, 0, 0, 1, subX, subY]);
  }
  function imageParams(sx, sy, rot, subX, subY, ow, oh, bw = ow, bh = oh) {  // KisQImagePyramid::calculateParams: the dab's size and the level's transform
    const r = mapRect(brushTransform(sx, sy, rot, subX, subY, ow, oh), ow, oh), t = brushTransform(sx / (bw / ow), sy / (bh / oh), rot, subX, subY, bw, bh);
    if (!(r.w > 0 && r.h > 0)) return { w: 1, h: 1, t };
    let x = r.x, y = r.y, w = r.w, h = r.h;  // roundRect
    if (x < 1e-6) { w += x; x = 0; } if (y < 1e-6) { h += y; y = 0; }
    if (Math.abs(w - Math.round(w)) < 1e-6) w = Math.round(w); if (Math.abs(h - Math.round(h)) < 1e-6) h = Math.round(h);
    return { w: Math.max(1, Math.ceil(x + w)), h: Math.max(1, Math.ceil(y + h)), t };
  }
  function brushOf(s, assets) {  // KisBrush: the tip's size, hot spot, mask sizes and its mask or stamp for a dab
    const tip = s.tip, auto = tip.type === 'auto_brush';
    let cells = null, selection = 'random';
    if (!auto) {
      const a = assets[tip.file], stamp = color => color && !tip.colorAsMask && !tip.lightness;  // KisPredefinedBrushFactory: a colour picture is a stamp unless used as a mask or a lightness map
      const raw = () => a.gih ? a.gih.cells : [a.gbr || (im => ({ w: im.w, h: im.h, px: im.px, color: [...Array(im.w * im.h).keys()].some(i => im.px[i * 4] !== im.px[i * 4 + 1] || im.px[i * 4 + 1] !== im.px[i * 4 + 2]), image: true }))(a.image)];
      if (a.gih) selection = a.gih.selection;
      const pictures = tip.pictures ||= raw().map(c => {  // premultiplied when first needed (a tip of 200 pictures took seconds), with their pyramids made once; the preset owns them, so they go when another is chosen
        const light = (c.color || c.image && tip.lightnessMap) && !!tip.lightness;  // Krita 5's lightness map works on any image brush, grey ones too
        let img = null;
        return { color: c.color, light, pyr: null, w: c.w, h: c.h, get img() {
          if (img) return img; const px = new Float32Array(c.w * c.h * 4), src = light ? greyed(c.px, tip.lightness) : c.px;
          for (let i = 0; i < c.w * c.h; i++) { const al = src[i * 4 + 3]; for (let k = 0; k < 3; k++) px[i * 4 + k] = src[i * 4 + k] * al / 255; px[i * 4 + 3] = al; }
          return img = { w: c.w, h: c.h, px }; } }; });
      cells = pictures.map(c => ({ stamp: stamp(c.color), light: c.light, color: !!c.color, w: c.w, h: c.h, get img() { return c.img; }, get pyr() { return c.pyr; }, set pyr(v) { c.pyr = v; } }));
    }
    const g = tip.gen, W = auto ? Math.max(1, Math.trunc(Math.max(1, g.diameter))) : cells[0].w, H = auto ? Math.max(1, Math.trunc(Math.max(1, g.diameter * g.ratio))) : cells[0].h;
    const softTable = auto && g.id === 'soft' ? { res: Math.round(Math.max(g.diameter, g.diameter * g.ratio) * 4) } : null;
    if (softTable) softTable.base = transfer(g.softCurve, softTable.res + 2);
    const brush = {
      auto, cells, selection, width: W, height: H, scale: auto ? 1 : tip.scale, angle: tip.angle, cell: 0,
      supportsCaching: !auto || (Math.abs(tip.density - 1) < 1e-12 && Math.abs(tip.randomness) < 1e-12),
      characteristic(scale, ratio, rot) { const r = mapRect(brushTransform(scale * this.scale, scale * this.scale * ratio, normAngle(rot + this.angle), 0, 0, W, H), W, H); return [r.w, r.h]; },
      hotSpot(d) { const [w, h] = this.characteristic(d.scale, d.ratio, d.rot); return [Math.max(1, w) / 2, Math.max(1, h) / 2]; },
      maskSize(d, subX, subY) { const p = imageParams(d.scale * this.scale, d.scale * this.scale * d.ratio, normAngle(d.rot + this.angle), subX, subY, W, H); return [p.w, p.h]; },
      prepare(info, seqNo) {  // KisImagePipeBrush::prepareForSeqNo: the cell of this dab
        if (cells) this.cell = cells.length < 2 ? 0 : selection === 'incremental' ? seqNo % cells.length : selection === 'angular' ? Math.floor(normAngle(info.drawingAngle) / TAU * cells.length) % cells.length : Math.floor(Math.random() * cells.length);
      },
      dab(d, subX, subY, softness) {  // the dab: { w, h, a: Uint8Array (opacity 0..255), rgb: Uint8Array or null (a stamp's own colours) }
        return auto ? autoDab(this, d, subX, subY, softness) : pictureDab(this, d, subX, subY);
      },
    };
    function autoDab(b, d, subX, subY, softness) {  // KisAutoBrush::generateMaskAndApplyMaskOrCreateDab with Krita's mask applicators
      const [w, h] = b.maskSize(d, subX, subY), [hx, hy] = b.hotSpot(d), cx = hx - 0.5 + subX, cy = hy - 0.5 + subY, ang = d.rot + b.angle, ca = Math.cos(ang), sa = Math.sin(ang);
      const ew = g.diameter * d.scale, eh = g.diameter * g.ratio * d.scale * d.ratio, a = new Uint8Array(w * h);
      if (!(ew > 0 && eh > 0)) return { w, h, a, rgb: null };
      const superSample = g.antialias && (ew < 10 || eh < 10), ss = superSample ? (ew < 1 || eh < 1 ? 6 : 3) : 1, fade = maskFade(ew, eh, softness, superSample);
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
        let v;
        if (ss === 1) {  // vectorised path: a float fade, the opacity rounded once
          const X = x - cx, Y = y - cy; v = Math.round((1 - fade(ca * X - sa * Y, sa * X + ca * Y)) * 255);
        } else {  // scalar path, small antialiased tips: 8-bit fades on an ss x ss grid from the pixel's corner, averaged with integer division
          let sum = 0;
          for (let sy = 0; sy < ss; sy++) for (let sx = 0; sx < ss; sx++) { const X = x + sx / ss - cx, Y = y + sy / ss - cy; sum += fade(ca * X - sa * Y, sa * X + ca * Y); }
          v = 255 - Math.trunc(sum / (ss * ss));
        }
        if (tip.randomness) v = Math.trunc(v * ((1 - tip.randomness) + tip.randomness * Math.random()));
        if (tip.density !== 1 && v !== 0 && !(tip.density >= Math.random())) v = 0;
        a[y * w + x] = Math.max(0, Math.min(255, v));
      }
      return { w, h, a, rgb: null };
    }
    // The generators' fade at a point of the dab (none = full paint): the scalar path gives Krita's 8-bit values 0..255 (valueAt),
    // the vectorised path floats 0..1 (FastRowProcessor); both with their antialiasing fade makers (KisAntialiasingFadeMaker1D).
    function maskFade(ew, eh, softness, scalar) {
      const xc = 2 / ew, yc = 2 / eh, aa = g.antialias ? 1 : 0, top = scalar ? 255 : 1, q = v => scalar ? Math.max(0, Math.min(255, Math.trunc(v * 255))) : v;
      if (g.id === 'gauss') {  // KisGaussCircleMaskGenerator
        let fd = 1 - (g.hfade + g.vfade) / 2; if (fd === 0) fd = 1e-6; else if (fd === 1) fd = 1 - 1e-6;
        const center = 2.5 * (6761 * fd - 10000) / (Math.SQRT2 * 6761 * fd), alphaf = 255 / (2 * erf(center)), distf = Math.SQRT2 * 12500 / (6761 * fd * ew / 2), yr = ew / eh;
        const base = (E, dist) => 255 - Math.max(0, Math.min(255, Math.trunc(alphaf * (E(dist * distf + center) - E(dist * distf - center)))));
        const R = 0.5 * ew, start = Math.max(0, R - 1), startV = base(erf, start), coeff = Math.max(0, 255 - startV) / (R - start);
        return (x, y) => {
          const dist = Math.hypot(x, y * yr);
          if (dist > R) return top;
          if (aa && dist > start) return scalar ? Math.min(255, Math.trunc(startV + (dist - start) * coeff)) : (startV + (dist - start) * coeff) / 255;
          if (scalar) return base(erf, dist);
          const full = alphaf * (erfFast(dist * distf + center) - erfFast(dist * distf - center));
          return (255 - (full < 0 ? 0 : full > 254.974 ? 255 : full)) / 255;
        };
      }
      if (g.id === 'soft') {  // KisCurveCircleMaskGenerator: the softness curve over the squared distance, softened by the softness option
        if (softness !== 1) {  // setSoftness: a softness of 1 keeps the curve last made
          const pts = g.softCurve.map(p => ({ ...p }));
          if (pts.length === 2) pts.splice(1, 0, { x: (pts[0].x + pts[1].x) / 2, y: Math.min(1, Math.max(0, (pts[0].y + pts[1].y) / 2 * softness)), corner: false });  // transformCurveForSoftness
          else for (let i = 1; i < pts.length - 1; i++) pts[i].y = Math.min(1, Math.max(0, pts[i].y * softness));
          softTable.cur = transfer(pts, softTable.res + 2);
        }
        const data = softTable.cur || softTable.base, value = n => { const dd = n * softTable.res, i = Math.trunc(dd), f = dd - i; return (1 - f) * data[i] + f * data[i + 1]; };
        const xf = Math.max(0, (1 / xc - 1) * xc), yf = Math.max(0, (1 / yc - 1) * yc), start = (0.5 * (xf + yf)) ** 2;  // setSquareNormCoeffs
        const startV = Math.trunc((1 - value(start)) * 255), coeff = Math.max(0, 255 - startV) / (1 - start);
        return (x, y) => {
          const n = (x * xc) ** 2 + (y * yc) ** 2;
          if (n > 1) return top;
          if (aa && n > start) return scalar ? Math.min(255, Math.trunc(startV + (n - start) * coeff)) : (startV + (n - start) * coeff) / 255;
          const al = value(n); return scalar ? Math.max(0, Math.min(255, Math.trunc((1 - al) * 255))) : al >= 1 ? 0 : 1 - Math.max(0, al);
        };
      }
      const soft = 1 / Math.max(0.01, softness), fx = (g.hfade === 0 ? 1 : 2 / (g.hfade * ew)) * soft, fy = (g.vfade === 0 ? 1 : 2 / (g.vfade * eh)) * soft;
      if (g.shape === 'rect') return (x, y) => {  // KisRectangleMaskGenerator
        x = Math.abs(x); y = Math.abs(y); const nx = x * xc, ny = y * yc; if (nx > 1 || ny > 1) return top;
        const fxr = (x + aa) * fx, fyr = (y + aa) * fy, fxn = nx * (fxr - 1) / (fxr - nx), fyn = ny * (fyr - 1) / (fyr - ny);
        let v = 0; if (fxr > 1) v = fxn; if (fxn < fyn && fyr > 1) v = fyn; return q(v);
      };
      return (x, y) => {  // KisCircleMaskGenerator
        const n = (x * xc) ** 2 + (y * yc) ** 2; if (n > 1) return top;
        const nf = ((Math.abs(x) + aa) * fx) ** 2 + ((Math.abs(y) + aa) * fy) ** 2; if (nf < 1) return 0;
        return q(n * (nf - 1) / (nf - n));
      };
    }
    function greyed(px, adj) {  // KisColorfulBrush::brushTipImage: the picture's grey (qGray), through the mid point, brightness and contrast
      const out = Uint8ClampedArray.from(px), midX = adj.mid, midY = adj.bright > 0 ? 127.5 + adj.bright * (255 - 127.5) : 127.5 - adj.bright * (0 - 127.5);
      let loA = 0, hiA = 0, loB = 0, hiB = 255;
      const adjust = Math.abs(midX - 127) > 0.1 || adj.bright || adj.contrast;
      if (adjust && Math.abs(adj.contrast - 1) > 1e-12) {
        if (adj.contrast > 0) { loA = midY / (1 - adj.contrast) / midX; hiA = (255 - midY) / (1 - adj.contrast) / (255 - midX); }
        else { loA = midY * (1 + adj.contrast) / midX; hiA = (255 - midY) * (1 + adj.contrast) / (255 - midX); }
        loB = midY - midX * loA; hiB = midY - midX * hiA;
      }
      for (let i = 0; i < out.length; i += 4) {
        let v = (out[i] * 11 + out[i + 1] * 16 + out[i + 2] * 5) >> 5;
        if (adjust) v = v >= midX ? Math.min(255, Math.round(hiA * v + hiB)) : Math.max(0, Math.round(loA * v + loB));
        out[i] = out[i + 1] = out[i + 2] = v;
      }
      return out;
    }
    function emptyTiles(L, kind) {  // per 8 x 8 tile of a pyramid level, whether every sample in it paints nothing (made once per level and kind)
      const key = 'empty' + (kind > 1 ? kind : 0); if (L[key]) return L[key];
      const P = L.u8, TX = (L.w + 7) >> 3, TY = (L.h + 7) >> 3, out = new Uint8Array(TX * TY).fill(1);
      for (let j = 0; j < L.h; j++) for (let i = 0; i < L.w; i++) {  // a pixel that paints marks every tile whose samples reach it (it and the tiles left and above)
        const q = (j * L.w + i) * 4, al = P[q + 3];
        const blank = !al || (kind === 3 ? P[q] === al : kind === 2 ? P[q] === al && P[q + 1] === al && P[q + 2] === al : false);  // nothing, or white paper in a mask
        if (blank) continue;
        for (const ty of [j >> 3, (j - 1) >> 3]) for (const tx of [i >> 3, (i - 1) >> 3]) if (tx >= 0 && ty >= 0) out[ty * TX + tx] = 0;
      }
      return L[key] = out;
    }
    let spare = null;  // the mask of a dab the cache let go of, painted over by the next dab instead of a new array each dab
    const spareMask = n => { const m = spare && spare.length >= n ? spare.subarray(0, n).fill(0) : new Uint8Array(n); spare = null; return m; };
    brush.recycle = dab => { if (dab.a.buffer.byteLength > (spare ? spare.buffer.byteLength : 0)) spare = new Uint8Array(dab.a.buffer); };
    function pictureDab(b, d, subX, subY) {  // KisBrush::generateMaskAndApplyMaskOrCreateDab: the pyramid level nearest the scale, drawn smoothly turned and scaled
      const c = cells[b.cell], pyr = c.pyr ||= pyramid(c.img), scale = d.scale * b.scale, rot = -normAngle(d.rot + b.angle);
      const level = pyr.nearest(scale);
      const L = pyr.level(level), p = imageParams(scale, scale * d.ratio, rot, subX, subY, pyr.w, pyr.h, L.w, L.h), t = p.t;
      const det = t[0] * t[3] - t[1] * t[2], inv = [t[3] / det, -t[1] / det, -t[2] / det, t[0] / det];
      // Krita draws the level with QPainter's smooth transform (Qt's fetchTransformedBilinear on 8-bit premultiplied pixels): the place in the
      // picture in 16.16 fixed point, the four neighbours weighed by 8-bit fractions, outside the picture empty
      const a = spareMask(p.w * p.h), rgb = c.stamp ? new Uint8Array(p.w * p.h * 3) : null, light = c.light ? new Uint8Array(p.w * p.h) : null;
      const rows = new Int32Array(p.h * 2), P = L.u8, LW = L.w, LH = L.h, opaque = L.opaque, s = new Int32Array(4);  // rows: each row's [first, past last) pixel the turned picture can reach
      const kind = light ? 0 : rgb ? 1 : c.color ? 2 : 3, G = L.dark;  // a lightness map, a stamp's colours, a colour picture as a mask, a grey picture as a mask
      const span = (c0, step, hi, lo, up) => {  // the x where c0 + step x stays strictly inside (-0.5, hi + 0.5): [lo, up) narrowed
        if (!step) return c0 > -0.5 && c0 < hi + 0.5 ? [lo, up] : [0, 0];
        const e0 = (-0.5 - c0) / step, e1 = (hi + 0.5 - c0) / step;
        return [Math.max(lo, Math.floor(Math.min(e0, e1))), Math.min(up, Math.ceil(Math.max(e0, e1)) + 1)];
      };
      const dU = Math.round(inv[0] * 65536) | 0, dV = Math.round(inv[1] * 65536) | 0, RW = LW * 4, empty = emptyTiles(L, kind), TX = (LW + 7) >> 3;
      for (let y = 0; y < p.h; y++) {
        const Y = y + 0.5 - t[5], u0 = inv[0] * (0.5 - t[4]) + inv[2] * Y, v0 = inv[1] * (0.5 - t[4]) + inv[3] * Y;
        let [x0, x1] = span(u0, inv[0], LW, 0, p.w); [x0, x1] = span(v0, inv[1], LH, x0, x1);
        if (x1 < x0) x1 = x0;
        let U = Math.round((u0 + inv[0] * x0 - 0.5) * 65536) | 0, V = Math.round((v0 + inv[1] * x0 - 0.5) * 65536) | 0;
        for (let x = x0, i = y * p.w + x0; x < x1; x++, i++, U += dU, V += dV) {  // this runs for every pixel of every picture dab
          const i0 = U >> 16, j0 = V >> 16; if (i0 < -1 || j0 < -1 || i0 >= LW || j0 >= LH) continue;
          if (i0 >= 0 && j0 >= 0 && empty[(j0 >> 3) * TX + (i0 >> 3)]) {  // a tile of the picture that paints nothing: on to where the row leaves it
            const tu = i0 & ~7, tv = j0 & ~7, nu = dU > 0 ? Math.ceil((((tu + 8) << 16) - U) / dU) : dU < 0 ? Math.floor((U - (tu << 16)) / -dU) + 1 : 1e9;
            const nv = dV > 0 ? Math.ceil((((tv + 8) << 16) - V) / dV) : dV < 0 ? Math.floor((V - (tv << 16)) / -dV) + 1 : 1e9, n = Math.max(1, Math.min(nu, nv)) - 1;
            x += n; i += n; U += n * dU; V += n * dV; continue;
          }
          const dx = (U >> 8) & 255, dy = (V >> 8) & 255, w00 = (256 - dx) * (256 - dy), w10 = dx * (256 - dy), w01 = (256 - dx) * dy, w11 = dx * dy, q = (j0 * LW + i0) * 4;
          if (kind === 3) {  // a grey picture as a mask: its coverage plane, one value a pixel (premultiplied, so it is weighed as the picture is)
            const e = j0 * LW + i0;
            if (i0 >= 0 && j0 >= 0 && i0 < LW - 1 && j0 < LH - 1) a[i] = (G[e] * w00 + G[e + 1] * w10 + G[e + LW] * w01 + G[e + LW + 1] * w11) >> 16;
            else a[i] = ((i0 >= 0 && j0 >= 0 ? G[e] * w00 : 0) + (i0 < LW - 1 && j0 >= 0 ? G[e + 1] * w10 : 0) + (i0 >= 0 && j0 < LH - 1 ? G[e + LW] * w01 : 0) + (i0 < LW - 1 && j0 < LH - 1 ? G[e + LW + 1] * w11 : 0)) >> 16;
            continue;
          }
          let al, s0, s1 = 0, s2 = 0;
          if (i0 >= 0 && j0 >= 0 && i0 < LW - 1 && j0 < LH - 1) {  // inside: the four neighbours straight
            const q2 = q + RW; if (!opaque && !(P[q + 3] | P[q + 7] | P[q2 + 3] | P[q2 + 7])) continue;
            al = opaque ? 255 : (P[q + 3] * w00 + P[q + 7] * w10 + P[q2 + 3] * w01 + P[q2 + 7] * w11) >> 16; if (!al) continue;
            s0 = (P[q] * w00 + P[q + 4] * w10 + P[q2] * w01 + P[q2 + 4] * w11) >> 16;
            if (kind === 1 || kind === 2) { s1 = (P[q + 1] * w00 + P[q + 5] * w10 + P[q2 + 1] * w01 + P[q2 + 5] * w11) >> 16; s2 = (P[q + 2] * w00 + P[q + 6] * w10 + P[q2 + 2] * w01 + P[q2 + 6] * w11) >> 16; }
          } else {  // the edge: neighbours outside the picture are empty
            const in00 = i0 >= 0 && j0 >= 0, in10 = i0 < LW - 1 && j0 >= 0, in01 = i0 >= 0 && j0 < LH - 1, in11 = i0 < LW - 1 && j0 < LH - 1;
            for (let k = 0; k < 4; k++) s[k] = ((in00 ? P[q + k] * w00 : 0) + (in10 ? P[q + 4 + k] * w10 : 0) + (in01 ? P[q + RW + k] * w01 : 0) + (in11 ? P[q + RW + 4 + k] * w11 : 0)) >> 16;
            al = s[3]; if (!al) continue; s0 = s[0]; s1 = s[1]; s2 = s[2];
          }
          const toByte = UNPREMUL[al], r = Math.min(255, (s0 * toByte + 0x8000) >> 16);
          if (kind === 0) { a[i] = al; light[i] = r; }
          else {
            const g = Math.min(255, (s1 * toByte + 0x8000) >> 16), bl = Math.min(255, (s2 * toByte + 0x8000) >> 16);
            if (kind === 1) { a[i] = al; rgb[i * 3] = r; rgb[i * 3 + 1] = g; rgb[i * 3 + 2] = bl; } else a[i] = mul(255 - ((r * 11 + g * 16 + bl * 5 + 16) >> 5), al);
          }
        }
        let f = x0, e = x1; const row = y * p.w; while (f < e && !a[row + f]) f++; while (e > f && !a[row + e - 1]) e--;
        rows[y * 2] = f; rows[y * 2 + 1] = e;  // the row's first and past last pixel that paints
      }
      return { w: p.w, h: p.h, a, rgb, light, rows };
    }
    return brush;
  }
  // GIMP brushes (gbr) and image pipes (gih) into pictures { w, h, px RGBA, color }; a grey gbr becomes a grey picture whose darkness is its paint
  function readGbr(bytes, at = 0) {
    const dv = new DataView(bytes.buffer, bytes.byteOffset + at), hs = dv.getUint32(0), w = dv.getUint32(8), h = dv.getUint32(12), bpp = dv.getUint32(16);
    const px = new Uint8Array(w * h * 4), data = bytes.subarray(at + hs, at + hs + w * h * bpp); let color = false;
    for (let i = 0; i < w * h; i++) {
      if (bpp === 1) px.set([255 - data[i], 255 - data[i], 255 - data[i], 255], i * 4);
      else { px.set(data.subarray(i * 4, i * 4 + 4), i * 4); if (data[i * 4] !== data[i * 4 + 1] || data[i * 4 + 1] !== data[i * 4 + 2]) color = true; }
    }
    return { px, w, h, color, image: bpp === 4, end: at + hs + w * h * bpp };  // image: a 4-byte picture, Krita's image brush even when grey (KisGbrBrush)
  }
  function readGih(bytes) {  // a name line, a parameters line (ncells, sel0), then each cell as a gbr; a file may hold fewer cells than it says
    let i = 0; const line = () => { const s = i; while (bytes[i] !== 10) i++; return new TextDecoder().decode(bytes.subarray(s, i++)); };
    line(); const params = line(), n = +params.split(' ')[0], cells = [];
    for (let k = 0; k < n && i + 28 < bytes.length; k++) { const c = readGbr(bytes, i); if (c.end > bytes.length) break; cells.push(c); i = c.end; }
    return { cells, selection: (/sel0:(\w+)/.exec(params) || [])[1] || 'random' };
  }

  // SECTION: TEXTURE -- the paper pattern (KisTextureMaskInfo::recalculateMask) and how it cuts each dab (KisTextureOption::apply, masking composite ops)
  function textureMask(tx, image, erasing) {
    let img = { w: image.w, h: image.h, px: Float32Array.from(image.px) };
    if (Math.abs(tx.scale) > 1e-12 && Math.abs(tx.scale - 1) > 1e-12) {
      for (let i = 0; i < img.w * img.h; i++) for (let k = 0; k < 3; k++) img.px[i * 4 + k] *= img.px[i * 4 + 3] / 255;
      const r = mapRect([tx.scale, 0, 0, tx.scale, 0, 0], img.w, img.h), w = Math.max(2, Math.round(r.w)), h = Math.max(2, Math.round(r.h)), k = Math.min(w / img.w, h / img.h);
      img = scaleImage(img, Math.round(img.w * k), Math.round(img.h * k));
      for (let i = 0; i < img.w * img.h; i++) for (let c = 0; c < 3; c++) img.px[i * 4 + c] = img.px[i * 4 + 3] ? img.px[i * 4 + c] * 255 / img.px[i * 4 + 3] : 0;
    }
    const m = new Uint8Array(img.w * img.h), invert = tx.invert !== erasing;  // AutoInvertOnErase inverts once more for the eraser
    for (let i = 0; i < img.w * img.h; i++) {
      const R = Math.round(img.px[i * 4]), G = Math.round(img.px[i * 4 + 1]), B = Math.round(img.px[i * 4 + 2]), a = Math.round(img.px[i * 4 + 3]) / 255;
      let v = Math.trunc((R * 11 + G * 16 + B * 5) / 32) / 255 * a + (1 - a);
      v = Math.min(1, Math.max(0, ((v - tx.brightness) - 0.5) * tx.contrast + 0.5));
      if (invert) v = 1 - v;
      const np = tx.neutralPoint;
      v = (np === 1 || (np !== 0 && v <= np)) ? v / (2 * np) : 0.5 + (v - np) / (2 - 2 * np);
      if (tx.cutoffPolicy && (v < tx.cutoffLeft / 255 || v > tx.cutoffRight / 255)) v = tx.cutoffPolicy === 1 ? 0 : 1;
      m[i] = u8(v);
    }
    return { w: img.w, h: img.h, m };
  }
  function textureOp(mode, soft, strength) {  // KisMaskingBrushCompositeOp with strength: the pattern (src) on the dab's alpha (dst)
    const st = u8(strength), inv = 255 - st;
    switch (mode) {
      case 0: return soft ? (s, d) => mul(unionShape(s, inv), d) : (s, d) => mul3(s, d, st);  // multiply
      case 1: return soft ? (s, d) => Math.max(0, d - mul(s, st)) : (s, d) => Math.max(0, d - (s + inv));  // subtract
      case 2: return soft ? (s, d) => Math.min(unionShape(s, inv), d) : (s, d) => Math.min(s, mul(d, st));  // darken
      default: return (s, d) => d;  // the other texturing modes: no preset of these families uses them
    }
  }
  const TEXTURE_TABLES = new Map();
  function unionShape(a, b) { return a + b - mul(a, b); }
  function applyTexture(dab, left, top, tex, s, info, stroke) {
    const tx = s.texture, st = u8(checked(tx.strength, info)), key = tx.mode * 512 + (tx.soft ? 256 : 0) + st;
    const table = TEXTURE_TABLES.get(key) || (() => {  // the composite for every pattern value and dab alpha, worked out once per mode and strength
      const op = textureOp(tx.mode, tx.soft, st / 255), t = new Uint8Array(65536);
      for (let v = 0; v < 256; v++) for (let d = 0; d < 256; d++) t[v << 8 | d] = op(v, d);
      TEXTURE_TABLES.set(key, t); return t;
    })();
    const offX = tx.randomX ? (stroke.texOff[0] ??= Math.floor(Math.random() * tex.w)) : tx.offsetX, offY = tx.randomY ? (stroke.texOff[1] ??= Math.floor(Math.random() * tex.h)) : tx.offsetY;
    const x0 = left % tex.w - offX, y0 = top % tex.h - offY;
    const A = dab.a, M = tex.m, TW = tex.w;
    for (let y = 0; y < dab.h; y++) { const row = wrap(y0 + y, 0, tex.h) * TW, xa = dab.rows ? dab.rows[y * 2] : 0, xb = dab.rows ? dab.rows[y * 2 + 1] : dab.w;
      for (let x = xa, i = y * dab.w + xa, u = wrap(x0 + xa, 0, TW); x < xb; x++, i++, u = u + 1 === TW ? 0 : u + 1) if (A[i]) A[i] = table[M[row + u] << 8 | A[i]]; }
  }

  // SECTION: COMPOSITE -- Krita's composite ops on 8-bit RGBA with straight alpha (KoCompositeOpOver, Erase, AlphaDarken creamy)
  function over(D, i, c, srcA, opacity) {  // KoCompositeOpAlphaBase<Over>
    const sa = opacity === 255 ? srcA : mul(srcA, opacity); if (!sa) return;
    const da = D[i + 3]; let blend;
    if (da === 255) blend = sa;
    else if (da === 0) { D[i + 3] = sa; blend = 255; }
    else { const na = da + mul(255 - da, sa); D[i + 3] = na; blend = div(sa, na); }
    if (blend === 255) { D[i] = c[0]; D[i + 1] = c[1]; D[i + 2] = c[2]; } else for (let k = 0; k < 3; k++) D[i + k] = lerp8(D[i + k], c[k], blend);
  }
  function erase(D, i, srcA, opacity) { D[i + 3] = mul(D[i + 3], 255 - mul(srcA, opacity)); }
  function layOn(D, i, c, a, opacity, op, glaze) { if (op === 'erase') erase(D, i, a, opacity); else if (glaze && D[i + 3]) glazeOver(D, i, c, a, opacity); else over(D, i, c, a, opacity); }
  // The game's glaze (owner 1 Dec: watercolours must mix): a see-through stroke over paint mixes with it as pigment (Mixbox), as a watercolour wash
  // over a dry one does (blue under yellow makes green); over bare paper it is Krita's over.
  const glazeLatents = new Map(), GA = new Float32Array(6), GRGB = [0, 0, 0];
  const latentOfByte = (r, g, b) => { const key = r << 16 | g << 8 | b; let l = glazeLatents.get(key); if (!l) { if (glazeLatents.size > 65535) glazeLatents.clear(); l = new Float32Array(6); toLatent([r / 255, g / 255, b / 255], l, 0); glazeLatents.set(key, l); } return l; };
  function glazeOver(D, i, c, srcA, opacity) {
    const sa = opacity === 255 ? srcA : mul(srcA, opacity); if (!sa) return;
    const da = D[i + 3], na = da === 255 ? 255 : da + mul(255 - da, sa), t = div(sa, na) / 255;
    const A = latentOfByte(D[i], D[i + 1], D[i + 2]), B = latentOfByte(c[0], c[1], c[2]);
    for (let k = 0; k < 6; k++) GA[k] = A[k] + (B[k] - A[k]) * t;
    poly(GA[0], GA[1], GA[2], GRGB); for (let k = 0; k < 3; k++) D[i + k] = Math.round(255 * Math.min(1, Math.max(0, GRGB[k] + GA[3 + k])));
    D[i + 3] = na;
  }
  function alphaDarken(D, i, c, msk, p) {  // KoCompositeOpAlphaDarken with the creamy parameters; p: opacity, flow, average opacity (8-bit) and flow == 1
    let v = msk * p.opacity + 0x80; const sa = ((v >> 8) + v) >> 8, da = D[i + 3];  // mul and lerp8 written out: this runs for every pixel of every dab
    if (da) {
      v = (c[0] - D[i]) * sa + 0x80; D[i] += ((v >> 8) + v) >> 8; v = (c[1] - D[i + 1]) * sa + 0x80; D[i + 1] += ((v >> 8) + v) >> 8;
      v = (c[2] - D[i + 2]) * sa + 0x80; D[i + 2] += ((v >> 8) + v) >> 8;
    } else { D[i] = c[0]; D[i + 1] = c[1]; D[i + 2] = c[2]; }
    D[i + 3] = darkenedAlpha(da, msk, sa, p);
  }
  function darkenedAlpha(da, msk, sa, p) {  // alpha darken's alpha (KoCompositeOpAlphaDarken): on its own for an alpha-only layer, the masking brush's (Alpha8)
    let full;
    if (p.average > p.opacity) full = p.average > da ? lerp8(sa, p.average, div(da, p.average)) : da;
    else full = p.opacity > da ? lerp8(da, p.opacity, msk) : da;
    return p.flowOne ? full : lerp8(da, full, p.flow);
  }
  const blendAverage = (opacity, avg) => avg < opacity ? opacity : 0.1 * opacity + 0.9 * avg;  // KisPainter::blendAverageOpacity

  // SECTION: DABS -- KisDabCache: where a dab goes (hot spot, sub-pixel, mirror), reused while the precision allows, then the texture
  const PRECISION = [[Math.PI / 180, 0.05, 1, 0.01, 0.05], [Math.PI / 180, 0.01, 1, 0.01, 0.01], [Math.PI / 180, 0, 1, 0.01, 1e-6], [Math.PI / 180, 0, 0.5, 0.01, 1e-6], [1e-6, 0, 1e-6, 1e-6, 1e-6]];
  function dabCache(s, brush, assets, stroke, noSubPixel) {
    const tex = s.texture && assets[s.texture.pattern] ? (s.texture.mask ||= textureMask(s.texture, assets[s.texture.pattern].image, s.texture.autoInvertOnErase && s.compositeOp === 'erase')) : null;
    let last = null, seqNo = 0, textured = new Uint8Array(0);
    const imprecise = s.scatter.on || s.rotation.on || s.airbrush;  // KisBrushOp: hasImprecisePositionOptions
    return function fetch(d, pos, info, softness) {  // d: { scale, ratio, rot }; returns { x, y, dab } or null
      const mir = mirrorOf(s, info), shape = { ...d, rot: mir.flipped ? TAU - d.rot : d.rot };
      brush.prepare(info, seqNo++);
      const [hx, hy] = brush.hotSpot(shape);
      let x = Math.floor(pos[0] - hx), y = Math.floor(pos[1] - hy), sx = noSubPixel ? 0 : pos[0] - hx - x, sy = noSubPixel ? 0 : pos[1] - hy - y;
      let [w, h] = brush.maskSize(shape, sx, sy);
      if (mir.h) { sx = wrap(-(pos[0] + hx), 0, 1); w = brush.maskSize(shape, sx, sy)[0]; x = Math.round(pos[0] + sx + hx) - w; }
      if (mir.v) { sy = wrap(-(pos[1] + hy), 0, 1); h = brush.maskSize(shape, sx, sy)[1]; y = Math.round(pos[1] + sy + hy) - h; }
      const params = { angle: shape.rot, w, h, sx, sy, softness, ratio: shape.ratio, index: brush.cell, mh: mir.h, mv: mir.v };
      const level = (s.precision.auto ? (Math.min(w, h) < 30 || !imprecise ? 5 : 3) : s.precision.level) - 1, pr = PRECISION[Math.max(0, Math.min(4, level))];
      const same = last && brush.supportsCaching && Math.abs(params.angle - last.p.angle) <= pr[0] && Math.abs(w - last.p.w) <= Math.trunc(pr[1] * w) && Math.abs(h - last.p.h) <= Math.trunc(pr[1] * h)
        && Math.abs(sx - last.p.sx) <= pr[2] && Math.abs(sy - last.p.sy) <= pr[2] && Math.abs(softness - last.p.softness) <= pr[3] && Math.abs(params.ratio - last.p.ratio) <= pr[4]
        && params.index === last.p.index && params.mh === last.p.mh && params.mv === last.p.mv;
      if (!same) {
        const dab = brush.dab(shape, sx, sy, softness);
        if (mir.h || mir.v) flip(dab, mir.h, mir.v);
        if (last) brush.recycle(last.dab);
        last = { p: params, dab };
      }
      let dab = last.dab;
      if (s.sharpness.on) dab = { ...dab, a: sharpened(dab.a, sizeLike(s.sharpness, info), s.sharpSoftness) };  // postProcessDab: the threshold, then the texture
      if (tex) {  // the texture on a copy of the mask (kept between dabs: the textured dab is used before the next one is fetched)
        if (dab === last.dab) { if (textured.length < dab.a.length) textured = new Uint8Array(dab.a.length); textured.set(dab.a); dab = { ...dab, a: textured.subarray(0, dab.a.length) }; }
        applyTexture(dab, x, y, tex, s, info, stroke);
      }
      return { x, y, dab };
    };
  }
  function sharpened(a, threshold, softness) {  // KisSharpnessOption::applyThreshold
    const tol = Math.trunc(255 - threshold * 255), low = Math.trunc((100 - softness) * tol / 100), out = a.slice();
    for (let i = 0; i < out.length; i++) if (out[i] > tol) out[i] = 255; else if (out[i] <= low) out[i] = 0;
    return out;
  }
  function flip(dab, h, v) {  // mirrored in place: each pixel swapped with its mirror once
    const W = dab.w, H = dab.h, a = dab.a, rgb = dab.rgb, light = dab.light;
    const swap = (i, j) => {
      let t = a[i]; a[i] = a[j]; a[j] = t;
      if (light) { t = light[i]; light[i] = light[j]; light[j] = t; }
      if (rgb) for (let k = 0; k < 3; k++) { t = rgb[i * 3 + k]; rgb[i * 3 + k] = rgb[j * 3 + k]; rgb[j * 3 + k] = t; }
    };
    if (h) for (let y = 0; y < H; y++) for (let x = 0, r = y * W; x < W >> 1; x++) swap(r + x, r + W - 1 - x);
    if (v) for (let y = 0; y < H >> 1; y++) for (let x = 0; x < W; x++) swap(y * W + x, (H - 1 - y) * W + x);
    const rows = dab.rows; if (!rows) return;  // the rows' spans mirrored with them
    if (h) for (let y = 0; y < H; y++) { const x0 = rows[y * 2]; rows[y * 2] = W - rows[y * 2 + 1]; rows[y * 2 + 1] = W - x0; }
    if (v) for (let y = 0; y < H >> 1; y++) for (let k = 0; k < 2; k++) { const t = rows[y * 2 + k]; rows[y * 2 + k] = rows[(H - 1 - y) * 2 + k]; rows[(H - 1 - y) * 2 + k] = t; }
  }

  // SECTION: MIXING -- wet paint mixes like real pigment (Mixbox, ../lib/mixbox, CC BY-NC 4.0, Secret Weapons; the rule for these pages, ../README.md How we work 6),
  // where Krita mixes RGB (blue and yellow make grey there, green here). Ported from mixbox.glsl: a colour's latent is its pigment amounts (from the table) and what they miss.
  let LUT = null, LUT_FLIP = false;  // the table: 512 x 512 RGB bytes, 64 blue slices of 64 x 64 (red, green) in 8 x 8 tiles
  function useMixbox(rgb) { LUT = rgb; LUT_FLIP = rgb[2] < 0.1 * 255; }  // mixbox_rgb_to_latent's check of the table's first texel
  const MB = [[.07717053, .02826978, .24832992], [.95912302, .80256528, .03561839], [.74683774, .04868586, 0], [.99518138, .99978149, .99704802], [.04819146, .83363781, .32515377],
    [-.68146950, 1.46107803, 1.06980936], [.27058419, -.15324870, 1.98735057], [.80478189, .67093710, .18424500], [-.35031003, 1.37855826, 3.68865000], [1.05128046, 1.97815239, 2.82989073],
    [3.21607125, .81270228, 1.03384539], [2.78893374, .41565549, -.04487295], [3.02162577, 2.55374103, .32766114], [2.95124691, 2.81201112, 1.17578442], [2.82677043, .79933038, 1.81715262],
    [2.99691099, 1.22593053, 1.80653661], [1.87394106, 2.05027182, -.29835996], [2.56609566, 7.03428198, .62575374], [4.08329484, -1.40408358, 2.14995522], [6.00078678, 2.55552042, 1.90739502]];
  const MBF = Float64Array.from(MB.flat()), PW = new Float64Array(20);  // the table flat, and the polynomial's 20 terms (filled in place: this runs for every pixel a wet brush changes)
  function poly(c0, c1, c2, out) {  // mixbox_eval_polynomial
    const c3 = 1 - (c0 + c1 + c2), w = PW;
    w[0] = c0 * c0 * c0; w[1] = c1 * c1 * c1; w[2] = c2 * c2 * c2; w[3] = c3 * c3 * c3; w[4] = c0 * c0 * c1; w[5] = c0 * c1 * c1; w[6] = c0 * c0 * c2; w[7] = c0 * c2 * c2;
    w[8] = c0 * c0 * c3; w[9] = c0 * c3 * c3; w[10] = c1 * c1 * c2; w[11] = c1 * c2 * c2; w[12] = c1 * c1 * c3; w[13] = c1 * c3 * c3; w[14] = c2 * c2 * c3; w[15] = c2 * c3 * c3;
    w[16] = c0 * c1 * c2; w[17] = c0 * c1 * c3; w[18] = c0 * c2 * c3; w[19] = c1 * c2 * c3;
    let r = 0, g = 0, b = 0; for (let i = 0; i < 20; i++) { r += w[i] * MBF[i * 3]; g += w[i] * MBF[i * 3 + 1]; b += w[i] * MBF[i * 3 + 2]; }
    out[0] = r; out[1] = g; out[2] = b;
  }
  function texel(x, y, z, k) { const tx = (z % 8) * 64 + Math.min(63, x), ty = Math.floor(z / 8) * 64 + Math.min(63, y); return LUT[((LUT_FLIP ? 511 - ty : ty) * 512 + tx) * 3 + k] / 255; }
  const lutSlice = (ix, iy, z, k, fx, fy) => (texel(ix, iy, z, k) * (1 - fx) + texel(ix + 1, iy, z, k) * fx) * (1 - fy) + (texel(ix, iy + 1, z, k) * (1 - fx) + texel(ix + 1, iy + 1, z, k) * fx) * fy;  // bilinear in red and green
  const P3 = [0, 0, 0];
  function toLatent(rgb, L, o) {  // mixbox_rgb_to_latent into L[o..o+5]: the table's pigments (bilinear in red and green, linear in blue), then the rest
    const x = Math.min(1, Math.max(0, rgb[0])) * 63, y = Math.min(1, Math.max(0, rgb[1])) * 63, z = Math.min(1, Math.max(0, rgb[2])) * 63;
    const ix = Math.floor(x), iy = Math.floor(y), iz = Math.floor(z), fx = x - ix, fy = y - iy, fz = z - iz;
    for (let k = 0; k < 3; k++) L[o + k] = fz > 0 ? lutSlice(ix, iy, iz, k, fx, fy) * (1 - fz) + lutSlice(ix, iy, Math.min(63, iz + 1), k, fx, fy) * fz : lutSlice(ix, iy, iz, k, fx, fy);
    poly(L[o], L[o + 1], L[o + 2], P3); for (let k = 0; k < 3; k++) L[o + 3 + k] = Math.min(1, Math.max(0, rgb[k])) - P3[k];
  }

  // SECTION: PAINT OPS -- what one dab does: the brush op (KisBrushOp), the spray op (KisSprayPaintOp, SprayBrush), the colour smudge op (KisColorSmudgeOp, legacy mask strategy)
  function spacingOf(s, brush, scale, rot, info) {  // KisPaintOpPluginUtils::effectiveSpacing; the dab's ratio and turn do not count, the spacing's turn does
    const extra = s.spacing.on ? sizeLike(s.spacing, info) : 1, [w, h] = brush.characteristic(scale, 1, 0), t = s.tip;
    const auto = v => t.autoSpacingCoeff * (v < 1 ? v : Math.sqrt(v));
    let x, y;
    if (s.isotropic) { const m = Math.max(w, h); x = y = (t.useAutoSpacing ? auto(m) : m * t.spacing) * extra; rot = 0; }
    else { x = (t.useAutoSpacing ? auto(w) : w * t.spacing) * extra; y = (t.useAutoSpacing ? auto(h) : h * t.spacing) * extra; }
    return { enabled: !(s.airbrush && s.ignoreSpacing), x, y, rot };
  }
  const timingOf = (s, info) => s.airbrush ? (r => r <= 0 ? LONG_TIME : 1000 / s.airbrushRate / r)(checked(s.rate, info)) : LONG_TIME;  // effectiveTiming
  function brushOp(s, target, assets, stroke) {  // paints into target: { data, W, H, mode: 'wash' (alpha darken) or the composite op, color, dirty() }
    const brush = brushOf(s, assets), fetch = dabCache(s, brush, assets, stroke, false);
    let average = 0, lightKey = null, lightTable = null;
    const stampColor = [0, 0, 0];  // a stamp's colour at one pixel, filled in place (an array a pixel made the big tips slow)
    return {
      spacing(info) { return spacingOf(s, brush, checked(s.size, info), rotationOf(s.rotation, info), info); },
      paintAt(info) {
        const scale = checked(s.size, info);
        if (scale * brush.scale * brush.width < 0.01 || scale * brush.scale * brush.height < 0.01) return { enabled: true, x: 0, y: 0, rot: 0 };  // checkSizeTooSmall
        const d = { scale, ratio: checked(s.ratio, info), rot: rotationOf(s.rotation, info) };
        let pos = info.pos;
        if (s.scatter.on && (s.scatterX || s.scatterY)) {  // KisScatterOption::apply, jitter by the dab's larger side
          const [mw, mh] = brush.maskSize(d, 0, 0), dia = Math.max(mw, mh), v = sizeLike(s.scatter, info), j = (2 * Math.random() - 1) * dia * v;
          if (s.scatterX && s.scatterY) pos = [pos[0] + j, pos[1] + (2 * Math.random() - 1) * dia * v];
          else { const c = Math.cos(info.drawingAngle), sn = Math.sin(info.drawingAngle); pos = s.scatterX ? [pos[0] + c * j, pos[1] + sn * j] : [pos[0] - sn * j, pos[1] + c * j]; }
        }
        const opacity = s.wash && target.indirect ? sizeLike(s.opacity, info, false) : sizeLike(s.opacity, info), flow = sizeLike(s.flow, info);
        const softness = s.softness.on ? sizeLike(s.softness, info) : 1;
        const { x, y, dab } = fetch(d, pos, info, softness);
        average = blendAverage(opacity, average);
        const D = target.data, W = target.W, H = target.H, p = { opacity: u8(opacity), flow: u8(flow), flowOne: flow === 1, average: u8(Math.abs(opacity - average) <= 1e-5 * Math.max(opacity, average) ? opacity : average) };
        const color = dabColor(s, info, target.color), passes = target.passes && target.passes.dab(info.pos, Math.max(dab.w, dab.h));
        if (dab.light && lightKey !== color.join()) { lightKey = color.join(); lightTable = lightnessColors(color); }
        const wash = target.mode === 'wash', empty = wash && p.average > p.opacity, rows = !empty && dab.rows;  // alpha darken with no mask changes nothing unless the average opacity is above the opacity
        const A = dab.a, light = dab.light, rgb = dab.rgb, dw = dab.w;
        if (target.alphaOnly) for (let j = Math.max(0, -y); j < dab.h && y + j < H; j++) {  // a layer of alpha only (the mask): alpha darken's alpha
          const i0 = Math.max(0, -x, rows ? rows[j * 2] : 0), i1 = Math.min(W - x, rows ? rows[j * 2 + 1] : dw);
          for (let i = i0, k = j * dw + i0, o = (y + j) * W + x + i0; i < i1; i++, k++, o++) { const a = A[k]; if (a || (empty && D[o])) D[o] = darkenedAlpha(D[o], a, mul(a, p.opacity), p); }
        }
        else for (let j = Math.max(0, -y); j < dab.h && y + j < H; j++) {
          const i0 = Math.max(0, -x, rows ? rows[j * 2] : 0), i1 = Math.min(W - x, rows ? rows[j * 2 + 1] : dw);
          for (let i = i0, k = j * dw + i0, o = ((y + j) * W + x + i0) * 4; i < i1; i++, k++, o += 4) {
            const a = A[k]; if (!a && !(empty && D[o + 3])) continue;
            const c = light ? lightTable[light[k]] : rgb ? (stampColor[0] = rgb[k * 3], stampColor[1] = rgb[k * 3 + 1], stampColor[2] = rgb[k * 3 + 2], stampColor) : color;
            if (passes && a) passes.touch(D, o);
            if (wash) alphaDarken(D, o, c, a, p); else layOn(D, o, c, a, p.opacity, target.mode);
          }
        }
        target.dirty(x, y, x + dab.w - 1, y + dab.h - 1, empty ? null : dab.rows);
        return spacingOf(s, brush, scale, d.rot, info);
      },
    };
  }
  function markerOp(s, target) {  // KisRoundMarkerOp: KisMarkerPainter::fillFullCircle at each dab (the swept circles between dabs: dabs a tenth apart cover them)
    const m = s.marker;
    const spacing = (info, d) => { const v = (m.useAutoSpacing ? m.autoSpacingCoeff * (d < 1 ? d : Math.sqrt(d)) : d * m.spacing) * (s.spacing.on ? sizeLike(s.spacing, info) : 1); return { enabled: true, x: v, y: v, rot: 0 }; };
    return {
      spacing: info => spacing(info, m.diameter * checked(s.size, info)),
      paintAt(info) {
        const d = m.diameter * checked(s.size, info), r = d / 2;
        if (d < 0.01) return { enabled: true, x: 0, y: 0, rot: 0 };  // checkSizeTooSmall
        const cx = info.pos[0] - 0.5, cy = info.pos[1] - 0.5, fade = 1 / ((r + 1) ** 2 - r * r), D = target.data, W = target.W, H = target.H, c = target.color;  // KisAlgebra2D::OuterCircle
        const passes = target.passes && target.passes.dab(info.pos, d + 2);
        const x0 = Math.max(0, Math.floor(cx - r - 1)), x1 = Math.min(W - 1, Math.ceil(cx + r + 1)), y0 = Math.max(0, Math.floor(cy - r - 1)), y1 = Math.min(H - 1, Math.ceil(cy + r + 1));
        for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
          const v = ((x - cx) ** 2 + (y - cy) ** 2 - r * r) * fade; if (v > 1) continue;
          const a = v > 0 ? Math.trunc((1 - v) * 255) : 255, o = (y * W + x) * 4;
          if (passes) passes.touch(D, o);
          if (a > D[o + 3]) { D[o] = c[0]; D[o + 1] = c[1]; D[o + 2] = c[2]; D[o + 3] = a; }
        }
        target.dirty(x0, y0, x1, y1);
        return spacing(info, d);
      },
    };
  }
  function hairyOp(s, target, assets) {  // KisHairyPaintOp and HairyBrush: every pixel of the tip a bristle (kept by density), each drawing its own line between finger points
    const h = s.hairy, brush = brushOf(s, assets); brush.prepare({ drawingAngle: 0 }, 0);
    const tip = brush.dab({ scale: 1, ratio: 1, rot: 0 }, 0, 0, 1), cx = Math.trunc(tip.w * 0.5), cy = Math.trunc(tip.h * 0.5), bristles = [];
    let seed = 1;  // KisRandomSource(0): a fixed sequence, so the same bristles every stroke
    const random = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
    for (let y = 0; y < tip.h; y++) for (let x = 0; x < tip.w; x++) {  // fromDabWithDensity: the bristle's length is the tip's opacity there
      const a = tip.a[y * tip.w + x]; if (a && (h.density === 1 || random() <= h.density)) bristles.push({ x: x - cx, y: y - cy, length: a / 255, px: 0, py: 0 });
    }
    let lines = 0;
    return {
      spacing: () => ({ enabled: true, x: 0.5, y: 0.5, rot: 0 }),  // updateSpacingImpl: the paint op paints lines, not dabs
      paintAt: () => ({ enabled: true, x: 0.5, y: 0.5, rot: 0 }),
      paintLine(pi1, pi2) {
        lines++;
        const scale = checked(s.size, pi2) * h.scale, angle = rotationOf(s.rotation, pi2), shear = (pi2.pressure ?? pi2.stroke.pressure) * 2 * h.shear;
        const ca = Math.cos(-angle), sa = Math.sin(-angle), ink = new Map(), D = target.data, W = target.W, H = target.H;
        const particle = (px, py, op) => {  // paintParticle: the bristle's opacity shared over 4 pixels, added up (weight 1: no compositing)
          const ix = Math.trunc(px), iy = Math.trunc(py), fx = Math.abs(px - ix), fy = Math.abs(py - iy);
          for (const [dx, dy, w] of [[0, 0, (1 - fx) * (1 - fy)], [1, 0, fx * (1 - fy)], [0, 1, (1 - fx) * fy], [1, 1, fx * fy]]) {
            const X = ix + dx, Y = iy + dy; if (X < 0 || Y < 0 || X >= W || Y >= H) continue;
            const k = Y * W + X; ink.set(k, Math.min(255, (ink.get(k) || 0) + Math.round(w * op)));
          }
        };
        for (const b of bristles) {
          const rx = (random() * 2 - 1) * h.random, ry = (random() * 2 - 1) * h.random;
          const sx = b.x + shear * b.y + rx, sy = b.y + shear * b.x + ry, mx = ca * sx * scale - sa * sy * scale, my = sa * sx * scale + ca * sy * scale;  // rotate(-angle) . scale . translate(random) . shear
          const first = lines === 1 || !h.connected, x1 = (first ? mx : b.px) + pi1.pos[0], y1 = (first ? my : b.py) + pi1.pos[1], x2 = mx + pi2.pos[0], y2 = my + pi2.pos[1];
          b.px = mx; b.py = my;
          const path = trajectory(x1, y1, x2, y2), n = h.antialias ? path.length - 1 : path.length, op = Math.round(b.length * 255);
          for (let i = 0; i < n; i++) {
            if (h.antialias) particle(path[i][0], path[i][1], op);
            else { const X = Math.round(path[i][0]), Y = Math.round(path[i][1]); if (X >= 0 && Y >= 0 && X < W && Y < H) { const k = Y * W + X; ink.set(k, Math.max(ink.get(k) || 0, op)); } }  // darkenPixel
          }
        }
        const opacity = s.wash && target.indirect ? sizeLike(s.opacity, pi2, false) : sizeLike(s.opacity, pi2), p = { opacity: u8(opacity), flow: 255, flowOne: true, average: u8(opacity) };
        let x0 = W, y0 = H, x1 = -1, y1 = -1;
        for (const [k, a] of ink) {  // bitBlt of the line's dab onto the target at the opacity option's opacity
          const o = k * 4, x = k % W, y = (k - x) / W;
          if (target.mode === 'wash') alphaDarken(D, o, target.color, a, p); else layOn(D, o, target.color, a, p.opacity, target.mode);
          x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y);
        }
        if (x1 >= 0) target.dirty(x0, y0, x1, y1);
      },
    };
  }
  function trajectory(x1, y1, x2, y2) {  // Trajectory::getLinearTrajectory: a point a pixel apart along the longer axis
    const xd = x2 - x1, yd = y2 - y1, path = [[x1, y1]];
    let m = yd / xd, fx = x1, fy = y1, x = Math.trunc(x1), y = Math.trunc(y1);
    const X2 = Math.trunc(x2), Y2 = Math.trunc(y2);
    if (Math.abs(m) > 1) { let inc; if (yd > 0) { m = 1 / m; inc = 1; } else { m = -1 / m; inc = -1; } while (y !== Y2) { fx += m; fy += inc; y += inc; path.push([fx, fy]); } }
    else { let inc; if (xd > 0) inc = 1; else { inc = -1; m = -m; } while (x !== X2) { fy += m; fx += inc; x += inc; path.push([fx, fy]); } }
    path.push([x2, y2]);
    return path;
  }
  function sprayDistributions(sp) {  // KisSprayRandomDistributions: a uniform one, or a function sampled into a cumulative table
    const table = (n, a, b, fn) => {  // KisSprayFunctionBasedDistribution::initialize
      if (n < 3) return [{ x: a, c: 0, k: 0 }, { x: b, c: 1, k: 1 }];
      const iv = (b - a) / (n - 1); let eff = n;
      for (let i = 0; i < n; i++) { if (fn(a + iv * i) > 0) { if (i > 0) { a += iv * (i - 1); eff -= i - 1; } break; } if (i === n - 1) return null; }
      for (let i = 0; i < n; i++) { if (fn(b - iv * i) > 0) { if (i > 0) { b -= iv * (i - 1); eff -= i - 1; } break; } }
      const S = [{ x: a, c: 0, k: 0 }]; let lastX = a, lastY = fn(a), lastSum = 0, sum = 0, ref = 0, check = false, skipped = 0;
      for (let i = 1; i < eff; i++) {
        const x = a + iv * i, y = fn(x); sum += (x - lastX) * (y + lastY) / 2;
        if (y === 0) { if (lastY === 0) { lastX = x; lastY = y; lastSum = sum; skipped++; continue; } check = false; }
        else if (lastY === 0) { if (skipped > 0) S.push({ x: lastX, c: lastSum, k: 0 }); check = false; }
        if (i > 1 && check && Math.abs(Math.atan2(sum - S[S.length - 2].c, x - S[S.length - 2].x) - ref) <= Math.PI / 1000) { S.at(-1).x = x; S.at(-1).c = sum; continue; }
        S.push({ x, c: sum, k: 0 }); ref = Math.atan2(sum - lastSum, x - lastX); check = true; skipped = 0; lastX = x; lastY = y; lastSum = sum;
      }
      for (let i = 1; i < S.length - 1; i++) { S[i].c /= sum; S[i].k = 1 / (S[i].c - S[i - 1].c); }
      S.at(-1).c = 1; S.at(-1).k = 1 / (1 - S[S.length - 2].c);
      return S;
    };
    const gen = S => () => { const r = Math.random(); let i = S.findIndex(p => p.c > r); if (i < 1) i = S.length - 1; const t = (r - S[i - 1].c) * S[i].k; return S[i - 1].x + t * (S[i].x - S[i - 1].x); };
    const curveFn = (str, rep, polar) => { const v = curveValue(curvePoints(str)); return x => { const sx = x * rep; return (polar ? 2 * x : 1) * v(sx - Math.floor(sx)); }; };
    const curveN = str => ((curvePoints(str).length % 4) + 1) * 1000;
    const angular = sp.angular ? gen(table(curveN(sp.angular.curve) * sp.angular.repeat, 0, 1, curveFn(sp.angular.curve, sp.angular.repeat, false))) : Math.random;
    let radial;
    if (sp.radial === 'uniform') radial = sp.centerBiased ? Math.random : () => Math.sqrt(Math.random());
    else if (sp.radial === 'gaussian') { const sd = sp.stdDev, c1 = 1 / (sd * Math.sqrt(TAU)), c2 = 2 * sd * sd; radial = gen(table(1000, 0, sd * 5, sp.centerBiased ? x => c1 * Math.exp(-x * x / c2) : x => 2 * x * c1 * Math.exp(-x * x / c2))); }
    else if (sp.radial === 'clusterBased') {
      const cl = sp.clustering;
      if (cl === 0) radial = gen(table(1000, 0, 1, x => 2 * x));
      else { const sg = 1 / Math.abs(cl), c1 = 2 * sg * sg; radial = gen(cl < 0 ? table(1000, 1 - Math.min(1, sg * 4), 1, x => 2 * x * Math.exp(-((1 - x) ** 2) / c1)) : table(1000, 0, Math.min(1, sg * 4), x => 2 * x * Math.exp(-x * x / c1))); }
    } else radial = gen(table(curveN(sp.radialCurve) * sp.radialRepeat, 0, 1, curveFn(sp.radialCurve, sp.radialRepeat, true)));
    return { angular, radial };
  }
  function sprayOp(s, target, assets, stroke) {
    const sp = s.spray, brush = brushOf(s, assets), dist = sprayDistributions(sp);
    let painterOpacity = 255, seqNo = 0;  // SprayBrush's own painter keeps the last random opacity
    return {
      spacing() { return { enabled: !(s.airbrush && s.ignoreSpacing), x: s.sprayStep, y: s.sprayStep, rot: 0 }; },
      paintAt(info) {  // SprayBrush::paint: particles on a dab layer that goes on the paper at the opacity option
        const rotation = rotationOf(s.rotation, info), opacity = u8(sizeLike(s.opacity, info)), scale = checked(s.size, info), radius = sp.diameter / 2 * scale;
        let [x, y] = info.pos;
        if (sp.jitter) { x += (2 * radius * Math.random() - radius) * sp.jitterAmount; y += (2 * radius * Math.random() - radius) * sp.jitterAmount; }
        const want = sp.useDensity ? sp.coverage * Math.PI * radius * radius : sp.particleCount, n = Math.trunc(want) + (Math.random() < want % 1 ? 1 : 0);  // a dab's fraction of a particle is a chance of one, so a small size keeps the density (rounded down it painted nothing)
        const mr = -rotation + sp.rotation * Math.PI / 180, cr = Math.cos(mr), sr = Math.sin(mr), layer = new Map();
        let ink = target.color, inkA = 255, hsv = null, shouldColor = true;
        for (let k = 0; k < n; k++) {
          const ang = dist.angular() * TAU, len = dist.radial(); let rz = 0, ps = 1;
          if (sp.dyn.enabled) {
            if (sp.dyn.fixedRotation) rz = sp.dyn.fixedAngle * Math.PI / 180;
            if (sp.dyn.randomRotation) rz = rz + (TAU * Math.random() - rz) * sp.dyn.randomRotationWeight;
            if (sp.dyn.followCursor) rz = rz + (ang - rz) * sp.dyn.followCursorWeight;
            if (sp.dyn.followDrawingAngle) rz = rz + (info.drawingAngle - rz) * sp.dyn.followDrawingAngleWeight;
            if (sp.dyn.randomSize) ps = Math.random();
          }
          const nx0 = radius * Math.cos(ang) * len, ny0 = radius * Math.sin(ang) * len * sp.aspect;
          const nx = (cr * nx0 - sr * ny0) * sp.scale, ny = (sr * nx0 + cr * ny0) * sp.scale;
          if (shouldColor) {
            if (sp.col.useRandomHSV) { hsv = [sp.col.hue / 180 * Math.random(), sp.col.saturation / 100 * Math.random(), sp.col.value / 100 * Math.random()]; ink = hslShift(ink, ...hsv); }
            if (sp.col.useRandomOpacity) painterOpacity = inkA = u8(Math.random());
            if (!sp.col.colorPerParticle) shouldColor = false;
          }
          const d = { scale: ps, ratio: 1, rot: -rz }, [hx, hy] = brush.hotSpot(d), px0 = nx + x - hx, py0 = ny + y - hy, ix = Math.floor(px0), iy = Math.floor(py0);
          brush.prepare(info, seqNo++);
          const dab = brush.dab(d, px0 - ix, py0 - iy, 1);
          for (let j = 0; j < dab.h; j++) for (let i = 0; i < dab.w; i++) {
            const q = j * dab.w + i, m = dab.a[q]; if (!m) continue;
            const key = (iy + j + 16384) * 65536 + ix + i + 16384; let px = layer.get(key); if (!px) layer.set(key, px = new Uint8Array(4));
            const stampC = dab.rgb && [dab.rgb[q * 3], dab.rgb[q * 3 + 1], dab.rgb[q * 3 + 2]];
            over(px, 0, stampC ? (hsv ? hslShift(stampC, ...hsv) : stampC) : ink, stampC ? m : mul(m, inkA), painterOpacity);
          }
          if (sp.col.colorPerParticle) { ink = target.color; inkA = 255; }
        }
        const D = target.data, W = target.W, H = target.H; let x0 = Infinity, y0 = Infinity, x1 = -1, y1 = -1;
        for (const [key, px] of layer) {
          const ky = Math.floor(key / 65536), qx = key - ky * 65536 - 16384, py = ky - 16384; if (qx < 0 || py < 0 || qx >= W || py >= H || !px[3]) continue;
          layOn(D, (py * W + qx) * 4, px, px[3], opacity, target.mode);
          x0 = Math.min(x0, qx); y0 = Math.min(y0, py); x1 = Math.max(x1, qx); y1 = Math.max(y1, py);
        }
        if (x1 >= 0) target.dirty(x0, y0, x1, y1);
        return this.spacing();
      },
    };
  }
  const TAKE = { RATE: 0.004, SURFACE: 0.3 };  // per pixel the brush moves; a band of other paint 75 px wide turns its colour about halfway (by eye); the outer 0.3 of its paint mixes
  function smudgeOp(s, target, assets, stroke) {  // KisColorSmudgeOp with KisColorSmudgeStrategyMaskLegacy, worked in a precise (float) copy of the layer
    // The precise copy holds each pixel as Mixbox's latent (its pigments, what they miss) and alpha, made the first time the stroke touches the pixel:
    // every blend below is then a straight blend of latents, which is how Mixbox mixes, and a changed pixel goes back to 8-bit colour once each time the paper is shown (flush).
    const sm = s.smudge, brush = brushOf(s, assets), fetch = dabCache(s, brush, assets, stroke, !sm.dulling), W = target.W, H = target.H, D = target.data;
    const LP = stroke.latent ||= new Float32Array(W * H * 7), made = stroke.made ||= new Uint8Array(W * H);  // KisOverlayPaintDeviceWrapper: the layer in a precise colour space
    const before = stroke.before ||= new Float32Array(W * H * 7);  // the paint that was there when the stroke began: what the brush can take up (not the paint it just laid)
    const RGB = [0, 0, 0], latentOf = (rgb, a, out, o) => { toLatent(rgb, out, o); out[o + 6] = a; };
    // Krita's own colour smudge (owner 4 Dec: "don't deviate from Krita"), with the chosen colour as its fresh paint; pressure is the finger's speed, acting
    // through each preset's own settings, and:
    // 1. The opacity (the bucket) is the whole stroke's, as Krita's opacity slider gives a stroke (owner 4 Dec: "not per dab"): the stroke is worked at full
    //    opacity and laid over the paint before it at the most opacity it reached at each pixel.
    // 2. Over clean paper the brush lays its colour (owner 1 Dec: wet brushes painted nothing).
    // 3. The brush takes up the paint it passes through, mixed as pigment, so its colour turns with it (two-way paint transfer, as ArtRage and Rebelle do it).
    // The brush reaches only paint inside the stroke's area (stroke.within, a locked outline area): paint of another area is never smeared or taken up.
    const PL = stroke.brushPaint ||= (() => { const l = new Float32Array(7); latentOf(target.color.map(v => v / 255), 1, l, 0); return l; })();  // the brush's colour
    const cover = stroke.cover ||= new Float32Array(W * H), shownP = new Float32Array(7);  // 1. the most opacity the stroke reached at each pixel
    let lastCenter = null;
    const pend = stroke.pend ||= new Uint8Array(W * H), pending = stroke.pending ||= [];  // pixels changed since they were last turned back into the layer's 8-bit colour
    function flush() {  // each changed pixel back to 8-bit colour once, when the paper is next shown, not once per dab over it (a big dab covers a pixel many times)
      for (const q of pending) { const o = q * 7; pend[q] = 0;
        for (let c = 0; c < 7; c++) shownP[c] = before[o + c]; overF(shownP, 0, LP, o, LP[o + 6] * cover[q]);  // 1. the stroke at its opacity over the paint before it
        poly(shownP[0], shownP[1], shownP[2], RGB); const p = q * 4;
        for (let c = 0; c < 3; c++) D[p + c] = Math.round(255 * Math.min(1, Math.max(0, RGB[c] + shownP[3 + c]))); D[p + 3] = Math.round(255 * shownP[6]); }
      pending.length = 0;
    }
    const latents = stroke.latents ||= new Map();
    const at = (X, Y) => {  // the pixel's place in the precise copy, made from the layer when first needed
      const p = Y * W + X;
      if (!made[p]) {
        made[p] = 1; const i = p * 4, key = D[i] << 16 | D[i + 1] << 8 | D[i + 2], q = p * 7;
        let l = latents.get(key);  // a colour's latent worked out once (the paper and a laid colour repeat over many pixels)
        if (!l) { if (latents.size > 65535) latents.clear(); l = new Float32Array(6); RGB[0] = D[i] / 255; RGB[1] = D[i + 1] / 255; RGB[2] = D[i + 2] / 255; toLatent(RGB, l, 0); latents.set(key, l); }
        for (let k = 0; k < 6; k++) LP[q + k] = l[k]; LP[q + 6] = D[i + 3] / 255;
        for (let k = q; k < q + 7; k++) before[k] = LP[k];
      }
      return p * 7;
    };
    const within = stroke.within;
    const read = (X, Y, out, o) => { if (X < 0 || Y < 0 || X >= W || Y >= H || (within && !within[Y * W + X])) { out.fill(0, o, o + 7); return; } const q = at(X, Y); for (let k = 0; k < 7; k++) out[o + k] = LP[q + k]; };
    const lerp = (A, a, B, b, t) => { for (let k = 0; k < 6; k++) A[a + k] += (B[b + k] - A[a + k]) * t; };
    const overF = (A, a, B, b, sa) => {  // KoCompositeOpOver in float: B over A at sa
      if (sa <= 0) return; const da = A[a + 6];
      if (da >= 1) { lerp(A, a, B, b, sa); return; }
      if (da <= 0) { for (let k = 0; k < 6; k++) A[a + k] = B[b + k]; A[a + 6] = sa; return; }
      const na = da + (1 - da) * sa; lerp(A, a, B, b, sa / na); A[a + 6] = na;
    };
    function dullingColor(rect, radius, out) {  // KisColorSmudgeSampleUtils::sampleColor with AveragedSampleWrapper (Halton points, until the colour settles), averaged as pigments
      const cx = rect.x + ((rect.w - 1) >> 1), cy = rect.y + ((rect.h - 1) >> 1);
      let r = { x: cx, y: cy, w: 1, h: 1 };
      if (radius > 0) { const gw = Math.trunc(rect.w * 0.5 * (radius - 1)), gh = Math.trunc(rect.h * 0.5 * (radius - 1)), b = { x: rect.x - gw, y: rect.y - gh, w: rect.w + 2 * gw, h: rect.h + 2 * gh };
        if (b.w > 0 && b.h > 0) { const x0 = Math.min(b.x, cx), y0 = Math.min(b.y, cy), x1 = Math.max(b.x + b.w, cx + 1), y1 = Math.max(b.y + b.h, cy + 1); r = { x: x0, y: y0, w: x1 - x0, h: y1 - y0 }; } }
      const n = r.w * r.h, hg = halton(2), vg = halton(3), sum = new Float64Array(7), px = new Float32Array(7); let count = 0;
      const sample = () => { read(r.x + hg(r.w - 1), r.y + vg(r.h - 1), px, 0); for (let k = 0; k < 6; k++) sum[k] += px[k] * px[6]; sum[6] += px[6]; count++; };
      const mixed = () => { if (sum[6] > 0) { for (let k = 0; k < 6; k++) out[k] = sum[k] / sum[6]; out[6] = sum[6] / count; } else out.fill(0); };
      const minSamples = Math.min(n, Math.max(64, Math.round(0.02 * n)));
      for (let i = 0; i < minSamples; i++) sample();
      mixed(); const prev = Float32Array.from(out); let left = n - minSamples;
      while (left > 0) { const batch = Math.min(left, 16); for (let i = 0; i < batch; i++) sample(); mixed(); let diff = 0; for (let k = 0; k < 7; k++) { diff = Math.max(diff, Math.abs(out[k] - prev[k])); prev[k] = out[k]; } if (diff * 255 <= 2) break; left -= batch; }
    }
    function take(x, y, dab, run) {  // part 3: the brush takes up the paint that was under the dab before this stroke
      const sum = new Float64Array(7); let w = 0;
      for (let j = 0; j < dab.h; j++) for (let i = 0; i < dab.w; i++) {
        const a = dab.a[j * dab.w + i], X = x + i, Y = y + j; if (!a || X < 0 || Y < 0 || X >= W || Y >= H || (within && !within[Y * W + X])) continue;
        const q = at(X, Y), m = a / 255 * before[q + 6]; if (!m) continue;
        for (let k = 0; k < 6; k++) sum[k] += before[q + k] * m; w += m;
      }
      if (!w) return;
      const got = Math.min(1, w / (dab.w * dab.h)) * (1 - Math.exp(-TAKE.RATE * run)), share = got / (TAKE.SURFACE + got);
      for (let k = 0; k < 6; k++) PL[k] += (sum[k] / w - PL[k]) * share;
    }
    let blend = new Float32Array(0);
    return {
      flush,
      spacing(info) { return spacingOf(s, brush, checked(s.size, info), rotationOf(s.rotation, info), info); },
      paintAt(info) {
        const scale = checked(s.size, info), rot = rotationOf(s.rotation, info);
        if (scale * brush.scale * brush.width < 0.01 || scale * brush.scale * brush.height < 0.01) return { enabled: true, x: 0, y: 0, rot: 0 };
        const d = { scale, ratio: checked(s.ratio, info), rot };
        let pos = info.pos;
        if (s.scatter.on && (s.scatterX || s.scatterY)) {
          const [mw, mh] = brush.maskSize(d, 0, 0), dia = Math.max(mw, mh), v = sizeLike(s.scatter, info), j = (2 * Math.random() - 1) * dia * v;
          if (s.scatterX && s.scatterY) pos = [pos[0] + j, pos[1] + (2 * Math.random() - 1) * dia * v];
          else { const c = Math.cos(info.drawingAngle), sn = Math.sin(info.drawingAngle); pos = s.scatterX ? [pos[0] + c * j, pos[1] + sn * j] : [pos[0] - sn * j, pos[1] + c * j]; }
        }
        const radius = sm.radius.on ? sizeLike(sm.radius, info) : 0, spacing = spacingOf(s, brush, scale, rot, info);
        const { x, y, dab } = fetch(d, pos, info, 1), center = [x + dab.w / 2, y + dab.h / 2], n = dab.w * dab.h;
        if (!lastCenter) { lastCenter = center; return spacing; }
        const src = { x: x + Math.round(lastCenter[0] - center[0]), y: y + Math.round(lastCenter[1] - center[1]) };
        const run = Math.hypot(center[0] - lastCenter[0], center[1] - lastCenter[1]) + 1e-6; lastCenter = center;  // how far the brush moved since the last dab
        const colorRate = sm.colorRate.on ? sizeLike(sm.colorRate, info) : 0, smudgeRate = sm.rate.on ? sizeLike(sm.rate, info) : 1, maxSmudge = sm.rate.value, opacity = sizeLike(s.opacity, info);
        // Krita 5's new engine (SmudgeRateUseNewEngine, KisColorSmudgeStrategyBase::blendBrush): the paint under the dab, the smeared paint over it at the smudge
        // rate, the fresh paint over that at the colour rate squared, all copied through the mask; the legacy engine copies at the smudge rate instead
        const fresh = sm.newEngine, clamp1 = v => Math.min(1, Math.max(0, v));
        const crOpacity = clamp1(fresh ? colorRate * colorRate : Math.max(1 - maxSmudge, 0.2) * colorRate), finalOpacity = fresh ? 1 : clamp1(smudgeRate);  // opacity: the stroke's (1)  // opacity: once per stroke (3)
        const smear = clamp1((sm.dulling ? 0.8 : 1) * smudgeRate);
        take(x, y, dab, run);
        // 2. The paper is clean paper, not a hole: where the brush passes over nothing it lays its colour; the smear lies over that, and the fresh paint (colour rate) over both.
        const mixIn = crOpacity, under = new Float32Array(7);
        const onBrush = (out, o, src, so) => {
          const t = src[so + 6] * (1 - mixIn); for (let k = 0; k < 6; k++) out[o + k] = PL[k] + (src[so + k] - PL[k]) * t; out[o + 6] = 1; };  // a full brush: the same two overs in one step
        const here = new Float32Array(7);
        const onPaper = (out, o, X, Y, src, so) => {  // the new engine: the paper's paint (on the brush's own over clean paper), then the smear, then fresh paint
          read(X, Y, here, 0); for (let k = 0; k < 6; k++) out[o + k] = PL[k]; out[o + 6] = 1;
          overF(out, o, here, 0, here[6]); overF(out, o, src, so, src[so + 6] * smear); overF(out, o, PL, 0, mixIn); };
        const dc = sm.dulling ? new Float32Array(7) : null;
        if (dc && !fresh) { dullingColor({ ...src, w: dab.w, h: dab.h }, radius, under); onBrush(dc, 0, under, 0); }
        else if (dc) dullingColor({ ...src, w: dab.w, h: dab.h }, radius, dc);  // the new engine lays it per pixel (onPaper)  // fused: the brush's paint mixed into the dulling colour first
        if ((!dc || fresh) && blend.length < n * 7) blend = new Float32Array(n * 7);
        const span = j => [Math.max(0, -x, dab.rows ? dab.rows[j * 2] : 0), Math.min(W - x, dab.rows ? dab.rows[j * 2 + 1] : dab.w)];  // where the dab's row can paint
        if (fresh) for (let j = Math.max(0, -y); j < dab.h && y + j < H; j++) {
          const [i0, i1] = span(j);
          for (let i = i0, k = j * dab.w + i0; i < i1; i++, k++) if (dab.a[k]) { if (dc) onPaper(blend, k * 7, x + i, y + j, dc, 0); else { read(src.x + i, src.y + j, under, 0); onPaper(blend, k * 7, x + i, y + j, under, 0); } }
        }
        else if (!dc) for (let j = Math.max(0, -y); j < dab.h && y + j < H; j++) {  // the paint under the last dab, read before any of it changes, with the brush's paint mixed in; only where the mask paints
          const [i0, i1] = span(j);
          for (let i = i0, k = j * dab.w + i0; i < i1; i++, k++) if (dab.a[k]) { read(src.x + i, src.y + j, under, 0); onBrush(blend, k * 7, under, 0); }
        }
        for (let j = Math.max(0, -y); j < dab.h && y + j < H; j++) {  // the final painter: copy (smear alpha) or over, through the mask, at smudge rate times opacity
          const [i0, i1] = span(j), Y = y + j;
          for (let i = i0, k = j * dab.w + i0; i < i1; i++, k++) {
            const m = dab.a[k] / 255 * finalOpacity; if (m <= 0) continue;
            const X = x + i, o = at(X, Y), B = dc && !fresh ? dc : blend, b = dc && !fresh ? 0 : k * 7, q = Y * W + X; cover[q] = Math.max(cover[q], opacity);
            if (sm.smearAlpha) {  // KoCompositeOpCopy2: a premultiplied blend, its colour share taken as pigment
              const da = LP[o + 6], ba = B[b + 6], na = da + (ba - da) * m;
              if (m >= 1) for (let c = 0; c < 7; c++) LP[o + c] = B[b + c];
              else if (na > 0) { lerp(LP, o, B, b, ba * m / na); LP[o + 6] = na; }
              else LP[o + 6] = 0;
            } else overF(LP, o, B, b, B[b + 6] * m);
            if (!pend[q]) { pend[q] = 1; pending.push(q); }  // back to 8-bit colour when it is next shown (flush)
          }
        }
        if (s.tip.lightnessMap && dab.light) {  // KisColorSmudgeStrategyLightness: the dab's own grey goes over the layer's height map (impasto)
          const thick = sm.thickness.on ? sizeLike(sm.thickness, info) : 1, mode = sm.thickness.on ? sm.thicknessMode : 1;
          const adjust = mode === 1 ? 1 : (smudgeRate - 0.01) + (1 - (smudgeRate - 0.01)) * thick, op = Math.min(1, Math.max(0, opacity * adjust));
          const HM = D.height ||= new Uint8Array(W * H * 2), G = dab.light, T = Math.round(thick * 255);
          for (let j = Math.max(0, -y); j < dab.h && y + j < H; j++) {
            const [i0, i1] = span(j);
            for (let i = i0, k = j * dab.w + i0; i < i1; i++, k++) {
              const sa = dab.a[k] / 255 * op; if (sa <= 0) continue;
              let gr = G[k] - 127; if (T < 255) gr = gr >= 0 ? mul(gr, T) : -mul(-gr, T); gr = Math.max(0, Math.min(255, gr + 127));  // updateMask: the grey pressed towards the middle by the paint's thickness
              const o = ((y + j) * W + x + i) * 2, da = HM[o + 1] / 255, na = sa + da * (1 - sa);  // over
              HM[o] = Math.round((gr * sa + HM[o] * da * (1 - sa)) / na); HM[o + 1] = Math.round(na * 255);
            }
          }
        }
        target.dirty(x, y, x + dab.w - 1, y + dab.h - 1, dab.rows);
        return spacing;
      },
    };
  }
  // modulateLightnessByGrayBrushRGB (strength 1): a pixel's colour with its lightness bent by the height map's grey, f(0) = 0, f(1) = 1, f(0.5) = its own
  // lightness (Peter Schatz's quadratic); the grey counts as much as the height map covers. rgb 0..255 in place.
  function modulateLightness(rgb, grey, cover) {
    const r = rgb[0] / 255, g = rgb[1] / 255, b = rgb[2] / 255, L = (Math.max(r, g, b) + Math.min(r, g, b)) / 2;
    const m = (grey / 255 - 0.5) * cover / 255 + 0.5, B = 4 * L - 1, l = Math.max(0, Math.min(1, (1 - B) * m * m + B * m));
    const t = toneMapped(r + l - L, g + l - L, b + l - L); rgb[0] = u8(t[0]); rgb[1] = u8(t[1]); rgb[2] = u8(t[2]);
  }
  function halton(base) {  // KisAlgebra2D::HaltonSequenceGenerator
    let n = 0, d = 1;
    return max => { const x = d - n; if (x === 1) { n = 1; d *= base; } else { let y = Math.floor(d / base); while (x <= y) y = Math.floor(y / base); n = (base + 1) * y - x; } return Math.floor((n * max + Math.floor(d / 2)) / d); };
  }


  // SECTION: STROKE -- KisToolFreehandHelper (no smoothing, airbrush timer), KisPaintOpUtils::paintLine and paintFan, KisDistanceInformation
  function painterOf(s, target, assets, stroke) {  // one paint op with its own distance information (KisFreehandStrokeInfo)
    const op = s.spray ? sprayOp(s, target, assets, stroke) : s.smudge ? smudgeOp(s, target, assets, stroke) : s.marker ? markerOp(s, target)
      : s.hairy ? hairyOp(s, target, assets) : brushOp(s, target, assets, stroke);
    const dist = { last: null, lastAngle: 0, spacing: { enabled: true, x: 0, y: 0, rot: 0 }, timing: LONG_TIME, acc: [0, 0], accTime: 0,
      sinceSpacing: 0, sinceTiming: 0, spacingInterval: s.spacingUpdates ? 50 : LONG_TIME, timingInterval: s.airbrush ? 50 : LONG_TIME, lastInfo: null };
    function nextPoint(p1, p2, t1, t2) {  // getNextPointPosition: the part of the piece where the next dab goes, by distance or by time, whichever first
      let fd = -1, ft = -1;
      if (dist.spacing.enabled) fd = dist.spacing.x === dist.spacing.y ? isotropic(p1, p2) : anisotropic(p1, p2);
      if (dist.timing < LONG_TIME) ft = timed(t1, t2);
      const t = fd < 0 ? ft : ft < 0 ? fd : Math.min(fd, ft);
      if (t < 0) { dist.sinceSpacing += t2 - t1; dist.sinceTiming += t2 - t1; } else { dist.sinceSpacing = dist.sinceTiming = 0; }
      return t;
    }
    const reset = () => { dist.acc = [0, 0]; dist.accTime = 0; };
    function isotropic(p1, p2) {
      const sp = Math.max(0.5, dist.spacing.x); if (samePoint(p1, p2)) return -1;
      const len = Math.hypot(p2[0] - p1[0], p2[1] - p1[1]), next = sp - dist.acc[0];
      if (next <= 0) { reset(); return 0; } if (next <= len) { reset(); return next / len; } dist.acc[0] += len; return -1;
    }
    function anisotropic(p1, p2) {
      if (samePoint(p1, p2)) return -1;
      const ar = 1 / Math.max(0.5, dist.spacing.x), br = 1 / Math.max(0.5, dist.spacing.y), [x, y] = dist.acc, gamma = (x * ar) ** 2 + (y * br) ** 2 - 1;
      if (gamma >= 0) { reset(); return 0; }
      let dx = p2[0] - p1[0], dy = p2[1] - p1[1]; const r = dist.spacing.rot;
      if (r > 2e-3) { const c = Math.cos(r), sn = Math.sin(r); [dx, dy] = [c * dx - sn * dy, sn * dx + c * dy]; }
      dx = Math.abs(dx); dy = Math.abs(dy);
      const alpha = (dx * ar) ** 2 + (dy * br) ** 2, beta = x * dx * ar * ar + y * dy * br * br, D4 = beta * beta - alpha * gamma;
      if (D4 >= 0) { const k = (-beta + Math.sqrt(D4)) / alpha; if (k >= 0 && k <= 1) { reset(); return k; } dist.acc = [x + dx, y + dy]; }
      return -1;
    }
    function timed(t1, t2) {
      if (!(t1 < t2)) return -1;
      const next = Math.min(LONG_TIME, Math.max(0.5, dist.timing)) - dist.accTime;
      if (next <= 0) { reset(); return 0; } if (next <= t2 - t1) { reset(); return next / (t2 - t1); } dist.accTime += t2 - t1; return -1;
    }
    function paintAt(pi, angleOverride) {  // KisPaintInformation::paintAt: the drawing angle from the last dab, the dab, then registerPaintedDab
      const info = { ...pi, drawingAngle: angleOverride ?? direction(dist.last, pi.pos, dist.lastAngle) };
      const sp = op.paintAt(info);
      dist.spacing = sp; dist.timing = timingOf(s, info);
      dist.lastInfo = info; dist.lastAngle = info.drawingAngle; dist.last = info.pos;
    }
    const mix = (t, a, b) => {  // KisPaintInformation::mix: pressure and speed change evenly along a move, dab by dab
      const m = { ...b, pos: [(1 - t) * a.pos[0] + t * b.pos[0], (1 - t) * a.pos[1] + t * b.pos[1]], time: (1 - t) * a.time + t * b.time };
      if (b.speed !== undefined) m.speed = (1 - t) * (a.speed ?? b.speed) + t * b.speed;
      if (b.distance !== undefined) m.distance = (1 - t) * (a.distance ?? b.distance) + t * b.distance;
      if (b.pressure !== undefined) m.pressure = (1 - t) * (a.pressure ?? b.pressure) + t * b.pressure;
      return m;
    };
    function paintLine(pi1, pi2) {
      if (op.paintLine) {  // KisHairyPaintOp::paintLine: the whole piece at once, its drawing angle from the last piece
        const info = { ...pi2, drawingAngle: direction(dist.last || pi1.pos, pi2.pos, dist.lastAngle) };
        op.paintLine(pi1, info); dist.last = pi2.pos; dist.lastAngle = info.drawingAngle; return;
      }
      let pi = pi1, t;
      while ((t = nextPoint(pi.pos, pi2.pos, pi.time, pi2.time)) >= 0) {
        pi = mix(t, pi, pi2);
        if (s.fan && dist.lastInfo) {  // paintFan: dabs turning from the last dab's angle to this one's, a step apart
          const a0 = dist.lastAngle, a1 = direction(dist.last, pi.pos, dist.lastAngle), full = angularDistance(a0, a1), from = dist.lastInfo;
          let la = a0, i = 0;
          while (angularDistance(la, a1) > s.fan) { la = incrementInDirection(la, s.fan, a1); paintAt(mix(s.fan * i++ / full, from, pi), la); }
        }
        paintAt(pi);
      }
      if (dist.sinceSpacing >= dist.spacingInterval) { dist.spacing = op.spacing({ ...pi2, drawingAngle: direction(dist.last, pi2.pos, dist.lastAngle) }); dist.sinceSpacing = 0; }
      if (dist.sinceTiming >= dist.timingInterval) { dist.timing = timingOf(s, pi2); dist.sinceTiming = 0; }
    }
    return { paintAt, paintLine, startAngle: a => { dist.lastAngle = a; } , begin: pi => { dist.last = pi.pos; }, flush: () => op.flush && op.flush() };
  }
  // A stroke: layer is the paper's ImageData; s the brush; color [r, g, b]; assets the decoded tips and textures; pressure 0..1 for the whole stroke;
  // pressure 'speed': each point's pressure is the finger's speed (owner's edict 1 Dec: slower presses harder), as the game's speedPress, smoothed
  // down(x, y, t, from) starts it (from: where the mouse hovered before, for the first dab's angle), move(x, y, t) for each finger move,
  // tick(t) each frame (the airbrush), shown(view) draws what changed, end() finishes it.
  const BAND = 16;  // rows a shown box spans at most
  // Pressure from speed, in four parts (owner 1 Dec; stairs and lift owner 5 Dec):
  // 1. reach: how far the speed (smoothed over the last `reach` px of the stroke, owner 7 Dec) is from `from` (full pressure) to `to` (the lowest), 0 to 1, bent by `ease` (t^ease: above 1 the drop starts more gently).
  // 2. stairs: `steps` equal stairs a finger can hold (0: smooth), each flat but for a smooth climb `climb` of a stair wide in its middle (owner 7 Dec: the climbs took the whole stair, nothing to hold).
  // 3. pressure: from full to `low` along a smoothstep of the stairs.
  // 4. lift: a finger at `to` or faster has lifted the brush; the stroke paints no more until the finger is lifted, whatever `low` is.
  const SPEED_CURVE = { from: 1700, to: 10100, low: 0, ease: 1, steps: 6, climb: 0.2, reach: 30 };  // his settings (owner 5 Dec), the defaults his reset button returns to
  const SPEED_SETTINGS = [['from', 'Drop starts at (px/s)', 0, 15000, 100], ['to', 'Lowest reached at (px/s): faster lifts the brush', 100, 15000, 100], ['low', 'Lowest pressure', 0, 1, 0.05], ['ease', 'Gentle start', 0.3, 4, 0.1],
    ['steps', 'Pressure stairs (0: smooth)', 0, 8, 1], ['climb', 'Stair climb (share of a stair)', 0.05, 1, 0.05], ['reach', 'Speed measured over (px of stroke)', 10, 400, 10]];  // his sliders for them: key, label, lowest, highest, step
  const speedReach = (v) => Math.min(1, Math.max(0, (v - SPEED_CURVE.from) / Math.max(1, SPEED_CURVE.to - SPEED_CURVE.from))) ** SPEED_CURVE.ease;
  const smooth = (t) => t * t * (3 - 2 * t);
  function pressureAt(v) {  // the pressure a finger moving at v px a second gives (parts 1 to 3)
    let t = speedReach(v); const n = Math.round(SPEED_CURVE.steps || 0);
    if (n > 0 && t < 1) { const i = Math.floor(t * n), w = SPEED_CURVE.climb; t = (i + smooth(Math.min(1, Math.max(0, (t * n - i - (1 - w) / 2) / w)))) / n; }
    return 1 - (1 - SPEED_CURVE.low) * smooth(t);
  }
  function stroke(layer, s, color, assets, pressure = 1, reach = null, within = null) {  // reach: px the speed is measured over, if not the speed settings' (the game's fill has its own)
    const W = layer.width, H = layer.height, L = layer.data, dirty = [W, H, -1, -1], dirtyRows = new Int32Array(H * 2).fill(-1);  // the box changed since last shown, and each row's changed [first, last] pixel
    const markRow = (y, x0, x1) => {
      if (y < 0 || y >= H || x1 < x0) return; const r = y * 2;
      if (dirtyRows[r + 1] < 0) { dirtyRows[r] = x0; dirtyRows[r + 1] = x1; } else { dirtyRows[r] = Math.min(dirtyRows[r], x0); dirtyRows[r + 1] = Math.max(dirtyRows[r + 1], x1); }
      dirty[0] = Math.min(dirty[0], x0); dirty[1] = Math.min(dirty[1], y); dirty[2] = Math.max(dirty[2], x1); dirty[3] = Math.max(dirty[3], y);
    };
    const markDirty = (x0, y0, x1, y1, rows) => { for (let y = y0; y <= y1; y++) if (rows) markRow(y, x0 + rows[(y - y0) * 2], x0 + rows[(y - y0) * 2 + 1] - 1); else markRow(y, x0, x1); };  // rows: a dab's [first, past last) painting pixel per row
    const bySpeed = pressure === 'speed'; if (bySpeed) pressure = 1;
    let speed = null;  // px a second, smoothed over the last `reach` px the finger went (the test browser and a touchscreen send very different numbers of moves); the first move sets it, so a stroke does not start as a still finger
    const speedPressure = (d, dt) => { if (d && dt > 0) { const v = Math.min(d / dt * 1000, 20000); speed = speed === null ? v : speed + (v - speed) * (1 - Math.exp(-d / (reach || SPEED_CURVE.reach))); }
      return pressureAt(speed || 0); };
    const shared = { random: {}, texOff: [], latent: null, made: null, before: null, pressure, bySpeed, within };
    const wash = (s.wash || s.dye) && !s.spray;  // a wash stroke paints on a stroke layer first (indirect painting); spray and smudge paint on the layer; dye always (its passes are counted there: owner 2 Dec, every marker)
    const strokeLayer = wash ? new Uint8ClampedArray(W * H * 4) : null, maskLayer = wash && s.masking ? new Uint8Array(W * H) : null;  // the mask: alpha only (KisMaskingBrushRenderer's Alpha8 device)
    const passes = wash && s.dye ? dyePasses(W, H, u8(s.opacity.value)) : null;
    const mergeColor = [0, 0, 0];  // the stroke layer's colour at one pixel, filled in place (mergePixel)
    const layerOpacity = u8(s.opacity.value);  // the stroke layer goes on the layer at the preset's opacity
    const painters = [painterOf(s, { data: wash ? strokeLayer : L, W, H, color, mode: wash ? 'wash' : s.compositeOp, indirect: wash, passes, dirty: markDirty }, assets, shared)];
    if (maskLayer) {  // the masking brush: its own preset, white dabs in wash mode on the mask, sized from the main brush (createMaskingSettings)
      const ms = s.masking.settings, mshared = { random: {}, texOff: [], latent: null, made: null, before: null, pressure, bySpeed, within };
      if (s.masking.useMasterSize) {
        const main = s.tip.type === 'auto_brush' ? s.tip.gen.diameter : (assets[s.tip.file].gih ? assets[s.tip.file].gih.cells[0].w : (assets[s.tip.file].gbr || assets[s.tip.file].image).w) * s.tip.scale;
        const size = Math.min(1000, s.masking.coeff * main);
        if (ms.tip.type === 'auto_brush') ms.tip.gen.diameter = size; else ms.tip.scale = size / (assets[ms.tip.file].gih ? assets[ms.tip.file].gih.cells[0].w : (assets[ms.tip.file].gbr || assets[ms.tip.file].image).w);
      }
      painters.push(painterOf({ ...ms, wash: true }, { data: maskLayer, W, H, color: [255, 255, 255], mode: 'wash', alphaOnly: true, indirect: false, dirty: markDirty }, assets, mshared));
    }
    const each = fn => painters.forEach(fn);
    // KisToolFreehandHelper with no smoothing (owner 26 Nov: basic smoothing bent the line off where his finger went when its moves came close together):
    // a straight line from each finger point to the next
    // Start delay (owner 1 Dec, Krita's stabilizer "delay distance"): with pressure from speed, nothing is painted until the finger has gone START_DELAY px;
    // then the held points are painted at the pressure measured by then, so a fast stroke does not start fat while the finger speeds up.
    const START_DELAY = 20;
    let t0 = null, previous = null, last = null, held = null, paintedOnce = false, lastTime = 0, lifted = false;
    function paint(info) { paintedOnce = true; each(p => p.paintLine(previous, info)); previous = info; }  // KisToolFreehandHelper::paint, NO_SMOOTHING
    function release(pressure) { previous.pressure = pressure; for (const h of held) { h.pressure = pressure; paint(h); } held = null; }
    return {
      down(x, y, t, from) {
        t0 = t; lastTime = 0; lifted = false; previous = last = { pos: [x, y], time: 0, stroke: shared, speed: 0, distance: 0 }; held = bySpeed ? [] : null; if (bySpeed) previous.pressure = speedPressure(0, 0);
        const start = direction(from || [x, y], [x, y], 0);
        each(p => { p.begin(previous); p.startAngle(start); });
      },
      move(x, y, t) {
        if (last && x === last.pos[0] && y === last.pos[1] && t - t0 === last.time) return;
        const d = Math.hypot(x - last.pos[0], y - last.pos[1]), now = Math.max(lastTime, t - t0), info = { pos: [x, y], time: now, stroke: shared, distance: last.distance + d };
        const pressureNow = speedPressure(d, now - last.time); info.speed = Math.min(1, (speed || 0) / 30000);
        if (bySpeed) info.pressure = pressureNow;
        lastTime = now; last = info;
        if (bySpeed && speedReach(speed || 0) >= 1) lifted = true; // part 4
        if (lifted) return;
        if (held) { held.push(info); if (info.distance >= START_DELAY) release(pressureNow); return; }
        paint(info);
      },
      tick(t) {
        const now = t - t0;
        if (s.airbrush && previous && !lifted && now > lastTime) { lastTime = now; paint({ pos: previous.pos, time: now, stroke: shared }); }  // doAirbrushing
      },
      shown(view) {  // what the paper shows changed since last time: the layer with the stroke layer on it; returns the changed boxes, one per band of rows
        each(p => p.flush());
        const y0 = Math.max(0, dirty[1]), y1 = Math.min(H - 1, dirty[3]), V = view.data, boxes = [];
        dirty[0] = W; dirty[1] = H; dirty[2] = dirty[3] = -1;
        for (let band = y0; band <= y1; band += BAND) {  // a band's box is only as wide as its rows changed: a turned tip's corners are not drawn again
          let bx0 = W, bx1 = -1, by0 = -1, by1 = -1;
          for (let y = band; y <= Math.min(y1, band + BAND - 1); y++) {  // the band's box: as wide as its rows changed
            const a = Math.max(0, dirtyRows[y * 2]), b = Math.min(W - 1, dirtyRows[y * 2 + 1]); dirtyRows[y * 2] = dirtyRows[y * 2 + 1] = -1; if (b < a) continue;
            bx0 = Math.min(bx0, a); bx1 = Math.max(bx1, b); if (by0 < 0) by0 = y; by1 = y;
          }
          if (bx1 < bx0) continue;
          for (let y = by0; y <= by1; y++) {  // every pixel of the box is made fresh from the layer, then the stroke layer merged where it has paint (owner 4 Dec: after an undo,
            const r0 = (y * W + bx0) * 4, r1 = (y * W + bx1 + 1) * 4; V.set(L.subarray(r0, r1), r0);  // the box's unchanged corners showed the undone paint while painting)
            if (wash) for (let i = r0; i < r1; i += 4) if (strokeLayer[i + 3] || (passes && passes.layered(i >> 2))) mergePixel(V, i);
          }
          boxes.push([bx0, by0, bx1 - bx0 + 1, by1 - by0 + 1]);
        }
        return boxes;
      },
      over(view, [x, y, w, h], inside) {  // this stroke's paint not yet on the layer, laid on view in that box (another stroke showed it); inside: where it may show (null: anywhere)
        if (!wash) return; const V = view.data;
        for (let j = y; j < y + h; j++) for (let i = (j * W + x) * 4, e = i + w * 4; i < e; i += 4) if ((strokeLayer[i + 3] || (passes && passes.layered(i >> 2))) && (!inside || inside[i >> 2])) mergePixel(V, i);
      },
      end() {
        if (held && held.length) release(speedPressure(0, 0));  // a short stroke ended inside the start delay
        if (!paintedOnce) each(p => p.paintAt(previous));  // a tap: one dab where the finger was
        each(p => p.flush());
        if (wash) for (let i = 0; i < W * H * 4; i += 4) if (strokeLayer[i + 3] || (passes && passes.layered(i >> 2))) mergePixel(L, i);
      },
    };
    function mergePixel(D, i) {  // the stroke layer, its alpha cut or grown by the mask (KisMaskingBrushRenderer), onto the layer at the preset's opacity and composite op
      let a = strokeLayer[i + 3];
      if (maskLayer) { const m = maskLayer[i >> 2], op = s.masking.op;  // KisMaskingBrushCompositeOp: the mask is the source, the stroke's alpha the destination
        a = op === 'subtract' ? Math.max(0, a - m) : op === 'linear_dodge' ? (a ? Math.min(255, a + m) : 0) : op === 'darken' ? Math.min(a, m) : op === 'linear_burn' ? Math.max(0, a + m - 255)
          : op === 'dodge' ? (m === 255 ? (a ? 255 : 0) : Math.min(255, Math.round(a * 255 / (255 - m)))) : op === 'burn' ? (m === 0 ? (a === 255 ? 255 : 0) : 255 - Math.min(255, Math.round((255 - a) * 255 / m))) : mul(m, a); }
      const c = mergeColor; c[0] = strokeLayer[i]; c[1] = strokeLayer[i + 1]; c[2] = strokeLayer[i + 2];
      if (passes && passes.layered(i >> 2)) { const A = passes.over(i >> 2, c, a); if (A) layOn(D, i, passes.color, A, 255, s.compositeOp, s.glaze); }
      else if (a) layOn(D, i, c, a, layerOpacity, s.compositeOp, s.glaze);
    }
  }
  function dyePasses(W, H, opacity) {  // the game's dye (owner 30 Nov: every marker darkens where it goes back over itself): a place the felt comes back to,
    // after the stroke has gone on more than the felt's width since it last touched it, is a new pass; so is a place the felt touches going the other way
    // than when it last touched it (owner 2 Dec: where a back-and-forth stroke turns, the felt sweeps it twice). Ink is a colour filter: each pass lets
    // through its colour's share of the light (1 - coverage + coverage x colour), and the passes' filters multiply.
    const last = new Float32Array(W * H).fill(-1), heading = new Float32Array(W * H), filter = new Uint8Array(W * H * 3).fill(255), layers = new Uint8Array(W * H);
    let travel = 0, at = null, gap = 0, dx = 0, dy = 0; const trail = [];  // the felt's last places: [travel, x, y]
    const C = [0, 0, 0];  // the passes' colour at one pixel, filled in place (over)
    return {
      dab(pos, width) {  // the stroke's heading: from the last place the felt was a twelfth of its width away from here, so a finger shaking where it stops does not turn it (owner 2 Dec)
        if (at) travel += Math.hypot(pos[0] - at[0], pos[1] - at[1]);
        trail.push([travel, pos[0], pos[1]]); while (trail.length > 2 && trail[0][0] < travel - 2 * width) trail.shift();
        let k = trail.length - 1; while (k > 0 && Math.hypot(pos[0] - trail[k][1], pos[1] - trail[k][2]) < width / 12) k--;
        dx = pos[0] - trail[k][1]; dy = pos[1] - trail[k][2]; at = pos; gap = width; return this;
      },
      touch(D, o) {  // the felt on this place of the stroke layer
        const q = o >> 2, seen = last[q];
        const back = Math.cos(heading[q]) * dx + Math.sin(heading[q]) * dy < 0;  // going the other way than at its last touch
        if (seen >= 0 && D[o + 3] && (travel - seen > gap || back)) {  // a new pass: the ink so far goes into the place's filter, the new pass starts clean
          const m = mul(D[o + 3], opacity);  // one pass's filter: each colour's share of the light, 1 - coverage + coverage x colour
          for (let k = 0; k < 3; k++) filter[q * 3 + k] = mul(filter[q * 3 + k], lerp8(255, D[o + k], m));
          layers[q] = 1; D[o + 3] = 0;
        }
        last[q] = travel; heading[q] = Math.atan2(dy, dx);
      },
      layered: q => layers[q] === 1,
      over(q, c, a) {  // all passes as paint on the paper layer: exact on white paper (what it shows is the filters' product); returns the alpha, the colour in colour
        const m = mul(a, opacity); for (let k = 0; k < 3; k++) C[k] = mul(filter[q * 3 + k], lerp8(255, c[k], m));
        const A = 255 - Math.min(C[0], C[1], C[2]);
        if (A) for (let k = 0; k < 3; k++) C[k] = Math.max(0, Math.min(255, Math.round((C[k] - (255 - A)) * 255 / A)));
        return A;
      },
      color: C,
    };
  }
  const BIG_TIP = 2e5;  // pixels in all a tip's pictures past which only its own size is made when chosen, the rest while nobody paints (warm): a big picture tip took a second, a tip of 200 pictures 90 s
  function prepare(s, assets) {  // makes the brush's pictures at its own size now (when the brush is chosen), not in the middle of its first stroke
    for (const b of [s, s.masking && s.masking.settings]) if (b && b.texture && assets[b.texture.pattern])  // the paper texture now too, not in the first dab
      b.texture.mask ||= textureMask(b.texture, assets[b.texture.pattern].image, b.texture.autoInvertOnErase && b.compositeOp === 'erase');
    for (const b of [s, s.masking && s.masking.settings]) if (b && !b.marker) { const tip = brushOf(b, assets); if (tip.cells) {
      const all = tip.cells.reduce((n, c) => n + c.w * c.h, 0) < BIG_TIP;  // a small tip: every level now (its dabs change size along a stroke); a big one: its own size now, the rest while nobody paints (warm) or when a dab needs them
      for (const c of all ? tip.cells : tip.cells.slice(0, 1)) { c.pyr ||= pyramid(c.img); if (all) c.pyr.makeAll(); else c.pyr.level(c.pyr.nearest(tip.scale)); } } }  // a big tip: its first picture now, each other one when a dab first needs it
  }
  function warm(s, assets) {  // the rest of a big tip, one picture or level per call (the page calls it while nobody paints); false when all are made
    const left = [];  // each picture at its own size first, then one level up and every smaller one of every picture
    for (const b of [s, s.masking && s.masking.settings]) if (b && !b.marker && b.tip.type !== 'auto_brush') { const tip = brushOf(b, assets); if (tip.cells) for (const c of tip.cells) left.push(() => { c.pyr ||= pyramid(c.img); const own = c.pyr.nearest(tip.scale); c.pyr.level(own); for (let i = Math.max(0, own - 1); i < c.pyr.count; i++) left.push(() => c.pyr.level(i)); }); }  // one size up (a slow finger presses wider) and every smaller one
    return () => { const next = left.shift(); if (!next) return false; next(); return true; };
  }
  // The everyday settings a player changes (owner's edicts 1 Dec): the size buttons are Krita's size; the bucket is the stroke's opacity.
  const tipWidth = (s, assets) => { const a = assets[s.tip.file]; return a.gih ? a.gih.cells[0].w : (a.gbr || a.image).w; };  // a picture tip's own width in pixels
  function sizeOf(s, assets) {  // Krita's size: the auto tip's diameter, the picture tip's scale times its width, the spray's or quick brush's diameter
    return s.marker ? s.marker.diameter : s.spray ? s.spray.diameter : s.tip.type === 'auto_brush' ? s.tip.gen.diameter : tipWidth(s, assets) * s.tip.scale;
  }
  function resize(s, v, assets) {
    if (s.marker) s.marker.diameter = v; else if (s.spray) { s.spray.diameter = v; s.sprayStep = v * 0.5 > 1 ? v * 0.5 * s.spray.spacing : 1; }  // KisSprayOpOption: the step follows the diameter
    else if (s.tip.type === 'auto_brush') s.tip.gen.diameter = v; else s.tip.scale = v / tipWidth(s, assets);
  }
  function useStrength(s, opacity) {  // the brush's opacity: its preset's times his full strength times the bucket's level (owner 4 Dec: the bucket is only opacity)
    s.opacity.value = opacity;
  }
  const unzip = async url => new Uint8Array(await new Response((await fetch(url)).body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
  async function fromAtlas(url) {  // a GIMP brush or hose put back together from its headers and its one lossless picture (experiments/build.py gimp_atlas)
    const all = Uint8Array.from(atob(url.slice(url.indexOf(',') + 1)), (ch) => ch.charCodeAt(0)), n = new DataView(all.buffer).getUint32(0), meta = JSON.parse(new TextDecoder().decode(all.subarray(4, 4 + n)));
    const bmp = await createImageBitmap(new Blob([all.subarray(4 + n)], { type: 'image/webp' }), { colorSpaceConversion: 'none' });
    const c = document.createElement('canvas'); c.width = bmp.width; c.height = bmp.height; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(bmp, 0, 0); const px = x.getImageData(0, 0, c.width, c.height).data;
    const head = Uint8Array.from(meta.head, (ch) => ch.charCodeAt(0)), parts = [head];
    meta.frames.forEach(([hd, w, h, bpp], k) => { parts.push(Uint8Array.from(atob(hd), (ch) => ch.charCodeAt(0))); const out = new Uint8Array(w * h * bpp), x0 = (k % meta.cols) * meta.cw, y0 = Math.floor(k / meta.cols) * meta.ch;
      for (let y = 0; y < h; y++) for (let xx = 0; xx < w; xx++) { const i = ((y0 + y) * c.width + x0 + xx) * 4, o = (y * w + xx) * bpp; if (bpp === 1) out[o] = px[i]; else { out[o] = px[i]; out[o + 1] = px[i + 1]; out[o + 2] = px[i + 2]; out[o + 3] = px[i + meta.ch * meta.rows * c.width * 4]; } } // a colour frame's alpha: the grey below it
      parts.push(out); });
    const total = parts.reduce((m, q) => m + q.length, 0), b = new Uint8Array(total); let at = 0; for (const q of parts) { b.set(q, at); at += q.length; } return b;
  }
  async function decodeAsset(name, url) {  // a tip or texture from its data URL: GIMP brushes (gbr, gih; gzipped) read by readGbr / readGih, pictures (png, svg) to pixels
    if (/\.(gbr|gih)$/.test(name)) { const b = url.startsWith('data:application/x-gimp-atlas') ? await fromAtlas(url) : await unzip(url); return name.endsWith('.gih') ? { gih: readGih(b) } : { gbr: readGbr(b) }; }
    const img = new Image(); img.src = url; await img.decode();
    const c = document.createElement('canvas'); c.width = img.naturalWidth || 256; c.height = img.naturalHeight || 256;
    const x = c.getContext('2d'); x.drawImage(img, 0, 0, c.width, c.height);
    return { image: { w: c.width, h: c.height, px: x.getImageData(0, 0, c.width, c.height).data } };
  }
  const mixboxFrom = async b64 => useMixbox(await unzip('data:application/gzip;base64,' + b64));  // Mixbox's table as gzipped RGB bytes
  return { fromPreset, stroke, prepare, warm, readGbr, readGih, useMixbox, mixboxFrom, modulateLightness, speedCurve: SPEED_CURVE, speedSettings: SPEED_SETTINGS, pressureAt, sizeOf, resize, useStrength, decodeAsset };
})();
