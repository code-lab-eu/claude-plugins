---
name: ddev-drupal-contrib
description: Sets up or updates the local DDEV site of a checkout of a Drupal contrib module or theme, such as a drupal.org issue fork, with the ddev-drupal-contrib add-on, keeping every file it creates out of the project's repository. Use when starting work on a contrib project checkout, with or without a local site, or when asked to set up ddev-drupal-contrib.
---

# Set up ddev-drupal-contrib in a contrib checkout

The project belongs to its maintainers, who choose their own tooling. The site
is local to this machine: nothing it creates is committed, and no file the
project tracks is changed.

## Before you start

- The working tree is clean (`git status --porcelain` prints nothing), so that
  every untracked file afterwards is a setup artifact.
- If the project tracks a `.ddev/` directory, its maintainers use DDEV: keep
  their configuration, skip step 1 and leave `/.ddev/` out of step 2. Put local
  changes in `.ddev/config.local.yaml`, which DDEV ignores.
- Name the DDEV project after the module's machine name, with hyphens for
  underscores: the project name becomes the site's hostname. When `ddev list`
  already shows a project of that name, such as another checkout or a worktree
  of the same module, add a suffix, as in `<machine-name>-security`, or
  `<machine-name>-2x` for a worktree of `2.x`. In a project that tracks
  `.ddev/`, set the name with `name:` in `.ddev/config.local.yaml`.
- DDEV finds a project by walking up from the current directory to the first
  `.ddev/`. In a worktree nested in a checkout that has a DDEV project, such as
  `<checkout>/.claude/worktrees/<name>`, `ddev config` would reconfigure the
  parent project. Create the worktree's own `.ddev/config.yaml` first:

  ```sh
  mkdir -p .ddev && printf 'name: %s\n' <machine-name>-<suffix> > .ddev/config.yaml
  ```

## Steps

1. Configure DDEV and add the add-on:

   ```sh
   ddev config --project-type=drupal11 --docroot=web --project-name=<machine-name> \
     --web-environment-add=COMPOSER_NO_BLOCKING=1
   ddev add-on get ddev/ddev-drupal-contrib
   ```

   CI on git.drupalcode.org sets `COMPOSER_NO_BLOCKING=1`, so Composer installs
   a dependency version that has a security advisory, as a supported branch may
   require. Without it, `ddev poser` fails on such a dependency. In a project
   that tracks `.ddev/`, set it under `web_environment:` in
   `.ddev/config.local.yaml`.

2. Exclude the setup files locally, in `.git/info/exclude`, which every worktree
   of the clone shares:

   ```sh
   printf '%s\n' '# ddev-drupal-contrib' /.ddev/ /web/ /vendor/ /recipes/ \
     /.editorconfig /.gitattributes /.gitignore \
     /phpstan.neon /phpstan-baseline.neon /phpcs.xml.dist \
     >> "$(git rev-parse --git-common-dir)/info/exclude"
   ```

   `ddev poser` scaffolds core's `.editorconfig`, `.gitattributes` and
   `recipes/` into the checkout root, and `ddev symlink-project` writes a
   `.gitignore` when the project has none. `ddev phpstan` writes `phpstan.neon`
   and `phpstan-baseline.neon`, and `ddev phpcs` and `ddev phpcbf` write
   `phpcs.xml.dist`, when the project has none. Leave out any of these paths the
   project tracks; an exclude has no effect on tracked files. Skip the step when
   the exclude file already holds these lines, as for a worktree of a clone that
   has a site.

3. Build the site:

   ```sh
   ddev start
   ddev poser
   ddev symlink-project
   ddev config --update
   ddev restart
   ```

   `ddev poser` installs the project's `require-dev` along with core, through a
   temporary `composer.contrib.json` that it removes afterwards.
   `ddev config --update` sets the PHP version that matches the installed core.

4. Verify:
   - `git status --porcelain` prints nothing. A tracked file listed as modified
     was overwritten by core scaffolding: restore it with
     `git checkout -- <file>`.
   - A test of the project passes, e.g. `ddev phpunit tests/src/Kernel`, with
     the path relative to the checkout root. When the project has no
     `phpunit.xml(.dist)`, CI uses core's configuration, which fails on warnings
     and risky tests: add it, as in
     `ddev phpunit tests/src/Kernel -c web/core/phpunit.xml.dist`.

## Update an existing site

CI installs the newest versions that `composer.json` allows, and the add-on's
commands download the current scripts of CI, which an older release of the
add-on can fail on. A site built earlier can therefore give other results than
CI. At the start of each task that uses the site, and when a switch to another
branch or a merge changes `composer.json`, repeat steps 1 to 4 with the site's
current project name. In step 4, `git status --porcelain` lists no file that it
did not list before the update.

`ddev poser` removes Drush and every other package `drupal-contrib:install-site`
added: when the task needs the installed site or one of these packages, run that
skill after the update.

## Never

- Commit or push a setup file, or add one to the project's `.gitignore`.
- Leave a dependency for the local site in the project's `composer.json`.
- Import or copy another checkout's database into this site: install a fresh one
  with `drupal-contrib:install-site`, which holds the database rules.
- Change the project's CI, PHPUnit, PHPCS or PHPStan configuration to suit the
  local site.
