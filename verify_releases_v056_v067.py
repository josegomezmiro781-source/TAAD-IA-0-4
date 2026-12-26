import json, os, subprocess, sys, urllib.error, urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parent
EXPECTED = [f"v0.5.{i}" for i in range(6, 10)] + [f"v0.6.{i}" for i in range(0, 8)]


def run(cmd):
    return subprocess.run(cmd, cwd=REPO, capture_output=True, text=True)


def main() -> int:
    suite = run([sys.executable, "-B", "run_v05x_v060_suite.py"])
    out = (suite.stdout or suite.stderr).strip()
    if suite.returncode != 0 or "SUITE_V052_V066: OK" not in out:
        print("FAIL_SUITE:", out)
        return 1

    local_tags = set(run(["git", "tag", "-l"]).stdout.splitlines())
    main_sha = run(["git", "rev-parse", "main"]).stdout.strip()
    local_shas = {}
    for t in EXPECTED:
        if t not in local_tags:
            print(f"FAIL_LOCAL_TAG: {t}")
            return 1
        sha = run(["git", "rev-list", "-n", "1", t]).stdout.strip()
        if run(["git", "merge-base", "--is-ancestor", sha, main_sha]).returncode != 0:
            print(f"FAIL_ANCESTOR: {t} ({sha[:7]})")
            return 1
        local_shas[t] = sha

    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if token:
        base = "https://api.github.com/repos/josegomezmiro781-source/TAAD-IA-0-4"
        hdr = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
        }

        def get_paged(path):
            items, page = [], 1
            while True:
                sep = "&" if "?" in path else "?"
                req = urllib.request.Request(f"{base}{path}{sep}per_page=100&page={page}", headers=hdr)
                with urllib.request.urlopen(req) as resp:
                    batch = json.loads(resp.read().decode())
                if not batch:
                    break
                items.extend(batch)
                if len(batch) < 100:
                    break
                page += 1
            return items

        try:
            rels = {x.get("tag_name"): x.get("html_url") for x in get_paged("/releases")}
            tags = {
                x.get("name"): x.get("commit", {}).get("sha", "")
                for x in get_paged("/tags")
            }
        except urllib.error.HTTPError as e:
            print("FAIL_API:", e.code)
            return 1

        for t in EXPECTED:
            if tags.get(t) != local_shas[t] or t not in rels:
                print(f"FAIL_REMOTE: {t} (tag={tags.get(t, '')[:7]} rel={bool(rels.get(t))})")
                return 1

    print("VERIFY_V056_V067: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
