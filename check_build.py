#!/usr/bin/env python3
"""Sanity-checks a built dashboard before it is published. Exits non-zero if something looks wrong."""
import base64, json, re, sys, os
path = sys.argv[1] if len(sys.argv) > 1 else 'docs/index.html'
html = open(path, encoding='utf-8').read()
def block(i):
    m = re.search(r'<script id="%s" type="application/json">(.*?)</script>' % i, html, re.S)
    assert m, f'missing data block {i}'
    return json.loads(m.group(1))
problems = []
for ph in ('/*DATA*/', '/*LEADERS*/', '/*AWARDS*/'):
    if ph in html: problems.append(f'placeholder {ph} was not replaced')
shot, leaders, awards = block('shot-data'), block('leaders-data'), block('awards-data')
seasons = shot['seasons']
if len(seasons) < 3: problems.append('fewer than three seasons of shot data')
cur = seasons.get(leaders['key'])
if not cur: problems.append('current season missing from the shot data')
else:
    if cur['games'] != leaders['games']: problems.append(f"play-by-play has {cur['games']} games but box scores have {leaders['games']}")
    if cur['asof'] != leaders['asof']: problems.append('play-by-play and box scores end on different dates')
    if leaders['games'] < 1: problems.append('no games played this season yet')
page_dir = os.path.dirname(os.path.abspath(path))
for k, s in seasons.items():
    if 'd' in s:
        n = len(base64.b64decode(s['d'])) // 2
        if len(base64.b64decode(s['x'])) // 2 != n: problems.append(f'{k}: shot extras are not aligned with the shots')
    else:
        sh = s.get('shots') or {}; n = sh.get('n', 0)
        if not sh.get('url') or not n: problems.append(f'{k}: no shot arrays and no deferred shot file')
        local = os.path.join(page_dir, sh.get('url', '')) if sh.get('url', '').startswith('data/') else None
        if local and not os.path.exists(local): problems.append(f'{k}: deferred shot file {sh["url"]} is missing next to the page')
        elif local:
            try:
                part = json.load(open(local)); m = len(base64.b64decode(part['d'])) // 2
                if m != n or len(base64.b64decode(part['x'])) // 2 != m: problems.append(f'{k}: deferred shot file does not match the page ({m} vs {n} shots)')
            except Exception as e: problems.append(f'{k}: deferred shot file unreadable ({e})')
    if sum(p[2] + p[3] for p in s['pl']) != n: problems.append(f'{k}: player shot counts do not add up')
    if k != leaders['key'] and n < 150000: problems.append(f'{k}: only {n} shots, which looks incomplete')
# The league as the schedule files describe it (league_report in nba_build.py). A finished season must have as many games in the box
# scores as its schedule has finished: 1,230 in a full 30-team season, but that is read from the schedule and not assumed, so an
# expansion or a shortened season does not stop the publish. A page built before this existed has no report and is held to 1,230.
league = leaders.get('league') or {}; expected = league.get('expected') or {}; n_teams = league.get('teams', 30)
for k in leaders['hist']:
    want = expected.get(k, 1230)
    if leaders['hist'][k]['games'] != want: problems.append(f'{k}: {leaders["hist"][k]["games"]} games in the box scores, but the schedule has {want} finished')
    elif want != 1230: print(f'note: {k} has {want} regular-season games, not the usual 1,230 (a shortened season, or a league of a different size)')
for code, by in (league.get('unknown') or {}).items():
    problems.append(f"team code {code} plays {max(by.values())} regular-season games ({', '.join(sorted(by))}) but is not in DIVS in nba_build.py, so its games are being left out of every table. Add it to DIVS (a new team) or to OLD_CODES (a franchise that changed its code)")
tg = leaders.get('tgames', {})
if sorted(tg) != sorted(seasons): problems.append('team game data is missing for some seasons')
for k, t in tg.items():
    n = len(base64.b64decode(t['d'])) // 2 // t['w']
    want = leaders['games'] if k == leaders['key'] else expected.get(k, 1230)
    if n != want: problems.append(f'{k}: {n} team-game rows instead of {want}')
if not leaders.get('sched'): problems.append('no scores or schedule')
if leaders.get('sched') and any(len(r) != 15 for r in leaders['sched']): problems.append('scores table rows have the wrong shape (nba_build.py and template.html are out of step)')
if leaders.get('sched'):
    done = [r for r in leaders['sched'] if r[4] == 1]; notop = [r for r in done if not (isinstance(r[14], list) and len(r[14]) == 17)]
    if notop: problems.append(f'{len(notop)} completed games have no top player line (e.g. {notop[0][:4]})')
lc = leaders.get('lcov', {})
if sorted(lc) != sorted(seasons): problems.append('lineup data is missing for some seasons')
for k, (done, total) in lc.items():
    if k != leaders['key'] and total and done < 0.9 * total: problems.append(f'{k}: lineups rebuilt for only {done} of {total} games')
    if k == leaders['key'] and total >= 20 and done < 0.75 * total: problems.append(f'{k}: lineups rebuilt for only {done} of {total} games this season')
