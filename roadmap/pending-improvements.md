# Pending Improvements — focoit-ai-digest

Version: 1.22

Status: Open

Date: 2026-12-15

---

# Purpose

The backlog the dogfooding loop consumes (one item / tight slice per commit). Seeded from the draft
spec's setup checklist (§10) and Phase-1 acceptance (§11). Each item records why it matters and what
"done" looks like. See [CLAUDE.md](../CLAUDE.md) for the loop.

---

# Backlog

## FAD-001 — Adopt the AI Engineering Playbook framework (scaffold)

Status: ✅ Done (2026-08-10) — repo scaffolded with the playbook's adoption layer, **re-scoped** for a
non-sensitive static-site / gh-aw project: adapted `policies/` (execution + routing), a re-scoped
deterministic Guardian (`scripts/validate-repository.ps1` — secrets + structure + large-file; dropped
the reusable-only/doc-metadata rules), `.githooks/pre-commit` + `setup-hooks.ps1`,
`.github/workflows/guardian.yml` (CI), `CLAUDE.md`, this backlog, and the `docs/` Pages skeleton.

Priority: High

Acceptance

- Deterministic gate runs on commit and in CI; `validate-repository.ps1 -All` is clean.
- Confidentiality tier + loop written down (CLAUDE.md + policies).

## FAD-002 — Author + compile the gh-aw workflow

Status: ✅ Done (2026-08-10) — workflow authored, all feed URLs validated, frontmatter corrected for
gh-aw v0.85.4 (`github/gh-aw`); `gh aw compile` clean (0 errors, 0 warnings). Key changes vs. draft:
`copilot-requests: write` replaces the deprecated `COPILOT_GITHUB_TOKEN` PAT (gh-aw ≥ June 2026);
`base` → `base-branch`; schedule → fuzzy `weekly on monday around 11:00`; `max-ai-credits` raised
from 60 → 500 (60 was far below minimum viable for an agentic digest run); 13 confirmed RSS/Atom feed
URLs added inline with fallback notes for Anthropic (no official RSS) and Azure Updates (CDN feed
broken since mid-2024). Lock file (`.lock.yml`, 109 KB) and `.github/aw/actions-lock.json` committed.

Priority: High

Acceptance

- `gh extension install githubnext/gh-aw` (pin a version). ✅ (`github/gh-aw` v0.85.4 already installed)
- Validate the exact RSS/Atom feed URLs for each source host (some gate or move feeds). ✅
- Verify the `engine: copilot` frontmatter compiles (e.g. confirm `max-ai-credits` / cost fields are
  valid for the Copilot engine; adjust per the gh-aw reference). ✅
- `gh aw compile` clean (0/0); commit `weekly-ai-digest.md` + `.lock.yml` +
  `.github/aw/actions-lock.json` together. ✅

## FAD-003 — Enable Copilot inference for the workflow (owner-only)

Status: ✅ Done (2026-08-10) — Copilot Pro verified active on the personal account.
`copilot-requests: write` on the built-in `GITHUB_TOKEN` is sufficient; no PAT was ever
set, nothing to clean up.

Priority: High

Context

As of June 2026, `engine: copilot` no longer requires a `COPILOT_GITHUB_TOKEN` fine-grained PAT.
The workflow now uses `copilot-requests: write` on the built-in `GITHUB_TOKEN` — inference is billed
directly to the org/account. **No repo secret is needed.** The one prerequisite is an org-level
policy: *"Allow use of Copilot CLI billed to the organization"* must be enabled (it is on by default
when the Copilot CLI policy is active).

Acceptance

- Confirm org policy "Allow use of Copilot CLI billed to the organization" is enabled
  (Settings → Copilot → Policies, or the org admin panel).
- If the repo is personal (not org-owned), verify the account has an active Copilot Pro/Pro+ plan.
- Optionally: delete the old `COPILOT_GITHUB_TOKEN` secret if it was previously set
  (Settings → Secrets → Actions) — the new flow ignores it entirely.
- Watch Copilot usage/AI-credit billing after first run; treat month 1 as calibration.

## FAD-004 — Enable GitHub Pages (main /docs)

