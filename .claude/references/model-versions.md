<!-- CURRENT: Fable 5.2 | Opus 5.5 | Sonnet 5.5 | Haiku 5.5 -->

# Current Model Versions (single source of truth)

**Last verified against Anthropic docs:** 2026-11-27\
**Expires:** 2027-01-26 (60 days) — after this date the currency gate fails until re-verified.

This file is the **one place** that names current Claude model point versions. Everything else in the template should either refer to tiers abstractly ("newest Opus", "the Haiku tier") or point here. `scripts/check-model-versions.sh` flags any **superseded** version that is presented as **current** in the template's user-facing surfaces.

The machine-readable `<!-- CURRENT: ... -->` marker at the top is parsed by the checker — keep it in sync with the table.

Sources (all read 2026-11-27): platform.claude.com `docs/en/about-claude/models/overview`, `about-claude/pricing`, `about-claude/model-deprecations`, `release-notes/overview`, `models/fable-5-2/whats-new-fable-5-2`, `models/sonnet-5-5/migration-guide`; code.claude.com `docs/en/model-config` and `docs/en/advisor`.

| Tier | Current version | Model ID | Notes |
|------|-----------------|----------|-------|
| Fable (Mythos-class; hardest, long-horizon) | **Fable 5.2** | `claude-fable-5-2` (alias `fable`, except in Claude apps gateway sessions, where `fable` is Fable 5) | most capable model in Claude Code; **opt-in** (`/model fable`) — NOT the default on any plan or provider; launched 2026-11-09; $8/$40 per MTok (cache reads $0.20); 1M context, 128K max output; adaptive thinking always on; API default effort `high`, but Claude Code starts it at `medium`; requires Claude Code ≥ 2.1.321. Since v2.1.321 the `best` alias selects the same model as `opus`, not Fable |
| Opus (high-judgment) | **Opus 5.5** | `claude-opus-5-5` (alias `opus`) | **the Claude Code default** on Pro / Max / Ultra / Team / Enterprise / Anthropic API (and on Claude Platform on AWS, Claude Models on Google Cloud (Anthropic managed), Bedrock, Google Cloud's Agent Platform; Microsoft Foundry defaults to Sonnet 4.5); launched 2026-09-22; $4/$20 per MTok (cache reads $0.20); 1M context, 128K max output; adaptive thinking **always on** (cannot be disabled — effort is the only depth control); **defaults to `medium` effort** (API and Claude Code); requires Claude Code ≥ 2.1.280 |
| Sonnet (workhorse) | **Sonnet 5.5** | `claude-sonnet-5-5` (alias `sonnet` on the Anthropic API) | launched 2026-09-28; $2/$10 per MTok (cache reads $0.10); 1M context, 128K max output; adaptive thinking (`disabled` returns a 400 — `between_tools` is the off switch); API default effort `high` with levels recalibrated from Sonnet 5, but Claude Code starts it at `medium`; rejects forced `tool_choice`; requires Claude Code ≥ 2.1.284 |
| Haiku (fast / mechanical) | **Haiku 5.5** | `claude-haiku-5-5` (alias `haiku` on the Anthropic API) | launched 2026-10-07; priced by prompt length — $0.10/$0.50 per MTok up to 100K prompt tokens, $0.50/$2.50 above (cache reads $0.01 / $0.05); 1M context, 128K max output; adaptive thinking and **the effort parameter** (Haiku 4.5 had no effort parameter); defaults to `medium` effort (API and Claude Code); use Claude Code ≥ 2.1.293 |

**Effort defaults differ by tier and by surface — set `effort` explicitly rather than assuming one.** On the Claude API, Opus 5.5 and Haiku 5.5 default to `medium`; Fable 5.2 and Sonnet 5.5 default to `high`. In Claude Code, all four current models start at `medium` unless a level is set (env var, session, `--effort`, or settings). Anthropic's Opus 5.5 guidance: its `medium` matches or exceeds Opus 5 at `high` on coding and knowledge-work evaluations, and at a given level it thinks *more* per turn — so lower effort before adding "think less" prose, and reserve `xhigh`/`max` for measured gains. For Fable 5.2, Anthropic says most of the capability gain is already present at `high`. **Haiku 5.5 now honours effort**, so an `effort:` pin on a Haiku-tier agent takes effect where it was ignored on Haiku 4.5. Routing consequences live in [`model-routing.md`](../rules/model-routing.md).

**Alias resolution is provider-dependent** (verified 2026-11-27, code.claude.com `model-config`): on the Anthropic API `opus`→Opus 5.5, `sonnet`→Sonnet 5.5, `haiku`→Haiku 5.5; on Claude Platform on AWS `opus`→Opus 5.5, `sonnet`→Sonnet 4.6, `haiku`→Haiku 4.5; on Claude Models on Google Cloud (Anthropic managed) `opus`→Opus 5.5, `sonnet`→Sonnet 5.5, `haiku`→Haiku 4.5; on Amazon Bedrock and Google Cloud's Agent Platform `opus`→Opus 5.5, `sonnet`→Sonnet 4.5, `haiku`→Haiku 4.5; on Microsoft Foundry `opus`→Opus 4.6, `sonnet`→Sonnet 4.5, `haiku`→Haiku 4.5. `fable` resolves to Fable 5.2 except in Claude apps gateway sessions (Fable 5 there). Sonnet 4.5 is deprecated and retires 2026-11-30 on Anthropic-operated platforms (Microsoft Foundry included), so a `sonnet` alias that still resolves to it is a pin-now case. Pin with a full model name or `ANTHROPIC_DEFAULT_OPUS_MODEL` / `ANTHROPIC_DEFAULT_SONNET_MODEL` / `ANTHROPIC_DEFAULT_HAIKU_MODEL` / `ANTHROPIC_DEFAULT_FABLE_MODEL` where an alias resolves older; `CLAUDE_CODE_SUBAGENT_MODEL` sets the default for subagents, agent-team teammates and workflow agents that carry no `model:`.

**Fast mode** (Claude API; Opus 5.5 also on Claude Models on Google Cloud (Anthropic managed) and Azure-hosted Foundry): Opus 5.5 is $8/$40 per MTok, out of research preview since 2026-10-15 (no beta header); Fable 5.2 is $16/$80 per MTok. *(Prior generation, historical: Opus 5 and Opus 4.8 fast mode are $10/$50; fast mode on Opus 4.8 is deprecated and removed 2026-11-30.)*

**Fable vs Opus, per Anthropic's models overview** (read 2026-11-27): start with Opus 5.5 for most workloads; use Fable 5.2 for demanding reasoning and long-horizon agentic work, or when evals on Opus 5.5 at higher effort still fall short. Fable 5.2 is 2× the Opus 5.5 per-token price.

**Forced tool choice is gone on the top three tiers.** Fable 5.2 (as Fable 5.1 did), Opus 5.5 and Sonnet 5.5 reject `tool_choice` `any`/`tool` at the API with a 400; harnesses steer with `auto` + `strict` tool schemas or structured outputs. The launch-week "28/28 structured-output failures" observation that once kept Fable off the reviewer fleet was about a forced-tool protocol that no longer exists on these tiers — the routing rule now rests on cost and Anthropic's own guidance alone.

**The advisor tool is the native form of "strongest model adjudicates"** (verified 2026-11-27; experimental, on the Anthropic API, Claude Platform on AWS, and Claude Models on Google Cloud (Anthropic managed)): set `advisorModel` or `/advisor`, and the main model consults a stronger advisor at hard decisions. An Opus 4.7-or-later main accepts a Fable advisor; a Fable 5.2 main accepts only a Fable 5.2 (or Mythos 5.2) advisor. This is worth evaluating against the current per-agent model pinning.

## Prior generations

It is fine to mention older versions in **historical** contexts (CHANGELOG entries) or in explicit **"prior generation" / comparison** lines (e.g. "Opus 4.8's `high` does what Opus 4.7's `xhigh` did"). They must **not** be presented as the current / newest / default model.

- **Fable 5.1** (`claude-fable-5-1`) — prior Fable generation; still served (retirement not sooner than 2027-09-01). On Pro / Max / Ultra / Team / Enterprise plans a saved `claude-fable-5-1` moves to the `fable` alias; Console accounts, third-party providers, and project, local or managed settings keep it.
- **Fable 5** (`claude-fable-5`) — earlier Fable generation; still served (and what `fable` resolves to in Claude apps gateway sessions).
- **Opus 5** (`claude-opus-5`) — prior Opus generation (the Claude Code default from Week 30 until Opus 5.5, v2.1.280); defaulted to `high` effort.
- **Opus 4.8**, **Opus 4.7**, **Opus 4.6** — earlier Opus generations; Opus 4.6 is still what `opus` resolves to on Microsoft Foundry.
- **Sonnet 5** (`claude-sonnet-5`) — prior Sonnet generation ($2/$10, cache reads $0.20); `sonnet` resolved to it on the Anthropic API from v2.1.197 until v2.1.284.
- **Sonnet 4.6**, **Sonnet 4.5** — earlier Sonnet generations; still what `sonnet` resolves to on some third-party providers (see alias resolution above). Sonnet 4.5 is deprecated and retires 2026-11-30 on Anthropic-operated platforms.
- **Haiku 4.5** (`claude-haiku-4-5-20251001`) — prior Haiku generation; still Active (retirement "not sooner than 2026-10-15", no deprecation notice as of 2026-11-27) and still what `haiku` resolves to on every provider except the Anthropic API.

The checker allows a line to mention an older version when it carries a marker such as `prior generation`, `retire`, `migrat`, `deprecat`, `or later`, `historical`, an `X.Y's` comparison, or an inline `<!-- model-allow -->` comment.

## Update protocol (when Anthropic ships a new model)

1. Update the table **and** the `<!-- CURRENT: ... -->` marker above, plus the "Last verified" and "Expires" dates.
2. Run `./scripts/check-model-versions.sh` and fix every current-state surface it flags.
3. **Manually grep for superlatives and default claims** — `grep -rniE "newest|most capable|defaults? to" README.md CLAUDE.md TROUBLESHOOTING.md guide/ docs/index.html .claude/rules/ .claude/references/` — and re-verify each hit. The checker validates *version strings*; "X is the newest model" or "the Opus tier defaults to `high`" are **semantic** assertions it can only partially catch. The 2026-06-09 Fable 5 launch and the 2026-09-22 Opus 5.5 launch (default effort `high` → `medium`) each made exactly this class of claim false while the gate stayed green.
4. **Re-check effort pins.** A new default effort changes what every `effort:` pin in `.claude/agents/` and `.claude/skills/` means; re-read [`model-routing.md`](../rules/model-routing.md) § effort against the new default.
5. Add a "Changed — model refresh" entry to `CHANGELOG.md`; leave historical CHANGELOG entries intact.
