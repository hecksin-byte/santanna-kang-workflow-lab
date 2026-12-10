---
paths:
  - "scripts/**/*.py"
---

# Python Code Conventions (Sant'Anna-Kang Workflow)

**Code the advisor could read, and that cannot be silently wrong.** These rules apply to the Python
analysis code of papers covered by [`staged-analysis.md`](staged-analysis.md) — new papers, not the
template's own tooling under `scripts/`. The gates (who writes what first, what may run) are in
that rule; this file is about the code. It prescribes no estimator or diagnostic.

## 1. Language

- Python is the base language. Data work (reading, cleaning, merging, building the sample) is
  always Python.
- **Estimator gate.** Before a new estimator is used, check which language holds the original
  authors' implementation and record it on the spec card. If it exists only in R or Stata, that
  stage runs in that language (rule 10).

## 2. Shape

- Straight-line scripts, read top to bottom. Default layout: one numbered script per pipeline
  stage (`01_read_farms.py`, `02_merge_prices.py`, …); paths relative to the repository root;
  outputs under `output/<paper>/`.
- **Three-times rule.** A loop or a function only when the same code would otherwise appear three
  or more times. No classes, nested functions or `lambda`.
- A helper that repeats for every operation (e.g. writing the verification table) may live in one
  module; it is written and approved like any other code before its first use, and its hash is
  part of every bundle that imports it.
