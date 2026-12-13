---
name: review-loop
description: Reviews a change with a fresh reviewer sub-agent per round until one approves, and keeps settled findings from coming back. Use when a change made without the developer watching needs an independent review before it is committed.
---

# Review a change until a fresh reviewer approves

The session that runs the loop is the caller. Each round, a fresh reviewer
sub-agent reviews the whole change; the caller, or a worker sub-agent it starts,
handles the findings. The loop ends when a reviewer approves the change: it
returns `APPROVED`, or findings that are all nits, and the verification commands
pass after the caller handles them.

## 1. Write the reviewer brief

Copy `${CLAUDE_SKILL_DIR}/reviewer-brief.md` to `<scratchpad>/review/brief.md`
and fill in its placeholders. Every fact in it is one read from its source: the
task's documents, the repository's instructions (`AGENTS.md`, `CLAUDE.md`), the
skills that apply and the CI configuration. Under "Excluded", list every note,
draft, report and handover the session that made the change wrote inside the
checkout, such as `docs/notes/`. The brief holds no reasoning of that session:
the reviewer judges the change, not the argument for it.

## 2. Run the rounds

Start a fresh reviewer sub-agent for each round; never resume a finished one
with SendMessage, as it brings back its whole context. Its prompt is a few
lines: the brief to read, the round number, and its own scratchpad directory,
`<scratchpad>/review/round-<n>/`. It returns `APPROVED` or numbered findings,
each marked `blocking` or `nit`.

On findings:

1. Check each finding against the code and its cited rule or precedent, and its
   mark against the brief's definition of a nit. Apply it, or decline it with
   the reason. Decline a finding that adds code or a test for a case that the
   task does not require and that neither the code nor a probe shows to occur.
   Applying every such finding grew one change from +202/−11 to +546/−22 lines
   over 11 rounds. A worker sub-agent that does the fixes gets the findings
   verbatim with the notes below.
2. When a class of defect recurs, fix the whole class across the change at once,
   such as a map of every documented claim to the test that covers it, instead
   of the instances reported. Fixing one instance per round kept one change in
   review for 13 rounds.
3. When a fix changes a behaviour or a term, grep for every description of it
   (comments, documentation, messages, tests) and bring them all in line.
4. Before the next round, add each declined finding, and each finding that
   reverses an earlier round, to "Settled" in the brief, with its outcome and
   reason. A reviewer raises a settled point again only with a new fact; when
   one does, weigh the fact, not the repetition. Without "Settled", one change
   took 19 rounds, with a declined finding raised three times.
5. Run the verification commands and record the added and removed lines of the
   diff against its base. When every finding of the round is a nit and the
   commands pass, the reviewer has approved the change and the loop ends;
   otherwise start the next round. Rounds started after a nits-only round each
   found 1–2 more wording or style findings and kept one change in review for
   two more rounds of 10–12 minutes.

## 3. Report

Per round: the findings, and for each its mark and whether it was applied or
declined, with the reason; then the added and removed lines of the diff against
its base after the round's fixes. The final round's `APPROVED`, or its nits and
the result of the verification commands.
