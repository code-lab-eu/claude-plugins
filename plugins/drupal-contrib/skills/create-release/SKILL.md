---
name: create-release
description: Creates a release of a drupal.org contrib project - proposes the version, drafts the release notes, pushes the git tag and fills the release form on drupal.org. Use when asked to release or tag a new version of a contrib module or theme, or to draft its release notes.
---

# Create a release of a contrib project

A release is permanent: once its page is saved on drupal.org, the page cannot be
deleted and the tag cannot be moved. Until then a wrong tag can still be
deleted. The developer approves the version, commit and notes before the tag is
pushed, and saves the release form themselves.

A release that fixes a vulnerability covered by a security advisory follows the
[security release process](https://www.drupal.org/drupal-security-team/security-team-procedures/security-issue-release-process)
instead: its commits, tag and release page wait for the release window agreed
with the Drupal Security Team. When the commits contain such a fix, stop and
tell the developer.

## Before you start

- The checkout is a clone of the project itself, not of an issue fork, and
  `git status --porcelain` prints nothing.
- `glab` is logged in to git.drupalcode.org:
  `GITLAB_HOST=git.drupalcode.org glab auth status` succeeds.
- The checkout has a DDEV project with PHP 8.2 or higher, which `ddev start`
  starts. Without one, set it up with `drupal-contrib:ddev-drupal-contrib`. It
  runs [drupalorg-cli](https://github.com/mglaman/drupalorg-cli), so nothing is
  installed on the host.

## Steps

1. Find the previous release and the commit to release. Fetch the release branch
   and the tags, and read the published releases:

   ```sh
   git fetch origin --tags
   curl -sL https://updates.drupal.org/release-history/<project>/current \
     | grep -oE '<(supported_branches|version)>[^<]+'
   ```

   The previous release is the highest `<version>` on the release branch,
   without the `-dev` ones. Take it from this list, not from `git tag`: a tag
   can exist without a release. For the first release of a branch, it is the
   highest one on the branch it started from. A project without any release has
   none: write its notes in step 4 without the generator. The commit is the head
   of the release branch, `origin/<branch>`, unless the developer names another.
   Its pipeline has to have succeeded:

   ```sh
   GITLAB_HOST=git.drupalcode.org glab api \
     "projects/project%2F<project>/pipelines?sha=<commit>"
   ```

   Report a failed or missing pipeline and wait for the developer's answer.

2. Propose the version, with the reason, from the commits in
   `git log <previous>..<commit>`. Read the diff as well: a commit type such as
   `fix:` does not show that a change breaks an API. The tag has the form
   `<major>.<minor>.<patch>`, with `-alpha<N>`, `-beta<N>` or `-rc<N>` for a
   pre-release, or `8.x-<major>.<minor>` on an `8.x-*` branch. A project that
   changes from `8.x-*` to semantic versioning starts at a higher major version:
   `4.0.0` after `8.x-3.5`. The rules are in the
   [release naming conventions](https://www.drupal.org/docs/develop/git/git-for-drupal-project-maintainers/release-naming-conventions).

3. When the developer agrees to the version, create the tag locally. The
   generator in the next step finds the change records by the name of the tag.

   ```sh
   git tag <version> <commit>
   ```

   When `git cat-file -t <previous>` prints `tag`, the project uses annotated
   tags: add `-m`, with a message in the form of the previous tag's.

4. Draft the release notes from the change log that drupalorg-cli generates. The
   download stays in the web container's `/tmp`:

   ```sh
   ddev exec curl -fsSL -o /tmp/drupalorg.phar \
     https://github.com/mglaman/drupalorg-cli/releases/latest/download/drupalorg.phar
   ddev exec php /tmp/drupalorg.phar maintainer:release-notes \
     <previous> <version> --format=html
   ```

   - Replace "Add a summary here" with what matters to a site owner: what
     changed, who is affected, and what they have to do when they update. Put
     anything that needs action, such as a changed API, a changed default or a
     dropped Drupal core version, under its own heading. Describe the change in
     behaviour, not the commit.
   - Compare the change log with `git log <previous>..<version>`, and correct
     it: the category and the contributors come from the issue and the commit
     message. A test committed as `feat:` is listed as a feature, and a commit
     without an issue number or `By:` lines can miss its contributors.
   - Use the HTML that the "Filtered HTML" text format allows, such as `<h3>`,
     `<ul>`, `<a>`, `<code>` and `<table>`. Drupal.org escapes the content of
     `<code>` itself: write `->` there, not `-&gt;`.
   - Link an issue of a project whose queue is on git.drupalcode.org by its full
     URL. The form's `[#1234]` syntax finds issues on drupal.org only.

   Write the short description too: one line of plain text, which the project
   page shows next to the download.

5. Show the developer the version, the commit, the release types ("Bug fixes",
   "New features"), the short description and the notes. When a change is needed
   that moves the commit, delete the local tag with `git tag -d <version>` and
   return to step 1.

6. When the developer approves, push the tag:

   ```sh
   git push origin <version>
   ```

7. Fill the release form, at
   `https://www.drupal.org/node/add/project-release/<nid>`. The `<nid>` is
   printed by:

   ```sh
   curl -sL 'https://www.drupal.org/api-d7/node.json?field_project_machine_name=<project>' \
     | jq -r '.list[0].nid'
   ```

   Without the chrome-devtools-mcp plugin, give the developer the URL and the
   value of each field, and continue with step 8. With it, open the form in the
   browser:

   1. When drupal.org shows its sign-in page or a "Client Challenge" CAPTCHA,
      ask the developer to complete it in the open tab, and continue once the
      form shows.
   2. Select `<version>` under "Release branch or tag". The list holds every tag
      without a release, so an old tag can be the only option: when `<version>`
      is not in it, stop and report that.
   3. When the checkbox "This release will not be covered for security
      advisories" shows, for a stable release of a project without that
      coverage, ask the developer to decide on it. Then click "Next".
   4. Check that the page says "Making tagged release from `<version>`". Fill
      "Release notes" and "Short description", and tick the release types. Keep
      the text format, and leave "Security update" unticked.
   5. Click "Preview", compare the rendered notes with the approved ones, and
      ask the developer to check the page and click "Save".

8. When the developer has saved the form, wait until the release history of step
   1 lists `<version>`. Drupal.org publishes the page after it has packaged the
   files, usually within 10 minutes and at most about an hour.

   For the first release of a branch, check that `<supported_branches>` in the
   release history includes it, such as `2.0.` for `2.0.0`. When it does not,
   the developer ticks "Supported" for it at
   `https://www.drupal.org/node/<nid>/edit/releases`.

Done when the release history lists the version. Report the URL of the release,
`https://www.drupal.org/project/<project>/releases/<version>`.
