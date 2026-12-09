// Screenshots of a built page, for a person or the verifier agent to look at, with a count of what went wrong while it loaded.
// It serves the page's folder over http itself (from file:// the page cannot fetch its season files), opens each tab asked for,
// scrolls it so pictures that load on sight are in, and saves the tab in slices.
//
//   node page_shots.js docs/index.html [--tabs today,awards] [--out DIR] [--width 1280] [--dark] [--team GS]
//                                      [--block-espn] [--injuries latest|FILE] [--slices 2] [--scale 1] [--element SELECTOR]
//
// The options combine (a phone in dark mode with ESPN refused is --width 390 --dark --block-espn). One run is one width and one mode.
// Every tab times every slice is a lot of pictures: name the tabs, and use --slices 1 when the top of each is enough.
//
//   --tabs        tab names as the page has them (today, teams, shots, leaders, awards, players, stats, outlook, hub, about); all if left out
//   --width       1280 for a desk, 390 for a phone
//   --dark        the page in dark mode
//   --team        the favorite team's code, as the page keeps it in localStorage['nba-fav']
//   --block-espn  refuse every request to ESPN's image server, to see the page without logos and photos
//   --injuries    put a logged injury report (logs/injuries/<day>.json, or "latest") into the page as it is served, for the parts of
//                 Today that depend on one; the file on disk is not changed
//   --slices      how many 1500 px slices of each tab to save, from the top
//   --scale       2 for a picture twice as sharp, when a detail has to be judged
//   --element     save a close-up of the first thing on each tab that matches this CSS selector (for example .tytop), in place of the
//                 slices: a 1500 px slice is too coarse to judge something 90 px tall
//   --help        print this
//
// Needs Playwright and a Chromium: both are preinstalled in a Claude Code cloud session and deliberately not in package.json (a second
// copy would not find the session's browser). Elsewhere: npm install --no-save playwright, then npx playwright install chromium.
// Exits 1 if the page threw an error or the document is wider than the window on any tab, 2 if it could not run.
const fs = require('fs'), path = require('path'), http = require('http'), os = require('os');

const argv = process.argv.slice(2), opt = { tabs: null, out: path.join(os.tmpdir(), 'page_shots'), width: 1280, slices: 2, scale: 1 };
let pageFile = null;
if (argv.indexOf('--help') >= 0 || argv.indexOf('-h') >= 0) {   // the comment at the top of this file is the help
  const lines = fs.readFileSync(__filename, 'utf8').split('\n'), end = lines.findIndex(l => l.slice(0, 2) !== '//');
  console.log(lines.slice(0, end).map(l => l.replace(/^\/\/ ?/, '')).join('\n')); process.exit(0);
}
for (let i = 0; i < argv.length; i++) {
  const a = argv[i];
  if (a === '--dark') opt.dark = true;
  else if (a === '--block-espn') opt.blockEspn = true;
  else if (a.slice(0, 2) === '--') { const k = a.slice(2); if (i + 1 >= argv.length) fail('missing value for ' + a); opt[k] = argv[++i]; }
  else pageFile = a;
}
function fail(msg) { console.error('page_shots: ' + msg); process.exit(2); }
if (!pageFile || !fs.existsSync(pageFile)) fail('give the built page, e.g. node page_shots.js docs/index.html');
opt.width = +opt.width; opt.slices = +opt.slices; opt.scale = +opt.scale;
if (!(opt.width >= 200) || !(opt.slices >= 1) || !(opt.scale >= 1)) fail('--width, --slices and --scale take numbers');

let playwright;
try { playwright = require('playwright'); } catch (e) { fail('Playwright is not installed here (it is preinstalled in a Claude Code cloud session; see the top of this file)'); }

const root = path.dirname(path.resolve(pageFile)), pageName = path.basename(pageFile);

// the injury report to serve inside the page, if one was asked for
let injuries = null;
if (opt.injuries) {
  let f = opt.injuries;
  if (f === 'latest') {
    const dir = path.join(__dirname, 'logs', 'injuries'), days = fs.existsSync(dir) ? fs.readdirSync(dir).filter(n => /^\d{4}-\d{2}-\d{2}\.json$/.test(n)).sort() : [];
    if (!days.length) fail('no logged injury report in logs/injuries/');
    f = path.join(dir, days[days.length - 1]);
  }
  if (!fs.existsSync(f)) fail('no such injury report: ' + f);
  injuries = { file: f, report: JSON.parse(fs.readFileSync(f, 'utf8')).report };
  if (!injuries.report) fail(f + ' has no "report" object');
}