gb = leaders.get('gbox') or []
if len(gb) != leaders['games']: problems.append(f'box scores for {len(gb)} games instead of {leaders["games"]}')
elif any((not g[2]) or (not g[3]) or g[1] is None for g in gb): problems.append('some games have no box score or score-flow data')
if not isinstance(leaders.get('remaining'), list): problems.append('the remaining schedule is missing')
if not leaders.get('builtAt'): problems.append('the build time is missing')
for marker in ('/*DATA*/', '/*LEADERS*/', '/*AWARDS*/', '/*MASTPHOTOS*/'):
    if marker in html: problems.append(f'the build left {marker} in the page: template.html is newer than nba_build.py (update nba_build.py from the same package)')
# every inline script must at least parse: a syntax error leaves the whole page blank while the static text still shows
import shutil, subprocess, tempfile
if shutil.which('node'):
    for i, block in enumerate(re.findall(r'<script(?![^>]*type="application/json")[^>]*>(.*?)</script>', html, re.S)):
        if not block.strip(): continue
        with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f: f.write(block); path_js = f.name
        r = subprocess.run(['node', '--check', path_js], capture_output=True, text=True); os.unlink(path_js)
        if r.returncode:
            why = [l for l in r.stderr.splitlines() if 'Error' in l and 'Node.js' not in l]; problems.append(f'script block {i} does not parse: ' + (why[0] if why else r.stderr.strip().splitlines()[0])[:160])
else: print('note: node not found, so the scripts were not syntax-checked')
best = shot.get('best') or {}
if len(best) < 300: problems.append(f'the best-season map has only {len(best)} players (the Show Best Season checkboxes need it)')
else:
    known = set(seasons) | set((shot.get('archive') or {}).keys())
    stray = [k for k in {v[0] for v in best.values()} if k not in known]
    if stray: problems.append(f'best seasons point at seasons not on the page: {sorted(stray)}')
if len(shot.get('arc') or {}) < 300: problems.append('the career-arc map is missing or nearly empty')
if not (leaders.get('awardfit') or {}).get('mvp', {}).get('tau'): problems.append('awardfit (vote-share temperatures) is missing from the leaders block')
if leaders.get('injuryLogNote'): print('note:', leaders['injuryLogNote'])
# lineup coverage: from 2020-21 the play-by-play rebuilds at least 95% of games; a drop below that means the reconstruction regressed, not the data
for k, m in (shot.get('archive') or {}).items():
    if int(k) >= 2021 and m.get('lineups', 1) < 0.95: problems.append(f'archived {k}: lineups rebuilt for only {100*m["lineups"]:.0f}% of games (expected 95%+)')
gm = leaders.get('gamemodel') or {}
if not all(k in gm for k in ('K', 'PW', 'GAP', 'HCA', 'B2B', 'SIG')) or not gm.get('avail'): problems.append('gamemodel (the fitted win-chance constants) is missing or incomplete in the leaders block')
if not isinstance(leaders.get('injuries'), dict): problems.append('the injury report block is missing (should be a dict, possibly empty)')
for w in leaders.get('warnings') or []:
    if 'injury report' in w.lower() or w.lower().startswith('injury'): print('note:', w)   # trouble with the injury feed is shown on the About tab but must not block the daily publish
    else: problems.append('WARNING: ' + w)
for w in leaders.get('notes') or []: print('note:', w)   # reminders and news of the data source: shown on the page, never a reason not to publish
if leaders.get('roster') is not None and len(leaders['roster'].get('roster', [])) < 13: problems.append('the Grizzlies roster has fewer than 13 players')
sn = leaders.get('snapshots')
if not sn or not sn.get('dates'): problems.append('the award tracker (snapshots) is missing')
elif any(len(v) != len(sn['dates']) for v in sn['awards'].values()): problems.append('the award tracker has a different number of days per award')
if cur:
    if cur.get('gx') and len(base64.b64decode(cur['gx'])) // 2 != len(base64.b64decode(cur['d'])) // 2: problems.append('game tags are not aligned with the shots')
    if len(cur.get('off', {})) < n_teams: problems.append('team offense shot zones are missing')
if not leaders.get('race', {}).get('dates'): problems.append('no MVP race data')
if len(leaders.get('tcolors', {})) < n_teams: print('note: team colors are missing for some teams, so the highlighted team will use the default color there')
arch = shot.get('archive') or {}
import os
for k, m in arch.items():
    u = m.get('url', '')
    if not u.startswith('http') and not u.startswith('/'):
        f = os.path.join(os.path.dirname(os.path.abspath(path)), u)
        if not os.path.exists(f): problems.append(f'archived season {k}: file {u} is missing beside the page')
        elif os.path.getsize(f) != m.get('bytes'): problems.append(f'archived season {k}: file size differs from the manifest')
    if m.get('games', 0) < 500: problems.append(f'archived season {k}: only {m.get("games")} games')
size = len(html.encode('utf-8')) / 1e6
if size > 15: problems.append(f'page is {size:.1f} MB; the hosting limit is 16 MB')
print(f'{path}: {size:.2f} MB | seasons {sorted(seasons)} | current season {leaders["key"]}: {leaders["games"]} games through {leaders["asof"]} | {len(leaders["sched"])} schedule rows | lineups rebuilt for {sum(v[0] for v in lc.values())} of {sum(v[1] for v in lc.values())} games | archived seasons: {len(arch)}')
if problems:
    print('PROBLEMS:'); [print(' -', p) for p in problems]; sys.exit(1)
print('OK')
