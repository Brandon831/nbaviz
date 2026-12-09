# NBA Dashboard: notes for Claude Code

A single-page NBA analytics dashboard built from ESPN play-by-play and box scores (via the sportsdataverse mirror), published to
GitHub Pages from `docs/`. Read `README.md` first for the full picture; this file is the short operating manual.

## What produces what
- `nba_build.py` reads the raw parquet files in `raw/` (downloaded on demand, several hundred MB, cached) and writes `docs/index.html`
  plus `docs/data/season-<year>.json` (one per archived season: every season before the five most recent, back to `--history`) and
  `docs/data/shots-<year>.json` (the shot arrays of the four seasons before the current one).
- `template.html` is the page: HTML, CSS and several inline scripts. The build fills `/*DATA*/`, `/*LEADERS*/`, `/*AWARDS*/` and
  `/*MASTPHOTOS*/`. `awards_models.py` is the Python mirror of the page's award ladders; the two must agree.
- `static/` holds the hand-maintained inputs: `awards.json`, `votes.json` (the real award voting, one season added each summer),
  `defmodel.json`, `awardfit.json`, `gamemodel.json`, `roster.json`, `mast_photo_<TEAM>.webp`.
- `.github/workflows/update.yml` builds and deploys four times a day and on every push to `main`. It runs the four checks below on
  the page it built and publishes only if all four pass; a failed run leaves the site on the last good build.
  `check.yml` runs the same build and checks on every pull request and publishes nothing; keep the two in step.
  `backup.yml` runs `backup_raw.py` monthly: a copy of the finished seasons' source files in the `raw-data` release, which
  `fetch` in `nba_build.py` falls back to when the source cannot supply one.
- `raw/`, `docs/`, `node_modules/` and `__pycache__/` are build output and are listed in `.gitignore`.

## The commands
    pip install -r requirements.txt            # pandas, numpy, pyarrow, scipy at exact versions; refits also need scikit-learn
    npm ci                                     # once: jsdom and @napi-rs/canvas, at the versions in package-lock.json
    python nba_build.py --raw raw --out docs/index.html --history 2003
    python check_build.py docs/index.html       # data integrity, leftover markers, JS syntax, deferred shot files
    python check_models.py docs/index.html      # page JavaScript vs awards_models.py on 50 ladders (needs node)
    node smoke_test.js docs/index.html          # drives every tab in jsdom; fails on an error or a link whose data-pid/data-team is empty
    node render_test.js docs/index.html         # draws the shot chart with a real canvas; fails on NaN path commands
The first full build takes 5 to 10 minutes (the download, then every finished season once); later builds take about 2 minutes.
Two more take the same argument and print rather than fail: `theme_test.js` (the palette for several favorite teams) and
`scan_test.js` (NaN, empty cells, duplicate ids and unlabeled controls on every tab).
`node page_shots.js docs/index.html --tabs today,awards` saves screenshots of those tabs and prints the errors the page threw; its
options (phone width, dark mode, favorite team, ESPN refused, an injury report put in) are at the top of the file. It needs
Playwright, which a cloud session has.

## Rules that have bitten us
1. `nba_build.py`, `template.html` and `check_build.py` change together. A template newer than the build leaves a marker behind and
   the page goes blank; `check_build.py` now catches it, but do not commit one without the others.
2. The games-played filter (`did_not_play == False & minutes > 0`) must NOT be applied inside `lineup_data`; 0:00 players appear in
   substitution events. Coverage below 95% from 2020-21 on means the lineup rebuild regressed.
3. Standings come from the box scores (final scores); the play-by-play is truncated for many early-season games.
4. Model changes are tested by holding each season out, and `bootstrap.py` prints an ADOPT/SMALL/NOISE verdict; `--write` only adopts
   ADOPT. Refit at most once a season: `refit_defmodel.py`, `refit_awards.py`, `fit_gamemodel.py`.
5. Changing the cached season payloads (`ARCHIVE_VERSION`) or the lineup cache version changes the archived JSON files; GitHub Pages
   regenerates them, but the claude.ai artifact copy needs its assets re-uploaded (`archive_urls.json` maps them). If you only deploy
   to GitHub Pages, ignore `archive_urls.json`.
6. The page's `ARC` is the three-point radius; name new globals in the shot-chart script carefully (the career-arc data is `CAREER`).
7. `data-pid` and `data-team` make an element a link: page-wide click handlers and hover styles act on them. Do not put either on a
   container, or on a picture as bookkeeping; use another attribute name.
