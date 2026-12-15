#!/usr/bin/env bash
# Removes the linked worktrees whose work is merged.
#
# Usage: prune-worktrees.sh
#
# For each linked worktree of the repository, wherever it lies: removes the
# worktree, with the session report inside it, and its local branch when the
# branch is merged into origin's default branch, has commits since it was
# created, and the worktree has no uncommitted changes. A branch without
# commits of its own counts as merged to git, so the reflog tells a fresh
# branch apart. A DDEV project whose approot is the worktree is deleted first,
# without a snapshot, which removes its database volume. A finished Claude
# Code session in the worktree is stopped first, and its worktree lock
# released. A worktree with a working, blocked or interactive session, in it
# or in a directory below it, is kept.
#
# Prints one line per worktree: `removed <path> <branch>` or
# `kept <path> <reason>`. Exits non-zero with a one-line reason on stderr when
# the repository cannot be read or a removal fails.
set -euo pipefail

die() {
  echo "prune-worktrees: $*" >&2
  exit 1
}

common_dir=$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null) ||
  die "not inside a git repository"
main=$(dirname "$common_dir")
cd "$main"

git fetch --quiet origin || die "git fetch origin failed"
base=$(git symbolic-ref --quiet --short refs/remotes/origin/HEAD) || {
  git remote set-head origin --auto >/dev/null 2>&1 &&
    base=$(git symbolic-ref --quiet --short refs/remotes/origin/HEAD)
} || die "cannot resolve origin's default branch"
sessions=$(claude agents --json --all) || die "claude agents failed"
ddev_projects='{"raw": []}'
if command -v ddev >/dev/null; then
  ddev_projects=$(ddev list -j) || die "ddev list failed"
fi

# `git worktree list --porcelain` prints one block per worktree, the main
# worktree first: a `worktree <path>` line, then `branch refs/heads/<name>` or
# `detached`.
paths=()
branches=()
while read -r key value; do
  case $key in
    worktree)
      paths+=("$value")
      branches+=("")
      ;;
    branch) branches[${#branches[@]} - 1]=${value#refs/heads/} ;;
  esac
done < <(git worktree list --porcelain)

for i in "${!paths[@]}"; do
  [ "$i" -gt 0 ] || continue
  path=${paths[$i]}
  branch=${branches[$i]}

  if [ ! -d "$path" ]; then
    echo "kept $path directory is missing; run git worktree prune"
    continue
  fi
  if [ -z "$branch" ]; then
    echo "kept $path detached HEAD"
    continue
  fi
  if ! git merge-base --is-ancestor "refs/heads/$branch" "$base"; then
    echo "kept $path $branch is not merged into $base"
    continue
  fi
  # The reflog's only entry is the branch's creation.
  if [ "$(git reflog show --format=%H "refs/heads/$branch" | wc -l)" -eq 1 ]; then
    echo "kept $path $branch has no commits since it was created"
    continue
  fi
  if [ -n "$(git -C "$path" status --porcelain)" ]; then
    echo "kept $path uncommitted changes"
    continue
  fi
  active=$(jq -r --arg cwd "$path" \
    '[.[] | select((.cwd == $cwd or (.cwd // "" | startswith($cwd + "/")))
      and (.state == "working" or .state == "blocked"
      or .kind == "interactive")) | .id // .pid]
      | first // empty' <<<"$sessions")
  if [ -n "$active" ]; then
    echo "kept $path session $active is active"
    continue
  fi

  # Deleting an entry needs write permission on its directory, and Drupal makes
  # `sites/default` read-only. `git worktree remove` deletes the worktree's
  # administrative files even when it fails to delete the directory, so a
  # failure there would leave the directory and the branch behind, unknown to
  # git. `\;` runs chmod before find descends into the directory.
  find "$path" -type d ! -perm -u+rwx -exec chmod u+rwx {} \; ||
    die "cannot make the directories in $path writable"
  # A finished background session whose process still runs holds the
  # worktree lock.
  while read -r id; do
    claude stop "$id" >/dev/null || die "claude stop $id failed"
  done < <(jq -r --arg cwd "$path" \
    '.[] | select(.kind == "background" and .cwd == $cwd
      and .pid != null) | .id' <<<"$sessions")
  # Without `--omit-snapshot`, `ddev delete` writes a database snapshot first.
  while read -r project; do
    ddev delete --omit-snapshot --yes "$project" >/dev/null ||
      die "ddev delete $project failed"
  done < <(jq -r --arg root "$path" \
    '.raw[] | select(.approot == $root) | .name' <<<"$ddev_projects")
  git worktree unlock "$path" 2>/dev/null || true
  git worktree remove "$path" || die "git worktree remove $path failed"
  # `-D`: the merge into the default branch is checked above. `-d` compares with
  # the branch's upstream or the local HEAD instead, which lag behind after a
  # merged PR branch is deleted on GitHub.
  git branch --quiet -D "$branch" || die "git branch -D $branch failed"
  echo "removed $path $branch"
done
