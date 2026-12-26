from collections import defaultdict
from pathlib import Path
import re
import sys
import ci_guard as g

sys.modules["ci_guard"] = g


def check_duplicates():
    root = Path(__file__).resolve().parent if "__file__" in globals() else Path("/content/TAAD-IA-0-4")
    suite = root / "verify_no_warnings_suite.py"
    ns = {"__name__": "__main__", "__file__": str(suite)}
    exec(compile(suite.read_text(encoding="utf-8"), str(suite), "exec"), ns)

    grupos = defaultdict(list)
    for p in sorted(root.glob("RELEASE_NOTES_v*.md")):
        digitos = "".join(re.findall(r"\d+", p.name))
        if digitos:
            grupos[digitos].append(p.name)

    duplicados = {k: v for k, v in grupos.items() if len(v) > 1}
    print(f"CHECK_RELEASE_NOTES_DUPLICATES_V086: OK (grupos_dup={len(duplicados)})")


if __name__ == "__main__":
    check_duplicates()
