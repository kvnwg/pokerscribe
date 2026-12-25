// Presses "Next" through recorded hands in a real browser and checks that the bot's move is never on the page before the press.
//   node tools/watch/test_page.js FOLDER [HOW_MANY_HANDS] [PICTURES_FOLDER]      FOLDER: index.html beside hands.json
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const [dir, many = '200', shots] = process.argv.slice(2);
const kinds = { html: 'text/html', json: 'application/json' };
const server = http.createServer((q, a) => {
  const f = path.join(dir, q.url === '/' ? 'index.html' : path.basename(q.url));
  if (!fs.existsSync(f)) return a.writeHead(404).end();
  a.writeHead(200, { 'content-type': kinds[f.split('.').pop()] }).end(fs.readFileSync(f));
});
const want = (ok, what) => { if (!ok) throw Error(what); };
const hands = JSON.parse(fs.readFileSync(path.join(dir, 'hands.json')));

(async () => {
  await new Promise(r => server.listen(0, r));
  const browser = await chromium.launch(), url = `http://127.0.0.1:${server.address().port}/`;
  const walk = async (size, scheme, name) => {
    const page = await browser.newPage({ viewport: size, colorScheme: scheme }), errors = [];
    page.on('pageerror', e => errors.push(e.message));
    await page.goto(url);
    await page.waitForFunction(() => document.querySelector('#list button'));
    const wide = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
    want(wide <= 0, `${name}: ${wide} pixels too wide`);
    // Every state the page ever shows is looked at, not only those at a stop.
    await page.evaluate(() => {
      window.presses = 0; window.worst = 0; window.bars = 0;
      const mine = () => [...document.querySelectorAll('#log li')].filter(x => x.textContent.startsWith('My bot')).length;
      new MutationObserver(() => { window.worst = Math.max(window.worst, mine() - window.presses); if (document.querySelector('.odds .did1')) window.bars = Math.max(window.bars, mine()); })
        .observe(document.body, { childList: true, subtree: true, characterData: true });
      document.getElementById('fast').value = '1'; document.getElementById('fast').click();
    });
    // At the fastest speed a hand's stops come within a blink, so the test asks what was seen in between.
    await page.evaluate(() => { const later = window.setTimeout; window.setTimeout = (f) => later(f, 1); });
    let decisions = 0, score = 0;
    const stop = () => page.waitForFunction(() => !document.getElementById('next').disabled);
    for (const h of hands.slice(0, +many)) {
      const mine = h.moves.filter(m => m[0] === 0);
      for (const [k, m] of mine.entries()) {
        await stop();
        const s = await page.evaluate(() => ({
          say: document.getElementById('say').textContent, odds: document.getElementById('odds').textContent, did: document.querySelector('.s0 .did').textContent, button: document.getElementById('next').textContent,
          log: [...document.querySelectorAll('#log li')].map(x => x.textContent), cell: document.querySelector('#list [aria-current] small').textContent,
          bars: document.querySelectorAll('.odds').length, hidden: document.querySelectorAll('.back').length, turn: !!document.querySelector('.s0.turn'), where: document.getElementById('where').textContent, worst: window.worst,
        }));
        want(s.where.startsWith(`Hand ${h.n} of`), `${s.where} instead of ${h.n}`);
        want(s.say.includes('What would you do') && (k ? s.odds.startsWith('Its last move: ') : s.odds === '') && !s.bars && s.turn && s.button === 'Next: show its move', `hand ${h.n}: the stop ${JSON.stringify(s)}`);
        want(s.log.filter(x => x.startsWith('My bot')).length === k && s.worst <= 0, `hand ${h.n}: the move was shown too early`);
        want(s.cell === '' && s.hidden === 2 * (5 - [...new Set(h.moves.slice(0, h.moves.indexOf(m)).filter(x => x[2] === 'f').map(x => x[0]))].length), `hand ${h.n}: the others' cards`);
        await page.evaluate(() => { window.presses++; });
        await page.keyboard.press(['Space', 'ArrowRight'][k % 2]);
        want(await page.evaluate(() => window.bars) === k + 1, `hand ${h.n}: no chances after the press`);
        decisions++;
      }
      await stop();
      score += h.net[0];
      const e = await page.evaluate(() => ({ left: [...document.querySelectorAll('.plate i')].map(x => +x.textContent), score: document.getElementById('score').textContent, worst: window.worst, button: document.getElementById('next').textContent, say: document.getElementById('say').textContent }));
      want(e.left.every((x, p) => Math.abs(x * 100 - 10000 - h.net[p]) < 0.6), `hand ${h.n}: chips ${e.left} against ${h.net}`);
      want(Math.abs(+e.score.replace('−', '-') * 100 - score) < 0.6, `hand ${h.n}: the score ${e.score}, not ${score / 100}`);
      want(e.worst <= 0 && !e.button.includes('move'), `hand ${h.n}: the end`);
      await page.evaluate(() => { window.presses = window.bars = 0; document.getElementById('next').click(); });
      await page.evaluate(() => { window.worst = 0; });
    }
    want(!errors.length, errors.join());
    console.log(`${name}: ${Math.min(many, hands.length)} hands, ${decisions} decisions, never shown early`);
    await page.close();
  };
  const pictures = async (size, scheme, name) => {
    const page = await browser.newPage({ viewport: size, colorScheme: scheme });
    await page.goto(url); await page.waitForFunction(() => document.querySelector('#list button'));
    // The first hand with at least three decisions and a showdown shows the most.
    const h = hands.find(x => x.showdown && x.moves.filter(m => m[0] === 0).length >= 3) || hands[0];
    await page.click(`#list button:nth-child(${h.n})`);
    const stop = async () => { await page.evaluate(() => { const b = document.getElementById('hurry'); if (!b.hidden) b.click(); }); };
    const n = h.moves.filter(m => m[0] === 0).length;
    for (let k = 0; k < n; k++) { await stop(); if (k === n - 1) await page.screenshot({ path: `${shots}/${name}-turn.png` }); await page.keyboard.press('Space'); if (k === n - 1) await page.screenshot({ path: `${shots}/${name}-move.png` }); }
    await stop(); await page.screenshot({ path: `${shots}/${name}-end.png` });
    await page.screenshot({ path: `${shots}/${name}-page.png`, fullPage: true });
    await page.close();
  };
  try {
    const phone = { width: 375, height: 740 }, computer = { width: 1280, height: 800 }, pane = { width: 720, height: 860 };
    if (shots) await Promise.all([pictures(phone, 'light', 'phone'), pictures(phone, 'dark', 'phone-dark'), pictures(computer, 'dark', 'computer'), pictures(pane, 'light', 'pane')]);
    await Promise.all([walk(phone, 'light', 'phone'), walk(computer, 'dark', 'computer')]);
  } catch (e) { console.error('WRONG:', e.message); process.exitCode = 1; }
  await browser.close(); server.close();
})();
