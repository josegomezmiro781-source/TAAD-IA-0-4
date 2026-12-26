import json, os, subprocess, sys, urllib.error, urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parent
EXPECTED = [f"v0.5.{i}" for i in range(6, 10)] + ["v0.6.0", "v0.6.1"]

def run(cmd):
    return subprocess.run(cmd, cwd=REPO, capture_output=True, text=True)

def main() -> int:
    suite = run([sys.executable, "-B", "run_v05x_v060_suite.py"])
    if suite.returncode != 0 or "SUITE_V052_V060: OK" not in (suite.stdout or ""):
        print("FAIL_SUITE:", (suite.stdout or suite.stderr).strip())
        return 1

    local_tags = set(run(["git", "tag", "-l"]).stdout.splitlines())
    main_sha = run(["git", "rev-parse", "main"]).stdout.strip()
    for t in EXPECTED:
        if t not in local_tags:
            print(f"FAIL_LOCAL_TAG: {t}")
            return 1
        sha = run(["git", "rev-list", "-n", "1", t]).stdout.strip()
        if run(["git", "merge-base", "--is-ancestor", sha, main_sha]).returncode != 0:
            print(f"FAIL_ANCESTOR: {t} ({sha[:7]})")
            return 1

    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if token:
        base = "https://api.github.com/repos/josegomezmiro781-source/TAAD-IA-0-4"
        hdr = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"}
        def get(path):
            req = urllib.request.Request(f"{base}{path}", headers=hdr)
            with urllib.request.urlopen(req) as resp:
                return json.loads(resp.read().decode())
        try:
            rels = {x.get("tag_name") for x in get("/releases?per_page=50")}
            tags = {x.get("name"): x.get("commit", {}).get("sha", "") for x in get("/tags?per_page=50")}
        except urllib.error.HTTPError as e:
            print("FAIL_API:", e.code)
            return 1
        for t in EXPECTED:
            local_sha = run(["git", "rev-list", "-n", "1", t]).stdout.strip()
            if tags.get(t) != local_sha or t not in rels:
                print(f"FAIL_REMOTE: {t}")
                return 1

    print("VERIFY_V056_V061: OK")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
