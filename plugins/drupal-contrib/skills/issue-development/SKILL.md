---
name: issue-development
description: Develops a change for a drupal.org issue in its public issue fork, creates the fork and the issue branch when they are missing, reads the issue and the reviewers' remarks, adds commits on top of other contributors' work and pushes them as a fast-forward. Use when asked to implement, start work on or do an iteration on an issue or work item, address a reviewer's remark, backport a change to another branch, or commit, push or rebase on an issue fork.
---

# Develop a change for an issue in its issue fork

The merge request branch is shared history: it holds the commits of everyone who
worked on the issue, and many contributors may be working from it. Every commit
already on the fork's branch stays as it is. New commits go on top of the fork's
remote head, so each push is a fast-forward. The one exception is a
[reroll](#reroll) of a merge request that conflicts with its target branch.

Asking for an iteration, a change or a backport on an issue is the developer's
instruction to commit it and push it to the fork as the steps below describe:
the developer reviews it in the merge request. Creating the merge request and
posting a comment still wait for the developer to ask.

Comments are posted under the developer's account; see [Comments](#comments).

## Before you start

- `glab` is logged in to git.drupalcode.org:
  `GITLAB_HOST=git.drupalcode.org glab auth status` succeeds. Otherwise the
  developer runs `glab auth login --hostname git.drupalcode.org`. Pass
  `GITLAB_HOST=git.drupalcode.org` to every `glab` command, as `glab` defaults
  to gitlab.com.
- The developer's drupal.org account is linked to git.drupalcode.org, and an SSH
  key is on that profile.
- The checkout is a clone of the project or of the issue fork, and
  `git status --porcelain` prints nothing. When it lists a file, stop and show
  the list to the developer. Personal files belong in `.git/info/exclude`.
- The issue shows its fork as `<project>-<number>`. The fork's SSH URL is
  `git@git.drupal.org:issue/<project>-<number>.git`, and its branches start with
  `<number>-`. When the fork is already a remote, such as `origin`, use that
  remote's name for `<project>-<number>` below.

## Steps

1. Read the issue with its comments. For a work item on git.drupalcode.org, with
   the number from its URL:

   ```sh
   GITLAB_HOST=git.drupalcode.org glab issue view <number> -R project/<project> --comments
   ```

   For an issue on drupal.org, read the issue page. Then find the merge request,
   whose source branch starts with `<number>-`, and read it:

   ```sh
   GITLAB_HOST=git.drupalcode.org glab mr list -R project/<project> --search <number>
   GITLAB_HOST=git.drupalcode.org glab mr view <iid> -R project/<project> --comments
   ```

   When several merge requests are open, ask which one. The target branch is the
   merge request's target. For an issue without a merge request, it is the
   issue's version: the work item label `v<target>-dev`, such as `v3.x-dev` for
   `3.x`, or the Version field on drupal.org. When the issue names no version,
   ask. Note the other branches the issue asks the change for, such as a
   backport under Remaining tasks or in a comment.
2. Make sure the fork exists and the developer can push to it. The fork exists
   when `git ls-remote git@git.drupal.org:issue/<project>-<number>.git`
   succeeds; "The project you were looking for could not be found" means it does
   not. Create it on a work item with the `/do:fork` command:

   ```sh
   GITLAB_HOST=git.drupalcode.org glab issue note <number> -R project/<project> -m '/do:fork'
   ```

   The command holds no prose, so [Comments](#comments) does not apply to it.
   drupalbot answers with a "Fork created" note; repeat `git ls-remote` until it
   succeeds. On an issue on drupal.org, the developer creates the fork with
   "Create issue fork".

   Check push access with the developer's role on the fork:

   ```sh
   GITLAB_HOST=git.drupalcode.org glab api projects/issue%2F<project>-<number> \
     | jq .permissions.project_access.access_level
   ```

   30 or higher means the developer can push. A lower level or `null` means no
   push access: on a work item, post `/do:access` the same way as `/do:fork`,
   and repeat the check until it prints 30. On an issue on drupal.org, the
   developer clicks "Get push access". A `git push --dry-run` is no check: the
   server refuses a push in its pre-receive hook, which a dry run never reaches.
3. Add the fork as a remote named `<project>-<number>`, unless `git remote`
   already lists it, fetch it, and fetch the target branch from the project:

   ```sh
   git remote add <project>-<number> git@git.drupal.org:issue/<project>-<number>.git
   git fetch <project>-<number>
   git fetch git@git.drupal.org:project/<project>.git <target>
   ```

   When the issue has a merge request, switch to its source branch with
   `git switch <branch>`, which creates the local branch, tracking the fork's,
   when it does not exist yet. When the branch does not hold the target's head,
   because `git merge-base --is-ancestor FETCH_HEAD <project>-<number>/<branch>`
   fails, bring it up to date before any change or test, per
   [Update to the target](#update-to-the-target).

   Without a merge request, look for a fork branch that starts with `<number>-`.
   Such a branch is usable as it is when it holds no commit that is not on the
   target:

   ```sh
   git merge-base --is-ancestor <project>-<number>/<branch> FETCH_HEAD
   ```

   When that fails, `git log --oneline FETCH_HEAD..<project>-<number>/<branch>`
   lists the commits the branch adds to the target. Use the branch when they are
   work on the issue. When they are the history of another project branch, such
   as the default branch that `/do:fork` starts its branch from, or when the
   fork has no `<number>-` branch, start the branch from the target and push it:

   ```sh
   git switch -c <number>-<words> FETCH_HEAD
   git push -u <project>-<number> <number>-<words>
   ```

   `<words>` are a few words from the issue title in lowercase, joined by
   hyphens, such as `3615365-respect-submission-limit`.
4. Make the change with `drupal-contrib:drupal-upstream-code`: load it before
   writing any code, comment or test. Checks run on the local site from
   `drupal-contrib:ddev-drupal-core` for Drupal core, or from
   `drupal-contrib:ddev-drupal-contrib` for any other project, where a site that
   exists already is updated first, per its *Update an existing site*. In a
   ddev-drupal-contrib site, run `ddev symlink-project` when the checkout root
   gains a file or directory, by an edit or a switch to another branch: the
   add-on links each top-level item on its own, and only `ddev start` relinks.
   The step is done when the skill's precedent report covers every construct in
   the diff, code and comments alike.
5. Commit with a plain message that says what the commit does, such as
   `Address PHPStan warnings`, with no prefix and no issue number.
6. Bring in commits pushed to the fork in the meantime, check that only your
   commits are new, and push. When the branch has a merge request, first load
   `drupal-contrib:wait-pipeline` and record its pipeline, with the path
   `project/<project>`.

   ```sh
   git fetch <project>-<number>
   git rebase --rebase-merges --autostash <project>-<number>/<branch>
   git log --oneline --first-parent <project>-<number>/<branch>..HEAD
   git push <project>-<number> <branch>
   ```

   The rebase moves only the commits that are not on the fork yet, and `git log`
   lists exactly those. `--rebase-merges` keeps a merge of the target branch as
   a merge; without it, the rebase replays the target's commits onto the branch.
   `--first-parent` lists such a merge without the target's commits it brings
   in. Uncommitted changes the developer keeps in the tree are stashed for the
   rebase and come back after it.
7. Verify: the push is accepted. `! [rejected]` with `fetch first` means the
   fork moved: repeat step 6. "You are not allowed to push code to this project"
   means the developer has no push access yet; see step 2.
8. When the developer asks for the merge request, create it from the fork's
   branch into the target branch, with drupal.org's default title and
   description:

   ```sh
   GITLAB_HOST=git.drupalcode.org glab mr create -R project/<project> \
     --head issue/<project>-<number> -s <branch> -b <target> \
     -t 'Resolve #<number> "<issue title>"' -d 'Closes #<number>' --yes
   ```

   Then name the other branches noted in step 1 to the developer, and offer to
   start each with [Backport to another branch](#backport-to-another-branch).
9. When the branch has a merge request, wait for its pipeline with
   `drupal-contrib:wait-pipeline`. When it fails, fix the failing job in a new
   commit.

   When the merge request adds or changes a `*Test.php` file, the pipeline has a
   manual `test-only changes` job. It reverts every file that is not a test to
   the target branch and runs the changed tests: public evidence of what the
   tests do against the unchanged code. It may fail without failing the
   pipeline. The Drupal Association asks to run it only when strictly needed. It
   is needed for a bug fix, to show that the tests detect the bug, and for a
   refactoring that adds tests for the code it refactors, to show that they pass
   before and after it. For such a merge request, run it once the pipeline
   succeeds when the push changed a file the job keeps:

   ```sh
   git diff --name-only <project>-<number>/<branch>@{1} HEAD \
     | grep -E 'tests/|composer\.json|\.info\.yml|phpunit\.xml|\.gitlab-ci\.yml'
   ```

   or when none of the merge request's pipelines has a run of it yet. The list
   holds pipelines of the fork as well, so each is read in its own project:

   ```sh
   for p in $(GITLAB_HOST=git.drupalcode.org glab api projects/project%2F<project>/merge_requests/<iid>/pipelines \
     | jq -r '.[] | "\(.project_id)/pipelines/\(.id)"'); do
     GITLAB_HOST=git.drupalcode.org glab api "projects/$p/jobs?scope[]=success&scope[]=failed" \
       | jq -r '.[] | select(.name == "test-only changes") | .web_url'
   done
   ```

   Play the job, wait for it in the background, and read its result, with `<id>`
   the pipeline id the script printed:

   ```sh
   GITLAB_HOST=git.drupalcode.org glab api 'projects/project%2F<project>/pipelines/<id>/jobs?scope[]=manual' \
     | jq '.[] | select(.name == "test-only changes") | .id'
   GITLAB_HOST=git.drupalcode.org glab ci trigger <job id> -R project/<project>
   GITLAB_HOST=git.drupalcode.org glab ci trace <job id> -R project/<project> > /dev/null
   GITLAB_HOST=git.drupalcode.org glab api projects/project%2F<project>/jobs/<job id> \
     | jq -r '.status, .web_url'
   ```

   `glab ci trace` exits with 0 whatever the job's result. Report the job's URL
   and status: the tests of a bug fix fail on the unchanged code, those of a
   refactoring pass. When the job passes on a bug fix, the tests do not
   reproduce the bug: change them in a new commit until they fail on the
   unchanged code. The exception is a fix in a file the job keeps, under
   `tests/` or in `composer.json`, an `.info.yml` file, `phpunit.xml` or
   `.gitlab-ci.yml`; name it in the report.

   The step is done when the pipeline succeeds and the result of its
   `test-only changes` job, when the job is needed, is reported.

## Update to the target

Commits on the target branch can invalidate a merge request without conflicting
with it, so a merge request that is behind its target is updated before it is
changed or tested. The update is pushed: it saves everyone who works on the
merge request from doing it again. Merge the target into the branch, which keeps
the commits on the fork as they are:

```sh
git fetch <project>-<number>
git fetch git@git.drupal.org:project/<project>.git <target>
git switch <branch>
git merge --ff-only <project>-<number>/<branch>
git merge --no-edit FETCH_HEAD
```

Then push per step 6 and follow step 9. When the merge stops on a conflict, run
`git merge --abort` and [reroll](#reroll) instead.

## Reroll

When the merge request conflicts with its target branch, rebase the branch onto
the target and push it with a lease on the head you fetched, per drupal.org's
[Rebase a merge request](https://www.drupal.org/docs/develop/git/using-gitlab-to-contribute-to-drupal/rebase-a-merge-request).
A merge request that is only behind its target, without a conflict, is not
rebased but [updated](#update-to-the-target).

```sh
git fetch <project>-<number>
git fetch git@git.drupal.org:project/<project>.git <target>
git switch <branch>
git merge --ff-only <project>-<number>/<branch>
git rebase FETCH_HEAD
git push --force-with-lease=<branch>:$(git rev-parse <project>-<number>/<branch>) \
  <project>-<number> <branch>
```

The fast-forward puts the local branch on the fork's head; it fails when the
branch holds commits that are not on the fork yet: push those first, per step 6.
Resolving a conflict is writing code: load `drupal-contrib:drupal-upstream-code`
before the first one, keep the merge request's behaviour, and run the tests the
conflicting files have. A commit that comes out empty, because the target
already holds its change, is dropped; name it in the comment. A rejected push
means someone pushed after your fetch: start again from the fetch. GitLab keeps
the earlier versions of the merge request. Then follow step 9, and draft a
comment that says the merge request is rebased onto `<target>`, with each
conflict and how it was resolved.

## Backport to another branch

When the developer asks for the change on another branch, such as `2.x`, the
work happens in a worktree of its own, beside the checkout, with a local site
built from that branch's dependencies. The checkout and its site stay on their
branch. `git worktree list` shows whether the worktree exists from an earlier
backport to that branch.

Start a branch from the project's current `<target>`, named after the merge
request branch with the target appended, in a new worktree, or with
`git switch -c` in the existing one, and push it to the fork:

```sh
git fetch git@git.drupal.org:project/<project>.git <target>
git worktree add -b <branch>-<target> ../<checkout>-<target> FETCH_HEAD
cd ../<checkout>-<target>
git push -u <project>-<number> <branch>-<target>
```

`<checkout>` is the checkout's directory name. Set up the worktree's site, per
step 4, when it has none, and run every command for the branch in the worktree,
as in `cd ../<checkout>-<target> && ddev phpunit …`.

Apply the change of the merge request you backport from, open or merged:

```sh
GITLAB_HOST=git.drupalcode.org glab mr diff <iid> -R project/<project> --raw | git apply --3way
```

The diff starts at the merge base, so it holds the issue's change and nothing
the branch merged in from its target. `git status` shows a conflicting file as
`UU`. Resolve it for the code on the new branch and `git add` it. Resolving a
conflict is writing code: load `drupal-contrib:drupal-upstream-code` before the
first one. The precedent report covers the resolved conflicts and the commits
only this branch has; for the code applied unchanged, it cites the merge request
you backport from. Then follow steps 4 to 9 on the new branch, with
`-b <target>` in step 8.

While the merge request you backport from is open, each commit pushed to it goes
to every backport branch as well. In each backport worktree, run
`git cherry-pick <commit>` and follow steps 6 to 9. A commit that only one
branch needs, such as one for a dependency version of that branch, stays on that
branch.

## Comments

drupal.org's
[AI policy](https://www.drupal.org/docs/develop/issues/issue-procedures-and-etiquette/policy-on-the-use-of-ai-when-contributing-to-drupal)
requires a disclosure at the end of every comment and issue summary that AI
helped write. Draft each in the format of where it is posted:

- **An issue on drupal.org** takes HTML through a line-break filter, not
  Markdown, per drupal.org's
  [text format tips](https://www.drupal.org/filter/tips): paragraphs separated
  by a blank line, `<code>` for code, `<a href="…">` for a merge request,
  `[#<number>]` for an issue and `[#<number>-<comment>]` for a comment. Save the
  draft as a `.html` file.
- **A work item, or a thread on a merge request**, takes GitLab Markdown. Save
  the draft as a `.md` file.

End each draft with the disclosure line the project's `AGENTS.md` prescribes,
verbatim, such as Drupal core's `Generated with the help of an LLM.`; when it
prescribes none, end it with this placeholder for the developer's own statement:

```
AI disclosure: <write what AI was used for>
```

A review is one post: its inline threads on the merge request carry no
disclosure of their own, as reviewers on GitLab do not repeat it per thread; the
review's issue comment carries it.

Never cite a line number in the text of a comment or an issue summary: GitLab's
diff views number the lines of a merge request differently, and a line number
goes stale with the next commit to the branch. Name a place in a file by its
function or method, and anchor a comment on a line of the merge request as an
inline thread.

Post it only after the developer has replaced any placeholder with their own
words and asks for it. Before posting, read the comments posted since the draft
was written: a new one, such as the developer's own reply, can overtake it. On a
work item:

```sh
GITLAB_HOST=git.drupalcode.org glab issue note <number> -R project/<project> \
  -m "$(cat <draft file>)"
```

The command prints the comment's URL. Report it. On an issue on drupal.org, the
developer posts it: drupal.org has no API to post a comment or change an issue.

Changing the labels of an existing work item takes the Planner role or higher on
the project. Below that role, the author and the assignees can still change the
title and the description, but GitLab ignores their label changes without an
error; anyone else gets a 403 for all of them. What the developer's role does
not allow, a
[drupalbot command](https://www.drupal.org/drupalorg/gitlab-custom-commands) in
a comment does, posted the same way. The label commands take labels of every
kind, several at once:

```
/do:label ~state::needsReview ~category::bug ~"Needs tests"
/do:unlabel ~state::needsWork
```

`/do:description` replaces the whole description with everything that follows it
in the comment. Post it as a comment of its own, followed by the current
description with the change made in it.

## Never

- Force-push to the fork, or rebase the merge request onto the target branch,
  other than a [reroll](#reroll).
- Amend, squash, rebase or drop a commit that is already on the fork, other than
  a [reroll](#reroll).