const TYPES = { '.html': 'text/html; charset=utf-8', '.json': 'application/json', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.webp': 'image/webp', '.svg': 'image/svg+xml' };
const notes = [];
const server = http.createServer((req, res) => {
  const rel = decodeURIComponent(req.url.split('?')[0]).replace(/^\/+/, '') || pageName, file = path.join(root, rel);
  if (file !== root && file.indexOf(root + path.sep) !== 0) { res.writeHead(403); return res.end(); }   // nothing outside the page's folder
  fs.readFile(file, (err, buf) => {
    if (err) { res.writeHead(404); return res.end('not found'); }
    if (injuries && rel === pageName) {
      const html = buf.toString('utf8'), empty = '"injuries":{}', n = html.split(empty).length - 1;
      if (n === 1) buf = Buffer.from(html.replace(empty, () => '"injuries":' + JSON.stringify(injuries.report)), 'utf8');
      else if (!notes.length) notes.push(n ? 'the page has more than one empty injury report; none was replaced' : 'the page already carries an injury report; --injuries left it as it is');
    }
    res.writeHead(200, { 'Content-Type': TYPES[path.extname(file).toLowerCase()] || 'application/octet-stream', 'Cache-Control': 'no-store' });
    res.end(buf);
  });
});

(async () => {
  await new Promise(done => server.listen(0, '127.0.0.1', done));
  const base = 'http://127.0.0.1:' + server.address().port + '/';
  fs.mkdirSync(opt.out, { recursive: true });
  const browser = await playwright.chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: opt.width, height: 900 }, deviceScaleFactor: opt.scale, colorScheme: opt.dark ? 'dark' : 'light' });
  if (opt.team) await ctx.addInitScript(t => { try { localStorage.setItem('nba-fav', t); } catch (e) {} }, String(opt.team).toUpperCase());
  const page = await ctx.newPage();
  const thrown = [], consoleErrors = [], failed = [], espn = { asked: 0, ok: 0, failed: 0 };
  const isEspn = u => /(^|\.)espncdn\.com\//.test(u.replace(/^https?:\/\//, ''));
  page.on('pageerror', e => thrown.push(String(e && e.message || e).split('\n')[0]));
  page.on('console', m => { if (m.type() === 'error' && !isEspn((m.location() || {}).url || '')) consoleErrors.push(m.text().split('\n')[0].slice(0, 200)); });   // a picture ESPN did not send is counted below, not here
  page.on('request', r => { if (isEspn(r.url())) espn.asked++; });
  page.on('response', r => { const u = r.url(); if (isEspn(u)) { if (r.status() < 400) espn.ok++; else espn.failed++; } else if (r.status() >= 400) failed.push(r.status() + ' ' + u.replace(base, '')); });
  page.on('requestfailed', r => { const u = r.url(); if (isEspn(u)) espn.failed++; else failed.push('failed ' + u.replace(base, '').slice(0, 120)); });
  if (opt.blockEspn) await page.route(u => isEspn(u.toString()), r => r.abort());

  await page.goto(base + pageName, { waitUntil: 'load' });
  await page.waitForTimeout(1500);
  const all = await page.evaluate(() => Array.prototype.map.call(document.querySelectorAll('.tabs button[data-view]'), b => b.getAttribute('data-view')));
  if (!all.length) { await browser.close(); server.close(); fail('this does not look like the dashboard: it has no tabs'); }
  const want = opt.tabs ? String(opt.tabs).split(',').map(s => s.trim()).filter(Boolean) : all, unknown = want.filter(t => all.indexOf(t) < 0);
  if (unknown.length) { await browser.close(); server.close(); fail('no tab named ' + unknown.join(', ') + '; the page has ' + all.join(', ')); }
  const fav = await page.evaluate(() => window.NBA_FAV || null);
  const tag = opt.width + (opt.dark ? '-dark' : '') + (opt.blockEspn ? '-noespn' : '');
  const rows = [];

  for (const tab of want) {
    await page.click('#tab-' + tab);
    await page.waitForTimeout(1200);
    // walk down the tab so pictures that load when they come into view do, then come back up
    let height = await page.evaluate(() => document.documentElement.scrollHeight);
    for (let y = 0; y < Math.min(height, 40000); y += 700) { await page.evaluate(v => window.scrollTo(0, v), y); await page.waitForTimeout(120); }   // the whole tab, so the counts below cover all of it
    await page.evaluate(() => window.scrollTo(0, 0));
    await page.waitForLoadState('networkidle', { timeout: 5000 }).catch(() => {});
    await page.waitForTimeout(300);
    const m = await page.evaluate(() => {
      const de = document.documentElement, seen = n => n.offsetParent !== null, arr = sel => Array.prototype.filter.call(document.querySelectorAll(sel), seen);
      const logos = arr('img.tlogo'), photos = arr('img.pshot'), loaded = i => i.complete && i.naturalWidth > 0;
      return { height: de.scrollHeight, over: de.scrollWidth - de.clientWidth, logos: logos.length, logosIn: logos.filter(loaded).length, photos: photos.length, photosIn: photos.filter(loaded).length, bars: arr('.scbar').length };
    });
    height = m.height;
    const files = [];
    if (opt.element) {
      const el = page.locator(String(opt.element)).first(), f = path.join(opt.out, tab + '-' + tag + '-element.png');
      if (await el.count() && await el.isVisible()) { await el.scrollIntoViewIfNeeded(); await page.waitForTimeout(250); await el.screenshot({ path: f }); files.push(f); }
      else files.push('(nothing visible on this tab matches ' + opt.element + ')');
    }
    for (let i = 0; !opt.element && i < opt.slices && i * 1500 < height; i++) {
      const f = path.join(opt.out, tab + '-' + tag + '-' + (i + 1) + '.png');
      await page.screenshot({ path: f, fullPage: true, clip: { x: 0, y: i * 1500, width: opt.width, height: Math.min(1500, height - i * 1500) } });
      files.push(f);
    }
    rows.push({ tab, height, widerThanWindowBy: Math.max(0, m.over), logos: m.logosIn + ' of ' + m.logos + ' in', photos: m.photosIn + ' of ' + m.photos + ' in', colorBars: m.bars, shots: files });
  }
  await browser.close(); server.close();

  const wide = rows.filter(r => r.widerThanWindowBy > 0);
  const summary = { page: pageFile, width: opt.width, mode: opt.dark ? 'dark' : 'light', favoriteTeam: fav, espnBlocked: !!opt.blockEspn, injuryReport: injuries ? path.relative(process.cwd(), injuries.file) : null,
    tabs: rows, errorsThrown: thrown, consoleErrors, failedRequests: failed, espn, notes };
  fs.writeFileSync(path.join(opt.out, 'summary-' + tag + '.json'), JSON.stringify(summary, null, 1));
  console.log('page ' + pageFile + ' | ' + opt.width + ' px, ' + summary.mode + ' | favorite ' + fav + (opt.blockEspn ? ' | ESPN blocked' : '') + (injuries ? ' | injury report ' + summary.injuryReport : ''));
  rows.forEach(r => console.log('  ' + r.tab.padEnd(8) + String(r.height).padStart(6) + ' px tall' + (r.widerThanWindowBy ? ' | WIDER THAN THE WINDOW by ' + r.widerThanWindowBy + ' px' : '') + ' | logos ' + r.logos + ' | photos ' + r.photos + ' | color bars ' + r.colorBars + '\n' + r.shots.map(f => '      ' + f).join('\n')));
  console.log('errors thrown by the page: ' + thrown.length + (thrown.length ? '\n' + thrown.slice(0, 8).map(e => '  - ' + e).join('\n') : ''));
  console.log('errors on the console: ' + consoleErrors.length + (consoleErrors.length ? '\n' + consoleErrors.slice(0, 8).map(e => '  - ' + e).join('\n') : ''));
  console.log('requests to the page\'s own files that failed: ' + failed.length + (failed.length ? '\n' + failed.slice(0, 8).map(e => '  - ' + e).join('\n') : ''));
  console.log('requests to ESPN: ' + espn.asked + ' asked, ' + espn.ok + ' answered, ' + espn.failed + ' failed or refused');
  notes.forEach(n => console.log('note: ' + n));
  process.exit(thrown.length || wide.length ? 1 : 0);
})().catch(e => { console.error('page_shots: ' + (e && e.stack || e)); try { server.close(); } catch (x) {} process.exit(2); });
