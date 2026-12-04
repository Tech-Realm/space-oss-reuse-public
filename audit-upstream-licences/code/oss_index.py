#!/usr/bin/env python3
"""oss-index: given a need ("open-source CRM with WhatsApp"), find open-source candidates on GitHub and in awesome-lists,
then score them on licence, stars, activity, last release and self-host ease. Reuse-by-reference starts here.

usage: oss_index.py search "need words" [--n 10] [--json] [--no-awesome]     (network: gh CLI if logged in, else public REST)
       oss_index.py score CANDIDATES.json [--json]                           (offline: score pre-fetched metadata)
       oss_index.py audit PACK_YAML...                                       (re-check recorded upstream licences)
Licence classes: permissive (MIT/Apache/BSD/ISC/0BSD/Unlicense) > weak-copyleft (LGPL/MPL/EPL) > copyleft (GPL)
> copyleft-network (AGPL: flagged) > source-available/unknown (SSPL/BUSL/Elastic/Sustainable Use/NOASSERTION: flagged).
"""
import argparse, json, math, os, re, shutil, subprocess, sys, urllib.parse, urllib.request
from datetime import datetime, timezone

CLASSES = [("permissive", 30, r"^(MIT|Apache-2\.0|BSD-[23]-Clause|ISC|0BSD|Unlicense|Zlib)$"),
           ("weak-copyleft", 22, r"^(LGPL|MPL|EPL)"), ("copyleft", 15, r"^GPL"), ("copyleft-network", 8, r"^AGPL"),
           ("source-available-or-unknown", 4, r".*")]
STOP = set("a an the with for and or of to in on open source opensource self hosted selfhosted tool app software alternative".split())
AWESOME = "https://raw.githubusercontent.com/awesome-selfhosted/awesome-selfhosted/master/README.md"


def lic_class(spdx):
    spdx = spdx or "NOASSERTION"
    for name, pts, rx in CLASSES:
        if re.search(rx, spdx):
            return name, pts
    return CLASSES[-1][0], CLASSES[-1][1]


def days_since(iso, now):
    if not iso:
        return None
    return (now - datetime.fromisoformat(iso.replace("Z", "+00:00"))).days


def score(c, now=None):
    now = now or datetime.now(timezone.utc)
    if c.get("archived"):
        return dict(c, score=0, license_class="archived", flags=["archived"])
    cls, lp = lic_class(c.get("license"))
    sp = min(25, round(5 * math.log10((c.get("stars") or 0) + 1), 1))
    d = days_since(c.get("pushed_at"), now)
    ap = 0 if d is None else 20 if d <= 30 else 12 if d <= 180 else 5 if d <= 365 else 0
    r = days_since(c.get("release_at"), now)
    rp = 0 if r is None else 10 if r <= 180 else 5
    hp = 15 if c.get("compose") else 8 if c.get("dockerfile") else 0
    flags = []
    if cls in ("copyleft-network", "source-available-or-unknown"):
        flags.append("licence:" + cls + " (" + str(c.get("license")) + ")")
    if d is not None and d > 365:
        flags.append("stale")
    return dict(c, license_class=cls, score=round(lp + sp + ap + rp + hp, 1), flags=flags,
                parts={"licence": lp, "stars": sp, "activity": ap, "release": rp, "selfhost": hp})