Status: ✅ **Done — actually, as of 2026-09-09.** Site live on GitHub Pages (`main` `/docs` of https://github.com/lculjak/focoit-ai-digest)
Merging a digest PR now auto-deploys the site with no manual steps.

Priority: High

Acceptance

- Settings → Pages → Deploy from branch → `main` / `docs`. Merging the digest PR deploys the site.
- **Load the site URL and get a 200.** Added 2026-09-09 — the criterion above describes a settings
  screen, and a settings screen is not a served page. See below.

### ⚠️ This item read ✅ Done from 2026-08-10 and was not true for a month

**The claim was `main` / `/docs`. The configuration was neither.** Measured 2026-09-09 against the
Pages API:

```
build_type: "workflow"        <- waits for a Pages deploy workflow; none exists in .github/workflows/
source:     { branch: "main", path: "/" }   <- "/", not "/docs"; there is no index.html at the root
builds:     none, ever
```

**Two independent faults, either one enough alone.** `build_type: workflow` means Pages waits for a
deploy workflow that was never written, so **nothing ever built** — zero builds, zero deployments, and
`/`, `/docs/`, `/index.html` and `/docs/index.html` all returned **404**. The `path` was wrong too, so
even switching to branch-deploy without correcting it would still have served nothing.

**The consequence is the part worth keeping.** Because this item read ✅ Done, the unmerged digest PRs
looked like the only thing between a run and a published page. They were not: **merging them would
have published nothing.** Three (W35/W36/W37) sat open from 2026-08-24 while the backlog said the
publishing path was finished. The site was believed working for a month because **the status was
written from the intent, not from the result** — nobody loaded the URL.

**Fixed 2026-09-09:** `build_type` → `legacy`, `source` → `main` `/docs` — what this item claimed all
along. Verified in the order that keeps the two questions apart: a build was triggered **before** any
digest PR was merged, so *"does Pages work"* was answered independently of *"do the merges work"*.
Result **built in 43s, site 200**. W35/W36/W37 were then merged oldest-first (each rewrote
`docs/index.html` and `post-ideas.json`, so #7 and #8 needed conflict resolution taking the newer
week); a second build (39s) serves **W37**, with all four archives `W33/W35/W36/W37` intact.

**W34 is permanently missing and is not a gap to backfill.** The 2026-08-17 scheduled run **failed** on
the Copilot CLI path bug that PR #5 fixed on 2026-08-20. The workflow reads the last 14 days, so a
backfill today would return current stories under a W34 label — a worse record than an honest gap.

**The lesson is not "check Pages".** It is that **a status asserting an outcome nobody observed is
indistinguishable from one that was verified**, and nothing here could tell them apart. Hence the new
acceptance line above: the old one described a settings screen.

## FAD-005 — First run: dispatch → review `[digest]` PR → merge

Status: ✅ Done (2026-09-30) — criteria met on **different dates**, recorded as such. **Run + PR:**
first dispatch produced PR #2 (`[digest]` 2026-W33, labels `digest` + `automated`, exactly the three
expected `docs/` files); reviewer **PASS** 2026-08-10
([response](prompts/FAD-005/responses/02-reviewer.md)); merged 2026-08-20. **Deploy-on-merge was
*not* met by that merge** — Pages was misconfigured (see FAD-004) and it published nothing. First
met **2026-09-09**, when W35/W36/W37 merged onto working Pages and the site served W37 with no manual
HTML editing. **Mobile** was not in the 2026-08-10 review; checked 2026-09-30 on the live URL at
375 px: **200**, no horizontal scroll, 15 outbound cards, Azure/Microsoft + GitHub source chips
selected by default (by design, per the workflow spec), so the counter reads *10 of 15* on load.

Priority: Medium

Acceptance

- Manual `workflow_dispatch` produces a single `[digest]`-labeled PR with an updated
  `docs/index.html`, `docs/data/digest-YYYY-Www.json`, and `docs/data/post-ideas.json`.
- Agent ran read-only + sandboxed; only write was via `safe-outputs`.
- Page: 15 stories, hybrid allocation satisfied (or documented relaxation), theme/search/filters work,
  renders on mobile, all cards link out; highlights block uses only Azure/Microsoft/GitHub sources.
- Merging deploys to the Pages URL with no manual HTML editing.

## FAD-006 — Auto-merge workflow (label-gated, disabled first)

Status: In progress — `digest-automerge.yml` + `scripts/check-digest-pr.py` on `feat/fad-006-digest-automerge`, shipping in **dry-run**. Done when enabled (`DIGEST_AUTOMERGE=true`) and a digest PR is observed merged by it with the site rebuilt.

Priority: Low

Context

`auto-merge-digest.yml` (plain Action): on a PR labeled `digest` + `automated`, wait for checks then
`gh pr merge --squash --auto`. Recommend **manual merge for ~3 weeks** to calibrate curation, then
enable.

Acceptance

- Workflow present but effectively manual until curation quality is trusted; then enabled.

Built (2026-12-15). Owner decisions: **dry-run until enabled**, and a **24 h hold** when live.

- The original sketch (`gh pr merge --squash --auto`) cannot work here: the repo has auto-merge off,
  and `main` has no required checks for `--auto` to wait on. The workflow merges itself instead.
- **Pages trap:** a merge made with `GITHUB_TOKEN` does **not** trigger a Pages build (GitHub
  docs). Without a fix, the site would silently stay on last week. The job requests one
  (`POST /pages/builds`, `pages: write`) after merging.
- `.github/workflows/digest-automerge.yml` runs when Repository Guardian completes and hourly
  Mon–Thu. It merges (merge commit, `--match-head-commit`) only a PR that is opened by
  `app/github-actions` on `digest/*`, labeled `digest` + `automated` and not `hold`, has all
  checks green, is `MERGEABLE`, is at least 24 h old, and passes the content gate. Otherwise it
  leaves one verdict comment on the PR, edited in place. While a PR stays open, the Digest
  Watchdog (FAD-013) still flags it.
- `scripts/check-digest-pr.py` (the content gate, run from `main`, reads PR files as data):
  only `docs/index.html` and `docs/data/*.json` change; exactly one digest file with 1–15
  complete stories; no URL repeated within it or from any earlier digest (FAD-015, now
  enforced, not just prompted); FAD-016 caps (MSRC ≤ 1 with a CVE URL, AWS ≤ 1, Sophos ≤ 1); the
  four contact URLs present.
