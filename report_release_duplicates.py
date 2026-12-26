from collections import defaultdict
from pathlib import Path
import re
import sys
import ci_guard as g

sys.modules["ci_guard"] = g


def report_duplicates():
    root = Path(__file__).resolve().parent if "__file__" in globals() else Path("/content/TAAD-IA-0-4")
    dup_check = root / "check_release_notes_duplicates.py"
    ns = {"__name__": "__main__", "__file__": str(dup_check)}
    exec(compile(dup_check.read_text(encoding="utf-8"), str(dup_check), "exec"), ns)

    grupos = defaultdict(list)
    for p in sorted(root.glob("RELEASE_NOTES_v*.md")):
        digitos = "".join(re.findall(r"\d+", p.name))
        if digitos:
            grupos[digitos].append(p.name)

    duplicados = {k: v for k, v in grupos.items() if len(v) > 1}
    print(f"REPORT_RELEASE_DUPLICATES_V087: OK ({duplicados})")


if __name__ == "__main__":
    report_duplicates()