- One master script per paper, `scripts/python/<paper>/00_run_all.py`, runs the numbered stage
  scripts in order as a straight-line list; how a full rerun is approved and recorded is in
  [`staged-analysis.md`](staged-analysis.md#full-rerun).
- **Every script stops under `python -O`**, which strips `assert` statements and with them the
  user's conditions: its first code line is
  `if not __debug__: raise SystemExit(...)` (see the example below).
- **Text encoding is stated.** Scripts run as `PYTHONUTF8=1 python3 <script>` (as in
  `CLAUDE.md`), and every text read or write names its encoding: `encoding="utf-8"` for every file
  the pipeline writes (verification tables, local files, text outputs) and for `open()`; for a raw
  file, the encoding the stage-1 listing established (rule 3). On Korean Windows the default
  without this is cp949.
- Package versions are pinned with `==` in one file (default: the repository-root
  `requirements.txt`).
- A stochastic step sets its seed once, at the top of the script.
- Printed output: summaries, verification tables, and — where the data terms allow — the trace
  rows (up to 3 identifiers) and dropped-row examples (up to 5). Never whole data frames.

## 3. Comments

- Every block starts with a Korean comment that says **what it does and why**, written as if the
  advisor reads it. (This replaces the "why, not what" habit of other code rules.)
- Comments never state an expected N, a cardinality or a match result. An assertion that
  transcribes the user's condition is marked as such, without restating the number.
- Script header (Korean): purpose, paper, stage and approved bundle id, inputs, outputs.

```python
# =============================================================
# 02_merge_prices.py — 농가 자료에 연도·작물별 가격을 붙인다
# 논문: <paper> / 단계 2 / 승인 묶음 s2-03
# 입력: output/<paper>/farms.parquet, data/raw/prices.csv
# 출력: output/<paper>/farms_prices.parquet,
#       output/<paper>/verification/s2-03_merge-prices_run<k>.md
# =============================================================

# 0. python -O로 실행하면 assert가 모두 사라져 사용자 조건을 확인하지 못하므로 멈춘다.
if not __debug__:
    raise SystemExit("python -O 없이 실행하세요. 이 스크립트의 확인(assert)이 꺼집니다.")

# 1. 가격을 붙인다. 왜: 농가별 수입을 계산하려면 그해 그 작물의 가격이 필요하다.
#    키에 결측이 없는지 먼저 확인한다(규칙 1).
keys = ["crop_code", "year"]
assert farms[keys].notna().all().all()
assert prices[keys].notna().all().all()
n_farms = len(farms)
farms = farms.merge(
    prices,
    on=keys,
    how="left",
    validate="many_to_one",       # 사용자가 적은 대응 관계
    indicator="_merge_s2_03",     # 이 단계만의 이름(규칙 2)
)
assert len(farms) == n_farms  # 사용자가 적은 조건을 그대로 옮긴 단언

# 2. 병합 대조를 센다. 왜: 왼쪽 병합의 결과에는 가격 자료에만 있는 행이 남지 않으므로,
#    그 수는 가격 자료에서 직접 센다. 다 센 뒤에는 표시 열을 지운다(규칙 2).
n_both = (farms["_merge_s2_03"] == "both").sum()
n_left_only = (farms["_merge_s2_03"] == "left_only").sum()
in_farms = pd.MultiIndex.from_frame(prices[keys]).isin(pd.MultiIndex.from_frame(farms[keys]))
n_right_only = (~in_farms).sum()
farms = farms.drop(columns="_merge_s2_03")
```

## 4. Rules that stop silent errors

Numbered as in the approved design, so `규칙 N` in a comment points here.

1. **Missing keys.** Before a merge, assert that neither side's key has missing values. If one
   side is approved to keep missing keys, still assert the other side has none — pandas matches a
   missing key to a missing key (§5).
2. **Real identifiers only.** Every merge states `how`, `validate` and `indicator=` with a name
   unique to the step (`"_merge_s2_03"`); once the verification table has counted it, drop the
   column — a second merge cannot reuse a name already in the data. Rows the join type drops
   (e.g. right-only rows of a left merge) are counted from the input, not the result.
   `validate="many_to_many"` checks nothing; if the user's conditions say something about
   duplicate keys, that is a separate assertion. Never merge by row number. Never assign a column
   from another data frame without a merge — pandas aligns on the row index, not the identifier.
   After a merge, assert for every column it adds that the missing count equals the rows with no
   partner plus the matched rows whose value is missing in the other table — computed from the
   inputs (e.g. by mapping the other table's missing flag through the key), not from the merged
   result. Before a bundle is shown, search its code for a column taken from another data frame
   (`df["c"] = other["c"]`, `.assign(c=other["c"])`, values copied with `.values` or `.to_numpy()`);
   any hit is rewritten as a merge first. (Practice run 2026-11-29: a row-position assignment
   passed every other assertion.)
3. **State every option that carries a statistical default:** file reading (`encoding`, `dtype`,
   `na_values`, `keep_default_na`, `skip_blank_lines`), de-duplication (`subset`, `keep`), missing group keys
   (`dropna`), sums over all-missing values (`min_count`), quantiles (`interpolation`). The value
   follows the treatment the user approved — dropping missing keys or turning all-missing sums
   into 0 is itself a decision. pandas and NumPy rounding have no mode option and round half to
   even; say so in a comment, and get approval for any other rounding rule.
4. **Estimation calls** state the standard-error type, the small-sample correction and the
   singleton handling as explicit arguments wherever the estimator has the option and lets it be
   set. An option the estimator does not have is recorded as `not applicable`; one its
   implementation fixes is recorded as `fixed by <package>`, with the documented behaviour and its
   source. After the fit, print from the result object the options actually applied and the
   package versions; an option the object does not expose through a documented method is
   reported as `not verified`.
5. **Verification tables come from executed output** — the script computes and writes them
   ([`staged-analysis.md`](staged-analysis.md#verification-table)). Never fill one from comments
   or memory.
6. **Numbers in the paper come from output files.** No calculation by hand or in chat, no
   re-rounding of a rounded value. Numbers quoted from the literature follow their source.
7. **Stage 1** writes frequency tables of the code columns that define the sample (crop code,
   year, unit, …) into its verification table.
8. **A new estimator's first use:** the user writes the original methods paper's identifying
   assumptions on the spec card. Which estimator or diagnostic to use is not decided here
   ([`meta-governance.md`](meta-governance.md)).
9. **Row-level content** (trace rows, dropped-row examples, rows a check question follows) is
   written only to `output/<paper>/local/`, which git ignores, and is shown in the session only if
   the data-use terms allow it — checked before stage 1.
10. **Hand-off to R or Stata.** Pass one file in a typed format the receiver reads (e.g. parquet
    for R, `.dta` for Stata) plus a column-description file. The receiving script first asserts
    that row count, duplicate-key count, per-column missing counts and the means of the main
    variables equal Python's last verification table, and stops otherwise. Dtypes are compared by
    kind (text, integer, float, date). Compare missing counts first; compare means only where both
    sides can compute them, within a tolerance fixed in advance. The comment rules of §3 apply in
    that language too.

Results from a different *estimator* are reported separately as sensitivity analysis.

## 5. pandas behaviours that change results without an error

Run on pandas 3.1.0 on 2026-11-27 (the `skip_blank_lines`, `indicator` and `many_to_many` rows
on 2026-11-28) unless marked "documented default".

| Behaviour | What goes wrong | Do instead |
|---|---|---|
| `read_csv` reads `00123` as the number 123 and turns `NA` and empty cells into missing | leading zeros vanish; a real code `NA` becomes missing | `dtype=str` (or per-column dtypes), `keep_default_na=False`, `na_values=` the codebook's missing codes |
| with `keep_default_na=False`, an empty cell stays an empty string `""` | blanks are not counted as missing | list `""` in `na_values` if the codebook treats blanks as missing |
| `read_csv` skips a wholly blank line (`skip_blank_lines=True`) — an empty *record*, unlike an empty *cell* | a blank record vanishes, and a listing read the same way agrees with it | state `skip_blank_lines=` (rule 3); stage 1 reports the file's line and blank-line counts |
| a missing key matches a missing key in `merge` (marked `both`); two missing keys on each side give four rows | unmatched rows look matched; rows multiply | rule 1 |
| `indicator=True` names the column `_merge`; a second merge with `indicator=True` stops with `ValueError` while `_merge` is still there | the pipeline stops at the second merge | a step-specific name, dropped after counting (rule 2) |
| `validate="many_to_many"` accepts any data, also keys unique on both sides | it looks like a check but checks nothing | rule 2 |
| `groupby` drops rows whose key is missing | those rows disappear from every group result | state `dropna=` (rule 3) |
| `sum` over values that are all missing is 0 — for a group and for a row (`sum(axis=1)`) | missing becomes a real zero | state `min_count=` (rule 3) |
| `df["x"] = other["x"]` aligns on the row index | values attach to the wrong observations, or become missing after a filter | merge on the identifier (rule 2) |
| chained assignment `df[mask]["c"] = v` leaves `df` unchanged (only a `ChainedAssignmentError` warning) | the edit silently does nothing | `df.loc[mask, "c"] = v` |
| comparisons with a missing value: `float64` and the default text dtype `str` give `False` for `==` and `True` for `!=` (`float64` also `False` for `>`); nullable dtypes (`Float64`) give missing, and the row drops out of a filter | rows silently stay or leave | count rows where the condition's columns are missing and say whether they stay (verification table) |
| the mean of an all-missing column is missing, and missing never equals missing | tolerance checks fail or pass for the wrong reason | compare missing counts first, then means where both exist |
| counting changed cells with `!=` | a cell missing before and after counts as changed | compare values only where both are present; count a cell missing on exactly one side as changed; match rows by a key that identifies one observation |
| `round(0.5)` is 0 and `round(2.5)` is 2 (half to even) | differs from "round half up" | rule 3 |
| `drop_duplicates` compares all columns and keeps the first (documented default) | which row survives is not a decision anyone made | state `subset=` and `keep=` |
| `quantile` interpolates linearly (documented default) | another package's quantile definition may differ | state `interpolation=` |
