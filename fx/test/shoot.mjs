// Render fx/test/techniques.html in headless Chrome (software WebGL) and save the contact sheet.
// node fx/test/shoot.mjs <out.jpg>   (serve fx/ on :8765 first: python3 -m http.server 8765 -d fx)
import { chromium } from '../../reelsmith/node_modules/playwright-core/index.mjs';
import { writeFileSync } from 'node:fs';
const out = process.argv[2] || '/tmp/fx_techniques.jpg';
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const p = await b.newPage();
p.on('console', m => { if (m.type() === 'error') console.log('console:', m.text().slice(0, 300)); });
p.on('pageerror', e => console.log('pageerror:', String(e).slice(0, 300)));
await p.goto('http://127.0.0.1:8765/test/techniques.html');
await p.waitForFunction(() => window.ready === true, null, { timeout: 60000 });
const r = await p.evaluate(() => window.renderAll());
console.log(r.log.join('\n'));
writeFileSync(out, Buffer.from(r.png.split(',')[1], 'base64'));
await b.close();
console.log('saved', out);
