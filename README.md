# NBA dashboard

One script rebuilds the whole dashboard from public data and writes it as a single self-contained web page.
The page has nine tabs, in this order:

- **League Scoreboard.** A day-by-day scores browser and the standings. Click any finished game for its box score, a
  score-margin chart and both teams' shot maps; back-to-backs are tagged.
- **Shot Charts.** Every shot since 2022-23 by zone, with filters (shot type, catch-and-shoot style or off the dribble, home or away, last games), a
  points-per-shot color mode, shot selection versus shot making, side-by-side comparison, and
  shot-profile twins.
- **League Leaders.** Fourteen top-10 leaderboards and the Grizzlies roster.
- **Awards Watch.** Top-5 candidates for MVP, Defensive Player, Rookie of the Year, Sixth Man, Most
  Improved and Clutch Player, plus projected All-NBA, All-Defensive and All-Rookie teams, and a day-by-day tracker
  of each race this season (the ladders are recomputed after every game date, so you can see who drops in and out).
- **Player Stats.** About 40 player statistics (per game, per 36, shooting, usage and other rates, Game Score, and
  on/off ratings) plotted against each other for every player in a season, with filters, presets, a Random
  button, highlighting and a sortable table.
- **Team Stats.** All 30 teams plotted on any two of 42 team statistics (offensive against defensive rating,
  last-10 net rating against season net rating, and so on) over the whole season, the latest games, or home
  and road games, with preset charts, a Random button and a sortable table. The highlighted team is drawn
  in its own colors, which come from ESPN's data. Below the table, the most-used five-man lineups or two-man
  duos for any team (a switch picks which); at the bottom, a defense shot chart shows where opponents shoot against any team and how well.
- **Projections.** Projected wins and playoff odds for all 30 teams from simulating the rest of the season, how hard
  each team's remaining schedule is (including back-to-backs left), and a live backtest of the projection model.
- **The Grindhouse** (named after the favorite team's arena: The Garden for Boston, The Blender for New Orleans, and so on;
  the nicknames are a map near the top of the hub script in `template.html`). Home base for the favorite team, Memphis unless
  you pick another one on this tab; the choice is kept in the browser. The favorite team is highlighted in every table, gets the roster card on League Leaders, and opens here by default.
  It shows only the favorite team: standing, next game with win chance, a matchup preview (where it shoots
  against how the opponent defends each zone), results, rotation with on/off, lineups, and the season trend.
- **About.** How fresh the data is, what is here, how well the award models reproduce past seasons, and the limits.

**Older seasons.** With `--history 2003` the build also writes one data file per season back to 2002-03 into a
`data/` folder beside the page (about 1 to 1.6 MB each, 25 MB in all). The page embeds the last five seasons and
lists the older ones in the season menus of the Shot charts, Team stats (including lineups and the defense chart)
and Player Stats tabs; picking one fetches its file, so the page itself stays small. The Awards Watch, League Scoreboard, Projections and
Grindhouse tabs cover the last five seasons only. Each archived season's menu entry shows its download size, and a
note under the menu says where ESPN's old data is thin: substitution records are too thin to rebuild lineups before
2017-18 (from 2017-18 to 2019-20 about 85% of games can be rebuilt, after inferring the few substitutions ESPN logged with a missing name from the box score; 99% from 2020-21) (about 65% of games from then, 99% from 2020-21), and shot descriptions before 2012-13 use only a few
types, so the shot-type filters are coarse there. Old franchises appear under today's codes (Seattle as OKC, New
Jersey as BKN; Charlotte has no games before 2004-05). The daily workflow passes `--history 2003`; finished
seasons are computed once and cached in `raw/season<year>.json`, so later runs only rebuild the season in progress.

**Armando "NBA" Venegas** is a synthetic player in every season, archived ones included: the average of every player with data that season (box-score
totals averaged across players, and a systematic sample of the league's shots sized to the average player's attempts). He can be
searched, charted and compared like anyone, and is rebuilt with every update, but he is left out of league baselines, leaderboards,
award ladders and team figures. He does get a best season and a career arc: his arc is the league's trend (the average player's
Game Score per game rose from about 7.1 in 2002-03 to 8.7 by 2022-23). Any column heading in a table can be clicked to sort by it.

Most charts and tables have **Save chart as image** and **Download table (CSV)** buttons. On your own site (not
on the Claude-hosted page) there are also **Copy link** buttons that save the current view in the address.

