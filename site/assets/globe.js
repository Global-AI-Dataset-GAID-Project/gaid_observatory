/* GAID Observatory: 3-D globe on the home page (decision D40).
   NASA imagery (public domain): Blue Marble surface, Earth at night, cloud cover taken from the clouded Blue Marble.
   Sunlight falls where the Sun is at this moment. Drag to turn the globe; point at a country to see its name;
   click it, or search for it, and the globe turns to it and shows its main GAID figures. */
import * as THREE from '/assets/vendor/three/three.module.min.js';

const hero = document.getElementById('globe-hero');
if (hero) start();

function noGL() {
  hero.classList.add('gh-nogl');
  const l = hero.querySelector('.gh-loading'); if (l) l.textContent = 'The 3-D globe needs WebGL, which this browser does not offer. The countries are listed under Countries above.';
}

function start() {
  const V = hero.dataset.v || '';
  const canvas = hero.querySelector('canvas');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
  } catch (e) { noGL(); return; }
  const small = Math.min(innerWidth, innerHeight) < 700;
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, small ? 1.75 : 2));
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.08;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.setClearColor(0x020308, 1);

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(32, 1, 0.1, 200);
  const world = new THREE.Group();          // moves sideways when the panel is open
  const earth = new THREE.Group();          // turns to show a place
  world.add(earth); scene.add(world);

  /* ── textures ─────────────────────────────────────────────── */
  const maxTex = renderer.capabilities.maxTextureSize, aniso = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  const loader = new THREE.TextureLoader();
  function tex(url, srgb) {
    const set = t => {
      t.anisotropy = aniso; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
      t.wrapS = THREE.RepeatWrapping; return t;
    };
    const plain = () => new Promise((ok, bad) => loader.load(url, t => ok(set(t)), undefined, bad));
    /* Chrome and Edge unpack the sharper maps in the background, so the page does not freeze; other browsers load the maps the usual way */
    if (!navigator.userAgentData || !window.createImageBitmap || !/_[48]k\./.test(url)) return plain();
    return fetch(url).then(r => r.ok ? r.blob() : Promise.reject(r.status))
      .then(f => createImageBitmap(f, { imageOrientation: 'flipY', premultiplyAlpha: 'none', colorSpaceConversion: 'none' }))
      .then(m => { const t = set(new THREE.Texture(m)); t.flipY = false; t.needsUpdate = true; t.addEventListener('dispose', () => m.close()); return t; })
      .catch(plain);
  }
  const G = '/assets/globe/';
  const blank = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); blank.needsUpdate = true;

  /* country highlight mask (red: under the pointer, green: chosen, blue: edge of the chosen country) and borders */
  const MW = 2048, MH = 1024;
  const maskCanvas = document.createElement('canvas'); maskCanvas.width = MW; maskCanvas.height = MH;
  const mctx = maskCanvas.getContext('2d');
  const maskTex = new THREE.CanvasTexture(maskCanvas); maskTex.colorSpace = THREE.NoColorSpace;
  const BW = 4096, BH = 2048;
  const borderCanvas = document.createElement('canvas'); borderCanvas.width = BW; borderCanvas.height = BH;
  const borderTex = new THREE.CanvasTexture(borderCanvas); borderTex.colorSpace = THREE.NoColorSpace; borderTex.anisotropy = aniso;

  /* ── Earth ────────────────────────────────────────────────── */
  const U = {
    dayTex: { value: blank }, nightTex: { value: blank }, cloudTex: { value: blank }, waterTex: { value: blank },
    maskTex: { value: maskTex }, borderTex: { value: borderTex },
    sunDir: { value: new THREE.Vector3(1, 0, 0) }, camPos: { value: new THREE.Vector3(0, 0, 4) },
    cloudShift: { value: 0 }, cloudAmt: { value: 0 }, selCol: { value: new THREE.Color(0xe5414b) }, glow: { value: 0 }
  };
  const earthMat = new THREE.ShaderMaterial({
    uniforms: U,
    vertexShader: `
      varying vec2 vUv; varying vec3 vP;
      void main(){ vUv = uv; vP = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
    fragmentShader: `
      uniform sampler2D dayTex, nightTex, cloudTex, waterTex, maskTex, borderTex;
      uniform vec3 sunDir, camPos, selCol; uniform float cloudShift, glow, cloudAmt;
      varying vec2 vUv; varying vec3 vP;
      void main(){
        vec3 n = normalize(vP), v = normalize(camPos - vP), l = normalize(sunDir);
        float ndl = dot(n, l);
        float dayAmt = smoothstep(-0.10, 0.20, ndl);
        vec3 day = texture2D(dayTex, vUv).rgb;
        vec3 night = texture2D(nightTex, vUv).rgb;
        float water = texture2D(waterTex, vUv).r;
        /* cloud shadow, cast a little away from the Sun */
        vec3 tl = normalize(l - n * ndl);
        float shadow = 0.8 * cloudAmt * texture2D(cloudTex, vUv + vec2(cloudShift, 0.0) - vec2(tl.x - tl.z, tl.y) * 0.0018).r;
        float diff = max(ndl, 0.0);
        vec3 col = day * (0.015 + 1.12 * pow(diff, 0.75)) * (1.0 - 0.38 * shadow * dayAmt);
        col *= mix(vec3(1.0), vec3(1.0, 0.72, 0.52), smoothstep(0.28, 0.0, ndl) * dayAmt);   /* warm light at dusk */
        vec3 h = normalize(l + v);
        float spec = pow(max(dot(n, h), 0.0), 70.0) * 0.9 + pow(max(dot(n, h), 0.0), 12.0) * 0.08;
        col += vec3(1.0, 0.9, 0.75) * spec * water * smoothstep(0.0, 0.12, ndl) * (1.0 - shadow);
        vec3 city = max(night - vec3(0.025, 0.035, 0.08), 0.0);
        col += (city * 2.4 + night * 0.13) * (1.0 - dayAmt) * (1.0 - 0.55 * shadow);   /* faint moonlit land on the night side */
        float fres = pow(1.0 - max(dot(n, v), 0.0), 2.6);
        col = mix(col, vec3(0.32, 0.56, 1.0) * (0.25 + 0.9 * smoothstep(-0.25, 0.7, ndl)), fres * 0.55);
        float b = texture2D(borderTex, vUv).r;
        col = mix(col, vec3(1.0), b * (0.10 + 0.16 * dayAmt) * (0.6 + 0.4 * glow));
        vec3 m = texture2D(maskTex, vUv).rgb;
        col += vec3(1.0, 0.95, 0.88) * m.r * (0.10 + 0.12 * dayAmt);
        col = mix(col, col * 1.22 + vec3(0.05, 0.035, 0.03), m.g * 0.85);
        col = mix(col, selCol * (1.2 + 0.5 * glow), m.b * 0.95);
        gl_FragColor = vec4(col, 1.0);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`
  });
  const sphere = new THREE.SphereGeometry(1, 192, 96);
  const earthMesh = new THREE.Mesh(sphere, earthMat);
  earth.add(earthMesh);

  /* clouds */
  const cloudMat = new THREE.ShaderMaterial({
    uniforms: { cloudTex: U.cloudTex, sunDir: U.sunDir, camPos: U.camPos, cloudShift: U.cloudShift, cloudAmt: U.cloudAmt },
    transparent: true, depthWrite: false,
    vertexShader: `varying vec2 vUv; varying vec3 vP; void main(){ vUv = uv; vP = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
    fragmentShader: `
      uniform sampler2D cloudTex; uniform vec3 sunDir, camPos; uniform float cloudShift, cloudAmt;
      varying vec2 vUv; varying vec3 vP;
      void main(){
        vec3 n = normalize(vP), v = normalize(camPos - vP);
        float ndl = dot(n, normalize(sunDir));
        float a = texture2D(cloudTex, vUv + vec2(cloudShift, 0.0)).r;
        float lit = smoothstep(-0.12, 0.35, ndl);
        vec3 c = mix(vec3(0.03, 0.035, 0.05), vec3(1.0, 0.98, 0.96), lit) * mix(vec3(1.0), vec3(1.0, 0.8, 0.65), smoothstep(0.3, 0.0, ndl) * lit);
        float edge = smoothstep(0.0, 0.35, dot(n, v));
        c *= 0.72 + 0.28 * a; gl_FragColor = vec4(c, pow(a, 1.15) * 0.8 * edge * cloudAmt);   /* thin cloud is grey and see-through, thick cloud bright */
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`
  });
  const clouds = new THREE.Mesh(new THREE.SphereGeometry(1.007, 160, 80), cloudMat);
  earth.add(clouds);

  /* atmosphere: a soft blue rim, brighter on the day side */
  const atmo = new THREE.Mesh(new THREE.SphereGeometry(1.075, 96, 48), new THREE.ShaderMaterial({
    uniforms: { sunView: { value: new THREE.Vector3(1, 0, 0) } },
    side: THREE.BackSide, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: `varying vec3 vN; varying vec3 vV; void main(){ vec4 mv = modelViewMatrix * vec4(position, 1.0); vN = normalize(normalMatrix * normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `
      uniform vec3 sunView; varying vec3 vN; varying vec3 vV;
      void main(){
        float x = clamp(-dot(vN, vV) / 0.36, 0.0, 1.0);   /* 0 at the outer edge of the air, 1 at the Earth's edge */
        float k = pow(x, 2.6) * 1.35;
        float sun = smoothstep(-0.45, 0.65, dot(-vN, normalize(sunView)));
        vec3 c = mix(vec3(0.05, 0.10, 0.25), vec3(0.32, 0.6, 1.0), sun);
        gl_FragColor = vec4(c * k * (0.25 + 0.95 * sun), 1.0);
      }`
  }));
  world.add(atmo);

  /* stars */
  (function stars() {
    const N = 5200, pos = new Float32Array(N * 3), col = new Float32Array(N * 3), size = new Float32Array(N);
    for (let i = 0; i < N; i++) {
      const u = Math.random() * 2 - 1, t = Math.random() * Math.PI * 2, r = 80;
      pos[3 * i] = r * Math.sqrt(1 - u * u) * Math.cos(t); pos[3 * i + 1] = r * u; pos[3 * i + 2] = r * Math.sqrt(1 - u * u) * Math.sin(t);
      const w = Math.random(), tint = w < 0.15 ? [1, 0.86, 0.72] : w < 0.3 ? [0.75, 0.85, 1] : [1, 1, 1];
      const b = Math.pow(Math.random(), 3.2);
      col.set(tint.map(x => x * (0.25 + 0.75 * b)), 3 * i); size[i] = 0.6 + 2.0 * b;
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.setAttribute('size', new THREE.BufferAttribute(size, 1));
    scene.add(new THREE.Points(g, new THREE.ShaderMaterial({
      uniforms: { px: { value: renderer.getPixelRatio() } }, transparent: true, depthWrite: false,
      vertexShader: `attribute float size; attribute vec3 color; uniform float px; varying vec3 vC; void main(){ vC = color; gl_PointSize = size * px; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
      fragmentShader: `varying vec3 vC; void main(){ float d = length(gl_PointCoord - 0.5); gl_FragColor = vec4(vC, smoothstep(0.5, 0.1, d)); }`
    })));
  })();

  /* pulsing ring on the chosen place */
  const ring = new THREE.Mesh(new THREE.RingGeometry(0.88, 1, 64), new THREE.MeshBasicMaterial({ color: 0xe5414b, transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide }));
  ring.renderOrder = 3; earth.add(ring);

  /* ── geography helpers ───────────────────────────────────── */
  const D2R = Math.PI / 180;
  function vec(lat, lon, r = 1) { const c = Math.cos(lat * D2R); return new THREE.Vector3(r * c * Math.cos(lon * D2R), r * Math.sin(lat * D2R), -r * c * Math.sin(lon * D2R)); }
  function sunNow(date) {   // sub-solar point (low-precision solar position, good to a fraction of a degree)
    const d = (date - Date.UTC(2000, 0, 1, 12)) / 864e5;
    const g = (357.529 + 0.98560028 * d) * D2R, q = 280.459 + 0.98564736 * d;
    const L = (q + 1.915 * Math.sin(g) + 0.02 * Math.sin(2 * g)) * D2R, e = (23.439 - 3.6e-7 * d) * D2R;
    const ra = Math.atan2(Math.cos(e) * Math.sin(L), Math.cos(L)) / D2R, dec = Math.asin(Math.sin(e) * Math.sin(L)) / D2R;
    const gmst = ((18.697374558 + 24.06570982441908 * d) % 24) * 15;
    let lon = ra - gmst; lon = ((lon + 540) % 360) - 180;
    return [dec, lon];
  }
  function setSun() { const s = sunNow(new Date()); U.sunDir.value.copy(vec(s[0], s[1])); }
  setSun(); setInterval(setSun, 60000);
  const SUN0 = sunNow(new Date());

  /* ── view state ──────────────────────────────────────────── */
  const S = { lat: 18, lon: ((SUN0[1] - 35 + 540) % 360) - 180, dist: 4.2, shiftPx: 0 };
  const T = { lat: S.lat, lon: S.lon, dist: S.dist, shiftPx: 0 };
  let fly = null, auto = !reduce, lastTouch = performance.now(), dragging = false, vel = [0, 0];
  const qX = new THREE.Quaternion(), qY = new THREE.Quaternion(), AX = new THREE.Vector3(1, 0, 0), AY = new THREE.Vector3(0, 1, 0);
  function applyView() {
    qX.setFromAxisAngle(AX, S.lat * D2R); qY.setFromAxisAngle(AY, (-S.lon - 90) * D2R);
    earth.quaternion.copy(qX).multiply(qY);
    camera.position.set(0, 0, S.dist); camera.lookAt(0, 0, 0);
    const h = canvas.clientHeight || 1, wpp = 2 * S.dist * Math.tan(camera.fov * D2R / 2) / h;
    world.position.x = S.shiftPx * wpp; world.position.y = (S.shiftPy || 0) * wpp;
  }
  function baseDist() {   // the globe fills about 80 per cent of the shorter side
    const a = (canvas.clientWidth || 1) / (canvas.clientHeight || 1), t = Math.tan(camera.fov * D2R / 2);
    return a >= 1 ? 1 / (0.74 * t) : 1 / (0.84 * t * a);
  }
  function fit() {   // the globe fills the screen below the header bar
    const hf = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--head-final'));
    const top = hf > 0 ? hf : hero.getBoundingClientRect().top + scrollY;
    hero.style.height = Math.max(360, innerHeight - top) + 'px';
  }
  function resize() {
    fit();
    const w = hero.clientWidth, h = hero.clientHeight;
    renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix();
    const bd = baseDist(); const sel = !!current; T.dist = sel ? bd * 0.78 : bd;
    T.shiftPx = sel && w >= 900 ? Math.min(240, w * 0.17) : 0; T.shiftPy = sel && w < 900 ? h * 0.24 : 0;
  }
  addEventListener('resize', resize); addEventListener('gaid:headfinal', resize);

  /* ── countries ───────────────────────────────────────────── */
  let FEATS = [], DATA = {}, byIso = {}, current = null, hoverIso = null;
  const ringPath = (ctx, W, H, rings) => { rings.forEach(r => { r.forEach((p, k) => { const x = (p[0] + 180) / 360 * W, y = (90 - p[1]) / 180 * H; k ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }); ctx.closePath(); }); };
  function drawBorders() {
    const c = borderCanvas.getContext('2d'); c.clearRect(0, 0, BW, BH);
    c.strokeStyle = '#fff'; c.lineWidth = BW / 4096 * 1.1; c.lineJoin = 'round';
    FEATS.forEach(f => { if (!f.geometry) return; c.beginPath(); f.geometry.coordinates.forEach(poly => ringPath(c, BW, BH, poly)); c.stroke(); });
    borderTex.needsUpdate = true;
  }
  function drawMask() {
    mctx.clearRect(0, 0, MW, MH); mctx.globalCompositeOperation = 'lighter';
    const fill = (iso, style) => { const f = byIso[iso]; if (!f || !f.geometry) return; mctx.beginPath(); f.geometry.coordinates.forEach(p => ringPath(mctx, MW, MH, p)); mctx.fillStyle = style; mctx.fill('evenodd'); };
    if (hoverIso && hoverIso !== current) fill(hoverIso, '#ff0000');
    if (current) {
      fill(current, '#00ff00');
      const f = byIso[current];
      if (f && f.geometry) { mctx.beginPath(); f.geometry.coordinates.forEach(p => ringPath(mctx, MW, MH, p)); mctx.strokeStyle = '#0000ff'; mctx.lineWidth = 2.2; mctx.lineJoin = 'round'; mctx.stroke(); }
    }
    mctx.globalCompositeOperation = 'source-over'; maskTex.needsUpdate = true;
  }
  function inRing(x, y, r) { let c = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) { const a = r[i], b = r[j]; if ((a[1] > y) !== (b[1] > y) && x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]) c = !c; } return c; }
  function countryAt(lat, lon) {
    for (const f of FEATS) {
      if (!f.geometry || lon < f.bb[0] || lon > f.bb[2] || lat < f.bb[1] || lat > f.bb[3]) continue;
      for (const poly of f.geometry.coordinates) { if (inRing(lon, lat, poly[0]) && !poly.slice(1).some(h => inRing(lon, lat, h))) return f; }
    }
    return null;
  }

  /* ── picking ─────────────────────────────────────────────── */
  const ray = new THREE.Raycaster(), ndc = new THREE.Vector2(), inv = new THREE.Matrix4();
  function pick(ev) {
    const r = canvas.getBoundingClientRect();
    ndc.set((ev.clientX - r.left) / r.width * 2 - 1, -((ev.clientY - r.top) / r.height) * 2 + 1);
    ray.setFromCamera(ndc, camera);
    const hit = ray.intersectObject(earthMesh, false)[0]; if (!hit) return null;
    inv.copy(earthMesh.matrixWorld).invert();
    const p = hit.point.clone().applyMatrix4(inv).normalize();
    return countryAt(Math.asin(p.y) / D2R, Math.atan2(-p.z, p.x) / D2R);
  }

  /* ── pointer: drag to turn, point to name, click to choose ── */
  const tip = hero.querySelector('.gh-tip');
  let down = null, last = null, moved = 0, pinch = null; const pts = new Map();
  canvas.addEventListener('pointerdown', ev => {
    pts.set(ev.pointerId, [ev.clientX, ev.clientY]); canvas.setPointerCapture(ev.pointerId);
    if (pts.size === 2) { const [a, b] = [...pts.values()]; pinch = { d: Math.hypot(a[0] - b[0], a[1] - b[1]), dist: T.dist }; }
    down = [ev.clientX, ev.clientY, performance.now()]; last = [ev.clientX, ev.clientY]; moved = 0; dragging = true; vel = [0, 0]; fly = null; touch();
  });
  canvas.addEventListener('pointermove', ev => {
    if (pts.has(ev.pointerId)) pts.set(ev.pointerId, [ev.clientX, ev.clientY]);
    if (pinch && pts.size === 2) { const [a, b] = [...pts.values()]; const d = Math.hypot(a[0] - b[0], a[1] - b[1]); T.dist = S.dist = clampDist(pinch.dist * pinch.d / d); return; }
    if (dragging && down) {
      const dx = ev.clientX - last[0], dy = ev.clientY - last[1]; last = [ev.clientX, ev.clientY]; moved += Math.abs(dx) + Math.abs(dy);
      const k = degPerPx();
      S.lon -= dx * k; S.lat = Math.max(-75, Math.min(75, S.lat + dy * k)); T.lat = S.lat; T.lon = S.lon;
      vel = [dx * k, dy * k]; hideTip(); return;
    }
    hoverAt(ev);
  });
  function endPtr(ev) {
    pts.delete(ev.pointerId); if (pts.size < 2) pinch = null;
    if (!dragging) return; dragging = false;
    if (down && moved < 6 && performance.now() - down[2] < 500) { const f = pick(ev); if (f && f.id && DATA[f.id]) choose(f.id); }
    down = null; touch();
  }
  canvas.addEventListener('pointerup', endPtr); canvas.addEventListener('pointercancel', endPtr);
  canvas.addEventListener('pointerleave', () => { if (!dragging) { setHover(null); hideTip(); } });
  function degPerPx() { const h = canvas.clientHeight || 1; const rpx = h / (2 * S.dist * Math.tan(camera.fov * D2R / 2)); return 1 / rpx / D2R; }
  function clampDist(d) { const b = baseDist(); return Math.max(b * 0.42, Math.min(b * 1.25, d)); }
  let hoverQueued = null;
  function hoverAt(ev) { hoverQueued = ev; }
  function doHover() {
    if (!hoverQueued) return; const ev = hoverQueued; hoverQueued = null;
    const f = pick(ev);
    setHover(f && f.id && DATA[f.id] ? f.id : null);
    if (f) {
      const r = hero.getBoundingClientRect();
      tip.innerHTML = '<b>' + esc((DATA[f.id] || f.properties).n) + '</b>' + (f.id && DATA[f.id] ? '<span>Click to see its data</span>' : '<span>No data in GAID wave 2 v1</span>');
      tip.hidden = false; tip.style.transform = 'translate(' + (ev.clientX - r.left + 16) + 'px,' + (ev.clientY - r.top + 14) + 'px)';
      canvas.style.cursor = f.id && DATA[f.id] ? 'pointer' : 'grab';
    } else { hideTip(); canvas.style.cursor = 'grab'; }
  }
  function hideTip() { tip.hidden = true; }
  function setHover(iso) { if (iso !== hoverIso) { hoverIso = iso; drawMask(); } }
  function touch() { lastTouch = performance.now(); }

  /* "View GAID Observatory": scroll down to the Observatory below the globe */
  const homeLink = hero.querySelector('.gh-home');
  if (homeLink) homeLink.addEventListener('click', ev => {
    const to = document.getElementById('observatory'); if (!to) return;
    ev.preventDefault(); history.replaceState(null, '', '#observatory');
    const hh = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--head-h')) || 0;
    scrollTo({ top: to.getBoundingClientRect().top + scrollY - hh - 16, behavior: reduce ? 'auto' : 'smooth' });
  });

  /* zoom buttons (the mouse wheel keeps scrolling the page) */
  hero.querySelector('.gh-zin').addEventListener('click', () => { T.dist = clampDist(T.dist * 0.8); fly = fly || { zoomOnly: true }; touch(); });
  hero.querySelector('.gh-zout').addEventListener('click', () => { T.dist = clampDist(T.dist * 1.25); fly = fly || { zoomOnly: true }; touch(); });

  /* ── choosing a country ──────────────────────────────────── */
  const panel = hero.querySelector('.gh-panel');
  function choose(iso) {
    const f = byIso[iso], c = f ? f.properties.c : null; if (!c) return;
    current = iso; auto = false; hero.classList.add('gh-chosen'); drawMask(); resize();
    const dLon = ((c[0] - S.lon + 540) % 360) - 180;
    fly = { t0: performance.now(), dur: reduce ? 1 : 1400 + Math.min(900, Math.abs(dLon) * 4), from: { lat: S.lat, lon: S.lon, dist: S.dist, shiftPx: S.shiftPx, shiftPy: S.shiftPy || 0 },
            to: { lat: Math.max(-70, Math.min(70, c[1])), lon: S.lon + dLon, dist: T.dist, shiftPx: T.shiftPx, shiftPy: T.shiftPy || 0 } };
    earth.updateMatrixWorld(true); ring.position.copy(vec(c[1], c[0], 1.004)); ring.lookAt(vec(c[1], c[0], 2).applyMatrix4(earth.matrixWorld)); ring.userData.t0 = performance.now() + (reduce ? 0 : fly.dur * 0.7);
    showPanel(iso);
    input.value = DATA[iso].n; list.hidden = true;
  }
  function closePanel() {
    current = null; hero.classList.remove('gh-chosen'); drawMask(); panel.classList.remove('open'); setTimeout(() => { if (!current) panel.hidden = true; }, 350);
    ring.material.opacity = 0; resize();
    fly = { t0: performance.now(), dur: reduce ? 1 : 900, from: { lat: S.lat, lon: S.lon, dist: S.dist, shiftPx: S.shiftPx, shiftPy: S.shiftPy || 0 }, to: { lat: S.lat, lon: S.lon, dist: T.dist, shiftPx: 0, shiftPy: 0 } };
    auto = !reduce; lastTouch = 0; vel = [0, 0]; dragging = false; down = null;
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])); }
  function spark(s) {
    if (!s || s.length < 2) return '';
    const xs = s.map(p => p[0]), ys = s.map(p => p[1]), x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
    const X = x => 2 + 116 * (x1 > x0 ? (x - x0) / (x1 - x0) : 0.5), Y = y => 26 - 22 * (y1 > y0 ? (y - y0) / (y1 - y0) : 0.5);
    const d = 'M' + s.map(p => X(p[0]).toFixed(1) + ',' + Y(p[1]).toFixed(1)).join('L');
    const last = s[s.length - 1];
    return '<svg class="gh-spark" viewBox="0 0 120 30" aria-hidden="true"><path d="' + d + '" pathLength="1"/><circle cx="' + X(last[0]).toFixed(1) + '" cy="' + Y(last[1]).toFixed(1) + '" r="2.4"/></svg>';
  }
  function showPanel(iso) {
    const d = DATA[iso];
    const cards = d.c.map((c, k) => '<a class="gh-card" style="--d:' + (0.18 + k * 0.08) + 's" href="/grapher/' + c.g + '/?country=' + iso + '">' +
      '<span class="gh-sec">' + esc(c.sec) + '</span><span class="gh-ind">' + esc(c.t) + '</span>' +
      '<span class="gh-val"><span class="gh-num">' + esc(c.v) + '</span> <span class="gh-yr">' + c.y + '</span></span><span class="gh-unit">' + esc(c.u) + '</span>' + spark(c.s) +
      (c.p ? '<span class="gh-rank">' + esc(c.p.replace(' countries with data', ' with data')) + '</span>' : '') + '</a>').join('');
    panel.innerHTML = '<button class="gh-close" type="button" aria-label="Close">×</button>' +
      '<p class="gh-kicker">' + esc([d.r, d.i].filter(Boolean).join(' · ')) + '</p>' +
      '<h2 class="gh-name">' + esc(d.n) + '</h2>' +
      '<p class="gh-count">Data on <b class="gh-num">' + d.k + '</b> of 87 indicators in GAID wave 2 v1</p>' +
      (d.st ? '<p class="gh-status">National AI strategy: ' + esc(d.st) + '</p>' : '') +
      '<div class="gh-cards">' + (cards || '<p class="gh-none">None of these six indicators has data for this place.</p>') + '</div>' +
      '<a class="gh-link" href="/country/' + iso + '/">Click to view this country <span aria-hidden="true">→</span></a>';
    panel.hidden = false; panel.classList.remove('open'); void panel.offsetWidth; panel.classList.add('open');
    panel.querySelector('.gh-close').addEventListener('click', closePanel);
    panel.scrollTop = 0;
    { // bring the whole hero, and so the whole panel and its country link, into view
      const hb = hero.getBoundingClientRect();
      const settled = !document.querySelector('header.site.intro');   // during the opening move the header is still shrinking
      if (settled && hb.bottom > innerHeight + 1 && hb.top > 0) scrollTo({ top: scrollY + (innerWidth < 900 ? hb.top : Math.min(hb.top, hb.bottom - innerHeight)), behavior: reduce ? 'auto' : 'smooth' });
    } const cl = panel.querySelector('.gh-cards'); if (cl) cl.scrollTop = 0;
    if (!reduce) panel.querySelectorAll('.gh-num').forEach((el, k) => countUp(el, 250 + k * 80));
  }
  function countUp(el, delay) {   // count up the first number in the text, keeping its format
    const txt = el.textContent, m = txt.match(/\d[\d,]*(\.\d+)?/); if (!m) return;
    const target = parseFloat(m[0].replace(/,/g, '')), dec = m[1] ? m[1].length - 1 : 0, comma = m[0].indexOf(',') >= 0 || target >= 1e4;
    const pre = txt.slice(0, m.index), post = txt.slice(m.index + m[0].length);
    const f = x => pre + (comma ? x.toLocaleString('en-GB', { minimumFractionDigits: dec, maximumFractionDigits: dec }) : x.toFixed(dec)) + post;
    el.textContent = f(0); const t0 = performance.now() + delay;
    (function step(now) { const t = Math.min(1, Math.max(0, (now - t0) / 1100)), e = 1 - Math.pow(1 - t, 3); el.textContent = t >= 1 ? txt : f(target * e); if (t < 1) requestAnimationFrame(step); })(performance.now());
  }
  addEventListener('keydown', ev => { if (ev.key === 'Escape' && current) closePanel(); });

  /* ── search ──────────────────────────────────────────────── */
  const input = hero.querySelector('.gh-input'), list = hero.querySelector('.gh-list');
  let opts = [], sel = -1;
  function norm(s) { return s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[‘’]/g, "'").toLowerCase(); }
  function suggest() {
    const q = norm(input.value.trim()); sel = -1;
    if (!q) { list.hidden = true; return; }
    const all = Object.keys(DATA).filter(i => byIso[i]);
    const starts = all.filter(i => norm(DATA[i].n).startsWith(q) || i.toLowerCase() === q);
    const has = all.filter(i => starts.indexOf(i) < 0 && norm(DATA[i].n).indexOf(q) >= 0);
    opts = starts.concat(has).slice(0, 8);
    list.innerHTML = opts.length ? opts.map((i, k) => '<li role="option" id="gh-o' + k + '" data-iso="' + i + '">' + esc(DATA[i].n) + '</li>').join('') : '<li class="gh-empty">No country or territory of that name</li>';
    list.hidden = false;
  }
  function mark() { [...list.children].forEach((li, k) => li.classList.toggle('on', k === sel)); input.setAttribute('aria-activedescendant', sel >= 0 ? 'gh-o' + sel : ''); }
  input.addEventListener('input', () => { if (!input.value.trim() && current) closePanel(); suggest(); });
  input.addEventListener('search', () => { if (!input.value.trim() && current) closePanel(); });
  input.addEventListener('focus', () => { if (input.value) suggest(); });
  input.addEventListener('keydown', ev => {
    if (ev.key === 'ArrowDown') { sel = Math.min(opts.length - 1, sel + 1); mark(); ev.preventDefault(); }
    else if (ev.key === 'ArrowUp') { sel = Math.max(0, sel - 1); mark(); ev.preventDefault(); }
    else if (ev.key === 'Enter') { ev.preventDefault(); const i = opts[sel >= 0 ? sel : 0]; if (i) { choose(i); input.blur(); } }
    else if (ev.key === 'Escape') { list.hidden = true; }
  });
  list.addEventListener('pointerdown', ev => { const li = ev.target.closest('li[data-iso]'); if (li) { ev.preventDefault(); choose(li.dataset.iso); input.blur(); } });
  input.addEventListener('blur', () => setTimeout(() => { list.hidden = true; }, 120));

  /* ── loading: a 48 KB map shows the globe at once; sharper maps, night lights, clouds and borders follow ── */
  const big = maxTex >= 8192 && innerWidth * (devicePixelRatio || 1) >= 1100, wide = innerWidth * (devicePixelRatio || 1) >= 1100;
  /* a sharper map holds the page still for a moment while it goes to the graphics chip, so the sharper maps wait until the title has moved (D80) */
  const calm = new Promise(ok => {
    const t0 = Date.now(), look = () => {
      const h = document.querySelector('header.site');
      if (!h || Date.now() - t0 > 4000 || (h.classList.contains('compact') && !h.classList.contains('moving'))) ok();
      else setTimeout(look, 80);
    };
    look();
  });
  let cloudsIn = false;
  function swap(u, t) { const old = u.value; u.value = t; if (old !== blank && old.dispose) old.dispose(); }
  tex(G + 'day_1k.webp?v=' + V, true).then(t => {
    if (U.dayTex.value === blank) U.dayTex.value = t;
    hero.classList.add('gh-ready');
    tex(G + 'day_4k.webp?v=' + V, true).then(async t4 => { await calm; swap(U.dayTex, t4); if (big) tex(G + 'day_8k.webp?v=' + V, true).then(t8 => swap(U.dayTex, t8)); });
  }).catch(noGL);
  tex(G + 'night_2k.webp?v=' + V, true).then(t => { swap(U.nightTex, t); if (wide) tex(G + 'night_4k.webp?v=' + V, true).then(async t4 => { await calm; swap(U.nightTex, t4); }); });
  tex(G + 'clouds_2k.webp?v=' + V, false).then(t => { swap(U.cloudTex, t); cloudsIn = true; if (wide) tex(G + 'clouds_4k.webp?v=' + V, false).then(async t4 => { await calm; swap(U.cloudTex, t4); }); });
  tex(G + 'water_2k.png?v=' + V, false).then(t => swap(U.waterTex, t));
  Promise.all([
    fetch('/data/globe_countries.json?v=' + V).then(r => r.json()).then(j => {
      FEATS = j.features;
      FEATS.forEach(f => {
        if (f.id) byIso[f.id] = f;
        if (!f.geometry) return;
        let a = [180, 90, -180, -90]; f.geometry.coordinates.forEach(p => p[0].forEach(q => { a[0] = Math.min(a[0], q[0]); a[1] = Math.min(a[1], q[1]); a[2] = Math.max(a[2], q[0]); a[3] = Math.max(a[3], q[1]); }));
        f.bb = a;
      });
      // borders are drawn once the header has finished moving, so the drawing never holds up that movement
      const wait = Math.max(0, 2500 - performance.now());
      setTimeout(() => (window.requestIdleCallback ? requestIdleCallback(drawBorders, { timeout: 800 }) : drawBorders()), wait);
    }),
    fetch('/data/globe.json?v=' + V).then(r => r.json()).then(j => { DATA = j; })
  ]).then(() => {
    hero.classList.add('gh-data');
    const q = new URLSearchParams(location.search).get('country'); if (q && DATA[q]) choose(q);
  });

  /* ── animation ───────────────────────────────────────────── */
  let visible = true, prev = performance.now(), cloudU = 0;
  new IntersectionObserver(es => { visible = es[0].isIntersecting; }, { threshold: 0.01 }).observe(hero);
  const ease = t => t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  const camLocal = new THREE.Vector3(), sunV = new THREE.Vector3();
  resize(); S.dist = T.dist; applyView();
  function frame(now) {
    requestAnimationFrame(frame);
    const dt = Math.min(0.05, (now - prev) / 1000); prev = now;
    if (!visible || document.hidden) return;
    doHover();
    if (fly && !fly.zoomOnly) {
      const t = Math.min(1, (now - fly.t0) / fly.dur), e = ease(t);
      for (const k of ['lat', 'lon', 'dist', 'shiftPx', 'shiftPy']) S[k] = fly.from[k] + (fly.to[k] - fly.from[k]) * e;
      if (t >= 1) { fly = null; T.lat = S.lat; T.lon = S.lon; if (!current && !reduce) auto = true; }
    } else {
      if (fly && fly.zoomOnly) fly = null;
      S.dist += (T.dist - S.dist) * Math.min(1, dt * 6); S.shiftPx += (T.shiftPx - S.shiftPx) * Math.min(1, dt * 5); S.shiftPy = (S.shiftPy || 0) + ((T.shiftPy || 0) - (S.shiftPy || 0)) * Math.min(1, dt * 5);
      if (!dragging && (Math.abs(vel[0]) + Math.abs(vel[1]) > 0.001)) { S.lon -= vel[0]; S.lat = Math.max(-75, Math.min(75, S.lat + vel[1])); vel[0] *= 0.92; vel[1] *= 0.92; }
      if (!auto && !current && !reduce && now - lastTouch > 9000) auto = true;
      if (auto && !dragging && !current) { S.lon -= dt * 3.2; S.lat += (16 - S.lat) * dt * 0.15; }
    }
    applyView();
    cloudU = (cloudU + dt * 0.0012) % 1; U.cloudShift.value = cloudU;
    if (cloudsIn && U.cloudAmt.value < 1) U.cloudAmt.value = Math.min(1, U.cloudAmt.value + dt / 0.9);
    earth.updateMatrixWorld(true);
    camLocal.copy(camera.position); earthMesh.worldToLocal(camLocal); U.camPos.value.copy(camLocal);
    sunV.copy(U.sunDir.value).applyQuaternion(earth.quaternion).transformDirection(camera.matrixWorldInverse); atmo.material.uniforms.sunView.value.copy(sunV);
    U.glow.value = current ? 0.5 + 0.5 * Math.sin(now / 420) : 0;
    if (current && ring.userData.t0 && now > ring.userData.t0) {
      const p = ((now - ring.userData.t0) / 1800) % 1, sc = 0.012 + 0.05 * p;
      ring.scale.setScalar(sc); ring.material.opacity = 0.85 * (1 - p);
    }
    renderer.render(scene, camera);
  }
  requestAnimationFrame(frame);
}
