---
name: issue-queue
description: Searches a drupal.org project's issue queue for an existing issue, drafts a new issue in Drupal's issue summary template, files it as a work item on git.drupalcode.org, waits for its merge request's auto-merge, and updates its labels after the merge. Use when asked whether an issue exists, to draft or file an issue, to wait for an auto-merge, or to close or relabel one.
---

# Search, draft and file drupal.org issues

An issue is public and goes out under the developer's account. The developer
reviews every draft before it is filed.

## Before you start

- Find where the project's issue queue lives:

  ```sh
  curl -sL -o /dev/null -w '%{url_effective}\n' \
    https://www.drupal.org/project/issues/<project>
  ```

  `https://git.drupalcode.org/project/<project>/-/work_items` means the queue is
  migrated to GitLab work items: every step below applies. Any other URL, such
  as `https://classic.drupal.org/project/issues/<project>`, means it is still on
  drupal.org: search it there, draft the issue, and the developer files it.
  Search with WebFetch on that URL with `?text=<term>&status=All`, and retry a
  503 or a timeout. Do not use `curl` for the search: it gets a "Client
  Challenge" page with HTTP 200 and no results. That search returns nothing for
  a term joined by `.` or `-`, such as `toolbar-tray`: search the bare word,
  `tray`.
- The issues of a deprecated core module are moved to the contributed project
  that continues it, such as `toolbar`: search that queue as well as `drupal`.
- For a migrated queue, `glab` is logged in to git.drupalcode.org:
  `GITLAB_HOST=git.drupalcode.org glab auth status` succeeds. Pass
  `GITLAB_HOST=git.drupalcode.org` to every `glab` command.

## Steps

1. Search titles and descriptions, once for each term: the class or method name,
   the error message, and the problem in plain words.

   ```sh
   GITLAB_HOST=git.drupalcode.org glab api \
     "projects/project%2F<project>/issues?search=<term>&state=all&per_page=100"
   ```

   Report each match with its number, title, state and version label. A closed
   match may have fixed the problem on another branch: a change that ports it is
   a backport of that issue. An open match covers the problem when its proposed
   resolution includes the fix, also when it does not mention the problem
   itself. The work then belongs in that issue: instead of a new issue, draft a
   comment on it with the new facts, per
   [Comments](../issue-development/SKILL.md#comments) in issue-development. The
   step is done when every term is searched and every open match is read and
   judged this way.
2. Draft the issue in Drupal's issue summary template, in the format, with the
   disclosure and the code references that
   [Comments](../issue-development/SKILL.md#comments) in issue-development
   prescribes for where the queue lives. Give each section that carries content
   its heading: Problem/Motivation and Proposed resolution always; Steps to
   reproduce, Remaining tasks, User interface changes, API changes and Data
   model changes only when the issue has something to say under them. Size the
   summary to the change: for a lint or CI fix, a few sentences under each
   heading.
   - On a work item, each heading is a `###` heading.
   - On drupal.org, each heading is the HTML element drupal.org's template
     pre-fills; Steps to reproduce is an `<h4>` under Problem/Motivation:

     ```html
     <h3 id="summary-problem-motivation">Problem/Motivation</h3>
     <h4 id="summary-steps-reproduce">Steps to reproduce</h4>
     <h3 id="summary-proposed-resolution">Proposed resolution</h3>
     <h3 id="summary-remaining-tasks">Remaining tasks</h3>
     <h3 id="summary-ui-changes">User interface changes</h3>
     <h3 id="summary-api-changes">API changes</h3>
     <h3 id="summary-data-model-changes">Data model changes</h3>
     ```

   - A backport names its original issue and commit in the title or the first
     sentence.
   - State each fact with how it was checked.
3. Choose the labels from those a recent open issue of the project carries, such
   as `category::task,code,priority::normal,state::accepted,v3.x-dev`: a
   `category::`, a component, a `priority::`, `state::accepted` for a new issue,
   and the version as `v<branch>-dev`.

   ```sh
   GITLAB_HOST=git.drupalcode.org glab issue list -R project/<project> \
     --per-page 5 --output json | jq -r '.[].labels | join(",")'
   ```

4. Show the draft, title and labels to the developer, and file the issue only
   when they have replaced any disclosure placeholder and approve:

   ```sh
   GITLAB_HOST=git.drupalcode.org glab issue create -R project/<project> \
     --title '<title>' --description "$(cat <draft file>)" \
     --label '<labels>' --no-editor --yes
   ```

   The command prints the work item's URL. Report it. When the developer is not
   a member of the project, GitLab files the issue without the labels and
   reports no error: read them back with `glab issue view`, and set missing ones
   with `/do:label`, per [Comments](../issue-development/SKILL.md#comments) in
   issue-development.

## After the merge

When the developer has set the merge request to auto-merge and asks to wait for
it, poll it until `state` is `merged`:

```sh
GITLAB_HOST=git.drupalcode.org glab api projects/project%2F<project>/merge_requests/<iid>
```

Stop and report to the developer when `merge_when_pipeline_succeeds` is `false`,
when `head_pipeline.status` is `failed` or `canceled`, or when
`detailed_merge_status` is none of `mergeable`, `ci_must_pass`,
`ci_still_running`, `checking`, `unchecked`, `preparing` and
`approvals_syncing`. These only wait for checks; any other status needs someone
to act, such as `requested_changes`.

A merge request with `Closes #<number>` closes the work item when it is merged,
but leaves its `state::` label. When the developer asks, replace that label,
whichever it is, with `state::fixed`; below the Planner role, with the drupalbot
commands under [Comments](../issue-development/SKILL.md#comments) in
issue-development. Read the item's labels first:

```sh
GITLAB_HOST=git.drupalcode.org glab issue view <number> -R project/<project>
GITLAB_HOST=git.drupalcode.org glab api -X PUT \
  "projects/project%2F<project>/issues/<number>" \
  -f remove_labels='<current state:: label>' -f add_labels='state::fixed'
```
