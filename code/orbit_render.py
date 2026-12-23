"""Menu panel images as views of the Earth from orbit (decision D47).

Every menu item gets its own view, rendered from the same NASA imagery as the home-page globe (Blue Marble day map,
Earth at night, cloud cover; all public domain), with the same lighting model, so the set reads as one family:
real surface, real city lights, real clouds, a thin atmosphere and stars, seen from orbit at different places,
heights and times of day. The views are listed in registry/menu_orbit_views.csv.

Each view is drawn with three.js in a headless browser at 1,920 x 1,080 pixels, then its brightest tones are
softly compressed so the menu text (#F5F0E8) keeps a contrast of at least 4.8:1 against the brightest 0.5 per cent
of the image. Output: site/assets/img/menu/<key>-d.webp.

Needs the preview server on port 8080 (for the textures and three.js). Run: python3 -P code/orbit_render.py [key ...]
"""
import asyncio, base64, csv, io, os, sys
import numpy as np
from PIL import Image
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'site', 'assets', 'img', 'menu')
VIEWS = os.path.join(ROOT, 'registry', 'menu_orbit_views.csv')
W, H = 1920, 1080

PAGE = r'''<!doctype html><html><body style="margin:0;background:#000"><canvas id="c" width="%(W)d" height="%(H)d"></canvas>
<script type="module">
import * as THREE from '/assets/vendor/three/three.module.min.js';
const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(%(W)d, %(H)d, false);
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.08;
renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.setClearColor(0x020308, 1);
const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(36, %(W)d / %(H)d, 0.01, 300);
const earth = new THREE.Group(); scene.add(earth);
const loader = new THREE.TextureLoader(), aniso = renderer.capabilities.getMaxAnisotropy();
const tex = (u, srgb) => new Promise((ok, bad) => loader.load(u, t => { t.anisotropy = aniso; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.wrapS = THREE.RepeatWrapping; ok(t); }, undefined, bad));
const U = { dayTex: { value: null }, nightTex: { value: null }, cloudTex: { value: null }, waterTex: { value: null },
            sunDir: { value: new THREE.Vector3() }, camPos: { value: new THREE.Vector3() }, lights: { value: 1 } };
const earthMat = new THREE.ShaderMaterial({ uniforms: U,
  vertexShader: `varying vec2 vUv; varying vec3 vP; void main(){ vUv = uv; vP = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
  fragmentShader: `
    uniform sampler2D dayTex, nightTex, cloudTex, waterTex; uniform vec3 sunDir, camPos; uniform float lights;
    varying vec2 vUv; varying vec3 vP;
    void main(){
      vec3 n = normalize(vP), v = normalize(camPos - vP), l = normalize(sunDir);
      float ndl = dot(n, l), dayAmt = smoothstep(-0.10, 0.20, ndl);
      vec3 day = texture2D(dayTex, vUv).rgb, night = texture2D(nightTex, vUv).rgb;
      float water = texture2D(waterTex, vUv).r;
      vec3 tl = normalize(l - n * ndl);
      float shadow = 0.8 * texture2D(cloudTex, vUv - vec2(tl.x - tl.z, tl.y) * 0.0018).r;
      vec3 col = day * (0.015 + 1.12 * pow(max(ndl, 0.0), 0.75)) * (1.0 - 0.38 * shadow * dayAmt);
      col *= mix(vec3(1.0), vec3(1.0, 0.72, 0.52), smoothstep(0.28, 0.0, ndl) * dayAmt);
      vec3 h = normalize(l + v);
      float spec = pow(max(dot(n, h), 0.0), 70.0) * 0.9 + pow(max(dot(n, h), 0.0), 12.0) * 0.08;
      col += vec3(1.0, 0.9, 0.75) * spec * water * smoothstep(0.0, 0.12, ndl) * (1.0 - shadow);
      vec3 city = max(night - vec3(0.025, 0.035, 0.08), 0.0);
      float cl = dot(city, vec3(0.3333));
      vec3 amber = vec3(1.0, 0.74, 0.40) * cl * 1.9 + vec3(1.0, 0.92, 0.78) * pow(cl, 2.0) * 1.2;   /* sodium-lamp amber, whiter only at the brightest cores */
      col += (amber * lights + night * 0.10) * (1.0 - dayAmt) * (1.0 - 0.55 * shadow);
      float fres = pow(1.0 - max(dot(n, v), 0.0), 2.6);
      col = mix(col, vec3(0.32, 0.56, 1.0) * (0.25 + 0.9 * smoothstep(-0.25, 0.7, ndl)), fres * 0.55);
      gl_FragColor = vec4(col, 1.0);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }` });
const earthMesh = new THREE.Mesh(new THREE.SphereGeometry(1, 384, 192), earthMat); earth.add(earthMesh);
const cloudMat = new THREE.ShaderMaterial({ uniforms: { cloudTex: U.cloudTex, sunDir: U.sunDir, camPos: U.camPos }, transparent: true, depthWrite: false,
  vertexShader: `varying vec2 vUv; varying vec3 vP; void main(){ vUv = uv; vP = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
  fragmentShader: `uniform sampler2D cloudTex; uniform vec3 sunDir, camPos; varying vec2 vUv; varying vec3 vP;
    void main(){ vec3 n = normalize(vP), v = normalize(camPos - vP); float ndl = dot(n, normalize(sunDir));
      float a = texture2D(cloudTex, vUv).r, lit = smoothstep(-0.12, 0.35, ndl);
      vec3 c = mix(vec3(0.03, 0.035, 0.05), vec3(1.0, 0.98, 0.96), lit) * mix(vec3(1.0), vec3(1.0, 0.8, 0.65), smoothstep(0.3, 0.0, ndl) * lit);
      float edge = smoothstep(0.0, 0.35, dot(n, v)); c *= 0.72 + 0.28 * a;
      gl_FragColor = vec4(c, pow(a, 1.15) * 0.8 * edge * (0.3 + 0.7 * lit));   /* clouds fade on the night side so city lights show */
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }` });
earth.add(new THREE.Mesh(new THREE.SphereGeometry(1.006, 256, 128), cloudMat));
const atmoU = { sunView: { value: new THREE.Vector3() }, rim: { value: 0.36 }, gain: { value: 1.35 } };
const atmo = new THREE.Mesh(new THREE.SphereGeometry(1.075, 192, 96), new THREE.ShaderMaterial({ uniforms: atmoU,
  side: THREE.BackSide, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
  vertexShader: `varying vec3 vN; varying vec3 vV; void main(){ vec4 mv = modelViewMatrix * vec4(position, 1.0); vN = normalize(normalMatrix * normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix * mv; }`,
  fragmentShader: `uniform vec3 sunView; uniform float rim, gain; varying vec3 vN; varying vec3 vV;
    void main(){ float x = clamp(-dot(vN, vV) / rim, 0.0, 1.0); float k = pow(x, 2.6) * gain;
      float sun = smoothstep(-0.45, 0.65, dot(-vN, normalize(sunView)));
      vec3 c = mix(vec3(0.05, 0.10, 0.25), vec3(0.32, 0.6, 1.0), sun);
      c = c * k * (0.25 + 0.95 * sun) + vec3(1.0, 0.52, 0.22) * pow(x, 9.0) * pow(sun, 2.0) * 0.55;   /* orange band at the horizon on the sunrise side */
      gl_FragColor = vec4(c, 1.0); }` }));
scene.add(atmo);
(function stars() {
  let s = 7; const R = () => (s = (s * 16807) %% 2147483647) / 2147483647;
  const N = 7000, pos = new Float32Array(N * 3), col = new Float32Array(N * 3);
  for (let i = 0; i < N; i++) { const u = R() * 2 - 1, t = R() * Math.PI * 2, r = 120;
    pos.set([r * Math.sqrt(1 - u * u) * Math.cos(t), r * u, r * Math.sqrt(1 - u * u) * Math.sin(t)], 3 * i);
    const b = Math.pow(R(), 3.4) * 0.8 + 0.05, w = R(); const tint = w < 0.15 ? [1, 0.86, 0.72] : w < 0.3 ? [0.75, 0.85, 1] : [1, 1, 1];
    col.set(tint.map(x => x * b), 3 * i); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  scene.add(new THREE.Points(g, new THREE.PointsMaterial({ size: 1.6, sizeAttenuation: false, vertexColors: true, transparent: true, depthWrite: false })));
})();
const D2R = Math.PI / 180;
window.ready = Promise.all([
  tex('/assets/globe/day_8k.webp', true).then(t => U.dayTex.value = t), tex('/assets/globe/night_4k.webp', true).then(t => U.nightTex.value = t),
  tex('/assets/globe/clouds_4k.webp', false).then(t => U.cloudTex.value = t), tex('/assets/globe/water_2k.png', false).then(t => U.waterTex.value = t)]);
window.renderView = (p) => {
  // the place (lat, lon) faces the camera; the camera sits dist Earth radii from the centre and looks at (lx, ly)
  const qX = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), p.lat * D2R);
  const qY = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), (-p.lon - 90) * D2R);
  earth.quaternion.copy(qX).multiply(qY); earth.rotateOnWorldAxis(new THREE.Vector3(0, 0, 1), (p.roll || 0) * D2R);
  camera.fov = p.fov; camera.position.set(0, 0, p.dist); camera.up.set(0, 1, 0); camera.lookAt(p.lx, p.ly, 0); camera.updateProjectionMatrix();
  // the Sun: sun_angle degrees away from the camera direction, towards screen direction sun_az
  const az = p.sun_az * D2R, axis = new THREE.Vector3(-Math.sin(az), Math.cos(az), 0);
  const sunW = new THREE.Vector3(0, 0, 1).applyAxisAngle(axis, p.sun_angle * D2R);
  earth.updateMatrixWorld(true);
  U.sunDir.value.copy(sunW).applyQuaternion(earth.quaternion.clone().invert());
  const cam = camera.position.clone(); earthMesh.worldToLocal(cam); U.camPos.value.copy(cam);
  camera.updateMatrixWorld(true); atmoU.sunView.value.copy(sunW).transformDirection(camera.matrixWorldInverse);
  U.lights.value = p.lights;
  renderer.render(scene, camera);
  return canvas.toDataURL('image/png');
};
</script></body></html>'''


