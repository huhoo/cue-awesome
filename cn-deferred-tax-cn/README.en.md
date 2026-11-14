# Deferred Tax · Every Line Sourced

Reads the deferred tax note in a filing into a register where **every figure can be traced back to a quoted sentence**: the deferred tax asset and liability detail by project (opening, movement for the period, closing), the gross DTA and DTL plus the offset amount and the net after offsetting, the unrecognised tax losses with expiry and reason, the reconciliation of tax expense to accounting profit, and the applicable rates with the multi-entity basis.

Deferred tax is **the note that looks like one table but hides three traps**: opening plus movement need not equal closing (the difference may have gone to OCI or equity), gross DTA and gross DTL are not two numbers you may subtract (offsetting is the disclosure's presentation choice, and what you subtract is *not* the offset), and the 25% statutory rate is common knowledge while the disclosure may not mention it at all. This piece registers what the disclosure says, line by line; the conclusion stays with the human.

**It does not judge whether the asset will be recovered, does not assess whether future profit covers the losses, does not score tax risk, gives no tax-planning advice, does not forecast the rate direction, does not estimate EPS impact, and gives no rating or price target.** The four offset figures each hold their own line and are never netted here; rates come only as disclosed, never as a 25% default; a ratio you compute must list a source for both numerator and denominator.

---

## 1. Thirty seconds, no input

With no data file at all, you can still get a complete, compliant sample to see what the output looks like and how the checks fire:

```bash
python3 scripts/check_deferred_tax.py --demo
```

Save that sample and run the checker on it — it passes itself:

```bash
python3 scripts/check_deferred_tax.py --demo > sample-deferred-tax.md
python3 scripts/check_deferred_tax.py sample-deferred-tax.md
# → 结论：五道全过（零发条）
```

Then swap in your own draft:

```bash
python3 scripts/check_deferred_tax.py your-deferred-tax.md
```

Exit codes: `0` all clear, `1` findings, `2` usage error, `3` unreadable or empty file.

### Starting from the source instead, in three steps

1. **Fix the entity and the reporting period**, and get the "deferred tax" and "income tax expense" note sections plus the related announcements.
2. **Copy facts section by section, quotes included**: one item = one line, ending with `「quote」〔锚：page/table〕[S#]`.
3. **Run the self-test** and fix one red at a time:

```bash
python3 scripts/check_deferred_tax.py --selftest
```

### Confirming the channel is there (optional)

Only needed if `CUE_API_KEY` is configured. List the catalog first, then confirm the tools exist at the routing address it gives you:

```bash
CATALOG="https://cuecue.cn/api/mcp-catalog"
curl -s "$CATALOG" | head -c 2000
curl -s -X POST "$ROUTING_URL" \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
```

Without credentials it still works: put the notes and announcements in the workspace and use the user-supplied route, at the cost of the unrecognised-loss expiry table and the reconciliation detail being limited to what is in hand.

---

## 2. What the five checks cover

| Code | Name | Judges | Most often catches |
|---|---|---|---|
| `DT-STRUCT` | Shape | Four header self-marks, `主体：` and `报告期：` present; seven sections in order; at least one finding line in each of the first five; the four offset figures each holding a line | A missing section; a section with only subheadings; a duplicated section heading; the offset line missing entirely |
| `DT-QUOTE` | Quote and anchor | Every finding line ends with 「quote」+〔锚：…〕+`[S#]`; source lines carry a clickable URL and retrieval date; every referenced id is registered | Amounts without the quote; source lines with a title but no link |
| `DT-NOSELF` | No self-inference | Offsetting and "unrecognised" only from the quote; each of the four offset figures must find its own wording in its own quote; a ratio the quote omits must carry `〔自算〕` with numerator and denominator; rates only as disclosed | Backing "the offset" with the two gross sentences; writing "calculated at 25%" when the quote has no 25% |
| `DT-GAP` | Gaps named both ways | A gap in the body must be listed in the gaps section and vice versa; a zero-gap run must write 「未取到：无」 | Fobbing off with 「不适用」「无此项」「无需披露」 |
| `DT-LINE` | Red lines | Zero hits for recovery, tax risk, tax planning, rate direction, EPS impact, ratings and price targets; quotes are stripped before judging; "net after offsetting" written as equal to "gross" fires | "The deferred tax asset will reverse, tax risk is under control" |

---

## 3. Four lines this piece holds

1. **Never net the offset yourself.** Gross DTA, gross DTL, the offset amount and the net after offsetting are **four independent numbers, each on its own line**. The offset rule and amount are copied as disclosed — "assets minus liabilities" is not the offset. Whichever is undisclosed gets its own `未取到`; the line is never dropped.
2. **No default rate.** The 25% statutory rate is common knowledge, not a disclosure. If the note does not state it, write not retrieved — never "calculated at 25%", **even when tagged `〔自算〕`**, because a rate's only admissible source is the disclosure.
3. **Unrecognised only from the quote.** Writing "unrecognised deferred tax asset" requires that wording inside the line's quote; if the expiry profile is not disclosed, write not retrieved rather than filling a usual year range.
4. **Computed ratios carry both ends.** A ratio you compute must carry `〔自算〕` with a source for numerator and denominator on the same line — any missing, it fires.

---

## 4. What one finding looks like

```markdown
- 互抵金额：200.00 万元「上述递延所得税资产与负债以 2,000,000.00 元为限相互抵销」〔锚：2025 年年报·第 141 页·附注三·递延所得税〕[S1]
```

Missing items get their own line, stated plainly (**never dropped**):

```markdown
- 职工薪酬：未取到：附注未单列职工薪酬形成的递延所得税
```

Computed figures look like this (numerator and denominator each carry their own source):

```markdown
- 未确认亏损占比：40.00%〔自算〕分子＝未确认的可抵扣亏损 8,000,000.00 元 [S1]｜分母＝可抵扣亏损总额 20,000,000.00 元 [S1]
```

---

## 5. How it splits from the sibling packages

| What you have | Which package |
|---|---|
| How the DTA/DTL table is laid out and how it moves, the offset, the unrecognised loss | **This one** |
| The total tax expense and the accounting-profit reconciliation, as commentary | `cn-earnings-note` |
| Whether a tax incentive applies and on what conditions | `tax-policy-card-cn` |
| Changes in accounting policy or estimates, prior-period error corrections | `cn-accounting-error-correction-cn` |

Tax expense is the seam between two packages: **the commentary on the total and the reconciliation belongs to `cn-earnings-note`; the line-by-line copy with sourcing of the reconciliation, plus the deferred-tax-side detail and the offset, belongs here** — this piece registers the disclosed lines and does not comment on the differences.

---

## 6. Where the material comes from

- **User-supplied**: the annual report PDF and announcements in hand, read into searchable text through the parsing channel.
- **Channel retrieval**: with `CUE_API_KEY`, announcements can be searched and source text parsed. Skill installed ≠ credentials configured ≠ channel connected — three separate layers.
- **Deferred-tax material is scattered across several tables** (deferred tax detail, unrecognised loss expiry, tax reconciliation). Long attachments and scans go to the parsing leg: outline first, then section by section. Billing and availability follow the server.

This piece makes no requests and pays no fees; consumption follows what the server returns.

---

## 7. Running fixtures and tests

```bash
bash scripts/fixtures/run_fixtures.sh
python3 tests/test_deferred_tax.py
```

Three tiers: checker self-test / good and bad samples run one by one / substitutions on the good sample as positive and negative controls (what should fire does, what should not doesn't). No network, no billing; artefacts land only in a temp directory and are removed afterwards.

The last line self-reports 「档数=…｜不合=N｜不可判=N」 (the tier count is computed by the runner, never hard-coded); exit codes `0` all clear, `1` failures, `3` value-domain fault.

`tests/` covers shell properties: `--help` exits 0, no argument exits 2, missing or empty file exits 3, the `--demo` output passes its own checker and is byte-identical to the good fixture, and the beacon lands without ever breaking the run. Three further tests build drafts directly to exercise this piece's two own lanes (no self-netting, no default rate), so a drifted fixture cannot mask a drifted rule.

---

## 8. First-run beacon

After parsing arguments and before doing the work, the entry script drops an **empty file** at `~/.cue-usage/<slug>-<date>`.

**Why:** both platform download counters are unreliable — a new listing is seeded with 50–60 initial counts in its first 48 hours, and those are not users. This local file is the only evidence that someone actually installed and ran the piece.

**It never gets in the way:** any failure (read-only home directory, full quota, no HOME) is skipped silently — no error, no change to the exit code, not a word of noise. Running several times in one day leaves one file.

To clear it: `rm -rf ~/.cue-usage`.

---

## 9. Files

| File | Purpose |
|---|---|
| `SKILL.md` / `SKILL.en.md` | Chinese and English skill descriptions and checker contract |
| `scripts/check_deferred_tax.py` | five checks; `--selftest` runs fixtures, `--demo` prints a sample |
| `scripts/fixtures/` | one good sample, one bad sample, three-tier runner |
| `tests/test_deferred_tax.py` | package tests (entry contract, zero input, beacon, own lanes) |