Data comes from ESPN play-by-play and box scores, republished by
[sportsdataverse](https://github.com/sportsdataverse/sportsdataverse-data/releases). Nothing needs an account or API key.

## Run it on your computer

The first run downloads about 500 MB of source files (all seasons since 2002-03) and takes several minutes;
later runs reuse them.

```
pip install -r requirements.txt
python nba_build.py --raw raw --out docs/index.html
```

The first run downloads about 90 MB of source files into `raw/` (the five most recent seasons) and takes
roughly half a minute. Later runs only re-download the season in progress. Open `docs/index.html` in a browser.

`python check_build.py docs/index.html` runs the same sanity checks the automation uses.

## Update it automatically every day (GitHub Pages)

This publishes the dashboard as its own website at a `github.io` address and rebuilds it every morning.
It does not update any page you have hosted elsewhere; those only change when you replace them.

**Before you start.** You need a free GitHub account. On a free account GitHub Pages works only for
public repositories, so the repository and the site will both be public. That is fine here: they contain only
code and public data.

1. **Create the repository and upload the files.** Unzip this folder and create a new public repository.
   Upload **every file** in the `nba-dashboard` folder, keeping the folder structure, to the top level of the
   repository, so that `nba_build.py` and `.github/workflows/update.yml` sit at the root, not inside a subfolder.
   Seven files are required: `nba_build.py`, `check_build.py`, `template.html`, `requirements.txt`,
   `static/awards.json`, `static/roster.json` and `.github/workflows/update.yml`. The other two,
   `README.md` and `static/defmodel.json`, are optional. Do not create `raw/` or `docs/`; the script makes them.
   - `.github` is a hidden folder and is easy to miss. On a Mac press Cmd+Shift+. in Finder to show hidden
     files; on Windows choose View > Show > Hidden items. Or skip the problem: in GitHub choose Add file >
     Create new file, type `.github/workflows/update.yml` as the file name, and paste in the contents of that
     file.
2. **Turn on Pages.** In the repository open **Settings > Pages** and set **Source** to **GitHub Actions**.
3. **Run it once.** Open the **Actions** tab, choose **Update NBA dashboard**, and click **Run workflow**
   (if GitHub asks you to enable workflows first, do that). The first run downloads about 90 MB and takes a
   few minutes; later runs are faster because finished seasons are cached.
4. **Open the site.** When both jobs show a green check, the address is on **Settings > Pages**, and it
   looks like `https://<your-name>.github.io/<repository>/`.

No passwords, tokens or secrets are needed.

After that it rebuilds itself every morning at 11:30 UTC (about 7:30 Eastern). GitHub sometimes starts
scheduled jobs a little late. To change the time, edit the `cron` line in `.github/workflows/update.yml`.
The checker runs before publishing, so a bad download never replaces a good page. If a run fails, the previous
version stays up; open the run in the Actions tab and click the red step to see why.

**One GitHub rule to know about.** In a public repository, GitHub switches off scheduled jobs after 60 days
with no activity in the repository, and this job does not commit anything itself. If the daily updates stop,
open the Actions tab and click **Enable workflow**. Any small edit to the repository, such as updating
`static/roster.json`, also counts as activity.

The data source updates on its own schedule, usually overnight or in the morning. If a game is not in the page
yet, it is not in the source yet. Running the workflow again later in the day picks it up.

## What updates itself, and what you maintain by hand

Everything about the current season updates itself: shots, box scores, standings, team statistics, clutch
statistics, the MVP race, scores and schedule, every leaderboard and every award ladder. The NBA Cup final
is found automatically from the schedule.

A few things are files you edit yourself:

| File | What it holds | When to change it |
|---|---|---|
| `static/awards.json` | Real award winners and teams for every finished season since 2002-03 (add a season with `python add_awards.py 2027 winners.json`; from July the About tab reminds you when the latest season is missing), as `[espn_player_id, "type"]` pairs under each season's end year. Types: `mvp`, `fmvp`, `dpoy`, `roy`, `smoy`, `mip`, `clutch`, `an1`-`an3`, `ad1`-`ad2`, `ar1`-`ar2`. | After a season's awards are announced. Add a new year key (`"2027": [...]`). These drive the gold badges and the finished-season tests in the explanations. |
| `static/roster.json` | The Grizzlies roster, coach and an "as of" date. Player IDs are filled in from the box scores when missing. | After roster moves. The page shows the "as of" date. |
| `static/defmodel.json` | The defensive model's weights: the ballot model fitted on All-Defensive vote shares (`static/votes.json`), plus the box-score-only and defense-index fits on the real teams. The build reads it for the scorecard and the season tracker; the page's copy is the `DEFM` line in `template.html`, and `check_models.py` fails if the two differ. | Only if you refit the model (`python refit_defmodel.py --write`), and then update the `DEFM` line too. |
| `static/votes.json` | Every award's voting points for every vote-getter, from Basketball-Reference's awards pages (`python add_votes.py 2027 awards_2027.html`). The ballot model, the MVP and Sixth Man weights and the vote-share temperatures are fitted on these. | After a season's voting is published, if you want to refit. |
| `static/awardfit.json` | The fitted team-record weights and vote-share temperatures (`python refit_awards.py --write`). The build embeds it; the page and `awards_models.py` read it from the leaders block. | Only when you refit. |
| `static/gamemodel.json` | The fitted win-chance constants and availability coefficients (`python fit_gamemodel.py --write`). The build embeds it; the page reads it as `L.gamemodel`. | Only when you refit, perhaps once a season. |

## Rolling over to a new season

Nothing has to be done: the build finds the season in progress from the data. `CURRENT` in `nba_build.py` is only the earliest it
can be and never needs editing. From September of the year a season ends, every build asks the source for the next season's three
files and moves on to it once each holds a regular-season game (the schedule a finished one, the box scores and the play-by-play
one each): the morning after opening night. Until then the page stays on the season before. The five most recent seasons are built,
the oldest of them moves to the archive files, and season labels in the page follow the data. `--current 2028` overrides what the
build finds. Tried on copies of 2026-27 cut off after opening night (3 games) and after its third day: both pages pass the four
checks, and team colors come from the schedule for the teams that have not played yet.

Still done by hand, once, when a season has ended. None of it stops the page from updating:

- `static/awards.json`: the finished season's awards (`python add_awards.py 2027 winners.json`). From July the About tab says so
  when they are missing; that is a reminder and no longer holds back the publish.
- `static/votes.json`: its award voting (`python add_votes.py 2027 awards_2027.html`).
- `static/roster.json`, and a refit of the models at most once.

If mid November comes and the source shows no new season, the About tab says so and the page stays on the last one.

## When the league changes

The teams are the 30 in `DIVS` in `nba_build.py`, with their divisions. A game against any other code is left out everywhere, which
is how All-Star and exhibition sides are dropped (EAST, WEST, STARS and the like: at most three rows a season in 25 seasons of
schedules). So a new or renamed team would lose its games quietly, and every other team's record would be wrong. The build guards
against that: a code outside `DIVS` with ten or more regular-season games in a schedule file is reported (`league_report`), and
`check_build.py` then refuses the page and says what to do. The site stays on the last good build until someone decides:

- a new team: add its code to a division in `DIVS` (the page's standings, play-in seeds and "of 30" wording assume 15 teams a
  conference and will want a look);
- a franchise that changed its code: add the old code to `OLD_CODES`, which keeps its history under today's code, and an entry
  to `ERAS`, so that its past seasons show the old name, colors and logo.

The number of games in a finished season is read from its schedule file, not assumed to be 1,230: a finished season must have as
many games in the box scores as its schedule has finished (the Cup final apart). The seasons on file run from 990 (2011-12) to
1,230, with 1,189 when there were 29 teams, so a shortened season or an expansion does not stop the publish; `check_build.py`
prints a note when the count is unusual, and still fails when the box scores are missing games the schedule has.

## The data source, and what happens when it fails

Everything comes from one place: the sportsdataverse project's GitHub releases, which republish ESPN's play-by-play, box scores and
schedules. The build is written to keep going when that source has trouble, and to say so when it does:

- **A download that fails** is asked for three times. A stalled connection gives up after two minutes and is asked for again.
- **The season in progress**: if its files cannot be refreshed, the build uses the copies from the last run and rebuilds the same
  page, with a warning in the run's log. (A 404 is different: the file is gone, not late, and the run fails.)
- **The source stops publishing**: when five or more regular-season games scheduled at least two days before the build are missing,
  the Today tab and the About tab say that the source has published nothing since the last game day on file, and which days'
  games are missing, and the run's log carries a warning. The page keeps publishing; it catches up when the source does. A few missing games are not reported, because
  a postponement looks the same.
- **The page itself stops being rebuilt** (the workflow disabled or failing): the Today tab says, as the reader looks, that the
  page was last rebuilt so many days ago, from two days on. The About tab already did.
- **The source removes old seasons**: `backup_raw.py`, run by `.github/workflows/backup.yml` on the 3rd of each month, keeps the
  three source files of every finished season in a release of this repository (tag `raw-data`, 72 files and about 450 MB today;
  it only adds files). When the source cannot supply a finished season's file, `fetch` in `nba_build.py` takes it from there.
  The season in progress is not copied: its files change daily and the source is the only place they come from.

Not covered: if the source stopped for good, the season in progress would have nowhere to come from. The files are built from
ESPN's public pages, so reading ESPN directly is possible, but that is a rewrite of the download step and not something the build
does today.

## The award models and their track record

`awards_models.py` holds the award models in Python. With `--history`, the build runs them on every finished season
since 2002-03 against the real winners in `static/awards.json`, fits the Most Improved regression on all of those
seasons, and writes the results into the page: the About tab shows a season-by-season scorecard. The models were tuned
on 2022-23 to 2025-26, so earlier seasons are an out-of-sample test. The defensive weights (`static/defmodel.json`)
and the Most Improved rules were refitted on all seasons with leave-one-season-out testing. The Defensive Player panel offers three rankings: the
**ballot model** (box score, team defence and voting history, fitted on the full All-Defensive voting of every season rather than the ten
selections; voting history raised the share of real selections found from 51% to 59% in that test, and the vote-share fit added two more, 138 of 230), the **defense index** (box score, team defence, rim deterrence and defensive adjusted plus-minus from the rebuilt lineup stints,
no voting history), and **adjusted plus-minus** alone. Adjusted plus-minus is a ridge regression (penalty 2,000, chosen by holding
stints out) of points per 100 possessions on the ten players on the floor, computed per season from 2017-18 on; it is also on the
Player Stats tab. Voters follow blocks, steals and reputation far more than measured impact, which is why the views are side by side. The All-Defensive teams follow the positional
rule used through 2022-23 (two guards, two forwards, one center per team). The projections break standings ties with the league's
tiebreakers (head-to-head, division winner, conference record, then point differential via the team rating). Clutch Player of the Year
only exists from 2022-23.

## The ballot model is fitted on vote shares (step 3 of the defensive-model work, done)

`static/votes.json` holds full All-Defensive voting points per player (every vote-getter, not just the ten selections) for every season
from 2003-04 to 2025-26, taken from Basketball-Reference's awards pages: 23 seasons, 950 vote-getters in all, 868 of them among the
players the Defensive Player ladder considers. The ballot model's weights are a fractional logistic regression on each player's share
of the points possible (0 for a player with no vote), with the same six features and the same regularisation (C=0.1) as the earlier
yes/no fit on the ten selections, so the page's `dscore` is unchanged apart from the weights.

`python refit_defmodel.py` reruns the comparison (it needs the cached seasons from a `--history 2003` build). Holding each season out in
turn and scoring it with a model fitted on the other 22, the vote-share fit found 138 of 230 real All-Defensive selections against 136
for the yes/no fit, ranked the same 13 of 23 Defensive Players of the Year first, and correlated with the vote points at 0.647 against
0.645 among the vote-getters (Spearman; 0.576 for both over every eligible player). The gain is small, and a within-season softmax on
the points, a square-root share and a linear fit all landed in the same 136 to 141 band, as did the yes/no fit with weaker
regularisation: the six features carry about as much as the vote can tell them, and a better ballot model would need new inputs rather
than a new target. The vote-share weights are a near-uniform rescaling of the yes/no ones (team defence counts a little less relative
to steals and blocks). The defense index and adjusted plus-minus views were not refitted.

To add a season, save `https://www.basketball-reference.com/awards/awards_<year>.html` from your browser and run
`python add_votes.py <year> <saved file>` (it reads the hidden table from the HTML, matches names to ESPN ids, and reports any it cannot
match, listing the box-score names with the same surname; add the spelling to `ALIASES` in the script, as was done for Darrell
Armstrong, whom ESPN lists as Darrel; the table now also covers Herrmann, Ayón, Jeff Taylor, Marcelo Huertas and Ron Holland). Each season's points should add up to 7.5 times the points possible (every voter gives 15);
2005-06, 2008-09 and 2010-11 are off by a few points on the source pages themselves.

## The rule for model changes: bigger than the noise between seasons

Every fitting script now ends with a bootstrap over seasons (`bootstrap.py`): a change is tested by holding each season out, which gives
one gain per season; the script resamples those seasons and prints the mean gain with a 95% interval and a verdict. ADOPT means the
interval excludes zero and the mean clears a threshold a reader could notice (log loss 0.002, rank correlation 0.02, half a selection
per season, a tenth of a winner per season); SMALL means consistent but below that; NOISE means the interval includes zero. `--write`
only adopts changes that come out ADOPT and keeps the simpler constant otherwise. Under this rule the recent refits kept the Sixth Man
weight (0.14, rank correlation +0.043 [+0.024, +0.065]), the two-era Defensive Player ballot model (rank correlation +0.054 [+0.017,
+0.089], though its selections-found gain of +0.56 per season [-0.22, +1.44] is not distinguishable from noise), the rest term (+0.002
of log loss [+0.001, +0.003]) and the availability adjustment (+0.010 [+0.006, +0.014]); it reverted the MVP weight to 0.2 (+0.002
[-0.004, +0.010]) and the blend to K=10, PW=0.4 (+0.001 [+0.000, +0.001], consistent but negligible). Refit at most once a season.

## Every award is scored against its real voting

`static/votes.json` now holds every voting table from the Basketball-Reference awards pages (MVP, Defensive Player, Rookie, Sixth Man,
Most Improved, Clutch Player, All-NBA, All-Defensive and All-Rookie) for every season from 2003-04 to 2025-26 (add a season with
`python add_votes.py <year> <saved page>`). `python refit_awards.py`
scores each ladder against its vote (where the real winner ranks, Spearman correlation among the vote-getters, the share of voting
points that fall inside the model's eligible pool), fits a within-season softmax temperature per award so that a ladder's scores can
be read as predicted vote shares, and fits the team-record weight of the MVP and Sixth Man scores. `--write` stores the result in
`static/awardfit.json`, which the build embeds as `leaders.awardfit`; `awards_models.py` and the page read it from there, and
`check_models.py` fails if they disagree. Results on the 23 seasons: the MVP ladder ranks the real winner first in 16 of 23
(correlation 0.74 among vote-getters), Rookie 22 of 23 (0.76), Sixth Man 14 of 23 (15 with the fitted weight), Defensive Player 13 of
23, Most Improved 9 of 23. The fit put the MVP weight at 0.22 per point of winning percentage, but the gain over 0.2 is noise, so
0.2 stays; the Sixth Man weight is 0.14 (held out, correlation 0.59 to 0.64, a real gain). The Awards cards show the predicted share of
the vote as the headline number, with the raw score in the detail line.

**Two-era ballot model.** From 2017-18, when lineups can be rebuilt, the Defensive Player ballot model adds defensive RAPM and
opponent rim shooting on/off to the six ballot features (`defmodel.json` → `recent`, fitted by `refit_awards.py`). Held out one
season at a time over 2017-18 to 2025-26, the nine-feature fit found 57 of 90 All-Defensive selections against 52 for the six-feature
fit, and its rank correlation with the vote rose from 0.61 to 0.66. Seasons before 2017-18 keep the six-feature weights. The page's
`DEFM_RECENT` constant holds the recent-era block.

## The game model: fitted constants, rest and availability

Every win chance on the page (the Grindhouse next game and schedule, the Projections simulation) comes from `static/gamemodel.json`,
fitted by `python fit_gamemodel.py --write` on the box scores in `raw/` (needs the cached seasons from a `--history 2003` build). The
model: strength = this season's net rating blended with PW of last season's, this season weighted n/(n+K); expected home margin =
GAP x (strength gap) + HCA - B2B x (home on a back-to-back) + B2B x (away on a back-to-back) + availability; win chance = Phi(margin / SIG).
Fitted on 27,278 games of 2003-04 to 2025-26 with each season held out. The blend stays at K=10, PW=0.4: the fit preferred K=15,
PW=0.5, but by 0.001 of log loss, below the bar. On 2017-18 onward, GAP 0.97, HCA 1.9 (home court has fallen from 3.5 points in 2003-04
to about 1.7), B2B 2.4 points, SIG 13.7. The rest term improved the held-out log loss by 0.002, consistently across seasons.

**Availability.** The build fetches ESPN's injury report (`injuries_from_espn`, embedded as `leaders.injuries`; `--no-injuries` skips
it) and the page prices each listing: cost = minutes share x (value x RAPM + mins), with value -0.28 and mins -1.97 fitted on which
regulars actually sat out each game from 2018-19 on (RAPM from the previous season). So a missing regular costs about 2 points of
margin per full game of minutes almost regardless of who he is, plus 0.24 per point of RAPM; knowing who sat out improved the held-out
log loss from 0.6226 to 0.6131 (0.6106 with same-season RAPM, the hindsight ceiling). Live, a listing is weighted by status (Out 1,
Doubtful 0.8, Questionable or Day-To-Day 0.5, Probable 0.15, hand-set until measured), fades over the following days unless a return
date is given (Out: full for 3 days then to zero by day 21; shorter statuses by day 5), and is scaled by how much of the team's rating
was earned with the player on the floor, so a player out all season does not count twice.

**Checking the live plumbing.** The status weights and the fade are the least-evidenced part of the model, so the daily build saves
each day's report to `logs/injuries/<date>.json` (the workflow commits it) and, once the log covers 60 days, prints a reminder and
shows one on the About tab. Then `python check_injuries.py` compares every listing with whether the player recorded minutes in his
team's next game: the share who did not play, by status, is the weight to use, and the script also measures how long an "Out" listing
holds and how often players beat ESPN's return date. `--write` stores the measured weights in `static/gamemodel.json` (`avail.status`),
which the page reads on the next build. The Projections tab lists the report with each player's cost; the
Grindhouse next-game panel itemizes the margin. If the feed cannot be read the page says so on the About tab and assumes full rosters;
`check_build.py` reports that as a note rather than a failure, so a feed outage does not block the daily publish.

## The November 2026 batch: a front page, depth for analysts, and a lighter first load

- **Today** is the landing tab: last night's results with the top-player lines (and, since December 2026, the night's top scorer
  with his photo; see below), the next slate with win chances and who is out (the count opens the list; see below), a
  standings snapshot (games behind, last five), the five award races as vote shares, and the favorite team's record, odds (4,000
  simulations) and next game. Everything on it is composed from data the other tabs already carry.
