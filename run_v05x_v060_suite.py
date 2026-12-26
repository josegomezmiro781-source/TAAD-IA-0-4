from pathlib import Path
import subprocess
import sys

REPO = Path(__file__).resolve().parent
SUITES = [f"tests_v{i:03d}_guards.py" for i in range(52, 61)] + [
    "tests_v062_esquema_real.py",
    "tests_v064_limite_bytes.py",
]


def main() -> int:
    for name in SUITES:
        script = REPO / name
        if not script.exists():
            print(f"FAIL: falta {name}")
            return 1
        res = subprocess.run(
            [sys.executable, "-B", name],
            cwd=REPO,
            capture_output=True,
            text=True,
        )
        out = (res.stdout or res.stderr).strip()
        if res.returncode != 0:
            print(f"FAIL: {name} (rc={res.returncode}) -> {out}")
            return res.returncode
        print(f"OK: {name} -> {out.splitlines()[-1] if out else 'RC=0'}")

    ci = subprocess.run(
        [sys.executable, "-B", "ci_check.py", "."],
        cwd=REPO,
        capture_output=True,
        text=True,
    )
    ci_out = (ci.stdout or ci.stderr).strip()
    if ci.returncode != 0 or "guards=39 residuos=0 extra=OK" not in ci_out:
        print(f"FAIL: ci_check.py (rc={ci.returncode}) -> {ci_out}")
        return ci.returncode or 1

    print(f"SUITE_V052_V064: OK ({ci_out})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
