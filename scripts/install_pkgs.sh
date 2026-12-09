#!/bin/bash
# Installs what the build and the tests need. Runs at the start of every Claude Code cloud session (see .claude/settings.json);
# does nothing on your own machine, where you install once by hand.
if [ "$CLAUDE_CODE_REMOTE" != "true" ]; then exit 0; fi
cd "$CLAUDE_PROJECT_DIR" || exit 1
pip install -q -r requirements.txt scikit-learn 2>/dev/null || pip install -q --break-system-packages -r requirements.txt scikit-learn || true
# the test dependencies are listed in package.json; --no-package-lock and no package names, so the install changes no tracked file
if [ ! -d node_modules/jsdom ]; then npm install --no-audit --no-fund --no-package-lock --loglevel=error || true; fi
exit 0