- **Shaded tables.** The Players, Team Stats and standings tables tint each numeric column by percentile (warm is better, lower-is-better
  columns inverted). The tint is a CSS class with a custom property, so it works in every browser and in the test harness.
- **Thin zones fade** on the shot charts below ten attempts, so a 2-for-3 corner no longer looks as confident as a 90-for-200 one.
- **Projections headline**: the favorite team's top-six, play-in, out and first-seed odds, the projected-wins band, and the rating
  change against seven days ago.
- **Era-adjusted career arc**: a checkbox draws the arc relative to the average player that season (Armando's arc is the baseline).
- **Uncertainty**: RAPM carries standard errors from the ridge solve (elements 4 and 5 of each entry), shown as ± in the Players
  table and on the cards; the lineup cache is v9 for this.
- **Player cards** (the "card" button on the Players tab): season line, impact with errors, honors, the full vote history from
  `votes.json` (embedded as `leaders.votehist`), the career arc and a shot-diet chart by season (`shot.diet`, computed by the build for
  every player-season with 100+ shots as rim, paint, mid-range, above-the-break three and corner three shares).
- **All teams** in the Team Stats selectors: the defense chart shows every shot in the league (neutral against itself; use points per
  shot or shot share), and the lineups and duos tables pool every team's most-used units with a team column (the matrix needs one team).
- **Several highlights at once** on the Players and Team Stats tabs: clicking a dot or a row adds or removes it, each highlighted
  item gets a summary line with a remove button, "Clear all" appears with two or more, and the last one picked is the lead that drives
  the linked defense chart and lineups (teams) or the chart link (players). Share links carry the whole list. A "Fade the rest"
  checkbox beside each highlight control dims every unhighlighted dot and row (hover restores one) and drops the outlier labels.
- **Who works with whom**: a third lineup mode, a matrix of pair net ratings for the nine players with the most pair minutes, the
  diagonal being each player's own on-court net.
- **Shareable views**: the shot chart writes its state to the address (`#shots~p=&s=&m=&c=`) and has a copy-link button.
- **Masthead search** for any player or team; a **Data** section on About lists every season file with its fields; a **glossary**
  (`NBA_UI.GLOSS`) supplies tooltips on table headers.
- **Lighter first load.** The shot arrays of the four embedded seasons before the current one now live in `data/shots-<year>.json`
  (about 1.25 MB each) and load when a season is picked, like the archive; the page itself fell from 8.6 MB to 3.6 MB. Standings,
  leaders and player tables for those seasons stay embedded, so every other tab is unchanged. The archive loader (`NBA_ARCHIVE`)
  handles both kinds, menus that need several seasons load them all, tallies skip seasons whose arrays have not arrived and redraw
  when they do, and last season's file is prefetched when the browser is idle. `check_build.py` verifies each deferred file against
  the page. For the artifact these four files are assets too (`archive_urls.json` maps `shots-<year>`); GitHub Pages serves them
  from `docs/data/` automatically.

## Shot Charts: shot quality, difference map, career arc

- **FG% vs. expected** (a fourth zone coloring): expected FG% is the league's conversion rate on the same kind of shot (zone, shot
  type, catch-and-shoot or off the dribble), computed in the page from the season's shots; the KPI tile shows the player's FG% above
  that expectation, which separates shot-making from shot selection.
