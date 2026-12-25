// Stills of Explainer Video templates for study: node fx/test/ev_stills.mjs <out_dir> <t> <slug...>
// (serve the engine dir on :8766 first: python3 -m http.server 8766 -d ~/.cache/doorlessai/explainer-video)
import { chromium } from '../../reelsmith/node_modules/playwright-core/index.mjs';
const [out, t, ...slugs] = process.argv.slice(2);
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
for (const s of slugs) {
  const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
  try {
    await p.goto(`http://127.0.0.1:8766/styles/${s}/demo/index.html`, { waitUntil: 'networkidle', timeout: 30000 });
    await p.waitForFunction(() => typeof window.seekTo === 'function', null, { timeout: 20000 });
    await p.evaluate((x) => window.seekTo(x), Number(t)); await p.waitForTimeout(800);
    await p.screenshot({ path: `${out}/${s}.jpg`, quality: 85, type: 'jpeg' }); console.log('ok', s);
  } catch (e) { console.log('fail', s, String(e).slice(0, 120)); }
  await p.close();
}
await b.close();
