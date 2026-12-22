---
name: advance-patches
description: Surveys the upstream issues behind the composer patches a Drupal project carries, decides the step that moves each issue toward a merge, runs each step in a background session in the upstream checkout, and keeps the patch entries in line with upstream. Use when asked to advance, iterate on or check the state of a project's patches, or of one of them.
argument-hint: "[<package> | <issue URL>]"
---

# Advance the issues behind a project's patches

A patch carries upstream work that is not finished: a merge request or patch on
a drupal.org issue that is not yet in a release. Every patch costs maintenance
on each update, so the goal of each one is its own removal. Advancing an issue
is the next step that brings it closer to a merge: a review, an answer to a
reviewer's remark, a reroll, or a test.

This session is the coordinator. It runs in the Drupal project that carries the
patches, and changes nothing upstream itself:

1. The [survey](#1-survey) finds the next step of each patch in scope:
   `$ARGUMENTS` names one package or issue; without it, every patch.
2. The developer [selects](#2-select) the issues to advance.
3. One [background session](#3-start-the-issue-sessions) per issue does the step
   in the upstream checkout, with the drupal-contrib issue skills, and reports
   back.
4. The coordinator [collects](#4-collect) the reports and updates the
   [patch entries](#patch-entries).

## Before you start

- The project uses `cweagans/composer-patches`. The patches are in
  `extra.patches` of `composer.json`, or in the file that `extra.patches-file`
  names. Patch files live in the directory those entries reference.
- `GITLAB_HOST=git.drupalcode.org glab auth status` succeeds; otherwise the
  developer runs `glab auth login --hostname git.drupalcode.org`. Reads of
  public issues and merge requests also work without it, with `curl` on
  `https://git.drupalcode.org/api/v4/`.
- The developer's username: `GITLAB_HOST=git.drupalcode.org glab api user`. It
  is the same as on drupal.org.
- The directory that holds the upstream checkouts: from the developer's
  instructions, such as their `CLAUDE.md`. When they name none, ask.
- The limit of active issue sessions: from the developer's instructions; 3 when
  they set none. A session is active from its start until the developer has
  posted or dropped its drafts. The developer's review is the bottleneck: the
  limit keeps work ready for review without a backlog that waits on them.

## 1. Survey

For each patch entry, collect the facts below into one table, one row per entry.
Read every source; a status from the patch description or an earlier run is
stale.

Find the issue of each entry first, then collect the upstream facts of every
issue at once with the survey script, into a directory in the scratchpad:

```sh
python3 -I ${CLAUDE_SKILL_DIR}/survey.py <directory> <project>:<number> ...
```

It writes `<project>-<number>.json` per issue: the queue, the issue with its
status, summary and every comment, and each merge request with how it was found
(from the issue fork, related to the work item, or mentioning the number), its
versions, commits, merge status, commits behind its target, head pipeline,
unresolved threads and approvals, whether its target branch has CI and that
branch's latest pipeline, and for a merged one the fixing commit and the
releases that contain it. A line marked `FAILED` names an issue to read by hand,
per the sources below.

- **Entry:** the package, the version in `composer.lock`, the description, and
  the source: a fixing commit's `.diff`, a merge request diff URL, a patch file
  on drupal.org, or a file in the project with its header.
- **Issue:** the project and number, from the issue URL in the description, the
  file header or the file name. The project is the package name without
  `drupal/`, and `drupal` for `drupal/core`; never infer it from the number, as
  numbers repeat across projects since the queues move to GitLab. An entry with
  no issue is a local change: its step is to file one with
  `drupal-contrib:issue-queue`, or the developer keeps it as a project patch.
- **Issue state:** whether the queue is on drupal.org or migrated, per
  `drupal-contrib:issue-queue` *Before you start*. On drupal.org, read the issue
  with `curl -s 'https://www.drupal.org/api-d7/node.json?nid=<number>'`:
  `field_issue_status` (see [Statuses](#statuses)), `field_issue_version`,
  `field_issue_assigned`, `changed`, and the comments, each at
  `https://www.drupal.org/api-d7/comment/<id>.json`. On a work item, read it per
  `drupal-contrib:issue-development` step 1; the status is its `state::` label.
- **Merge requests:** each merge request from the issue fork
  `issue/<project>-<number>`, whatever its branch, with its state, author,
  latest version (`.../merge_requests/<iid>/versions`), `detailed_merge_status`,
  head pipeline status, and the unresolved review threads with their last note.
  A merge request that only mentions the number may belong to another issue:
  read it before counting it. Note patches attached to the issue after the last
  merge request version.
- **Carried version:** which merge request version or patch the project carries,
  and whether newer work exists upstream.
- **Fixed:** for a merged merge request, the fixing commit and the releases that
  contain it:
  `glab api projects/project%2F<project>/repository/commits/<sha>/refs?type=tag`.
  Whether the version in `composer.lock` contains it.
- **Our part:** what the developer did on the issue: the merge request they
  opened, the commits they authored (`.../merge_requests/<iid>/commits`), and
  their comments and reviews, with dates. Classify their commits as
  [minor or substantive](#roles).
- **Next step:** from [Next step](#next-step).

The step is done when every entry has every column filled, or the reason it
cannot be, such as an issue that does not resolve.

Report the table to the developer, sorted by next step, with the issue URLs, and
a count per next step.

## 2. Select

The developer picks the issues to advance in this run, in the order to start
them. Rows whose next step is to wait get no session. Steps in the Drupal
project alone, such as carrying the fixing commit or a newer version, go to
[Collect](#4-collect) directly.

## 3. Start the issue sessions

One session per issue, in its own git worktree of the upstream project's
checkout, `<checkouts>/<project>`: a background session edits only inside a
worktree, and the worktrees let the issues of one project run in parallel while
the checkout itself stays as the developer left it.

Before the first session, clone each missing checkout of the selection from
`git@git.drupal.org:project/<project>.git`, and add `.advance-patches/` and
`.claude/worktrees/` to its `.git/info/exclude`. `claude --bg` refuses a
directory that is not trusted, and the trust cannot be read beforehand: list
every checkout of the selection for the developer at once, and ask them to start
`claude` once in each one they have not trusted yet.

Start the selected issues in their order until the [limit](#before-you-start) of
active sessions is reached; [Collect](#4-collect) starts the next one. For each
issue:

1. Find the coordinator's session name, for the issue session's report: the
   first line of `ListAgents`.
2. Decide the developer's role on the issue per [Roles](#roles): whether they
   may set RTBC, and why.
3. Write the brief to `<checkout>/.advance-patches/<number>.md`, from
   `${CLAUDE_SKILL_DIR}/session-prompt.md` with each `{{…}}` filled: the patch
   entry, the step, the survey's facts for the issue (status, merge request and
   version, the remarks or threads the step addresses, with links), the role,
   the skill, `issue-review` for a review and `issue-development` for any
   change, and the coordinator's session name. Quote a reviewer's remark with
   its link and ask for the step; never prescribe the solution to it. Every
   other fact in the brief is one read from its source, not an assumption.
4. A substantive step, such as tests for Needs tests or a remark that changes
   behaviour across files, runs through `plan-execution:orchestrate`, for a
   fresh reviewer before the developer sees the change. Write the plan to
   `<checkout>/.advance-patches/<number>-plan.md`: the brief as its preamble,
   with the issue branch and the plain commit message form of
   `drupal-contrib:issue-development` step 5, and one phase per remark or
   requested change, each with the project's tests and the checks its GitLab CI
   runs as verification commands. A phase for a remark first verifies the
   remark's premise on the local site, and stops to report when it does not
   hold. No `Review:` entry: the pushes wait for the developer.
5. Start the session in the worktree `<checkout>/.claude/worktrees/<number>`,
   with the brief or, for a substantive step, the plan:

   ```sh
   cd <checkout> && claude --bg --worktree <number> --name <project>-<number> \
     --settings ${CLAUDE_SKILL_DIR}/session-settings.json \
     -- "Read <checkout>/.advance-patches/<number>.md and do what it says."
   cd <checkout> && claude --bg --worktree <number> --name <project>-<number> \
     --settings ${CLAUDE_SKILL_DIR}/session-settings.json \
     -- "/plan-execution:orchestrate <checkout>/.advance-patches/<number>-plan.md"
   ```

   `session-settings.json` makes each push, comment, status change and merge
   request wait for the developer's approval in a permission prompt. The session
   writes its drafts to `.advance-patches/` in its worktree.

Show the developer the table of sessions: name, issue URL, step. They follow the
sessions with `claude agents`, and attach with `claude attach <name>` to one
that waits for an approval.

## 4. Collect

Each session reports by `SendMessage`. For each report:

- When upstream now has a version the project does not carry, carry it per
  [Patch entries](#patch-entries), and leave the change uncommitted for the
  developer.
- Once the developer has posted or dropped every draft and the session's commits
  are pushed, clean up its worktree: `ddev delete` in the worktree, then
  `claude rm <id>` for every session that used it, the first one last.
  `claude agents --json --all` lists them, also the finished ones. `claude rm`
  removes the worktree; `git worktree remove` fails on the lock that
  `claude --bg --worktree` holds. The session is no longer active: start the
  next selected issue per
  [Start the issue sessions](#3-start-the-issue-sessions).

The run is done when every session has reported and every patch entry of the
survey's steps is updated. Report per issue: what was done, the URLs of what was
posted, what still waits for the developer, and the patch entries changed.

## Next step

Take the first row that matches.

| Upstream state | Next step |
|---|---|
| Merged, in a release the version constraint allows | Update the package and remove the patch. |
| Merged, in no release yet | Carry the fixing commit. |
| Closed as duplicate | Follow the issue it duplicates. |
| Closed otherwise, not merged | Report to the developer; the patch becomes a project patch or goes. |
| Postponed on another issue | Advance that issue first. |
| Postponed (maintainer needs more info) | Answer the question with what the project shows, such as steps to reproduce. |
| Only patches, no merge request | Open a merge request from the latest patch, which drupal.org lists as a way to [get an issue addressed sooner](https://www.drupal.org/docs/develop/issues/issue-procedures-and-etiquette/getting-an-issue-addressed-sooner): minor work. |
| Merge request conflicts with its target | Reroll per `drupal-contrib:issue-development` *Reroll*: minor work. |
| Pipeline fails, with errors in files the merge request changes or in a job the target branch's latest pipeline passes | Fix the failing job. Coding standards and static analysis fixes are minor work. A failure the target branch has as well is the target's: report it, with no step for the merge request. |
| Needs work, with remarks from someone else that are not addressed | Address the remarks, then set Needs review. |
| Needs work after our review | Wait for the author, and report their last activity: a takeover is the developer's call, and makes us an author. |
| Needs review, and we are not its main author | Review it with `drupal-contrib:issue-review`. |
| Needs review, and we are its main author | Wait for another reviewer. |
| RTBC | Wait for the maintainer. |
| Active, with no merge request or patch | Push the carried change as a merge request. |

An issue assigned to someone else, or with a recent comment that someone works
on it, gets no change from us: drupal.org's
[assigning guidelines](https://www.drupal.org/docs/develop/issues/fields-and-other-parts-of-an-issue/assigning-ownership-of-issues)
say to ask before working on it. A comment that only asks for progress is no
step: drupal.org asks
[not to bump issues](https://www.drupal.org/docs/develop/issues/issue-procedures-and-etiquette/getting-an-issue-addressed-sooner).

Independent of the issue's step: when upstream has a newer version than the
project carries, review the difference and carry the new version, per
[Patch entries](#patch-entries).

## Roles

The
[issue status field](https://www.drupal.org/docs/develop/issues/fields-and-other-parts-of-an-issue/issue-status-field)
documentation: "You should not generally mark an issue RTBC when you're the sole
or main author", while "having previously contributed code to an MR does not
disqualify someone from marking the issue RTBC" on an issue with several authors
and reviewers. The developer's part per issue decides what we may do:

- **Minor work** keeps the developer a reviewer: a reroll whose conflict
  resolutions keep the behaviour, an update to the target branch, coding
  standards, static analysis, typo and documentation fixes, and turning a patch
  into a merge request unchanged. This follows community practice; the
  documentation names no such list. The review that sets RTBC names this work.
- **Substantive work** makes the developer an author: any change to behaviour,
  tests or API. The main author of the change sets Needs review, never RTBC.
- After our review set Needs work, the fixes are the author's. Changing them
  ourselves makes us an author of that change.

## Statuses

drupal.org `field_issue_status` values and the `state::` labels of a migrated
queue, per
[GitLab issues for drupal.org projects](https://www.drupal.org/docs/develop/issues/gitlab-issues-for-drupalorg-projects).
On a work item, a draft merge request also means Needs work, a ready one Needs
review, and an approval RTBC; a closed work item carries its reason in a
comment.

| Value | Status | Label |
|---|---|---|
| 1 | Active | `state::accepted` |
| 13 | Needs work | `state::needsWork` |
| 8 | Needs review | `state::needsReview` |
| 14 | Reviewed & tested by the community | `state::rtbc` |
| 15 | Patch (to be ported) | `state::toBePorted` |
| 2 | Fixed | `state::fixed` |
| 4 | Postponed | `state::postponed` |
| 16 | Postponed (maintainer needs more info) | |
| 7 | Closed (fixed) | `state::closed` |
| 3 | Closed (duplicate) | `state::closed` |
| 5 | Closed (won't fix) | `state::closed` |
| 6 | Closed (works as designed) | `state::closed` |
| 17 | Closed (outdated) | `state::closed` |
| 18 | Closed (cannot reproduce) | `state::closed` |

## Patch entries

A patch's content must not change under its checksum: a change fails every
install, a production deploy included, until someone commits a fix. Reference
the upstream change by URL only when its content is fixed:

1. The fixing commit, once merged:
   `https://git.drupalcode.org/project/<project>/-/commit/<full sha>.diff`. A
   shortened SHA returns 404.
2. A patch file attached to the drupal.org issue.

Carry an open merge request as a file in the project's patch directory, named
`<project>-<number>-<short head sha>.patch`, downloaded from
`https://git.drupalcode.org/project/<project>/-/merge_requests/<iid>/diffs.diff?diff_id=<id>`
with the `id` from `.../merge_requests/<iid>/versions.json`. Never reference a
merge request URL from `composer.json`: GitLab renders the diff on each request,
and `merge_requests/<iid>.diff` follows every push. Start the file with a header
that names the issue, the merge request and its version, and says to switch to
the fixing commit once it is merged.

Before carrying a newer version, diff it against the carried file and review
every changed line; act on what changed, such as a renamed configuration key or
a new update hook. Then dry-run it against the installed package:
`patch --dry-run -p1 -d <install path> < <patch>`.

Removing a patch, changing its source, and the reinstall that applies it follow
the project's own composer instructions, such as a project skill.
