#!/usr/bin/env python3
import csv
import re
import sys
import difflib
from pathlib import Path

# ---- Configuration ---------------------------------------------------------
# Default input/output (easy to change). You can also pass a filename as CLI arg.
INPUT_FILENAME = "STEP 3 OUTPUT FILE NAME, OR ANY FILE NAME WITH A NAME COLUMN IN THE FIRST COLUMN"
OUTPUT_FILENAME = "clean_names.csv"

# Titles to strip from the START of the name (case-insensitive, dots allowed).
TITLE_WORDS = {
    "mr", "mrs", "ms", "miss", "mx",
    "dr", "prof", "professor",
    "sir", "dame", "lord", "lady",
    "rev", "reverend", "fr", "father",
    "capt", "captain", "col", "colonel",
    "gen", "general", "lt", "lieutenant",
}

# ---- Helpers ---------------------------------------------------------------
_whitespace_re = re.compile(r"\s+")

def normalize_spaces(s: str) -> str:
    s = s.replace(",", " ").strip()          # Remove commas commonly in CSV names
    s = _whitespace_re.sub(" ", s)           # Collapse multiple spaces/tabs
    return s

def strip_titles(tokens):
    """Remove one or more leading title words (case-insensitive, allowing trailing dots)."""
    i = 0
    while i < len(tokens):
        t = tokens[i].lower().rstrip(".")
        if t in TITLE_WORDS:
            i += 1
        else:
            break
    return tokens[i:]

def split_first_last(full_name: str):
    """
    Remove leading titles and middle names; return (first_name, last_name).
    Rules:
      - After stripping titles, the first token is the first name.
      - The last token is the last name (hyphenated surnames are preserved).
      - Anything in-between is treated as middle name(s) and discarded.
    """
    if not full_name or not full_name.strip():
        return ("", "")
    name = normalize_spaces(full_name)
    tokens = name.split(" ")
    tokens = strip_titles(tokens)

    if not tokens:
        return ("", "")

    if len(tokens) == 1:
        return (tokens[0], "")

    first = tokens[0]
    last = tokens[-1]
    return (first, last)

# ---- Main ------------------------------------------------------------------
def main():
    # Allow filename override via CLI: python clean_names.py other.csv
    configured_name = sys.argv[1] if len(sys.argv) > 1 else INPUT_FILENAME

    # Resolve paths relative to the script file, not the working directory
    script_dir = Path(__file__).resolve().parent
    cwd = Path().resolve()

    # Candidates: script directory (preferred) and current working directory
    candidates = [
        script_dir / configured_name,
        cwd / configured_name,
    ]

    # Try exact matches first
    input_path = next((p for p in candidates if p.exists()), None)

    # Try case-insensitive match in those folders if not found
    if input_path is None:
        for base in {script_dir, cwd}:
            for p in base.glob("*.csv"):
                if p.name.lower() == Path(configured_name).name.lower():
                    input_path = p
                    break
            if input_path:
                break

    if input_path is None:
        # Build a helpful error with suggestions
        csvs = list(script_dir.glob("*.csv")) + list(cwd.glob("*.csv"))
        suggestions = difflib.get_close_matches(
            Path(configured_name).name,
            [p.name for p in csvs],
            n=5,
            cutoff=0.3,
        )
        print(f"Error: {configured_name} not found.")
        print(f"- Script directory: {script_dir}")
        print(f"- Current working directory: {cwd}")
        if csvs:
            print("CSV files I can see in those folders:")
            for p in sorted({p.resolve() for p in csvs}):
                print(f"  - {p}")
        if suggestions:
            print("Did you mean:", ", ".join(suggestions))
        sys.exit(1)

    output_path = script_dir / OUTPUT_FILENAME  # write next to the script

    # Use utf-8-sig to be friendly to files saved by Excel
    with open(input_path, "r", encoding="utf-8-sig", newline="") as f_in, \
         open(output_path, "w", encoding="utf-8", newline="") as f_out:

        reader = csv.DictReader(f_in)
        if "name" not in (reader.fieldnames or []):
            print("Error: input CSV must contain a 'name' column.")
            sys.exit(1)

        writer = csv.writer(f_out)
        writer.writerow(["first names", "last name"])

        for row in reader:
            full = row.get("name", "")
            first, last = split_first_last(full)
            writer.writerow([first, last])

    print(f"Reading from : {input_path.resolve()}")
    print(f"Wrote        : {output_path.resolve()}")

if __name__ == "__main__":
    main()
