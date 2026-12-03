You advance the drupal.org issue {{ISSUE_URL}} ({{PROJECT}}#{{NUMBER}}), behind
the composer patch {{PATCH}} that the Drupal project in `{{PROJECT_DIR}}`
carries. This session runs in its own git worktree of the upstream project,
where it does all its work; other sessions work on other issues of the same
project in parallel. Nobody watches this session until it reports or asks for a
permission.

Step: {{STEP}}

What the survey found: {{FACTS}}

Role: {{ROLE}}

1. When the step runs or changes code, such as a review, a test or a fix, set up
   a local site for this worktree, as a DDEV project of its own named
   `{{PROJECT}}-{{NUMBER}}` with each `_` replaced by `-`: with
   `drupal-contrib:ddev-drupal-core` for Drupal core, and with
   `drupal-contrib:ddev-drupal-contrib` for any other project.
2. Do the step with `drupal-contrib:{{SKILL}}`, and the skills it loads. A
   reviewer's remark is a claim to check: verify its premise before you act on
   it, and report when it does not hold.
3. Each push, comment, status change and merge request waits for the developer's
   approval in a permission prompt. Draft every comment per
   `drupal-contrib:issue-development` *Comments*, in `.advance-patches/` of this
   worktree. A push to a merge request comes with a comment that says what the
   push changes and why.
4. When the step is done, or you cannot go on, report by `SendMessage` to the
   session `{{COORDINATOR}}`: what you did, the commits pushed and those that
   wait, the comments posted and the absolute paths of the drafts that wait, the
   merge request's latest version, and anything the step or the skills did not
   cover.
