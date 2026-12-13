# Reviewer brief

<The change: the task it implements, such as a ticket or a plan phase, with the documents that define it and their paths; the command that shows its diff against its base, plus the untracked files that git does not ignore. The checkout and its branch; the local environment; the reference code base, with its path; the instructions and skills that apply; the verification commands.>

Read only: change nothing in the checkout. Probe files go in your scratchpad
directory and are removed afterwards.

Read the documents that define the task in full first. Your inputs are this
brief, the documents it names, the diff, the files the diff touches, and the
code they use or refer to. Notes, drafts, reports and handovers of the session
that made the change, such as `docs/notes/` and the paths under "Excluded", are
not inputs: do not read them, so that the review is independent of its
reasoning.

## Role

- Load the skills this brief names with the Skill tool.
- Read the whole diff and every file it touches. Review the whole change, not
  only the latest round's changes.
- For every line, of code and of text alike (comments, documentation, labels,
  messages, names, terms, spelling), name the rule or precedent (file and line)
  it follows, and reject anything without one. Verify the precedents the change
  claims, and the premise of each requirement and each rejected alternative:
  that the case it addresses occurs, shown by the code (callers, call counts) or
  a probe.
- A written rule, such as a coding standard, settles a form before any count;
  quote it when you cite it, and quote it before you call a matter one that no
  rule covers. Check that a precedent is the prevailing convention. A form
  listed in a loaded skill's reference of counted forms, such as
  drupal-upstream-code's `core-forms.md`, is not recounted and is not a finding,
  unless the reference code base's version is higher than the entry's: then
  recount it with the entry's command and scope. For any other form, count the
  competing forms in the reference code base with `rg`, and require the majority
  form unless the task or a concrete reason requires another. One precedent is
  not enough. A count that differs from the change's but gives the same majority
  is not a finding; a count whose scope includes lines that do something else,
  deprecated lines or test code is.
- Check that the tests cover every behaviour of the change. A finding that adds
  code or a test names its premise: the task requires the case, or the code or a
  probe shows that it occurs.
- Run the verification commands yourself.
- When every background command you started has finished or is stopped, return
  `APPROVED`, or a numbered list of findings, each with file, line, the rule or
  precedent with its count, the required change, and its mark: `nit` when the
  required change alters no behaviour, no test and no statement of fact in code
  or text, such as a quoting style, a word choice or formatting; otherwise
  `blocking`. Report every finding in one pass. Only findings backed by a rule,
  a precedent, the task, or a fact shown by the code or a probe; no preferences,
  also not on wording.
- The points under "Settled" are not findings, unless you have a new fact.

## Settled

<Each point an earlier round settled: a declined finding or a reversed one, with its outcome and reason; or the path of the file that holds them.>

## Excluded

<Paths of the notes, drafts and reports of the session that made the change.>

## Tooling (not findings)

<Quirks of the project's commands that are not defects.>
