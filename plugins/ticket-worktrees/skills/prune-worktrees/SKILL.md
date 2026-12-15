---
name: prune-worktrees
description: Removes the linked git worktrees of a repository whose branch is merged into origin's default branch, with their local branches and DDEV projects. Use when asked to prune, remove or clean up merged worktrees.
allowed-tools: Bash(${CLAUDE_SKILL_DIR}/prune-worktrees.sh)
---

# Prune merged worktrees

Run `${CLAUDE_SKILL_DIR}/prune-worktrees.sh` from any checkout of the
repository. It prints `removed <path> <branch>` or `kept <path> <reason>` per
linked worktree, and on failure exits non-zero with a one-line reason; report
that reason to the developer.

Report the `removed` lines in one sentence; mention a `kept` line only when its
reason is not "not merged into <default branch>", "detached HEAD", "uncommitted
changes" or "no commits since it was created".
