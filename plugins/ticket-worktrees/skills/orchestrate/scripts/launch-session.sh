#!/usr/bin/env bash
# Starts a background Claude Code session in a ticket's worktree.
#
# Usage:
#   launch-session.sh [--plugin-dir <dir>]... <name> fix <pr>
#   launch-session.sh [--plugin-dir <dir>]... <name> new <keep|publish> \
#     <ticket> [<instructions file>]
#
# Run create-worktree.sh first. The session starts from the main checkout with
# `--worktree <name>`, which opens the existing `.claude/worktrees/<name>`.
# Each `--plugin-dir` is passed on to the session, such as for a trial of a
# plugin in development; without it the session loads the installed plugins.
#
# The session writes its report to `.ticket-report.md` at the root of its
# worktree, because Claude Code confines the session's writes to that
# worktree. The entry create-worktree.sh adds to the repository's
# `info/exclude` keeps the report out of commits. A report of an earlier run
# is removed before the launch.
#
# - `fix`: review fix of PR <pr>, on branch <name>; the prompt is
#   `prompts/fix.md`. Sonnet at medium effort; the session commits, pushes
#   and swaps the PR labels. Allow rules scoped to the branch and the PR
#   approve those commands, so the auto mode classifier cannot stop the
#   handback.
# - `new`: greenfield work on <ticket>, an ID or URL; the prompt is
#   `prompts/new.md` with the developer's instructions from the instructions
#   file, and the handover from `prompts/handover-<keep|publish>.md`. Opus at
#   xhigh effort.
#   - `keep`: ask rules make every `git commit` and `git push` wait for the
#     developer's approval in a permission prompt, also in auto mode.
#   - `publish`: the session commits, pushes and opens the merge request;
#     allow rules approve those commands.
#
# On success prints `session <id> <name> <mode>`, where <id> is the short id
# `claude attach`, `claude logs` and `claude stop` take. On a refused case
# prints one line with the reason to stderr and exits non-zero.
set -euo pipefail

die() {
  echo "launch-session: $*" >&2
  exit 1
}

usage="usage: launch-session.sh [--plugin-dir <dir>]... <name> fix <pr> | <name> new <keep|publish> <ticket> [<instructions file>]"

plugin_args=()
while [ "${1:-}" = --plugin-dir ]; do
  [ "$#" -ge 2 ] || die "$usage"
  [ -d "$2" ] || die "plugin directory '$2' does not exist"
  plugin_args+=(--plugin-dir "$(cd "$2" && pwd)")
  shift 2
done

[ "$#" -ge 2 ] || die "$usage"
name=$1
mode=$2
shift 2
[[ $name =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]] ||
  die "name '$name' is not letters, digits, '.', '_' and '-'"
case $mode in
  fix)
    [ "$#" -eq 1 ] || die "$usage"
    pr=$1
    [[ $pr =~ ^[0-9]+$ ]] || die "mode fix needs a PR number"
    ;;
  new)
    [ "$#" -ge 2 ] && [ "$#" -le 3 ] || die "$usage"
    handover=$1
    ticket=$2
    instructions_file=${3:-}
    [[ $handover == keep || $handover == publish ]] ||
      die "handover '$handover' is not keep or publish"
    [ -z "$instructions_file" ] || [ -f "$instructions_file" ] ||
      die "instructions file '$instructions_file' does not exist"
    ;;
  *) die "mode '$mode' is not fix or new" ;;
esac

skill_dir=$(cd "$(dirname "$0")/.." && pwd)
common_dir=$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null) ||
  die "not inside a git repository"
main=$(dirname "$common_dir")
cd "$main"
[ -d ".claude/worktrees/$name" ] ||
  die "$name: .claude/worktrees/$name does not exist; run create-worktree.sh"

report="$main/.claude/worktrees/$name/.ticket-report.md"
# The replacements are quoted: unquoted, bash 5.2 replaces each `&` in them
# with the placeholder.
prompt=$(<"$skill_dir/prompts/$mode.md")
prompt=${prompt//\{\{REPORT\}\}/"$report"}
if [ "$mode" = fix ]; then
  prompt=${prompt//\{\{TICKET\}\}/"$name"}
  prompt=${prompt//\{\{PR\}\}/"$pr"}
else
  base=$(git symbolic-ref --quiet --short refs/remotes/origin/HEAD) ||
    die "cannot resolve origin's default branch"
  instructions="None beyond this prompt."
  [ -z "$instructions_file" ] || instructions=$(<"$instructions_file")
  handover_text=$(<"$skill_dir/prompts/handover-$handover.md")
  prompt=${prompt//\{\{TICKET\}\}/"$ticket"}
  prompt=${prompt//\{\{NAME\}\}/"$name"}
  prompt=${prompt//\{\{BASE\}\}/"$base"}
  prompt=${prompt//\{\{HANDOVER\}\}/"$handover_text"}
  # Last, so that no `{{…}}` in the developer's text is replaced.
  prompt=${prompt//\{\{INSTRUCTIONS\}\}/"$instructions"}
fi
rm -f "$report"

args=(--bg --worktree "$name" --name "$name" "${plugin_args[@]}")
if [ "$mode" = fix ]; then
  args+=(--model sonnet --effort medium
    --allowedTools "Bash(git add:*)" "Bash(git commit:*)"
    "Bash(git push origin $name)" "Bash(gh pr edit $pr *)")
elif [ "$handover" = keep ]; then
  args+=(--model opus --effort xhigh --settings
    "{\"permissions\":{\"ask\":[\"Bash(git commit:*)\",\"Bash(git push:*)\"]}}")
else
  args+=(--model opus --effort xhigh
    --allowedTools "Bash(git add:*)" "Bash(git commit:*)" "Bash(git push:*)"
    "Bash(gh pr create *)" "Bash(glab mr create *)"
    "Bash(GITLAB_HOST=* glab mr create *)")
fi

# `--allowedTools` takes a variable number of values; `--` ends them so the
# prompt is not read as a tool name.
output=$(claude "${args[@]}" -- "$prompt" 2>&1) ||
  die "$name: claude --bg failed: $(tail -n 1 <<<"$output")"

# `claude --bg` prints `backgrounded · <id> · <name>`.
id=$(sed -n 's/^backgrounded · \([0-9a-f]*\) · .*/\1/p' <<<"$output")
[ -n "$id" ] || die "$name: no session id in claude --bg output: $output"

echo "session $id $name $mode"
