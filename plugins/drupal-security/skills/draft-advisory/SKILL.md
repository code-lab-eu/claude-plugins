---
name: draft-advisory
description: Drafts the Drupal security advisory for a confidential security work item, from the form link drupalbot posts after the `Security advisory::needed` label. Use when a Drupal security fix needs its advisory.
---

# Draft a security advisory

> Placeholder. The steps below are an outline to be worked out.

The process and its rules:
[`../../reference/workflow.md`](../../reference/workflow.md). The scoring:
[`../../reference/risk-levels.md`](../../reference/risk-levels.md).
The form:
https://www.drupal.org/drupal-security-team/security-team-procedures/drafting-a-security-advisory

## Steps

1. Find drupalbot's link to the draft form in the work item.
2. Write the fields in the chat, in the order of the form:
   - **Security risk:** the six metric values, rechecked against the final fix.
   - **Vulnerability:** the type, such as "Access bypass".
   - **Description:** two or three paragraphs: what the project does, the
     vulnerability at a high level without exploit steps, and the mitigating
     factors.
   - **Solution:** every supported branch, highest version first, naming the
     unaffected ones, and any workaround.
   - **Reported by**, **Fixed by:** drupal.org usernames.
3. The maintainer fills the form from that text and saves the draft. When the
   chrome-devtools-mcp plugin is installed, offer to fill the form in the
   maintainer's logged-in browser instead, and leave saving to the maintainer:
   - When drupal.org answers with a "Client Challenge" CAPTCHA, ask the
     maintainer to solve it in the open tab, and continue once the form shows.
   - **Security risk:** open "Show Risk calculator" and set its six selects;
     they write the vector, such as
     `AC:Basic/A:User/CI:Some/II:Some/E:Theoretical/TD:Uncommon`, into the
     field.
   - **Reported by**, **Fixed by:** enter the usernames in the field's "user
     names" input and press its "Update" button, which generates the credit list
     in the text area below it.
   - **Description**, **Solution:** the text replaces the template that prefills
     these Filtered HTML text areas.
4. Post the advisory link in the work item.

Done when the advisory link is in the work item.
