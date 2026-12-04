import json
import tkinter as tk
from pathlib import Path

# -------------------- SETTINGS --------------------
JSON_FILE = "data/forge_lsm_v2.json"
FIRST = 67  # Zero-based, inclusive
LAST = 72   # Zero-based, inclusive
NAMESPACE = "ECR_ForgeMoltenVein"
# --------------------------------------------------

def quote(value):
    value = str(value)
    value = value.replace("\\", "\\\\").replace('"', '\\"')
    value = value.replace("\r", "\\r").replace("\n", "\\n").replace("\t", "\\t")
    return f'"{value}"'


def main():
    json_path = Path(__file__).resolve().parent / JSON_FILE

    with open(json_path, "r", encoding="utf-8-sig") as file:
        data = json.load(file)

    lines = data["lines"]

    if FIRST < 0 or LAST < FIRST or LAST >= len(lines):
        raise ValueError(f"Invalid range. JSON contains {len(lines)} lines.")

    entries = []

    for line in lines[FIRST:LAST + 1]:
        entries.append(
            f'(LineId={quote(line["id"])},'
            f'Speaker={quote(line["speaker"])},'
            f'Text='
            f'NSLOCTEXT({quote(NAMESPACE)},{quote(line["id"])},{quote(line["text"])}))'
        )

    output = "(" + ",".join(entries) + ")"

    root = tk.Tk()
    root.withdraw()
    root.clipboard_clear()
    root.clipboard_append(output)
    root.update()
    root.destroy()

    print(output)
    print(f"\nCopied entries {FIRST}–{LAST} to clipboard.")


if __name__ == "__main__":
    main()