- **Difference map**: with a comparison on, "Comparison view" switches the second court to A minus B by zone for the metric in use.
- **Career arc**: a sparkline under the player's name shows the MVP formula's score for every season with 20+ games (`shot.arc`,
  computed by the build), best season filled, the season on screen ringed; clicking a dot shows that season.
- On narrow screens the filter row is folded behind a "Filters and comparison" button; it opens itself when a filter or comparison is
  active. Hovering a best-season checkbox prefetches that archived season.
- The About scorecard is shaded by rank (warm for winners found, cool for misses), with a key under the table.
- Each completed game on the League Scoreboard names one top player, the best performer by Game Score, with the stat line (points,
  rebounds, assists, steals and blocks when notable, shooting); hovering shows the Game Score, minutes and the complete line. The
  Grizzlies roster table was removed from the League Leaders page (the roster file still feeds the Grindhouse).
- The standings on the League Scoreboard show Home and Away records, computed in the page from the completed games (the Cup final excluded).
- The season tracker on the Awards tab can plot each race as the model's predicted share of the vote day by day (a checkbox under
  the chart) instead of rank; the snapshots carry the share as a third value where the award has a fitted temperature.
- Most Improved was checked against its voting too: 11.4% of its real points fall outside the model's pool, spread across five
  rules (previous Game Score of 16 or more 3.5%, previous season under half the games 2.9%, under 70% of games 2.5%, previous
  season under 10 minutes 1.2%, under 24 minutes 1.1%). The biggest misses are established stars the cap excludes on purpose
  (Gilgeous-Alexander 2022-23, Durant 2009-10, Curry 2015-16), so the rules were left alone.

