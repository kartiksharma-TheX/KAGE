// Render device.glb in headless Chrome with the panorama baked by ../product_closeup.py, and write
// the MeshPhysicalMaterial values GLTFLoader actually produced to report.json.
//   node render.mjs <folder with device.glb, env.hdr, camera.json> [--out three.png]
import { createServer } from 'node:http';
import { readFile, writeFile } from 'node:fs/promises';
import { dirname, extname, join, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

const args = process.argv.slice(2);
if (!args.length || args.includes('--help')) {
  console.log('usage: node render.mjs <data folder> [--out file.png]');
  process.exit(args.includes('--help') ? 0 : 2);
}
const here = dirname(fileURLToPath(import.meta.url));
const data = resolve(args[0]);
const out = args.includes('--out') ? resolve(args[args.indexOf('--out') + 1]) : join(data, 'three.png');
const { chromium } = await import('playwright-core');

const page = `<!doctype html><meta charset="utf-8"><style>body{margin:0}</style>
<script type="importmap">{"imports":{"three":"/node_modules/three/build/three.module.js",
"three/addons/":"/node_modules/three/examples/jsm/"}}</script><script type="module">
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js';
try {
  const cfg = await (await fetch('/data/camera.json')).json();
  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setSize(cfg.width, cfg.height);
  renderer.toneMapping = THREE.NeutralToneMapping;   // Khronos PBR Neutral, as in Blender
  renderer.toneMappingExposure = 1;
  document.body.appendChild(renderer.domElement);
  const scene = new THREE.Scene();
  const env = await new HDRLoader().loadAsync('/data/env.hdr');
  env.mapping = THREE.EquirectangularReflectionMapping;
  scene.environment = env;
  scene.background = env;
  scene.backgroundBlurriness = 0;
  const gltf = await new GLTFLoader().loadAsync('/data/device.glb');
  scene.add(gltf.scene);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), new THREE.MeshStandardMaterial({
    color: new THREE.Color().setRGB(...cfg.floor.color, THREE.LinearSRGBColorSpace), roughness: cfg.floor.roughness }));
  floor.rotation.x = -Math.PI / 2;
  floor.position.y = -0.0001;
  scene.add(floor);
  const camera = new THREE.PerspectiveCamera(cfg.fov, cfg.width / cfg.height, 0.01, 20);
  camera.position.set(...cfg.position);
  camera.lookAt(...cfg.target);
  renderer.render(scene, camera);
  const report = { revision: THREE.REVISION, materials: {} };
  gltf.scene.traverse((o) => {
    if (!o.isMesh) return;
    const m = o.material;
    const rgb = (c) => c ? [c.r, c.g, c.b].map((v) => +v.toFixed(5)) : undefined;
    const entry = { type: m.type, color: rgb(m.color), metalness: m.metalness, roughness: m.roughness };
    for (const k of ['ior', 'transmission', 'thickness', 'attenuationDistance', 'clearcoat', 'clearcoatRoughness',
      'sheen', 'sheenRoughness', 'anisotropy', 'anisotropyRotation', 'specularIntensity', 'emissiveIntensity']) {
      if (m[k] !== undefined) entry[k] = Number.isFinite(m[k]) ? +m[k].toFixed(5) : String(m[k]);
    }
    if (m.sheen) entry.sheenColor = rgb(m.sheenColor);
    if (m.transmission) entry.attenuationColor = rgb(m.attenuationColor);
    if (m.emissiveMap) entry.emissiveMapColorSpace = m.emissiveMap.colorSpace;
    report.materials[m.name] = entry;
  });
  window.result = report;
} catch (error) { window.failure = String(error && error.stack || error); }
</script>`;

const types = { '.js': 'text/javascript', '.json': 'application/json', '.glb': 'model/gltf-binary' };
const server = createServer(async (request, response) => {
  const path = decodeURIComponent(new URL(request.url, 'http://localhost').pathname);
  if (path === '/favicon.ico') return response.writeHead(204).end();
  if (path === '/') return response.writeHead(200, { 'content-type': 'text/html' }).end(page);
  const [base, rest] = path.startsWith('/data/') ? [data, path.slice(6)]
    : path.startsWith('/node_modules/') ? [join(here, 'node_modules'), path.slice(14)] : [null, null];
  const file = base && resolve(base, rest);
  if (!file || !file.startsWith(base + sep)) return response.writeHead(404).end();
  try {
    const body = await readFile(file);
    response.writeHead(200, { 'content-type': types[extname(file)] ?? 'application/octet-stream' }).end(body);
  } catch {
    response.writeHead(404).end();
  }
});
await new Promise((done) => server.listen(0, '127.0.0.1', done));

let browser;
try {
  browser = await chromium.launch({ channel: process.env.BROWSER_CHANNEL ?? 'chrome', headless: true,
    args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const tab = await browser.newPage();
  const errors = [];
  tab.on('pageerror', (e) => errors.push(e.message));
  tab.on('console', (m) => m.type() === 'error' && errors.push(m.text()));
  await tab.goto(`http://127.0.0.1:${server.address().port}/`);
  await tab.waitForFunction('window.result || window.failure', null, { timeout: 240000 });
  const failure = await tab.evaluate('window.failure');
  if (failure) throw new Error(failure);
  await tab.locator('canvas').screenshot({ path: out });
  const report = await tab.evaluate('window.result');
  report.consoleErrors = errors;
  await writeFile(join(data, 'report.json'), JSON.stringify(report, null, 2) + '\n');
  console.log(`three r${report.revision}: wrote ${Object.keys(report.materials).length} materials, image and report`);
} catch (error) {
  console.error(`render failed: ${error.message}`);
  process.exitCode = 1;
} finally {
  await browser?.close();
  server.close();
}
