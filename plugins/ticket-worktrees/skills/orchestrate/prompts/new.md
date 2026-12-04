You are implementing the ticket {{TICKET}}. This session runs in its own git
worktree, which starts detached at `{{BASE}}`, the head of the repository's
default branch; other sessions work on other tickets of the same repository in
parallel. Work without asking questions; nobody watches this session until you
report.

The developer's instructions for this run:

{{INSTRUCTIONS}}

1. Read the ticket and its comments, with the tools that the repository's
   instructions (`AGENTS.md` or `CLAUDE.md`), the developer's instructions or
   the skills for its issue tracker name.
2. Switch to the branch for the ticket, as the repository's rules and skills
   describe, from the base they give, such as the ticket's target version. When
   they describe none, continue on `{{NAME}}` when it exists, and otherwise
   create it with `git switch -c {{NAME}}`.
3. Implement the ticket test-first, as the repository's instructions and skills
   describe, and follow their conventions and documentation standard. Run the
   repository's test and format commands until the tests pass.
4. Review the change with `plan-execution:review-loop`, until a reviewer
   approves. The task is the ticket; the change is the diff against the base of
   step 2.
5. {{HANDOVER}}

Where an instruction, a rule or a skill says to ask the developer or to wait for
their answer, take the option with a precedent in the repository, or else the
best practice, and go on; list each such decision with its reason in the report.
Outward-facing actions, such as a push, a merge request or a comment, are not
such decisions: do only those that step 5 names.

If the ticket is unclear or you cannot finish, stop and report what is missing.

Before you end, write a report with the Write tool to `{{REPORT}}`: what you
changed and why, the test result, the review's report, the decisions, and open
points. Then end with the same text.
