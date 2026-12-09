#!/usr/bin/env python3
"""Keeps a copy of the finished seasons' source files as a release of this repository, so the archived seasons can still be rebuilt if
the source (the sportsdataverse-data releases) ever removes them. nba_build.fetch falls back to this release when the source cannot
supply a finished season's file. Run by .github/workflows/backup.yml; needs the GitHub CLI (gh) with write access to the releases.

    python backup_raw.py --raw raw [--first 2003] [--tag raw-data] [--dry-run]

For every finished season from --first on it makes sure the three source files are in raw/ (downloading any that are missing), then
uploads the ones the release does not hold yet, or holds at a different size. The season in progress is left out: its files change
every day and the source is the only place they come from. Nothing is ever deleted from the release."""
import argparse, json, os, subprocess, sys

NOTES = ('Copies of the play-by-play, box score and schedule files of finished NBA seasons, as published by the sportsdataverse project '
         '(github.com/sportsdataverse/sportsdataverse-data) from ESPN. Kept here so that this dashboard can rebuild its archived seasons '
         'if the originals move or disappear. Maintained by .github/workflows/backup.yml: files are added, never removed.')

def gh(*args, check=True):
    r = subprocess.run(['gh'] + list(args), capture_output=True, text=True)
    if check and r.returncode: sys.exit('gh ' + ' '.join(args[:3]) + ' failed:\n' + (r.stderr or r.stdout)[-2000:])
    return r

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--raw', default='raw'); ap.add_argument('--first', type=int, default=2003, help='the earliest season to keep (2003 = 2002-03)')
    ap.add_argument('--tag', default='raw-data', help='the release the files are kept in')
    ap.add_argument('--dry-run', action='store_true', help='say what would be uploaded, and change nothing')
    a = ap.parse_args()
    import nba_build
    current = nba_build.current_season(a.raw, nba_build.CURRENT)[0]
    files = [nba_build.fetch(a.raw, kind, y) for y in range(a.first, current) for kind in ('pbp', 'box', 'sched')]
    print(f'{len(files)} files of the {current - a.first} finished seasons {a.first - 1}-{str(a.first)[2:]} to {current - 2}-{str(current - 1)[2:]}, {sum(os.path.getsize(f) for f in files) / 1e6:.0f} MB')
    r = gh('release', 'view', a.tag, '--json', 'assets', check=False)
    if r.returncode:
        held = {}
        if a.dry_run: print(f'the release {a.tag} does not exist yet; it would be created')
        else: gh('release', 'create', a.tag, '--title', 'Source files of the finished seasons', '--notes', NOTES, '--latest=false'); print('created the release', a.tag)
    else:
        held = {x['name']: x['size'] for x in json.loads(r.stdout).get('assets', [])}
    todo = [f for f in files if held.get(os.path.basename(f)) != os.path.getsize(f)]
    changed = [os.path.basename(f) for f in todo if os.path.basename(f) in held]
    print(f'the release holds {len(held)} files; {len(todo)} to upload' + (f' ({len(changed)} of them replace a copy of a different size: {", ".join(changed[:6])})' if changed else ''))
    if a.dry_run or not todo:
        for f in todo[:12]: print('  would upload', os.path.basename(f))
        return
    for i in range(0, len(todo), 10):   # a few at a time, so a failure names a small batch
        gh('release', 'upload', a.tag, *todo[i:i + 10], '--clobber')
        print(f'  uploaded {min(i + 10, len(todo))} of {len(todo)}')
    r = gh('release', 'view', a.tag, '--json', 'assets')
    now = {x['name']: x['size'] for x in json.loads(r.stdout).get('assets', [])}
    missing = [os.path.basename(f) for f in files if now.get(os.path.basename(f)) != os.path.getsize(f)]
    if missing: sys.exit(f'{len(missing)} files are still not in the release at the right size: {", ".join(missing[:8])}')
    print(f'the release now holds all {len(files)} files')

if __name__ == '__main__':
    main()
