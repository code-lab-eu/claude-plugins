---
name: issue-review
description: Reviews the merge request of a drupal.org issue, checks each finding on the local site, and drafts the review for the work item before any change is pushed. Use when asked to review a merge request, or an issue in Needs review.
---

# Review the merge request of an issue

The review is posted under the developer's account. Every claim in it is checked
on the local site.

## Before you start

- The checkout is on the merge request's branch, and the branch holds the
  target's head: steps 1 and 3 of `drupal-contrib:issue-development` read the
  issue, fetch the branch and push the target merged into it, per its
  *Update to the target*. A merge request that conflicts with its target is
  rerolled instead, per its *Reroll*. The review tests the branch once the
  pipeline of that push has ended; a failure the target's latest pipeline does
  not have is a finding.
- The local site runs the project's tests: from
  `drupal-contrib:ddev-drupal-core` for Drupal core, from
  `drupal-contrib:ddev-drupal-contrib` for any other project, where a site that
  exists already is updated first, per its *Update an existing site*. In a
  ddev-drupal-contrib site, run `ddev symlink-project` when the checkout root
  gains a file or directory, by an edit or a switch to another branch: the
  add-on links each top-level item on its own, and only `ddev start` relinks.

## Steps

1. Read the issue summary, whether it is a bug report, a feature request or a
   task, every comment on the issue, the merge request and its review threads.
   Search the project for every other place that is affected by the change, such
   as other calls to the same API or code that depends on the changed code. The
   step is done when each place is listed as handled by the merge request or
   not, with the reason, and each proposal or finding in an earlier comment is
   listed with its comment number, so the review builds on it instead of
   repeating it.
2. Test the merge request and its side effects on the local site. Run the
   project's tests on the merge request's branch and on the target branch.
   Confirm each finding with a throwaway test in `web/scratch/`, which
   ddev-drupal-contrib excludes from git and DDEV mounts in the container, or in
   `scratch/` in a core checkout, which ddev-drupal-core excludes:

   ```sh
   ddev phpunit web/scratch/<Name>Test.php -c web/core/phpunit.xml.dist
   ddev phpunit scratch/<Name>Test.php
   ```

   The step is done when every finding is confirmed by a test or a command.
   Delete the scratch directory once the review is posted.
3. Draft the review, following
   [Comments](../issue-development/SKILL.md#comments) in issue-development, as
   one inline thread on the merge request per finding on a line, and one comment
   on the issue:
   - **Each thread** starts with what is wrong on that line, then why, in
     Drupal's terms, such as "when an exception is thrown in a hook
     implementation". A mechanism is told as a chain of events in the order they
     happen, ending in the harm it does. The thread ends with a suggested fix; a
     serious finding always has one. A thread that depends on another line
     points to it.
   - **The issue comment** says what was reviewed and tested, the findings that
     have no line, and the verdict with the status it sets. The pipeline shows
     the tests that pass, so the comment does not list them.
   - Missing test coverage or a missing change record is the tag "Needs tests"
     or "Needs change record", set with the status.
   - An issue summary the review finds outdated is updated, not reported: draft
     the changed section only, self-contained, with comment numbers only as
     sources and each heading's text fitting the heading, such as tasks under
     *Remaining tasks*. The comment says what was updated.
   - A finding is reported by its steps and result, never by the throwaway test
     that confirmed it. A bug in the unmerged merge request needs no regression
     test. A test that covers a gap the merge request leaves is a suggested
     change.

   Review the merge request as it is now, without mentioning changes you plan to
   push. Anchor each thread on a line of the merge request's latest version,
   read again after any update or reroll; the line numbers of a local checkout
   differ. Post a thread with a JSON position on the discussions endpoint, from
   that version's `base_commit_sha`, `start_commit_sha` and `head_commit_sha`
   (`.../merge_requests/<iid>/versions`): `new_line` for an added line,
   `old_line` for a removed one, both for an unchanged one.

   ```sh
   GITLAB_HOST=git.drupalcode.org glab api --method POST \
     projects/project%2F<project>/merge_requests/<iid>/discussions --input - \
     -H 'Content-Type: application/json' <<'EOF'
   {"body": "<thread>", "position": {"position_type": "text",
     "base_sha": "…", "start_sha": "…", "head_sha": "…",
     "old_path": "<path>", "new_path": "<path>", "new_line": <line>}}
   EOF
   ```
4. When the review requests changes, the issue status becomes Needs work
   (`state::needsWork` on a work item). When it finds no problem, it sets RTBC
   (`state::rtbc`) only after a complete review and test, per drupal.org's
   [review task](https://www.drupal.org/community/contributor-guide/task/review-a-patch-or-merge-request):
   the issue title and summary describe the change as it will be merged
   (drupal.org builds the commit message from the title), every discussion
   thread is resolved, the pipeline passes, each `Needs …` tag is done, and the
   review says what was reviewed and tested. A review that is not complete
   leaves Needs review. The status is set on approval of the developer; on a
   work item, below the Planner role, with the drupalbot commands under
   [Comments](../issue-development/SKILL.md#comments) in issue-development.
5. Once the review is posted and the developer asks for the changes, make them
   with `drupal-contrib:issue-development`.