def rel_lum(a):
    c = a / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return c[..., 0] * 0.2126 + c[..., 1] * 0.7152 + c[..., 2] * 0.0722


# A few views have a bright patch exactly behind menu words; they are rendered with ORBIT_TARGET=5.6 (D47).
TARGET = float(os.environ.get('ORBIT_TARGET', '4.8'))


def readable(img):
    """Softly compress the brightness (a knee on the brightest channel, applied to all three channels in proportion,
    so colours keep their hue and saturation) until the menu text keeps 4.8:1."""
    a = np.asarray(img, dtype=float)
    v = a.max(axis=2, keepdims=True)
    text = 0.8712   # relative luminance of #F5F0E8
    for knee in np.linspace(140, 30, 56):
        top = knee + 50
        nv = np.where(v <= knee, v, knee + (top - knee) * (1 - np.exp(-(v - knee) / (top - knee))))
        b = a * np.where(v > 0, nv / np.maximum(v, 1e-6), 1.0)
        c = (text + 0.05) / (float(np.percentile(rel_lum(b), 99.5)) + 0.05)
        if c >= TARGET:
            break
    return Image.fromarray(b.clip(0, 255).astype(np.uint8)), c


async def main(only):
    views = list(csv.DictReader(open(VIEWS, encoding='utf-8')))
    if only:
        views = [v for v in views if v['key'] in only]
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': W, 'height': H})
        await pg.route('http://localhost:8080/__orbit__', lambda r: r.fulfill(status=200, content_type='text/html', body=PAGE % {'W': W, 'H': H}))
        await pg.goto('http://localhost:8080/__orbit__')
        await pg.evaluate('window.ready')
        for v in views:
            prm = {k: float(v[k]) for k in ('lat', 'lon', 'dist', 'fov', 'lx', 'ly', 'sun_angle', 'sun_az', 'lights', 'roll')}
            url = await pg.evaluate('p => window.renderView(p)', prm)
            img = Image.open(io.BytesIO(base64.b64decode(url.split(',', 1)[1]))).convert('RGB')
            img, c = readable(img)
            img.save(os.path.join(OUT, v['key'] + '-d.webp'), 'WEBP', quality=82, method=6)
            print('%-24s %-46s text contrast %.2f' % (v['key'], v['item'][:46], c))
        await b.close()

asyncio.run(main(sys.argv[1:]))
