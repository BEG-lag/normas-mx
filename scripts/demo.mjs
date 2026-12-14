/**
 * Graba la demostración del README con el sitio publicado
 * (https://beg-lag.github.io/normas-mx/ o la URL de NORMAS_URL) en Chrome sin cabeza.
 *
 *   npm i --no-save playwright-core
 *   node scripts/demo.mjs          # escribe assets/demo.mp4 y assets/demo.gif (requiere ffmpeg)
 *
 * Usa el Google Chrome instalado (no descarga navegadores); CHROME_PATH permite usar otro
 * Chromium y PLAYWRIGHT_CORE apunta a un playwright-core instalado en otra carpeta.
 * Recorrido: sector energía, "Vigente el" con una fecha pasada, consulta pública abierta y
 * la sección de alertas.
 */
import { execFileSync } from 'node:child_process';
import { mkdirSync, readdirSync, renameSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const { chromium } = await import(process.env.PLAYWRIGHT_CORE ?? 'playwright-core');

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const OUT = join(ROOT, 'assets');
const URL = process.env.NORMAS_URL ?? 'https://beg-lag.github.io/normas-mx/';
const CHROME = process.env.CHROME_PATH ?? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const espera = (ms) => new Promise((r) => setTimeout(r, ms));

// El GIF se arma con capturas sin pérdida tomadas en cada paso del mismo recorrido: el video
// (WebM) trae ruido de compresión que cambia cada píxel y vuelve enorme el GIF.
const cuadros = [];
async function foto(page, ms) {
  const archivo = join(FRAMES, `${String(cuadros.length).padStart(3, '0')}.png`);
  await page.screenshot({ path: archivo });
  cuadros.push([archivo, ms]);
  await espera(ms);
}

async function escribe(page, selector, texto) {
  await page.click(selector);
  for (const c of texto) {
    await page.keyboard.type(c);
    await foto(page, 110);
  }
}

async function cambia(page, selector, valor) {
  await page.locator(selector).evaluate((el, v) => {
    el.value = v;
    el.dispatchEvent(new Event('change', { bubbles: true }));
  }, valor);
}

async function baja(page, selector, margen = 70) {
  await page.evaluate(
    ([s, m]) => {
      const el = document.querySelector(s);
      window.scrollTo({ top: el.getBoundingClientRect().top + window.scrollY - m, behavior: 'instant' });
    },
    [selector, margen],
  );
}

async function sinDesborde(page) {
  const ancho = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
  if (ancho > 0) throw new Error(`Desplazamiento horizontal de ${ancho} px`);
}

const tmp = join(ROOT, '.cache', 'video');
const FRAMES = join(ROOT, '.cache', 'frames');
for (const d of [tmp, FRAMES]) {
  rmSync(d, { recursive: true, force: true });
  mkdirSync(d, { recursive: true });
}
const browser = await chromium.launch({ executablePath: CHROME });
const ctx = await browser.newContext({
  viewport: { width: 960, height: 600 },
  recordVideo: { dir: tmp, size: { width: 960, height: 600 } },
});
const page = await ctx.newPage();
await page.goto(URL);
await page.waitForFunction(() => !document.querySelector('#count').classList.contains('loading'));
await espera(800);
await foto(page, 1800);

// 1. Catálogo filtrado por sector: energía.
await baja(page, '#catalogo');
await foto(page, 1000);
await cambia(page, '#sec', 'energia');
await foto(page, 900);
await baja(page, '#count', 70);
await foto(page, 2200);

// 2. ¿Qué edición regía en una fecha pasada?
await baja(page, '#catalogo');
await escribe(page, '#q', 'NOM-016-ENER');
await cambia(page, '#rige', '2020-06-01');
await page.waitForSelector('.rige');
await foto(page, 1300);
await baja(page, '#count', 70);
await foto(page, 3600);

// 3. Consultas públicas abiertas, con el último día para comentar.
await page.fill('#q', '');
await cambia(page, '#sec', '');
await cambia(page, '#act', 'consulta');
await page.waitForSelector('.chip.open');
await baja(page, '#count', 70);
await foto(page, 3200);

// 4. Alertas por sector.
await baja(page, '#alertas', 80);
await foto(page, 3400);
await sinDesborde(page);
await ctx.close();
await browser.close();

const webm = readdirSync(tmp).find((f) => f.endsWith('.webm'));
if (webm === undefined) throw new Error('No se grabó el video');
const src = join(tmp, webm);
const mp4 = join(OUT, 'demo.mp4');
const gif = join(OUT, 'demo.gif');
mkdirSync(OUT, { recursive: true });
execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', src, '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '28', '-movflags', '+faststart', '-an', mp4]);
// GIF de 960 px y menos de 500 KB: las capturas con su duración, paleta corta y solo los cambios.
const COLORES = process.env.GIF_COLORES ?? '48';
const lista = join(FRAMES, 'lista.txt');
writeFileSync(
  lista,
  cuadros.map(([f, ms]) => `file '${f}'\nduration ${(ms / 1000).toFixed(2)}\n`).join('') + `file '${cuadros.at(-1)[0]}'\n`,
);
execFileSync('ffmpeg', [
  '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lista, '-vf',
  `split[a][b];[a]palettegen=max_colors=${COLORES}:stats_mode=diff[p];[b][p]paletteuse=dither=none:diff_mode=rectangle`,
  '-loop', '0', `${gif}.tmp.gif`,
]);
renameSync(`${gif}.tmp.gif`, gif);
console.log(`assets/demo.mp4 ${Math.round(statSync(mp4).size / 1024)} KB, assets/demo.gif ${Math.round(statSync(gif).size / 1024)} KB`);
