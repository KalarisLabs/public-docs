---
title: "peer-review — AI agent skill for research writing"
description: "Prepare evidence-bounded, constructive peer-review drafts and structured manuscript assessments."
keywords: ["peer review", "manuscript review", "reporting guidelines", "academic publishing"]
---

# `peer-review`

**Category:** [research-writing](/research-agent-skills/skills#research-writing) · **License:** MIT · **Version:** 2.2 · **Includes scripts**

**Tags:** peer review, manuscript review, reporting guidelines, academic publishing

## When to use it

Prepare evidence-bounded, constructive peer-review drafts and structured manuscript assessments. Use for authorized review of scientific manuscripts, protocols, preprints, or research proposals; reporting-guideline selection; claim–evidence checks; methods, statistics, reproducibility, ethics, figure/table, and citation critique; or revision-response planning. Also covers the former scholar-evaluation skill: qualitative developmental review of scholarly works and low-stakes rubric audits (never for ranking people).

## Example requests

Ask your agent in plain language, for example:

- *"I've been invited to review a Nature Communications manuscript on single-cell atlas integration. Can you help me draft my referee report?"*
- *"I'm a reviewer for BMJ Open and have the editor's invitation. The paper is a stratified cluster RCT of a school-based vaccination reminder (manuscript_v1.docx and supplement S1.pdf are saved locally). The abstract says the intervention 'reduced HPV vaccine hesitancy by 30%', but the primary outcome in the registry entry looks like uptake. Help me work out which reporting guideline applies and whether the claims match the evidence. I don't want anything uploaded anywhere."*
- *"Our grant resubmission got three reviewer reports back and I have to write the rebuttal. Reviewer 2 says our mixed-effects model ignores clustering by site and wants a sensitivity analysis. Help me plan how to respond to each comment point by point."*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill peer-review

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills peer-review
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `research-writing` category with `/plugin install research-writing@research-agent-skills`.

## Related

- [`hci-paper-writing`](/research-agent-skills/skills/hci-paper-writing)
- [`paper-card`](/research-agent-skills/skills/paper-card)
- [`cell-press`](/research-agent-skills/skills/cell-press)
- [`citation-verification`](/research-agent-skills/skills/citation-verification)
- [`reproducibility-statement`](/research-agent-skills/skills/reproducibility-statement)
- [`scientific-writing`](/research-agent-skills/skills/scientific-writing)
- [`rebuttal-and-response-to-reviewers`](/research-agent-skills/skills/rebuttal-and-response-to-reviewers)
- [`research-grants`](/research-agent-skills/skills/research-grants)
- [Write a research paper with AI](/research-agent-skills/guides/write-a-research-paper)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/peer-review/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