def gh_json(path):
    if shutil.which("gh"):
        p = subprocess.run(["gh", "api", path], capture_output=True, text=True)
        if p.returncode == 0:
            return json.loads(p.stdout)
    req = urllib.request.Request("https://api.github.com/" + path, headers={"Accept": "application/vnd.github+json", "User-Agent": "oss-index"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def keywords(need):
    return [w for w in re.findall(r"[a-z0-9+#.-]+", need.lower()) if w not in STOP]


def awesome_hits(kws, limit=15):
    try:
        txt = urllib.request.urlopen(urllib.request.Request(AWESOME, headers={"User-Agent": "oss-index"}), timeout=20).read().decode()
    except Exception:
        return []
    out = []
    for line in txt.splitlines():
        m = re.search(r"github\.com/([\w.-]+/[\w.-]+)", line)
        if m and line.startswith("- [") and all(k in line.lower() for k in kws[:2]):
            out.append(m.group(1).rstrip(").")) 
    return out[:limit]


def enrich(full):
    r = gh_json("repos/" + full)
    c = {"repo": full, "url": r["html_url"], "description": r.get("description"), "license": (r.get("license") or {}).get("spdx_id"),
         "stars": r.get("stargazers_count"), "pushed_at": r.get("pushed_at"), "archived": r.get("archived")}
    try:
        c["release_at"] = gh_json("repos/%s/releases/latest" % full).get("published_at")
    except Exception:
        c["release_at"] = None
    try:
        names = {x["name"].lower() for x in gh_json("repos/%s/contents/" % full)}
        c["compose"] = bool(names & {"docker-compose.yml", "docker-compose.yaml", "compose.yml", "compose.yaml"})
        c["dockerfile"] = "dockerfile" in names
    except Exception:
        c["compose"] = c["dockerfile"] = False
    return c


def search(need, n=10, use_awesome=True):
    kws = keywords(need)
    q = urllib.parse.quote(" ".join(kws) + " archived:false")
    found = [i["full_name"] for i in gh_json("search/repositories?q=%s&sort=stars&per_page=%d" % (q, n)).get("items", [])]
    if use_awesome:
        found += [x for x in awesome_hits(kws) if x not in found]
    return rank([enrich(f) for f in found[: n + 5]])


def rank(cands, now=None):
    return sorted((score(c, now) for c in cands), key=lambda x: -x["score"])


def table(rows):
    lines = ["%-5s %-36s %-26s %6s  %s" % ("score", "repo", "licence", "stars", "flags")]
    for r in rows:
        lines.append("%-5s %-36s %-26s %6s  %s" % (r["score"], r["repo"][:36], "%s/%s" % (r.get("license"), r["license_class"])[:26], r.get("stars"), "; ".join(r["flags"])))
    return "\n".join(lines)


def audit(paths, live=None):
    """Compare recorded `upstream:` licences in pack.yaml files with GitHub's current value."""
    sys.path.insert(0, os.environ.get("LP_ROOT", "~/logicpacks-spaces"))
    from lp import yamlish
    out = []
    for p in paths:
        for u in (yamlish.load_file(p) or {}).get("upstream") or []:
            m = re.search(r"github\.com/([\w.-]+/[\w.-]+)", u.get("repo", ""))
            if not m:
                continue
            now = (live or {}).get(m.group(1)) or ((gh_json("repos/" + m.group(1)).get("license") or {}).get("spdx_id"))
            rec = str(u.get("license", ""))
            out.append({"pack": p, "repo": m.group(1), "recorded": rec, "live": now,
                        "drift": not (rec == now or (now == "NOASSERTION" and u.get("license_flag")))})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd"); ap.add_argument("args", nargs="*")
    ap.add_argument("--n", type=int, default=10); ap.add_argument("--json", action="store_true")
    ap.add_argument("--no-awesome", action="store_true"); ap.add_argument("--now"); ap.add_argument("--live")
    a = ap.parse_args()
    now = datetime.fromisoformat(a.now).replace(tzinfo=timezone.utc) if a.now else None
    if a.cmd == "search":
        rows = search(" ".join(a.args), a.n, not a.no_awesome)
    elif a.cmd == "score":
        rows = rank(json.load(open(a.args[0])), now)
    elif a.cmd == "audit":
        res = audit(a.args, json.load(open(a.live)) if a.live else None)
        print(json.dumps(res, indent=1))
        print("DRIFT %d" % sum(r["drift"] for r in res))
        return
    print(json.dumps(rows, indent=1) if a.json else table(rows))


if __name__ == "__main__":
    main()