## Best-season checkboxes on the Shot Charts tab

The build computes, for every player on file, the season the MVP formula rated highest (`best_seasons` in `nba_build.py`, embedded
in the shot block as `best`). Each season is scored on its own, Game Score per game plus the team-record term with no blending, among
the seasons where the player met the MVP ladder's minimums (70% of the team's games and 25 minutes a game); players who never met them
get the best of their seasons with at least 20 games, flagged so the tooltip says so. The current season counts once teams have played
20 games. "Show <name>'s Best Season" under the Season menu jumps to that season (loading it if archived) and follows the player while
checked; the same checkbox under the second-player picker draws the comparison chart from that player's best season while the first
chart keeps the selected season. `check_build.py` fails if the map is missing or points at a season the page does not have.

## The look (November 2026 redesign)

One idea carries the page: an arena at night. A full-width midnight-navy masthead holds the name in Big Shoulders Display with the court
in the shot charts' own framing (baseline to just past the three-point apex) drawn in thin lines on the right (the SVG in
`template.html` is generated from the chart geometry: hoop at 5.25 ft, arc 23.75 ft, corners at 22 ft; the arc path uses the short
way over the top, large-arc flag 0), and the tabs sit in that band with the active one underlined in Grizzlies gold. Below it the surfaces are a
cool arena light (not cream), panels are flat with a tight 4 px radius, tables use hairlines and tabular figures, and gold appears only
where it means something: the active tab, the favorite team's rows, and first place. Dark mode is deep navy with a brighter gold.
Type: Big Shoulders Display for headlines and every large number, Source Sans 3 for everything read.

**The colors follow the favorite team.** `NBA_THEME` in `template.html` derives the palette at load from the team's ESPN colors (the
build puts them in the shot block as `tcolors`): the darker color becomes the base (masthead, ink, tinted neutrals), the other the
accent (active tab, favorite rows, first place). Black is never a base when the other color has a hue; white, black, grey or a color
too close to the base is replaced by a tint of the base; a few teams use their official third color (Grizzlies gold, Celtics gold,
Heat yellow, Magic silver) or a chosen neutral; the accent is lifted until it reads at 3:1 against the masthead, and all 30 teams pass
in both modes. The shot-chart pair (cold blue, hot ember) and the league-award gold stay fixed so the charts and the awards mean the
same thing whatever the team. Memphis comes out as the navy-and-gold design described above.

