#!/usr/bin/env python3
"""Gate for a weekly digest PR (FAD-006).

Content mode (local use, e.g. on an old PR):
    python3 scripts/check-digest-pr.py --head <sha> --base <ref> --files <path> [<path> ...]
PR mode (the auto-merge workflow), from `gh pr view <n> --json author,headRefName,headRefOid,
baseRefName,labels,createdAt,mergeable,statusCheckRollup,files`:
    python3 scripts/check-digest-pr.py --pr-json pr.json --base <ref> [--hold-hours 24] [--enabled]
PR mode adds the PR checks (author, branch, labels, CI, mergeable), the hold window, and the
decision: "action" is "merge" only when everything passes, the hold has expired and --enabled.

Reads files with `git show <ref>:<path>` only: nothing from the PR is executed.
Prints JSON {"ok", "failures", "summary", ...}; exit 0 = gate passes, 1 = it does not.
"""
import argparse
import datetime as dt
import json
import re
import subprocess
import sys

BOT = "app/github-actions"
GREEN = {"SUCCESS", "SKIPPED", "NEUTRAL"}

ALLOWED = re.compile(r"^docs/(index\.html|data/[A-Za-z0-9._-]+\.json)$")
DIGEST = re.compile(r"^docs/data/digest-\d{4}-W\d{2}\.json$")
FIELDS = ("title", "url", "source", "date", "tldr", "why", "importance", "tags")
MAX_STORIES = 15
CONTACT_URLS = (
    "https://focoit.com/",
    "https://calendly.com/leonardo-culjak/30min",
    "https://linkedin.com/in/leonardo-ccc",
    "mailto:info@focoit.com",
)
# FAD-016 caps: (label, match on `source`, max stories)
SOURCE_CAPS = (
    ("MSRC", re.compile(r"msrc", re.I), 1),
    ("AWS Security Blog", re.compile(r"\baws\b|amazon", re.I), 1),
    ("Sophos", re.compile(r"sophos", re.I), 1),
)
MSRC_URL = re.compile(r"^https://msrc\.microsoft\.com/update-guide/vulnerability/CVE-\d{4}-\d+/?$")


def git_show(ref, path):
    return subprocess.run(["git", "show", f"{ref}:{path}"], check=True,
                          capture_output=True).stdout.decode("utf-8-sig")


def git_ls(ref, prefix):
    out = subprocess.run(["git", "ls-tree", "-r", "--name-only", ref, prefix], check=True,
                         capture_output=True, text=True).stdout
    return [p for p in out.splitlines() if p]


def norm(url):
    return url.strip().rstrip("/").lower()


