---
paths:
  - "scripts/**/*.R"
  - "explorations/**"
  - "Figures/**/*.R"
  # this project (CLAUDE.md folder tree): the Stata/Python stages
  - "scripts/stata/**"
  - "scripts/python/**"
---

# Research Project Orchestrator (Simplified)

**For R scripts, simulations, and data analysis** -- use this simplified loop instead of the full multi-agent orchestrator.

> **New papers under the Sant'Anna-Kang Workflow:** [`staged-analysis.md`](staged-analysis.md) comes first. This loop then runs only inside one bundle the user approved (run, check it ran, print the verification table — no scoring or comment before the user's summary), and work in `explorations/` runs only while the user is present.

## The Simple Loop

```
R / analysis task (user-requested)
  │
  Step 1: IMPLEMENT — Execute plan steps
  │
  Step 2: VERIFY — Run code, check outputs
  │         R scripts: Rscript runs without error
  │         Simulations: set.seed reproducibility
  │         Plots: PDF/PNG created, correct format
  │         If verification fails → fix → re-verify
  │
  Step 3: SCORE — Apply quality-gates rubric
  │         (.do / .py have no rubric — the scorer exits 1 on them — so for
  │          them Step 2's run and output check is the gate; skip Step 3)
  │
  └── Score >= 80?
        YES → Done (commit when user signals)
        NO  → Fix blocking issues, re-verify, re-score
```

**One agent, no review fan-out:** write, run, verify, score. Reach for the fan-out runtime in `orchestrator-protocol.md` only through a skill that invokes it (e.g. `/review-r`, `/simulation-study`).

## Verification Checklist

- [ ] Script runs without errors
- [ ] All packages loaded at top
- [ ] No hardcoded absolute paths
- [ ] `set.seed()` once at top if stochastic
- [ ] Output files created at expected paths
- [ ] Tolerance checks pass (if applicable)
- [ ] Quality score >= 80 (`.R`; `.do` / `.py` are checked by running them)