**A photo in the masthead for a team.** Drop a cutout (transparent background) into `static/` as `mast_photo_<TEAM>.webp` (or .png,
.jpg) and the build inlines it; when that team is the favorite, the masthead shows the photo in place of the court drawing, anchored
to the band's bottom edge on the right, with room reserved so the tabs never sit under it (hidden below 860 px). Golden State has one.

**The same photo as the pointer.** For the teams listed in `MAST_CURSOR` in `template.html` (Golden State), the masthead photo is also
the mouse pointer when that team is the favorite. A browser uses a cursor image at its own size and refuses one over 128 px, so the
page draws the photo down on a canvas at load: 64 px wide over the page and 80 px over anything clickable (the size change says what
the hand used to say), each with a 2x copy for dense screens. The hot spot is the top of the head; text fields keep the I-beam; a
touch screen is left alone. Chrome drops a cursor image that would cross the edge of the viewport, whatever its size, so within about
50 px of the left, right and bottom edges the pointer steps down to a 32 px copy and then to the ordinary arrow or hand (nothing is
lost along the top, because the picture hangs below the hot spot). The script rewrites the page's `cursor:pointer` rules at load, so
new rules need nothing special. The images are handed to CSS as `blob:` URLs, not data URIs: a data URI that long, copied by `var()`
into the style of every clickable element, made a restyle of the Player Stats tab take 200 ms instead of 7.

**The night's top scorer on Today.** Under the date heading, a band names the highest scorer of the last day with games: his points,
the game as a score line with his team and its points first ("Toronto 117-111 Charlotte", "(OT)" after it when it applies), his
shooting line, and ESPN's headshot of him standing on the band's bottom edge. The page works it out itself from that day's box
scores (`gbox`): most points, fewer minutes if two players match (the build's rule for a game's top scorer), and anyone else on the
same points is named too; a game without a box score puts forward the top scorer on its schedule row. The band takes that team's
masthead colors from `NBA_THEME`, whatever the favorite team is (all 30 pass on the band's plain ground: the number at 3.8:1 or
better, the small text at 7.7:1). Behind everything sits the team's logo in one color, taller than the band so the band cuts its
top and bottom off. Text may sit on the logo, so it is kept pale (15%): over its whitest part the small text is still 4.8:1 or
better and the white text 7.8:1 for every team. The points number, in the team's accent color, would not be (it measured 2:1 on
seven teams when the logo ran under it on a phone), so the logo is placed left of the number, and in the top corner on a phone,
where the number is along the bottom.

**Player photos and the bands they stand on.** Three places show ESPN's headshot of a player: the top-scorer band on Today, the
player's band at the top of the Shot Charts card (his name and line on his team's colors, the photo at the right, the team's logo
behind; it replaces the plain heading), and the six leader cards at the top of Awards Watch (each photo on a small panel in the
team's colors with the team's logo pale behind him, between the award's name and the player's). `UI.photo(pid, h, cls)` returns the markup; the browser fetches
`a.espncdn.com/.../headshots/nba/players/full/<player id>.png` scaled by ESPN's server to the height shown (a double-size copy for
dense screens, no referrer sent, loaded as it comes into view): about 11 KB for a card, 40 KB for a band. `UI.band(el, pid, team, h)`
dresses a band already on the page and replaces the photo only when the player changes, so changing a filter does not reload it.
If a photo does not come (no headshot for that player, the league-average player, ESPN out of reach) it is removed with its
container's `has-photo` class and the layout closes up: the band keeps the name, the award card goes back to text.

The one-color logo (`UI.watermark(team)`, class `wmark`) is ESPN's dark-background logo turned grey and screened onto the band, so
its light parts show as a pale tint and its dark parts drop out. A flat silhouette was tried and rejected: every round logo
(Celtics, Warriors, Nets...) becomes a plain disc.