def pr_checks(pr):
    """Failures from the PR's metadata (who opened it, where, labels, CI, mergeability)."""
    failures = []
    author = (pr.get("author") or {}).get("login")
    if author != BOT:
        failures.append(f"author is {author}, not {BOT}")
    if not str(pr.get("headRefName", "")).startswith("digest/"):
        failures.append(f"branch {pr.get('headRefName')} is not digest/*")
    if pr.get("baseRefName") != "main":
        failures.append(f"base is {pr.get('baseRefName')}, not main")
    labels = {l.get("name") for l in pr.get("labels") or []}
    if not {"digest", "automated"} <= labels:
        failures.append("missing label `digest` or `automated`")
    if "hold" in labels:
        failures.append("labeled `hold`")
    checks = [(c.get("name") or c.get("context") or "?",
               c.get("conclusion") or c.get("state") or "PENDING")
              for c in pr.get("statusCheckRollup") or []]
    if not checks:
        failures.append("no checks have run on the head commit yet")
    not_green = [f"{n}={s}" for n, s in checks if s not in GREEN]
    if not_green:
        failures.append(f"checks not all green: {', '.join(not_green)}")
    if pr.get("mergeable") != "MERGEABLE":
        failures.append(f"GitHub reports mergeable={pr.get('mergeable')}")
    return failures


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--head")
    ap.add_argument("--files", nargs="+")
    ap.add_argument("--pr-json")
    ap.add_argument("--hold-hours", type=float, default=24)
    ap.add_argument("--enabled", action="store_true")
    a = ap.parse_args()

    failures, summary, pr = [], {}, None
    if a.pr_json:
        with open(a.pr_json, encoding="utf-8") as fh:
            pr = json.load(fh)
        a.head = pr["headRefOid"]
        a.files = [f["path"] for f in pr.get("files") or []]
        failures += pr_checks(pr)
    if not a.head or not a.files:
        ap.error("give --pr-json, or both --head and --files")

    # 1. Scope: the agent may only touch the page and its data.
    outside = [f for f in a.files if not ALLOWED.match(f)]
    if outside:
        failures.append(f"files outside docs/index.html and docs/data/*.json: {', '.join(outside)}")

    # 2. Exactly one digest file, well-formed.
    digests = [f for f in a.files if DIGEST.match(f)]
    if len(digests) != 1:
        failures.append(f"expected exactly one docs/data/digest-YYYY-Www.json, found {len(digests)}")
    stories = []
    if digests:
        summary["digest"] = digests[0]
        try:
            stories = json.loads(git_show(a.head, digests[0]))
            if not isinstance(stories, list):
                raise ValueError("top level is not an array")
        except Exception as e:  # noqa: BLE001 - report any parse problem as a failure
            failures.append(f"{digests[0]} does not parse as a JSON array: {e}")
            stories = []
    summary["stories"] = len(stories)
    if digests and not 1 <= len(stories) <= MAX_STORIES:
        failures.append(f"{len(stories)} stories; expected 1..{MAX_STORIES}")
    for i, s in enumerate(stories):
        missing = [k for k in FIELDS if not (isinstance(s, dict) and s.get(k))]
        if missing:
            failures.append(f"story {i + 1} missing/empty: {', '.join(missing)}")

    # 3. No repeats: within the digest, and against every earlier digest on the base (FAD-015).
    urls = [norm(s["url"]) for s in stories if isinstance(s, dict) and isinstance(s.get("url"), str)]
    dupes = sorted({u for u in urls if urls.count(u) > 1})
    if dupes:
        failures.append(f"URL repeated within the digest: {', '.join(dupes)}")
    published = {}
    earlier = [p for p in git_ls(a.base, "docs/data/") if DIGEST.match(p) and p not in digests]
    for p in earlier:
        try:
            for s in json.loads(git_show(a.base, p)):
                if isinstance(s, dict) and isinstance(s.get("url"), str):
                    published.setdefault(norm(s["url"]), p)
        except Exception:  # noqa: BLE001 - an unreadable old digest should not block the gate
            continue
    repeats = [f"{u} (in {published[u]})" for u in urls if u in published]
    summary["earlier_digests_checked"] = len(earlier)
    summary["repeats"] = len(repeats)
    if repeats:
        failures.append(f"{len(repeats)} story URL(s) already published: " + "; ".join(repeats))

    # 4. FAD-016 source caps.
    for label, rx, cap in SOURCE_CAPS:
        hits = [s for s in stories if isinstance(s, dict) and rx.search(str(s.get("source", "")))]
        summary[f"source:{label}"] = len(hits)
        if len(hits) > cap:
            failures.append(f"{len(hits)} {label} stories; cap is {cap}")
        if label == "MSRC":
            bad = [s.get("url") for s in hits if not MSRC_URL.match(str(s.get("url", "")))]
            if bad:
                failures.append(f"MSRC rollup url must be a CVE page, got: {', '.join(map(str, bad))}")

    # 5. The fixed contact block survives (docs/index.html at head).
    try:
        page = git_show(a.head, "docs/index.html")
        missing = [u for u in CONTACT_URLS if u not in page]
        if missing:
            failures.append(f"contact block missing: {', '.join(missing)}")
    except subprocess.CalledProcessError:
        failures.append("docs/index.html missing at head")

    result = {"ok": not failures, "failures": failures, "summary": summary}
    if pr is not None:
        created = dt.datetime.fromisoformat(pr["createdAt"].replace("Z", "+00:00"))
        age_h = (dt.datetime.now(dt.timezone.utc) - created).total_seconds() / 3600
        held = age_h < a.hold_hours
        mode = "live" if a.enabled else "dry-run"
        if failures:
            verdict = "**Will not merge.** Fix it or merge by hand:\n" + "".join(f"- {f}\n" for f in failures)
        elif held:
            verdict = (f"**Passes all checks.** Hold window: merges once {a.hold_hours:g} h old. "
                       "Add the `hold` label to stop it.")
        elif a.enabled:
            verdict = f"**Merged** by Digest Auto-merge (all checks passed, {age_h:.0f} h old)."
        else:
            verdict = ("**Would merge now** (dry-run: set the repo variable `DIGEST_AUTOMERGE=true` "
                       "to enable).")
        result.update(
            sha=a.head, age_hours=round(age_h, 1), held=held, mode=mode,
            action="merge" if (not failures and not held and a.enabled) else "none",
            comment=(f"<!-- digest-automerge -->\n**Digest Auto-merge** ({mode}), head `{a.head[:7]}`"
                     f"\n\n{verdict}\n\nGate: `{json.dumps(summary)}`\n"),
        )
    print(json.dumps(result, indent=2))
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
