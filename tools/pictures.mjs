// Takes every screenshot on the site by playing the real tool. Needs Playwright and Chrome. usage: node tools/pictures.mjs [address]
import { createRequire } from 'node:module'; import { writeFileSync } from 'node:fs';
const { chromium } = createRequire(process.env.PLAYWRIGHT || '/opt/node-tools/node_modules/')('playwright'), U = process.argv[2] || 'http://localhost:8123/', b = await chromium.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const conv = await b.newPage(), parts = {};
const webp = async (png, file) => { const s = await conv.evaluate(async d => { const i = new Image(); i.src = 'data:image/png;base64,' + d; await i.decode(); const c = document.createElement('canvas'); c.width = i.width; c.height = i.height; c.getContext('2d').drawImage(i, 0, 0); return c.toDataURL('image/webp', .8).split(',')[1]; }, png.toString('base64')); writeFileSync(`public/shots/${file}.webp`, Buffer.from(s, 'base64')); };
const take = async (kind, o) => {
  const phone = kind === 'p', c = await b.newContext(o), p = await c.newPage(), snap = async n => webp(await p.screenshot(), `${n}-${kind}`), wait = ms => p.waitForTimeout(ms), tap = s => p.locator(s).first().click();
  await p.addInitScript(() => localStorage.setItem('tmh-called', 'joan')); await p.goto(U + 'play.html'); await wait(3500);
  // 1: the plug on its way to a face
  const pl = await p.locator('#plug').boundingBox(), t = await p.locator('.tile').nth(phone ? 16 : 14).boundingBox(); await p.mouse.move(pl.x + pl.width / 2, pl.y + pl.height / 2); await p.mouse.down(); await p.mouse.move(t.x + t.width * .6, t.y + (phone ? 90 : 60), { steps: 20 }); await wait(700); await snap('board'); await p.mouse.move(phone ? 160 : 1300, phone ? 822 : 60, { steps: 10 }); await p.mouse.up(); await wait(500);
  await p.goto('about:blank'); await p.goto(U + 'play.html#1793'); await wait(3500); await snap('years');
  // 2: a typed question, answered
  await p.goto('about:blank'); await p.goto(U + 'play.html#darwin'); await wait(2500); await p.locator('.ask input').fill('Do you ever hate everybody?'); await tap('.ask button'); await p.waitForFunction(() => document.querySelectorAll('.say span.up').length > 6, null, { timeout: 60000 }); await wait(4200); await p.evaluate(() => document.activeElement.blur()); await snap('ask');
  // 3: the hands the words passed through
  await p.goto('about:blank'); await p.goto(U + 'play.html#joan'); await wait(2500); await p.locator('.chips button', { hasText: 'Naked angels' }).click(); await wait(4600); await p.evaluate(() => { document.activeElement.blur(); document.querySelector('.chips').scrollLeft = 0; }); await wait(300); await snap('hands');
  parts[kind] = await p.evaluate(() => ['#call .face', '.knots button:nth-child(2)', '.stamp b', '.say p', '.chips', '#life .grip'].map((s, i) => { const r = document.querySelector(s).getBoundingClientRect(), at = [[.5, .3], [.5, .5], [0, .5], [.5, .5], [0, .5], [.5, .5]][i]; return [+((r.x + r.width * at[0]) / innerWidth * 100).toFixed(1), +((r.y + r.height * at[1]) / innerHeight * 100).toFixed(1)]; }));
  // silence
  await p.locator('.ask input').fill('Do you watch television?'); await tap('.ask button'); await wait(5000); await p.evaluate(() => document.activeElement.blur()); await snap('silence');
  await p.goto('about:blank'); await p.goto(U + 'play.html#birds'); await wait(3000); await p.locator('.words').evaluate(e => scrollTo(0, e.getBoundingClientRect().top + scrollY - 20)); await p.locator('.words button', { hasText: 'dream' }).click(); await wait(4200); await snap('birds');
  await p.goto('about:blank'); await p.goto(U + 'play.html#fakes'); await wait(3000); await p.locator('#fakes').evaluate(e => scrollTo(0, e.getBoundingClientRect().top + scrollY)); await p.locator('.judge button').nth(1).click(); await wait(600); await p.locator('.next').click(); await p.locator('.judge button').first().click(); await p.locator(phone ? '.lamps' : '#fakes').evaluate(e => scrollTo(0, e.getBoundingClientRect().top + scrollY)); await wait(2600); await snap('fakes'); await c.close();
};
await Promise.all([take('l', { viewport: { width: 1440, height: 900 } }), take('p', { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, hasTouch: true, isMobile: true })]);
writeFileSync('src/app/parts.json', JSON.stringify(parts)); await b.close();
