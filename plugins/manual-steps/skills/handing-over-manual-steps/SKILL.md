---
name: handing-over-manual-steps
description: How to write the steps that the developer runs by hand - one list in execution order, each command as typed on its host, shell variables between steps, and the steps not yet done repeated at the end. Use when giving the developer commands or web-interface steps to run, such as a command that needs a credential the agent lacks or a page of a cloud console.
---

# Handing over manual steps

The developer runs the steps that need access the agent lacks, such as a
credential the agent lacks, `sudo` on a server, or a page of a web interface
that no agent tool reaches; a build that a CI tool of the agent can start is
started by the agent, and so is a check that needs no extra access, unless a
later step of the list depends on it.

## The list

- One complete list in execution order, with real values and no
  cross-references. The developer runs it from top to bottom, so every
  instruction is a step at its place in the order, nothing stands outside the
  list, and a check that a later step depends on is a step with its expected
  output. A step that runs what a change in the repository holds, such as a CI
  build that fetches the default branch, comes after a step that pushes the
  change.
- Each step states only its outcome: no fallbacks, UI click paths or
  explanations of routine tasks.
- Consecutive commands share one code block. Each command is under a
  `# 1. what it does` comment and starts with `$ `.
- A command that runs on a server is written as typed in a shell on that host,
  and its comment names the host, such as `# 3. web1: reload the web server`.
- A step without a command is a `**2.**` paragraph between the blocks; a step in
  a web interface gives the URL of the page where it is done, with no
  punctuation directly after it.
- A value that a later step needs is kept in a shell variable by the step that
  prints it, such as `KEY_ID=$(…)`, or `read -r TOKEN` for a secret, which shows
  the paste. Later steps use it as `"${VAR:?}"`.
- A secret that its source shows only once is used and stored in its permanent
  place, such as a CI credential, in the steps right after the one that creates
  it.

**1.** Create a fine-grained personal access token with read access to the
contents of `example-org/site` at
<https://github.com/settings/personal-access-tokens/new>

```bash
# 2. paste the token
$ read -r TOKEN
# 3. store the token as a secret of the deploy repository
$ gh secret set SITE_READ_TOKEN --repo example-org/deploy --body "${TOKEN:?}"
```

## Later messages

The output of a step shows that the steps before it are done. A list that
replaces an earlier one says so, and names the steps of that list that are still
valid.

Done when the last message holds every step not yet done, each in the form
above.