**Team logos.** Wherever a team is named, its logo stands beside the name: the score cards, standings, top-scorer band and award
races on Today; the scoreboard's games, standings and game pages (heading, box scores, shot maps); the player line on Shot Charts;
every row of League Leaders; the Awards cards, ladders, lists and race table; the Player Stats team column and player card; the Team
Stats and Projections tables; and the team page's title, next game, matchup headings, results and schedule. Two charts draw teams as
logos: the Team Stats scatter (a highlighted team's logo is larger, on a disc ringed in the team's color) and the team page's season
chart (each game's opponent under its bar, while the bars are wide enough). The Player Stats scatter keeps its dots: 275 logos would
be noise. `UI.logo(team, px, opt)` in `template.html` returns the markup; new places need only that call.

The logos are ESPN's, fetched by the reader's browser from `a.espncdn.com` by the team code the data already uses (64 px beside a
name, 200 px in a heading, ESPN's dark-background set in dark mode and on the dark bands, no referrer sent, loaded as they scroll
into view). Nothing is added to the build or the repository. If a logo does not come (ESPN out of reach) the page shows what it
showed before logos: the color bar or dot, the lettered scatter mark, or just the name; a team that fails once is not asked for
again. The archived seasons carry each franchise under its current code; a past season of a franchise that has since moved or
changed its name shows the logo it had then (see "Franchises as they were" below). The charts fetch their
logos as data URIs instead, because a chart saved as an image cannot fetch anything; the saved image therefore carries them. On a
phone the standings and recent-results tables give up some cell padding so they still fit with logos.

**Franchises as they were.** The data keeps every franchise under today's code (`OLD_CODES` in `nba_build.py`), so Seattle's
2007-08 is filed under OKC. The three places that can show a past season (Team Stats with its defense chart, Player Stats, Shot
Charts) now show the franchise as it was then: Seattle SuperSonics through 2007-08, New Jersey Nets through 2011-12, New Orleans
Hornets through 2012-13 (New Orleans/Oklahoma City in 2005-06 and 2006-07), Charlotte Bobcats from 2004-05 through 2013-14 (there
was no Charlotte team in the two seasons before). The old name, the old code (SEA, NJ, NOH, NOK), the old colors on the bands, the
chart marks and the Player Stats dots, and the old logo. ESPN still serves all four from its older logo folders, which were never
updated when the teams changed, but at the small sizes of their day: 110 px for the SuperSonics and the Bobcats
(`lrg/trans/sea`, `lrg/trans/cha`), 80 px for the Hornets (`med/trans/no`) and 50 px for the Nets (`sml/trans/nj`). The obvious
codes do not work (`njn` and `nor` return today's Nets and Pelicans), which is why these were first thought missing. They are
sharp beside a name and as chart marks; the Nets' 50 px shield is a little soft when its mark is highlighted (38 px) on a dense
screen, and there is no larger copy of it with a clear background. Behind a band, only the 110 px ones are used, because the
smaller ones stretched to that size are a smear. If ESPN stops answering for one, the page draws the old code on the old color,
the size a logo would be; its letters are drawn by CSS, so a downloaded table or a screen reader gets the code once, from the
words beside the mark. Team menus on those tabs are renamed and re-sorted with the season, badges name the team by its old code,
and the jump from a past season's chart to the defense chart lands on that season. A name opened from a past season's table,
by click or by keyboard, opens that season.
`ERAS` in `nba_build.py` is the table (the build passes it to the page as `eras`); `UI.era(team, season)` reads it. `UI.logo`
takes the season in its options (`{season: ...}`); `UI.tones`, `UI.watermark`, `UI.band` and `UI.logoFetch` take it as their last
argument. Colors are ESPN's for those seasons, except the SuperSonics' green and gold and the Nets' navy and red, which are set by
hand because ESPN's are wrong or lack a second color. Player photos are ESPN's current ones: it has none from the period.

An old team is only ever how a past season looks. The favorite-team menu, and everything about the current season, lists today's
30 teams (`LIB.teamList`) and nothing else, and a favorite kept in the browser that is not one of today's teams (an old code, a
typo) falls back to Memphis when the page loads.

**Who is out, on Today.** Each coming game's card counts the players on the two teams' injury reports ("9 listed out"). The count is a
button that opens the list inside the card: for each side, the players with their designation (Out, Day-To-Day, Suspension), the
injury and the return date as ESPN gives them; a side with nobody listed says so. The players the win chance counts come first, in the
model's order (costliest first); the rest of that team's listings follow in grey, with a note that they do not move the win chance
(due back by the day of the game, or too little floor time to be rated: under 8 minutes a game, or no games this season or last). A
listing whose return date falls before the game is left out. The count is the number of names the list shows; it used to be only the
players the model prices, so San Antonio at Memphis on December 8 said 4 where nine were listed. In a cloud session the build cannot
read ESPN's report, so the count never appears; to see it, put a logged report (`logs/injuries/<day>.json`, its `report` object) in
place of `"injuries":{}` in a test copy of the built page.

Removed: gradients, shine, drop
shadows, hover lifts, uppercase tracked labels, pill radii. The shot-chart palette (cold blue, hot ember, teal for shot share) is read
from the same CSS tokens, so the canvases follow the theme.

## Known data quirks (from the November 2026 review)

- Basketball-Reference's All-Rookie voting table omits rookies traded during the season (Derrick Favors 2010-11; Buddy Hield and Yogi
  Ferrell 2016-17, both real selections), so `votes.json` is short those rows and the All-Rookie totals for 2010-11, 2014-15 and
  2016-17 fall below the ballot arithmetic. Nothing on the page uses All-Rookie votes; `awards.json` is correct.
- ESPN lists a handful of fringe players as active with 0:00 minutes. A game now counts as played only with minutes on the floor
  (every games-played count in the build uses that rule), except inside the lineup reconstruction, which must keep 0:00 players because
  they appear in substitution events; dropping them there cost about 6% of lineup games in a November build (fixed, lineup cache v8,
  and `check_build.py` now fails if a season from 2020-21 on rebuilds under 95% of its games).
- Standings are built from the box scores, which always carry the final score; the play-by-play stops short of the final in many
  early-season games (316 of them in 2002-03, 28 with the wrong winner) and lacks a few games altogether (Chicago at the Clippers,
  2025-26). The play-by-play now only fills in a game the box scores do not have. Spot checks against the record books pass (Spurs
  and Mavericks 60-22 in 2002-03, Pacers 61-21 in 2003-04, Warriors 73-9 in 2015-16). The cached season files carry
  ARCHIVE_VERSION 9 for this, so a fresh build rebuilds them.
- The two unscheduled games per team in November are the NBA Cup placeholders; the projections count them at the team's average chance.

## Keep template.html and nba_build.py from the same package

The build fills markers in the template (`/*DATA*/`, `/*LEADERS*/`, `/*AWARDS*/`, `/*MASTPHOTOS*/`). A template newer than the build
leaves a marker behind, and if that marker sits inside a JavaScript statement the whole script fails to parse: the static text still
shows but every data-driven tab is blank. The markers are now written so a leftover one is a harmless comment, `nba_build.py` tolerates
a template without the photo marker, and `check_build.py` fails on any leftover marker and runs `node --check` on every script block
(the GitHub runner has node). Still: when you take files from a package, take `nba_build.py`, `template.html` and `check_build.py` together.

## When the site updates

