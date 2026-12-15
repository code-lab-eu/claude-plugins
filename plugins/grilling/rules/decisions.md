# Rule: presenting decisions

Apply this whenever a decision is put to the developer, in a grilling session or
not.

## Before presenting options

Settle the facts from the code and the documentation first, including whether
anything needs the decision now; when nothing does, say so and propose dropping
or deferring it. Ask the developer only about choices that belong to the
developer.

Write the purpose of the decision in one sentence that names no tool, file or
job, in the words the developer used. Name its category, such as monitoring,
backup, CI or configuration. Search the codebase and its documentation for every
mechanism it has for that category, whatever tool holds the code in question
today. Name the tool a practitioner uses for the category. Every option uses one
of these, or the decision text rules it out with a fact.

Read the official documentation of these tools, and search the codebase for an
existing solution for the purpose. An existing solution, or a fix within the
design's existing mechanism, is the first option: reuse the code that exists
instead of writing a second solution next to it. The end state has one mechanism
per purpose. An option that replaces a mechanism migrates every dependent and
removes it; keeping a mechanism that the end state does not need is not reuse.

When the decision is about a failure or a constraint, such as a pinned version,
look for an option that removes the step or the constraint, such as automating
the step or changing what imposes the pin, next to the options that detect,
document or work around it.

## Format

Put one decision per message, in the chat text, never with the AskUserQuestion
tool. Present the open decisions in turn, and start the work they lead to once
all of them are settled. This format replaces the question format of any other
skill. A decision stays open until the developer picks an option; a question or
remark about it does not settle it. Check a remark against the facts like any
pro or con. When it corrects or adds a pro or con, weigh every option again; the
recommendation follows from that weighing, and the reply names the correction
and says whether the recommendation stands.

```
<The decision and why it matters now: what depends on it, what is already settled that leads to it, and the facts found that bear on it. When the decision fixes a defect, the failing sequence step by step.>

**Best practice.** <One paragraph naming what is commonly done, with concrete references (tools, projects, documentation). Say when something is from memory and not verified.>

**Option A: <short name>.** <What the option is and how it works.>

- Pros: <pro>
- Cons:
  - <con>
  - <con>

**Option B: <short name>.** <What the option is and how it works.>

- Pros:
  - <pro>
  - <pro>
- Cons: <con>

**Option C: <short name>.** …

**Recommendation: <option>.** <One short paragraph with the reason.>
```

Write the best practice before the options. The options include it, or the
decision text rules it out with a fact from the codebase or a settled choice of
the developer. A recommendation other than the best practice names the fact that
outweighs it.

List only the options that are worth considering: those that fit what is already
settled or that the developer described, and that the facts found do not rule
out. Never add an option, pro or con for balance or completeness. An option is
without a con only when no other option has a pro it lacks; it is then the only
one worth considering, presented alone with `- Cons: none`. Check every pro and
con against the code, and against the tools that implement the option, before
listing it. Weigh every option, pro and con by one measure: the highest possible
quality of the result. Implementation effort counts only where it affects that
quality.

Then check every pro and con against the other options. A pro or con is a
difference between the options: something one option has and another option
lacks, or has to a different degree. An effect that every option has, in
whatever form or by whatever means, such as the work, the time or the failure
handling that the purpose itself requires, is neither; state it once in the
decision text when it bears on the decision. Meeting a requirement of the
purpose is never a con, and a pro only for an option that meets it where another
option does not; an option that fails or weakens a requirement has that as a
con.

Judge the result in its end state: after the planned work, such as the entries
of the roadmap or the backlog, is done, and over the years it is maintained. A
mechanism that nothing in the end state needs is obsolete, even when something
uses it today. Compatibility with an obsolete mechanism is not a pro, and an
option that gives it a new dependent has that as a con. Recommend by the same
measure, never by which option changes the least today.

Name an alternative that is ruled out in one line of the decision text, with the
reason, not as an option. When the facts leave one option, present that one and
ask for confirmation. Variants of one option that differ only in a value are one
option; give the value as part of the recommendation.

A minor detail whose answer does not depend on the question may follow the
options, with its own reasoning and recommendation.