8. A long `data:` URI in a CSS custom property that many elements use is slow: `var()` copies it into each element's style, and a
   restyle of the Player Stats tab went from 7 ms to 200. Hand the picture to CSS as a `blob:` URL (the masthead cursor does).
9. A chart saved as an image cannot fetch anything, so a picture inside an SVG chart must be a `data:` URI (`UI.logoFetch`), not a URL.

## Style
- Typographic apostrophes and quotes in text the reader sees (\u2019 in JS strings), straight quotes in code.
- Big Shoulders Display for headlines and large numbers, Source Sans 3 for text; flat panels, 4 px radius, no gradients or shadows;
  gold (`--gold`) only for the active tab, the favorite team's rows and first place. The palette follows the favorite team (`NBA_THEME`).
- Every number shown should be reproducible from the data blocks; when a figure is quoted in prose, keep the prose dynamic or update it.
- Logos and player photos are ESPN's, fetched by the reader's browser and not stored in the repository. The helpers are in
  `template.html`: `UI.logo(team, px, opt)`, `UI.photo(pid, h, cls)`, `UI.band(el, pid, team, h)` for a band in a team's colors,
  `UI.watermark(team)` for the pale logo behind one. Each falls back when ESPN does not answer (color bar, lettered mark, no
  photo), so a new placement has to leave the page whole without its picture.
- A past season shows a franchise as it was then (Seattle, New Jersey, the Hornets, the Bobcats): `ERAS` in `nba_build.py` is the
  table, `UI.era(team, season)` reads it, and those helpers take the season (`UI.logo` in its options, the others as their last
  argument). A view with a season menu passes its season; a view of the current season passes none. Two eras can share a code
  (the Bobcats and today's Hornets are both CHA), so compare eras, not codes. The favorite-team menu lists today's teams only
  (`LIB.teamList`).

## Working in a Claude Code cloud session (claude.ai/code)
- `scripts/install_pkgs.sh` runs at session start and installs the Python and Node dependencies; `raw/` starts empty, so the first
  build in a session downloads the source files from the sportsdataverse GitHub releases (a few minutes; 5 to 10 with
  `--history 2003`, which also rebuilds every finished season). Run long builds in the background and poll, or set
  `BASH_DEFAULT_TIMEOUT_MS` on the environment.
- For page work (template.html only), build without `--history 2003`: it embeds the five recent seasons in about 2 minutes and
  `check_build.py`, `smoke_test.js` and `render_test.js` all work on it. Use the full build when `nba_build.py` changes.
- The VM has Chrome for Testing at `$CHROME_PATH`. For layout work, take screenshots of the built page with headless Chrome
  (`google-chrome --headless=new --screenshot=... --window-size=1280,900 <url>`) and look at them with the Read tool before
  declaring a visual change done. Playwright with its own Chromium is also installed (`require('playwright')`), for anything that
  needs a click, a phone width or dark mode. Serve `docs/` over http (`python -m http.server` inside it): from `file://` the page
  cannot fetch its season files. A tab opens by its hash: `#today`, `#teams`, `#shots`, `#leaders`, `#awards`, `#players`,
  `#teamstats`, `#outlook`, `#hub`, `#about`. The favorite team is `localStorage['nba-fav']` (a team code such as `GS`), read once
  when the page loads.
- `site.api.espn.com` is not on the environment's default allowlist, so a cloud build says the injury report could not be read.
  That is expected; the GitHub Actions build fetches it. Do not try to work around it. The repository keeps each day's report in
  `logs/injuries/`; README ("Who is out, on Today") says how to put one into a copy of the built page to see what depends on it.
- Team logos and player photos are fetched by the browser from `a.espncdn.com`. Unless the session's environment allows that host
  (the `nbaviz` environment does), screenshots show color bars, lettered scatter marks and no photos; that is the intended
  fallback, not a bug.
- Push a branch and open a pull request; merging to `main` triggers the deploy workflow.

## Once a season
The season in progress is found from the data: `CURRENT` in `nba_build.py` is only the earliest it can be, and the build moves on
to the next season the morning after its opening night (`current_season`; `--current` overrides). Nothing in the workflow changes.
Still by hand when a season has ended: its awards with `add_awards.py`, its award voting into `static/votes.json` with
`add_votes.py`, the roster, and a refit of the models at most once. "Rolling over to a new season" in `README.md` has the detail.

## Before committing
Run the build and all four checks. If a check fails, fix the cause rather than the check. Keep `README.md` current when behavior changes.
For a change to what the page shows, have the `verifier` agent (`.claude/agents/verifier.md`) check it as well: it builds, runs the
checks, looks at screenshots and reports, and changes nothing. Tell it which tabs the change touches and what to look for.