The workflow runs four times a day (11:30, 15:30, 19:30 and 23:30 UTC) because the source posts the previous night's games at a time of
its own: on 2 December 2026 the play-by-play file was published at 13:01 UTC, after the old single 11:30 run. The build logs
"source play-by-play last published: ..." (from the release asset's Last-Modified header), so a page that is a day behind can be told
apart from a run that never happened: if the source timestamp is old, the source is late; if it is fresh and the page is not, look at the
Actions tab. A run with no new data rebuilds the same page, which costs a couple of minutes and nothing else.

## Working on it locally (Claude Code or by hand)

Clone the repository, drop in the package files, install the Python requirements (plus `scikit-learn` for the refit scripts) and
`npm ci` for the JavaScript tests (jsdom and @napi-rs/canvas, at the versions in `package-lock.json`), then build and check:

    python nba_build.py --raw raw --out docs/index.html --history 2003
    python check_build.py docs/index.html && python check_models.py docs/index.html && node smoke_test.js docs/index.html && node render_test.js docs/index.html

The workflow runs the same four checks on the page it has just built, and publishes only if all four pass: `check_build.py`
straight after the build, the other three (which need node and the two packages) after the day's injury report has been kept, so a
failure in them costs the publish and nothing else. A failed run leaves the site on the last good build and shows in the Actions
tab. `.github/workflows/check.yml` runs the same build and the same four checks on every pull request, so a change is tested
before it is merged; it publishes nothing and its token can only read.

**Pinned versions.** A publish depends on these tools, so none of them floats: `requirements.txt` names exact versions of the
Python packages (the ones the GitHub runner was using when they were pinned, which were already newer than a day-old cloud session
had), and `package-lock.json` those of the test tools and everything under them (`npm ci` installs exactly that and changes no
tracked file). `.github/dependabot.yml` has Dependabot propose updates once a month as pull requests, one each for the Python
packages, the test tools and the GitHub Actions the workflows use; the pull-request check tests each one, and nothing updates
until you merge. The Actions stay on major-version tags (`@v4`), which follow fixes within a version; Dependabot proposes the move
when GitHub publishes a new major one.

**Looking at the page, and the verifier.** `page_shots.js` serves a built page over http, opens the tabs asked for, and saves them
in slices with a count of errors thrown, failed requests, and whether the page is wider than the window: at a desk or phone width,
in dark mode, for any favorite team, with ESPN's image server refused, or with a logged injury report put into the page as it is
served; `--element` saves a close-up of one thing in place of the slices (`--help` lists the options, and they combine). It needs
Playwright and a Chromium, which a Claude Code cloud session has and `package.json` deliberately does not list.
`.claude/agents/verifier.md` defines a `verifier` agent for Claude Code: asked to check a change, it reads the diff, builds the
page into a temporary folder, runs the four checks, looks at those screenshots, clicks what the change made clickable, and reports
what it found, most serious first. It is given no editing tools and is told to change nothing; it still has a shell, so that is a
rule it follows, not a lock. Its instructions were first tried on two changes already published and found a link that opened the
wrong player, which the four checks and the screenshots had all passed; the click step and the smoke test's link check come from
that.

`CLAUDE.md` in the repository root is the operating manual Claude Code reads automatically: what builds what, the commands, the
rules that have bitten us, and the style. `.gitignore` keeps the build output out of commits (`raw/`, `docs/`, `node_modules/`, `__pycache__/`): the workflow builds `docs/` on
its own. Take `docs/` out of `.gitignore` only if you deploy Pages from the branch instead.

## Good to know

- Shot locations are ESPN's, so zone totals will not match NBA.com exactly. Free throws, heaves beyond 40
  feet, All-Star games and the NBA Cup final are left out of regular-season totals (the Cup final shows as a
  badge instead).
- About 0.01% of shots have a shooter ID but no player name in the source, and are skipped.
- The award models are statistical, built from box scores, standings and play-by-play. They are not votes. Each
  panel on the page says how it works and how it did on past seasons.
- On/off ratings and lineups are rebuilt from substitution records: events are put in order by period and game
  clock, the five starters come from the box score, and a game is used only if every player's rebuilt minutes agree
  with the box score (about 97% of games). Against ESPN's own plus-minus the rebuilt figures correlate 0.99 or
  better. Finished seasons are cached in `raw/` as `lineups<year>.json`; if you ever change the reconstruction code,
  change the version number inside `lineup_data` so old caches are ignored.
- The schedule file can end before the real season does (in 2026-27 it lists 80 games per team where 82 are
  played), so the projections fill the rest in as games against an average opponent and say so on the page.
- ESPN's box scores occasionally omit a player's line (seven games in 2025-26, all involving Chicago). Team
  points on the page use the official scores; figures built from player lines are slightly low in those games.
- `python nba_build.py --built-at 2026-11-02T20:00:00Z` fixes the timestamp shown on the About tab, so two builds
  can be compared byte for byte.
- The page is about 7.2 MB, mostly shot data, and works on phones. The only thing it fetches from the internet is the Barlow typeface from Google Fonts; if that is blocked or you are offline, it falls back to system fonts.

## Files

```
nba_build.py          the whole build: downloads data, computes everything, writes the page and the data/ season files
template.html         the page itself (layout, styles and the scripts that draw everything)
check_build.py        checks a built page before it is published
check_models.py       runs the page's own award ladders in node and checks them against awards_models.py (needs node)
smoke_test.js         loads a built page in jsdom and drives the new controls, failing on any runtime error or any player or team link without a usable id (needs node and jsdom)
render_test.js        draws the shot chart with a real canvas and fails if any path command carries NaN (needs node, jsdom and @napi-rs/canvas)
page_shots.js         screenshots of any tab of a built page (desk, phone, dark, ESPN refused, an injury report put in), with the errors it threw (needs Playwright)
.claude/agents/       verifier.md: a Claude Code agent that checks a change (build, the four checks, screenshots) and reports without changing anything
awards_models.py      the award models in Python, for the scorecard and the season tracker
refit_defmodel.py     refits the ballot model on vote shares and tests it season by season (--write updates static/defmodel.json)
add_awards.py         adds a season's real awards to static/awards.json; add_votes.py adds a season's full award voting to static/votes.json
refit_awards.py       scores every award model against its voting, fits the MVP/Sixth Man weights and vote-share temperatures (static/awardfit.json) and the recent-era ballot block
fit_gamemodel.py      fits the win-chance model (blend, home court, rest, spread, availability) from the box scores (static/gamemodel.json)
bootstrap.py          the seasons bootstrap and ADOPT/SMALL/NOISE verdict used by the three fitting scripts
check_injuries.py     compares the logged injury reports with who actually dressed and measures the status weights (run after 60 days of logs)
logs/injuries/        one JSON per day of ESPN's injury report, written by the build and committed by the workflow
backup_raw.py         copies the finished seasons' source files into the raw-data release (run monthly by backup.yml)
static/               awards.json, roster.json, defmodel.json, awardfit.json, gamemodel.json, votes.json and mast_photo_<TEAM>.webp cutouts (all read by the build or the refits)
.github/workflows/    update.yml: the daily build, checks and publish; check.yml: the same build and checks on every pull request, publishing nothing; backup.yml: the monthly copy of the source files
requirements.txt      the Python packages the build runs on, at exact versions (package.json and package-lock.json: the same for the test tools)
.github/dependabot.yml proposes updates to those versions, and to the Actions the workflows use, as monthly pull requests
```
