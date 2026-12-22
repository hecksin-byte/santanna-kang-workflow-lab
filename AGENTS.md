# Sant’Anna-Kang Workflow in Codex

Read the repository's [CLAUDE.md](CLAUDE.md) at the start of work and after compaction.
It is the **shared project policy**, including Current Project State. Apply its research
rules in Codex. Use Codex global instructions and permissions for this client.
Answer the user in Korean. Agent briefs and reports are in English.

## Before any paper analysis, including direct skill requests

Read [.claude/rules/staged-analysis.md](.claude/rules/staged-analysis.md) and
[.claude/rules/python-code-conventions.md](.claude/rules/python-code-conventions.md).
Follow the coverage test and routing in CLAUDE.md before planning, disclosing results,
reading the data or running code. An existing memo, even a draft, takes precedence.
Start a new paper at `$sk-rq-memo`. Keep the process of an existing paper without
a memo. If ownership is unclear, ask first. Read the actual paper records again at
handoff. Continue at the next unmet gate in the shared skill. This takes precedence
over general analysis, verification, rerun, writing and review requests.

- Ask for the user's expectations, summaries and interpretations as free text.
  Never hint at an answer through a default, example, comment or multiple-choice option.
  AI proxy answers pass no gate. A plan or an earlier session alone does not approve a run.
- Apply the rule's Approval, Records and While the user is away sections. Check the
  exact code, inputs and command against the approved record immediately before launch.
  Stop on changes, unresolved attempts or competing edits. Follow only the documented
  exceptions. Preserve the same paper folders, step IDs, spec ledger and verification
  tables across clients. Re-read before writing. Never silently overwrite another session.
- Apply matching rules in `.claude/rules/` by path and subject, including confidentiality,
  cross-artifact review and the relevant language rules. Read rules without a paths
  filter that govern the task. Follow each skill's linked references.

## Client conventions

- Use `$name` for a repository skill. Interpret a typed `/name` or a handoff to
  another skill as a request to open its `.claude/skills/<name>/SKILL.md`.
  Resolve `CLAUDE_SKILL_DIR` to that directory and `CLAUDE_PROJECT_DIR` to this root.
  Substitute the actual arguments for `$ARGUMENTS`. Respect explicit-only skills,
  tool restrictions, and third-party installation requirements. On a duplicate name
  follow CLAUDE.md's personal skill precedence. For the staged skills use this repository.
- Map Claude tool names to the equivalent available Codex tools. Use Git Bash for
  Bash syntax. Use the current Codex session as coordinator. Spawn agents only on
  explicit user delegation or within a directly requested skill's authorized scope.
  Use the corresponding project role. Never substitute a different independent
  reviewer silently. Keep CCC/CCCX reviewer identities, disclosure and consent rules.
  Do not recurse into this session. If a required CLI, model or tool is unavailable,
  report that boundary. Codex edits and checks flow maps, Claude handles publication.

## Maintaining the workflow from either client

Edit shared behavior in CLAUDE.md, `.claude/rules`, `.claude/skills`, `.claude/agents`,
`.claude/references` and `.claude/hooks`. The corresponding `.agents/` directories
are aliases. Use the canonical paths for patches and Git staging. Keep only client
adaptations here. Read [the maintenance guide](CODEX.md) before changing adapters.
Run `python scripts/sync-codex.py --apply` after changing agent metadata or hook
registrations, then `python scripts/sync-codex.py --check`. Never put workflow
instructions into generated TOML or edit the bundled personal copies directly.