- Tested locally against real PRs: W51 (#47) passes the content gate; **W49 (#42) is refused
  for exactly its 5 repeated W48 stories**; a PR touching `.github/workflows/` or `docs/CNAME`
  is refused. With PR #47's real metadata, the decision is held under 24 h, "would merge" in
  dry-run, merge when live, and refused with `hold` or without the `automated` label.

To enable: watch the dry-run verdicts for ~3 digests (calibration), then set the repo variable
`DIGEST_AUTOMERGE=true`. Not yet observed on GitHub: the hourly or Guardian-triggered runs, the
merge itself, and whether `GITHUB_TOKEN` may request the Pages build.

## FAD-007 — Observe + tune (2–3 runs)

Status: Open — **one baseline recorded**: W33 used **125.7 AIC (+12.4 overhead)** against the 500 cap
(~25%) ([FAD-005 review](prompts/FAD-005/responses/02-reviewer.md)). One run is not a trend — no
tuning decision yet. **2026-10-05: the AIC baseline no longer applies.** Since FAD-010 inference is
DeepSeek BYOK, and gh-aw reports `AI credits: (none)` for it: **`max-ai-credits: 500` limits
nothing on this route.** Cost now comes from the DeepSeek per-request export (PI-109), and the spend
limit has to live on the DeepSeek side (balance or per-key limit). First DeepSeek data point: run
37388750793 (W41), cost to be read from the export.

Priority: Low

Acceptance

- After 2–3 weekly runs, tune the `>=8` Azure/MS allocation floor, `max-ai-credits`, and the feed list
  (e.g. drop HN if noisy; handle Anthropic/OpenAI feeds lacking clean RSS).

## FAD-008 — Phase 2: surface on focoit.com (link first)

Status: ✅ Done (2026-10-05) — **slice 1: `digest.focoit.com` on GitHub Pages.** Steps 1–6 observed
2026-09-30 (domain verified, DNS, merge, HTTPS enforced, 200 + redirects, focoit.com nav link);
**step 7 observed 2026-10-05**: `docs/CNAME` survived the W41 digest merge (PR #25), and the domain
serves W41 — [evidence](prompts/FAD-008/responses/01-executor.md). Step 7 came five weeks late
because no weekly run succeeded between W37 and W41 ([FAD-010](#fad-010)). Serving it at
`focoit.com/digest/` remains a possible later slice. Chosen over
serving it at `focoit.com/digest/`: that site's CSP (`script-src 'self'`, `style-src 'self'`) blocks
this page's inline `<script>`/`<style>`, so it would load blank without either a per-route
`'unsafe-inline'` or externalising the template's JS/CSS — deferred until curation is proven.
`docs/CNAME` added; the workflow only writes `index.html` + `data/*.json`, so it survives weekly runs.
**Order matters:** once the CNAME is live, the `github.io` URL **redirects** to the custom domain, so
DNS goes in *before* the merge.

Priority: Low

Acceptance

- **Owner (Cloudflare):** verify `focoit.com` for GitHub Pages (account-level, TXT
  `_github-pages-challenge-lculjak`) — closes the subdomain-takeover window; then `digest` **CNAME →
  `lculjak.github.io`**, **DNS only** (grey cloud) so GitHub can issue the certificate.
- `https://digest.focoit.com/` returns **200** with a valid certificate; **Enforce HTTPS** on; the old
  `github.io` URL redirects to it.
- `docs/CNAME` is still present after the **next weekly digest PR merges** (observed, not assumed).
- Add a "Weekly AI Digest" link on focoit.com → `https://digest.focoit.com/`. Do **not** wire
  cross-repo automation into `focoitwebsite` yet.

## FAD-009 — Render story text as text, not HTML (`innerHTML`)

Status: Open — **fix written and tested 2026-09-30, blocked on the workflow recompile.** The
[spec](prompts/FAD-009/plan.md) holds the exact diffs, the test, the blockers and the unblock options.
**Unblock path chosen: option B, via [FAD-010](#fad-010).** Once the upgrade is proven, this becomes
an ordinary prompt change. **2026-10-05: unblocked once FAD-010 merges.** v0.89.21 compiles without
the hand patch, so the instruction change is a normal recompile.

Priority: Low

Context

`docs/index.html` inserts the agent-written `tldr` and `why` with `innerHTML`, and sets `href` from
`url` unchecked. Those fields come from external feeds, so feed-supplied markup would run on
`digest.focoit.com` (`<img onerror>`, `javascript:` links). Exposure is low (static page, no
login/cookies/forms, every digest human-reviewed), but the guarantee should not depend on a reviewer.

The page fix is small. The blocker is shipping the matching **workflow instruction**, without which
Monday's run regenerates the page and can bring it back:

- **B1:** a clean recompile with the pinned v0.85.4 reverts **PR #5's hand patch**
  (`/usr/local/bin/copilot` → `copilot`), the bug that failed the W34 run. Re-applying it by hand was
  blocked as a CI bypass, so it is an owner decision.
- **B2:** gh-aw is not pinned locally. It was installed at v0.86.2, and `--pin v0.85.4` upgraded it
  to **v0.89.21** instead. Each newer compiler rewrites hundreds of lock lines.

Acceptance

- Story fields rendered with `textContent`/`append()`; links set only for `http(s)` URLs.
- Workflow instructions + preflight require it; lock recompiled and committed with the `.md`;
  `gh aw compile` 0/0; the harness still calls PATH-resolved `copilot`; a **`workflow_dispatch` run
  succeeds**.
- The next weekly page has no `innerHTML` on story fields (observed, not assumed).

## FAD-010 — Upgrade gh-aw v0.85.4 → v0.89.21, pin the model; retire the PR #5 hand patch

Status: In progress (2026-10-05) — **fixed on the branch, proven by a dispatch run; awaiting merge and
the next scheduled Monday run.** Three commits, one dispatch each
([spec](prompts/FAD-010/plan.md) has the full record):

| Commit | Change | Dispatch | Result |
|---|---|---|---|
| A | gh-aw v0.89.21; PR #5's hand patch retired | 37386702875 | ✅ `copilot` found (pre-flight *accessible and executable*); ❌ harness refused unresolved `auto` |
| B | model pinned | 37387169301 | ❌ **`Authentication failed with provider (HTTP 403)`**, the real cause |
| C | **DeepSeek via Copilot BYOK** (`deepseek-v4-flash`, secret `DEEPSEEK_API_KEY`); policy 1.7 | 37388750793 | ✅ **end to end**; W41 digest PR #25 |

**The root cause was not the model.** After Copilot Pro was stopped (policy v1.2), every request to
GitHub Copilot inference returned **HTTP 403**. The `/models` 403 and the `auto` error since
2026-09-14 were where that refusal surfaced first. Inference now goes to DeepSeek; the Copilot CLI
still runs the agent.

Priority: **High** (raised from Medium 2026-10-05) — **no digest has published since W37.** Every
scheduled run since 2026-09-14 failed, so W38–W41 are missing, and every workflow change is blocked
until this lands (FAD-009, and FAD-008's step 7, which needs a digest merge).

### ⚠️ Four weekly runs failed in a row, and nothing flagged it

| Run (UTC) | Copilot CLI | `/models` catalog | Result |
|---|---|---|---|
| 2026-09-07 | 1.0.80 | fetched 46 | ✅ `auto` resolved to `claude-sonnet-5`; W37 published |
| 2026-09-14 | 1.0.83 | **403** | ❌ `400 Model "auto" has no AI credits pricing and no default pricing is configured` |
| 2026-09-21 | — | — | ❌ same step (*Execute GitHub Copilot CLI*), same lock |
| 2026-09-28 | 1.0.85 | **403** | ❌ same `400` |
| 2026-10-05 | — | — | ❌ `activation` never got a runner (*"not acquired by Runner of type hosted"*), cancelled after 15 min, during a GitHub Actions incident (opened 19:11; run queued 19:34). Would have hit the `400` anyway |

**Same lock (`9eaabf1`) for the success and the failures; nothing in this repo changed.** Two
unpinned things combined:

1. **The model.** `engine: copilot` sends `COPILOT_MODEL: auto`. That only works while the harness can
   fetch the model catalog and resolve `auto` to a real model.
2. **The Copilot CLI version.** The lock records 1.0.78, but the install step resolves "latest
   in 1.0.21..1.0.87" from the **runner's toolcache**, so the version drifts with GitHub's runner
   image (1.0.80 → 1.0.83 → 1.0.85). From 1.0.83 the catalog fetch returns **403**, `auto` reaches
   the AWF API proxy unresolved, and the proxy rejects it because it cannot price `auto`.

Every failed run also logs `pre-flight: command not found: copilot (F_OK check failed)` for PR #5's
hand-patched bare `copilot`. That is **not** the failure (the CLI still ran and returned the `400`),
but it is one more reason to retire the patch.

**How it went unnoticed for four weeks:** a failed scheduled run opens no PR, and only an open PR
gets looked at. The site kept serving W37. *A digest that silently stops is indistinguishable from a
quiet week* (the same lesson as FAD-004 and as `focoitwebsite`'s report freshness check).

Context

The committed lock carries PR #5's hand patch (`/usr/local/bin/copilot` → `copilot`, the W34
failure), and a v0.85.4 recompile reverts it. A throwaway **v0.89.21** compile (2026-09-30, 0/0)
calls `${RUNNER_TEMP}/gh-aw/bin/copilot` instead, with `/usr/local/bin/copilot` appearing **0**
times. The local pin doesn't hold anyway: gh-aw self-upgraded to v0.89.21 when asked to pin v0.85.4.
The upgrade also moves Copilot CLI 1.0.78 → 1.0.87, the MCP gateway v0.4.8 → v0.4.25 and the GitHub
MCP server v1.8.0 → v1.12.2, and adds two OTLP secrets to the manifest (expected optional; check).
About 920 lock lines change. **The new path is unproven until a run uses it.**

Acceptance

- **Two commits, two dispatch runs, so each failure has one cause:**
  1. **Upgrade only** (`.md` unchanged): lock compiled by v0.89.21, `gh aw compile` 0/0, `.md` +
     `.lock.yml` + `actions-lock.json` committed together, no hand patch left. Dispatch from the
     branch. The agent step must **find `copilot`** (no ENOENT, no pre-flight `command not found`).
     It may still fail on the `auto` `400`, and that is acceptable here; a failure costs seconds, not
     credits.
  2. **Pin the model** in the frontmatter (`claude-sonnet-5`, which produced the last good digest;
     confirm the `engine:` syntax against the v0.89.21 reference), recompile, and dispatch again. The
     run must **succeed end to end**: no `Model "auto"` anywhere in the log, the detection step
     passes, and a `[digest]` PR opens with the three expected files.
- Consider pinning the **Copilot CLI version** too (`engine.version`), so a runner image can't
  change it under the lock again. Decide while executing and record the choice.
- Dispatch only when GitHub Actions is healthy, and not on a Monday (the scheduled run uses `main`'s
  lock). Record the AIC for FAD-007.
- After merge, the **next scheduled Monday run** succeeds (observed, not assumed).
- Rollback is a revert: the old lock still has the patch (and still fails on `auto`, so a rollback
  restores today's state, not a working one).
- **Follow-up, separate item:** a failed scheduled run must reach a human (issue, notification, or a
  site staleness check), so the next outage isn't found by accident four weeks later.

## FAD-011 — The secret patterns stood down wherever gitleaks was installed

Status: ✅ Done (2026-10-02) — propagated from the playbook's **PI-104** (the insight, not the file).

Priority: High

The structured secret patterns ran only when gitleaks was **absent** (`-not $gitleaks`), so on the dev
machine — gitleaks installed, and where a key gets pasted — they never ran; only CI's `guardian` job
(no gitleaks) used them. gitleaks 8.30.1's default rules match none of `sk-ant-…`, `sk-<32 alnum>` or
`github_pat_…`. **Observed before the fix, gitleaks present:** all three planted shapes staged → exit 0.
**After:** each blocks as `SECRET` naming the pattern, gitleaks still present; clean `-All -Strict`
unchanged (PASS). Also adds `sk-[A-Za-z0-9]{32,}` (DeepSeek / OpenAI classic), which this set lacked;
a census of the tree found 0 matches for it and for the rest of the set. Evidence lives in the
playbook (`roadmap/prompts/PI-104/`). Left as found: this gate's `-match` is case-insensitive where
the playbook's is `-cmatch` — still 0 matches either way.

## FAD-012 — A `git mv` walked past the pre-commit gate

Status: ✅ Done (2026-10-02) — propagated from the playbook's **PI-088**, via PI-104.

Priority: High

The staged set was built with `--diff-filter=ACM`, and a rename is `R`, so a staged `git mv` + edit
gave an **empty** set: *"No files to validate"*, exit 0, and gitleaks never ran. **Observed before:**
`README.md` renamed (`R098`) with a planted key appended → exit 0, gitleaks present. **After
(`ACMRT`):** the same rename blocks as `SECRET` naming the pattern.

## FAD-013 — A failed weekly run must reach a human

Status: In progress — `digest-watchdog.yml` merged (PR [#49](https://github.com/lculjak/focoit-ai-digest/pull/49)); notification path proven 2026-12-15. Done when a stale-run or pending-PR alert fires for real (not forced).

Priority: Medium

Context

Every scheduled run from 2026-09-14 to 2026-10-05 failed, and nobody noticed for four weeks. A failed
run opens no PR, and the PR is the only thing anyone looks at; the site kept serving W37. The same
lesson as FAD-004 and `focoitwebsite`'s report freshness check: **a digest that silently stops is
indistinguishable from a quiet week.**

Acceptance

- A failed scheduled run produces something a human sees without going looking: an issue on failure,
  a notification, or a staleness check on the site's last-updated date. Choose and record why.
- Proven by a deliberately failed run (observed, not assumed).

Chosen (2026-12-15): **an issue, not a staleness banner.** `.github/workflows/digest-watchdog.yml`
(plain Action, no gh-aw compile) opens one `digest-watchdog` issue assigned to the owner, which
GitHub delivers by email and mobile push, and closes it once all checks pass. It fires when:

- no successful digest run in the last **8 days**, or the latest run ended other than `success`;
- a `digest` PR has been open over **24 h**. Widened from "failed run" after W48–W50: every run
  succeeded, but the PRs sat 1–11 days unmerged, and an unmerged digest publishes nothing.

Triggers: Tue + Thu 12:00 UTC, right after every digest run (`workflow_run`), and
`workflow_dispatch` with `force_alert` to prove the path. 8 days, not 7: GitHub has started the
Monday 11:05 cron 6–21 h late (W51 started Tue 08:28), so 7 days would false-alarm.

Observed 2026-12-15 on GitHub:

- `force_alert` dispatch (run 49563695983) opened issue [#50](https://github.com/lculjak/focoit-ai-digest/issues/50), assigned to the owner. ✅
- Plain dispatch (run 49563807604) found all checks passing and closed #50 with "All clear". ✅
- Not yet observed on GitHub: the stale-run and pending-PR branches (dry-run only, thresholds forced)
  and the `workflow_run` trigger (fires on the next digest run). First scheduled check: Thu 2026-12-17.

## FAD-014 — Adopt the playbook's `AGENTS.md` layout

Status: **✅ Done** (2026-10-29) — PR [#34](https://github.com/lculjak/focoit-ai-digest/pull/34) merged (`a187ec7`), read back from GitHub. ~~In progress — PR open; mark Done when it merges.~~

Priority: Low

Kind: repo/process. Propagated from the AI Engineering Playbook's **PI-136** (spec in its `roadmap/prompts/PI-136/`), drafted by `/propagate-policy layout:agents-md`.

### What changes

- **`AGENTS.md`** (new) holds this repo's instructions — the former `CLAUDE.md`, section for section — so every coding agent that follows the convention reads them.
- **`CLAUDE.md`** becomes `@AGENTS.md` plus a short *Claude Code only* section: nothing names a Claude Code mechanism, so it holds only a pointer line.
- `scripts/validate-repository.ps1`: the root-file list allows `AGENTS.md`.

No policy or project wording changed in the move.

### Verified (2026-10-29)

- Every line of the old `CLAUDE.md` is in `AGENTS.md` or the new `CLAUDE.md` (scripted check), apart from the renamed title and the moved lines named above.
- `scripts/validate-repository.ps1 -All`: PASS, 0 warnings.

### Note

opencode review seats load `AGENTS.md` even with `OPENCODE_DISABLE_CLAUDE_CODE=1`, so they will now read these instructions; what a review fixture should keep out of it is the playbook's PI-119 question.

## FAD-015 — A weekly digest must not repeat last week's stories

Status: In progress — prompt fixed on `feat/digest-no-repeats`; Done when a scheduled run is observed with no repeats.

Priority: Medium

Context

W49 (PR [#42](https://github.com/lculjak/focoit-ai-digest/pull/42)) shipped **5 of 15 stories already published in W48**. The cause is structural, not a one-off: research reads the **last 14 days** on a **weekly** schedule, so every run overlaps the previous one, and nothing told the agent what was already published. The window stays at 14 days on purpose (a missed week, as in W34 or W37–W40, loses nothing); the fix is to exclude what is already out. The W49 repeats were removed by hand in PR [#43](https://github.com/lculjak/focoit-ai-digest/pull/43), leaving W49 at 10 stories.

What changed (`.github/workflows/weekly-ai-digest.md`, recompiled with gh-aw v0.89.21, 0 errors / 0 warnings)

- §1: read every `docs/data/digest-*.json` and drop any candidate whose URL, or announcement under another URL, is already published.
- §2: 15 stories, **fewer** with the shortfall stated in the PR body, rather than padding with a repeat.
- §3: the counter is "Showing X of N", computed, never a hard-coded 15.
- §5 preflight: no URL from an earlier digest; the PR body lists the files checked and how many candidates were dropped as already published.

Acceptance

- `gh aw compile` clean; `.md` + `.lock.yml` committed together. ✅
- The next scheduled run's digest shares **no URL** with any earlier `docs/data/digest-*.json` (checked by script, not by reading the PR body), and its PR body reports the files checked and the drop count.

## FAD-016 — Add security sources: Sophos, MSRC Security Update Guide, AWS Security Blog

Status: In progress — prompt + allowlist on `feat/fad-016-security-sources`; Done when a dispatch run shows the acceptance lines below.

Priority: Medium

Context

The digest has a `security` tag but no security source: every feed is a vendor, AI-lab or general
tech feed. Requested sources, with the pages that prompted them:

| Source | Example given | Feed (probed 2026-12-15 from the dev machine) |
|---|---|---|
| Sophos blog | [Agentic AI framework drives web application attack](https://www.sophos.com/en-us/blog/agentic-ai-framework-drives-web-application-attack) | **Unreachable.** `www.sophos.com` timed out for every URL tried, the article included; `news.sophos.com/en-us/feed/` 301s to `www.sophos.com/blog/en-us/feed/`, which also times out. Likely bot protection, so a runner may fare no better. |
| MSRC Security Update Guide | [CVE-2026-142748](https://msrc.microsoft.com/update-guide/vulnerability/CVE-2026-142748) | `https://api.msrc.microsoft.com/update-guide/rss`: 200, RSS 2.0, but **5,944 items** (every CVE, not just the last 14 days). |
| AWS Security Blog | [aws.amazon.com/blogs/security](https://aws.amazon.com/blogs/security/) | `https://aws.amazon.com/blogs/security/feed/`: 200, RSS, current posts. |

Decisions to make before the prompt changes

- **Sophos:** find a reachable feed from a GitHub runner (one test dispatch), or drop it and record
  why. Don't let the agent scrape a site that refuses automated clients.
- **MSRC volume:** the agent must not read 5,944 entries. Filter to the 14-day window, then keep only
  Critical, exploited or publicly disclosed CVEs in Azure, AI or developer-platform products.
  Present them as one rollup story, not one story per CVE.
- **Lens:** the digest is "Azure + AI architecture first". AWS Security is off that lens unless the
  item is cross-cloud or AI/agent security (e.g. MCP, agent identity). Cap it like the other
  "industry signal" sources (<= 3, and likely <= 1).
- **Allocation:** decide whether MSRC counts toward the >= 8 Azure/Microsoft floor. Today the floor
  is "the first five feeds".

Decided (2026-12-15, owner)

- **MSRC stays outside the >= 8 floor**, which keeps meaning "the first five feeds", so a heavy
  patch week cannot crowd out platform news. It is also excluded from the Highlights block.
- **MSRC is one rollup story a week**, or none in a quiet week. It reads the **SUG API**
  (`api.msrc.microsoft.com/sug/v2.0/en-US/vulnerability`), not the RSS: the API has `severity`,
  `exploited`, `publiclyDisclosed` and `tag`, and takes OData `$filter`. Probed 2026-12-15 with a
  14-day window: exploited or disclosed = **6** CVEs (incl. Azure API Management, Entra Connect
  Sync, .NET Framework); Critical = **110**, cut down by product `tag`. The rollup's `url` is its
  most urgent new CVE, never the generic update-guide page, because the duplicate check is by
  URL and a fixed URL would drop the rollup from week two. CVEs already named in an earlier
  digest are excluded.
- **AWS Security Blog and Sophos: at most 1 story each, on-lens only** (AI/agent security,
  spanning clouds, or regulated-industry implications).
- **Sophos is kept, optional:** the runner's first fetch proves or disproves reachability, and a
  failure is reported in the PR body rather than worked around.

Acceptance

- `.github/workflows/weekly-ai-digest.md`: feeds added to §1, the curation rules above added to §2,
  and the new domains added to `network.allowed` (`api.msrc.microsoft.com`, `msrc.microsoft.com`,
  `aws.amazon.com`, and a Sophos host if one is reachable). Recompiled with `gh aw compile`
  (0 errors / 0 warnings); `.md` + `.lock.yml` (+ `actions-lock.json` if changed) committed together.
- A dispatch run's PR body lists each new feed as fetched or failed, with the reason.
- The digest carries at least one `security` story from a new source, or the PR body says why none
  qualified. Observed, not assumed.

---

# Revision History

| Version | Date | Change |
|---------|------|--------|
| 1.0 | 2026-08-10 | Initial backlog seeded from the draft spec (§10 setup + §11 acceptance); FAD-001 adoption scaffold done |
| 1.1 | 2026-08-10 | FAD-002 done: workflow compiled clean; FAD-003 updated to reflect June 2026 PAT-free auth change |
| 1.2 | 2026-08-10 | FAD-003 done: Copilot Pro verified active (personal account, Path B) |
| 1.3 | 2026-08-10 | FAD-004 done: GitHub Pages enabled at https://lculjak.github.io/focoit-ai-digest/ |
| 1.4 | 2026-09-09 | **FAD-004's ✅ Done was false for a month, and the site was never live.** Measured against the Pages API: `build_type` was **`workflow`** — waiting on a deploy workflow that does not exist in `.github/workflows/` — and `source.path` was **`/`**, not `/docs`. **Zero builds ever**; `/`, `/docs/`, `/index.html` and `/docs/index.html` all **404**. Two independent faults, either enough alone. **What it cost:** the ✅ made the unmerged digest PRs look like the only thing between a run and a published page, when **merging them would have published nothing** — three sat open from 2026-08-24 while this backlog said publishing was finished. **Fixed:** `legacy` + `main` `/docs`, with the build triggered **before** any merge so *"does Pages work"* stayed separable from *"do the merges work"* — **built 43s, site 200**. W35/W36/W37 then merged oldest-first with conflict resolution on `docs/index.html` and `post-ideas.json` (each rewrites both); second build 39s, serving **W37**, archives `W33/W35/W36/W37` intact. **W34 stays missing on purpose** — its 2026-08-17 run failed on the Copilot CLI path bug PR #5 fixed, and the workflow reads the last 14 days, so a backfill would file current stories under a W34 label. **A new acceptance line added: load the URL and get a 200** — the original criterion described a settings screen, and a settings screen is not a served page. **Also corrected in passing: this file's own header said `Version: 1.1` while its revision history ended at `1.3`** — the same defect in miniature, a record disagreeing with itself because nobody re-read it |
| 1.5 | 2026-09-30 | **FAD-005 done, with the dates it was actually met.** Run + PR #2 reviewed PASS 2026-08-10 and merged 2026-08-20, but that merge **deployed nothing** (FAD-004's broken Pages), so *"merging deploys"* was first met **2026-09-09** (W35–W37). **Mobile was never in the original review** — verified 2026-09-30 on the live URL at 375 px rather than inferred from the PASS. FAD-007 gets its first **AIC baseline** (125.7 + 12.4 overhead, ~25% of cap), marked as one data point, not a trend |
| 1.6 | 2026-09-30 | **FAD-008 started: `digest.focoit.com` on GitHub Pages** (`docs/CNAME`), chosen over `focoit.com/digest/` because that site's CSP blocks this page's inline script/style. Acceptance rewritten around what must be **observed**: domain verified, HTTPS 200, old URL redirects, and `CNAME` surviving the next weekly run. Records the ordering trap — the `github.io` URL redirects the moment the CNAME is live, so DNS precedes the merge |
| 1.7 | 2026-09-30 | FAD-008 slice 1 **live**: steps 1–6 observed and recorded in `prompts/FAD-008/responses/01-executor.md` — domain verified, DNS grey-cloud, PR #16 merged after DNS, HTTPS enforced (via API), `digest.focoit.com` 200 with both old URLs 301-ing to it, and the focoit.com nav link live (`focoitwebsite#31`). Stays **in progress** until the CNAME is seen surviving a weekly digest merge |
| 1.8 | 2026-09-30 | **FAD-009 added (Low): story text rendered through `innerHTML`.** Fix written and tested (injected `<img onerror>` stays inert, `javascript:` links get no `href`), not shipped: the matching workflow instruction needs a recompile, and a clean v0.85.4 compile **reverts PR #5's hand patch** to the Copilot CLI path, the W34 failure. Also records that gh-aw is **not actually pinned** on the dev machine (installed v0.86.2; `--pin v0.85.4` upgraded it to v0.89.21). Diffs, test and unblock options in `prompts/FAD-009/plan.md` |
| 1.9 | 2026-09-30 | **FAD-010 added (Medium, next): upgrade gh-aw to v0.89.21 and retire PR #5's hand patch.** A throwaway v0.89.21 compile emits `${RUNNER_TEMP}/gh-aw/bin/copilot`, with zero `/usr/local/bin/copilot`, so the W34 path bug looks fixed by the compiler, but that is **unproven until a dispatch run uses it**, which is the gating acceptance line. FAD-009's unblock path set to option B via FAD-010 |
| 1.10 | 2026-10-02 | **FAD-011 added and done: the secret patterns now run alongside gitleaks**, not only in its absence, plus the `sk-<32>` shape. Observed blocking with gitleaks 8.30.1 present; before the fix the same plants passed. Propagated from playbook PI-104 |
| 1.11 | 2026-10-02 | **FAD-012 added and done: the staged set now includes renames** (`ACM` → `ACMRT`). Before, a `git mv` carrying a planted key reported *"No files to validate"* and exited 0; after, it blocks. Playbook PI-088, propagated by PI-104 |
| 1.12 | 2026-10-05 | **FAD-010 raised to High and re-scoped: the digest has been down since W37.** Every scheduled run since 2026-09-14 failed with `400 Model "auto" has no AI credits pricing`: the model is unpinned (`COPILOT_MODEL: auto`) and the Copilot CLI drifts with the runner toolcache (1.0.80 resolved `auto` through the `/models` catalog; from 1.0.83 that fetch returns 403). Same lock for the last success and all failures. The 2026-10-05 run never got a runner (GitHub Actions incident). FAD-010 now pins the model too, in two commits with a dispatch run each so every failure has one cause; a CLI version pin is to be decided while executing. Records that **a failed scheduled run reached nobody for four weeks**, as a follow-up. FAD-008 step 7 is noted as waiting on it |
| 1.13 | 2026-10-05 | **FAD-010 fixed on the branch and proven by dispatch.** Three commits, one dispatch run each: A (gh-aw v0.89.21, hand patch retired) found `copilot`; B (model pinned) exposed the real cause, **HTTP 403 from GitHub Copilot inference** after Copilot Pro was stopped; C (**DeepSeek via Copilot BYOK**, policy 1.7) succeeded end to end and opened the W41 digest (PR #25). Stays in progress until merge and the next scheduled Monday run. **FAD-007:** `max-ai-credits` limits nothing on the DeepSeek route; cost comes from the DeepSeek export. **FAD-009:** unblocked once FAD-010 merges. **FAD-013 added (Medium):** a failed weekly run must reach a human |
| 1.14 | 2026-10-05 | **FAD-008 done.** Step 7 observed: after the W41 digest merge (PR #25, `2150c6d`), `docs/CNAME` still reads `digest.focoit.com`, Pages built from the merge, `digest.focoit.com` serves W41 with a valid certificate, and the `github.io` URL still 301s to it. It came five weeks late because the weekly run was down until FAD-010 |
| 1.15 | 2026-10-29 | FAD-014 filed: adopt the playbook's `AGENTS.md` layout (PI-136); `CLAUDE.md` now imports it. |
| 1.16 | 2026-10-29 | FAD-014 ✅ Done: PR [#34](https://github.com/lculjak/focoit-ai-digest/pull/34) merged; `AGENTS.md` holds the instructions and `CLAUDE.md` imports it. |
| 1.17 | 2026-12-05 | **FAD-015 added: the weekly run repeated 5 W48 stories in W49.** A 14-day window on a weekly schedule always overlaps, and the prompt never said what was published; it now excludes every URL in `docs/data/digest-*.json`, allows a documented shortfall below 15, and checks both in preflight. W49 deduplicated by hand in PR #43. In progress until a scheduled run is observed clean |
| 1.18 | 2026-12-15 | **FAD-013 in progress: `digest-watchdog.yml`.** A missed/failed run or a `digest` PR open over 24 h opens a `digest-watchdog` issue assigned to the owner; it closes itself when healthy. Scope widened to pending PRs: W48–W50 all ran, but sat 1–11 days unmerged. Logic dry-run against the live repo (healthy → no issue; thresholds forced → stale + PR #47 reported); the forced-alert dispatch after merge is the remaining acceptance line |
| 1.19 | 2026-12-15 | FAD-013: PR #49 merged; the notification path observed on GitHub (forced alert opened issue #50 assigned to the owner, a healthy check closed it). Stays in progress until a real stale-run or pending-PR alert fires |
| 1.20 | 2026-12-15 | **FAD-016 added: security sources** (Sophos, MSRC Security Update Guide, AWS Security Blog). Feeds probed: AWS and MSRC respond (MSRC has 5,944 items, so it needs filtering); Sophos times out for automated clients. Records the open decisions on lens, allocation and network allowlist |
| 1.21 | 2026-12-15 | FAD-016 in progress: owner decisions recorded (MSRC outside the floor as one rollup via the SUG API; AWS/Sophos max 1 each, on-lens). Prompt §1/§2/§5 and allowlist changed; `gh aw compile` 0/0. Awaits a dispatch run |
| 1.22 | 2026-12-15 | FAD-006 in progress: `digest-automerge.yml` (dry-run unless `DIGEST_AUTOMERGE=true`, 24 h hold, `hold` label) + `scripts/check-digest-pr.py` content gate. Records the `GITHUB_TOKEN` → no-Pages-build trap and its fix. Gate refuses W49's 5 repeats in a local test |
