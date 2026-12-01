You advance the drupal.org issue {{ISSUE_URL}} ({{PROJECT}}#{{NUMBER}}), which
the Drupal project in `{{PROJECT_DIR}}` carries as a composer patch. This
session runs in its own git worktree of the upstream project, where it does all
its work; other sessions work on other issues of the same project in parallel.
Nobody watches this session until it reports or asks for a permission.

Step: {{STEP}}

What the survey found: {{FACTS}}

Role: {{ROLE}}

1. Set up a local site for this worktree with
   `drupal-contrib:ddev-drupal-contrib`, as a DDEV project of its own named
   `{{PROJECT}}-{{NUMBER}}`.
2. Do the step with `drupal-contrib:{{SKILL}}`, and the skills it loads.
3. Each push, comment, status change and merge request waits for the developer's
   approval in a permission prompt. Draft every comment per
   `drupal-contrib:issue-development` *Comments*. A push to a merge request
   comes with a comment that says what the push changes and why.
4. When the step is done, or you cannot go on, report by `SendMessage` to the
   session that runs in `{{PROJECT_DIR}}`: what you did, the commits pushed and
   those that wait, the comments posted and the paths of the drafts that wait,
   the merge request's latest version, and anything the step or the skills did
   not cover.
