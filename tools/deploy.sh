#!/bin/bash
# tools/deploy.sh "What changed": commits everything to main and puts dist/ on the live page (gh-pages branch).
# Run tools/build.py and tests/run.sh first. A second argument is added to the end of the commit message.
set -e -o pipefail; cd "$(dirname "$0")/.."; [ -n "$1" ] || { echo 'usage: tools/deploy.sh "What changed"'; exit 1; }
M="$1"; [ -n "$2" ] && M="$M

$2"
git fetch -q origin '+refs/heads/*:refs/remotes/origin/*'
# another session may have added a piece meanwhile: uploading now would take it off the live page
git merge-base --is-ancestor origin/main HEAD || { echo 'NOT uploaded: main has newer work. Commit, run "git merge origin/main" (catalog/*.json: take either side, the build renews them), then tools/build.py, tests/run.sh and this again.'; exit 1; }
git add -A; git status --short | head -20; git diff --cached --quiet || git commit -q -m "$M"
git push origin HEAD:main 2>&1 | tail -1
# gh-pages holds exactly what is in dist/, without the test piece
touch dist/.nojekyll; X=$(mktemp -u); export GIT_INDEX_FILE="$X"; D=$(git rev-parse --absolute-git-dir)
(cd dist && git --git-dir="$D" --work-tree=. add -A -f . && git --git-dir="$D" --work-tree=. rm -q --cached --ignore-unmatch pieces/_test.json.gz)
T=$(git write-tree); unset GIT_INDEX_FILE; rm -f "$X"
P=""; git rev-parse -q --verify origin/gh-pages >/dev/null && P="-p origin/gh-pages"
C=$(git commit-tree "$T" $P -m "$M"); git push origin "$C:refs/heads/gh-pages" 2>&1 | tail -1
# GitHub takes one to ten minutes; wait until the live page really is this build
U=https://musicteachergulfport.github.io/solo-practice/
for i in $(seq 1 ${WAIT:-20}); do sleep 5; if curl -s --compressed "$U?v=$RANDOM$i" | cmp -s - dist/index.html && curl -s --compressed "${U}find.json?v=$RANDOM$i" | cmp -s - dist/find.json; then echo "live: $U"; exit 0; fi; done
echo "pushed, but not live yet: check the Pages run on GitHub (Actions), then compare again"
