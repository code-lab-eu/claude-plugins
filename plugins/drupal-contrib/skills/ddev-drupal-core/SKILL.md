---
name: ddev-drupal-core
description: Sets up a local DDEV site for a checkout or git worktree of Drupal core, such as a drupal.org issue fork of core, with the ddev-drupal-core-dev add-on, keeping every file it creates out of core's repository. Use when starting work on a Drupal core checkout or worktree that has no local site of its own yet.
---

# Set up ddev-drupal-core-dev in a core checkout

Each core checkout or worktree gets a DDEV project of its own, so its site runs
its own code and parallel sessions do not share a database. The site is local to
this machine: nothing it creates is committed, and no file core tracks is
changed. The
[ddev-drupal-core-dev](https://github.com/justafish/ddev-drupal-core-dev)
add-on runs core from its git checkout as the project root, with plain
`composer install`, SQLite instead of a database container, and Chromium for
functional JavaScript and Nightwatch tests.

## Before you start

- The working tree is clean (`git status --porcelain` prints nothing), so that
  every untracked file afterwards is a setup artifact.
- Name the DDEV project `drupal-<suffix>`, such as `drupal-3635501` for the
  worktree of issue 3635501: the project name becomes the site's hostname, and
  DDEV rejects `_` in it. Check `ddev list` for a clash.
- DDEV finds a project by walking up from the current directory to the first
  `.ddev/`. In a worktree nested in a checkout that has a DDEV project, such as
  `<checkout>/.claude/worktrees/<name>`, `ddev config` would reconfigure the
  parent project. Create the worktree's own `.ddev/config.yaml` first:

  ```sh
  mkdir -p .ddev && printf 'name: %s\n' drupal-<suffix> > .ddev/config.yaml
  ```

## Steps

1. Configure DDEV, install core's dependencies and add the add-on, in the
   checkout root:

   ```sh
   ddev config --project-name=drupal-<suffix> --omit-containers=db \
     --disable-settings-management
   ddev composer install
   ddev add-on get justafish/ddev-drupal-core-dev
   ```

   The add-on writes a `.gitignore` that ignores itself and the site files
   (`/.ddev`, `/vendor`, `/sites/default/settings.php`, `/sites/default/files`,
   `test_output`), copies `core/.env` for the tests, runs `yarn` in `core/` and
   restarts DDEV.
2. Exclude the throwaway test directory that `drupal-contrib:issue-review` uses,
   in `.git/info/exclude`, which every worktree of the clone shares:

   ```sh
   printf '%s\n' '# ddev-drupal-core' /scratch/ \
     >> "$(git rev-parse --git-common-dir)/info/exclude"
   ```

   Skip the step when the exclude file already holds these lines.
3. Install the site: `ddev drupal install standard`. `ddev drupal list` shows
   the add-on's other commands, such as the lint commands that core's CI runs.
4. Verify:
   - `git status --porcelain` prints nothing. Add an untracked setup file it
     lists to `.git/info/exclude`.
   - A test passes, such as `ddev phpunit core/modules/user/tests/src/Kernel`.
     The add-on's `phpunit` command passes `-c core` itself, so every path is
     relative to the checkout root.

## Never

- Commit or push a setup file, or add one to a file core tracks.
- Run `ddev composer require` or `ddev composer update`: they change core's
  `composer.json` and `composer.lock`.
- Copy another checkout's `.ddev/`, `vendor/` or `composer.local.json` into this
  one: each holds paths and settings of that checkout.
- Export, import, snapshot or copy the site's database, or keep one for a later
  task: it holds only test data, and every change must work on a fresh install.
  Count no existing site's state in favour of an option, such as where to run a
  task.
