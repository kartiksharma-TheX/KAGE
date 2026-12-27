// Compare an anisotropic highlight in Three.js with the Cycles one recorded by scripts/measure_optics.py.
//   node measure_anisotropy.mjs [--out report.json]
// Same scene as measure_optics.py: a 2 x 2 metal plane, a small light 1 unit above it, a 96 px orthographic
// view, and the spread of the pixels brighter than 10 percent of the peak. "copied" puts Blender's Roughness
// 0.25 and Anisotropic 0.8 straight into Three.js; "converted" uses gltf_anisotropy() from materials_core.py.
import { createServer } from 'node:http';
import { readFile, writeFile } from 'node:fs/promises';
import { dirname, join, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

const args = process.argv.slice(2);
if (args.includes('--help')) {
  console.log('usage: node measure_anisotropy.mjs [--out report.json]');
  process.exit(0);
}
const here = dirname(fileURLToPath(import.meta.url));
const modules = join(here, 'node_modules');
const { chromium } = await import('playwright-core');

const roughness = 0.25;
const anisotropic = 0.8;
const alpha = roughness ** 2;
const k = Math.sqrt(1 - 0.9 * anisotropic);
const narrow = alpha * k;
const wide = Math.min(alpha / k, 1);
const converted = { roughness: Math.sqrt(narrow), anisotropy: Math.sqrt((wide - narrow) / (1 - narrow)) };
const cases = {
  isotropic: { roughness, anisotropy: 0 },
  copied: { roughness, anisotropy: anisotropic },
  converted,
  converted_quarter_turn: { ...converted, anisotropyRotation: Math.PI / 2 },
};

const page = `<!doctype html><meta charset="utf-8">
<script type="importmap">{"imports":{"three":"/node_modules/three/build/three.module.js"}}</script>
<script type="module">
import * as THREE from 'three';
try {
  const size = 96;
  const renderer = new THREE.WebGLRenderer();
  const target = new THREE.WebGLRenderTarget(size, size, { type: THREE.FloatType });
  const camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 5);
  camera.position.z = 2;
  const result = { three: THREE.REVISION };
  for (const [name, values] of Object.entries(${JSON.stringify(cases)})) {
    const scene = new THREE.Scene();
    scene.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2),
      new THREE.MeshPhysicalMaterial({ color: 0xffffff, metalness: 1, ...values })));
    const light = new THREE.PointLight(0xffffff, 1);
    light.position.z = 1;
    scene.add(light);
    renderer.setRenderTarget(target);
    renderer.render(scene, camera);
    const data = new Float32Array(size * size * 4);
    renderer.readRenderTargetPixels(target, 0, 0, size, size, data);
    let peak = 0;
    for (let i = 0; i < data.length; i += 4) peak = Math.max(peak, data[i]);
    const lit = [];
    for (let i = 0; i < size * size; i++) if (data[i * 4] > 0.1 * peak) lit.push([i % size, Math.floor(i / size)]);
    const spread = (axis) => {
      const mean = lit.reduce((sum, p) => sum + p[axis], 0) / lit.length;
      return +Math.sqrt(lit.reduce((sum, p) => sum + (p[axis] - mean) ** 2, 0) / lit.length).toFixed(2);
    };
    result[name] = { spread_along_tangent_px: spread(0), spread_across_tangent_px: spread(1) };
  }
  window.result = result;
} catch (error) { window.failure = String(error && error.stack || error); }
</script>`;

const server = createServer(async (request, response) => {
  const path = decodeURIComponent(new URL(request.url, 'http://localhost').pathname);
  if (path === '/') return response.writeHead(200, { 'content-type': 'text/html' }).end(page);
  const file = path.startsWith('/node_modules/') ? resolve(modules, path.slice(14)) : null;
  if (!file || !file.startsWith(modules + sep)) return response.writeHead(404).end();
  try {
    const body = await readFile(file);
    response.writeHead(200, { 'content-type': 'text/javascript' }).end(body);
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
  await tab.goto(`http://127.0.0.1:${server.address().port}/`);
  await tab.waitForFunction('window.result || window.failure', null, { timeout: 120000 });
  const failure = await tab.evaluate('window.failure');
  if (failure) throw new Error(failure);
  const text = JSON.stringify(await tab.evaluate('window.result'), null, 2);
  console.log(text);
  if (args.includes('--out')) await writeFile(resolve(args[args.indexOf('--out') + 1]), text + '\n');
} catch (error) {
  console.error(`measurement failed: ${error.message}`);
  process.exitCode = 1;
} finally {
  await browser?.close();
  server.close();
}
