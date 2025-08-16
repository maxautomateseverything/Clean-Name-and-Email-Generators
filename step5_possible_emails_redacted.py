#!/usr/bin/env python3
import csv
import re
import sys
import argparse
import difflib
import unicodedata
from pathlib import Path

# ---- Defaults (easy to change) ---------------------------------------------
DEFAULT_INPUT  = "OUTPUT NAME FROM STEP 4, OR ANY FILE WITH A FIRST AND LAST NAME COLUMN"          # expects columns: first names, last name
DEFAULT_OUTPUT = "possible_emails.csv"
DEFAULT_DOMAIN = "ANY DOMAIN YOU WANT TO GENERATE FOR"
DEFAULT_MAX_SUFFIX = 20                    # generates base + 1..N (inclusive) to append to the email.
DEFAULT_LOWERCASE = True                    # emails are typically lowercase

# ---- Helpers ----------------------------------------------------------------
def strip_accents(s: str) -> str:
    nfkd = unicodedata.normalize("NFKD", s)
    return "".join(c for c in nfkd if not unicodedata.combining(c))

def clean_piece(s: str) -> str:
    s = strip_accents(s or "")
    s = s.strip()
    # Keep letters, digits, and hyphen; drop others (spaces, apostrophes, etc.)
    s = re.sub(r"[^A-Za-z0-9\-]", "", s)
    return s

def make_handle(first_names: str, last_name: str) -> str:
    """
    Build First.Last from first token of 'first names' and the entire 'last name'.
    Hyphens are preserved.
    """
    first_token = (first_names or "").strip().split()[0] if first_names else ""
    first = clean_piece(first_token)
    last  = clean_piece(last_name or "")
    parts = [p for p in (first, last) if p]
    return ".".join(parts)

def generate_emails(handle: str, domain: str, max_suffix: int, lowercase: bool = True):
    if not handle:
        return
    base = f"{handle}@{domain}"
    yield base.lower() if lowercase else base
    for i in range(1, max_suffix + 1):
        e = f"{handle}{i}@{domain}"
        yield e.lower() if lowercase else e

def find_input_path(configured_name: str) -> Path | None:
    """Search for the CSV next to the script first, then in CWD. Case-insensitive fallback."""
    script_dir = Path(__file__).resolve().parent
    cwd = Path().resolve()
    name = Path(configured_name).name

    # Exact matches
    for p in (script_dir / name, cwd / name):
        if p.exists():
            return p

    # Case-insensitive match within those folders
    for base in (script_dir, cwd):
        for p in base.glob("*.csv"):
            if p.name.lower() == name.lower():
                return p
    return None

def diagnose_missing(configured_name: str):
    script_dir = Path(__file__).resolve().parent
    cwd = Path().resolve()
    print(f"Error: {configured_name} not found.")
    print(f"- Script directory: {script_dir}")
    print(f"- Current working directory: {cwd}")

    csvs = sorted({*script_dir.glob('*.csv'), *cwd.glob('*.csv')}, key=lambda p: p.name.lower())
    if csvs:
        print("CSV files I can see in those folders:")
        for p in csvs:
            print(f"  - {p.resolve()}")

    suggestions = difflib.get_close_matches(
        Path(configured_name).name,
        [p.name for p in csvs],
        n=5,
        cutoff=0.3,
    )
    if suggestions:
        print("Did you mean:", ", ".join(suggestions))

# ---- Main -------------------------------------------------------------------
def parse_args():
    p = argparse.ArgumentParser(description="Generate possible emails from names.")
    p.add_argument("-i", "--input",  default=DEFAULT_INPUT,  help="Input CSV (with 'first names' and 'last name').")
    p.add_argument("-o", "--output", default=DEFAULT_OUTPUT, help="Output CSV filename.")
    p.add_argument("-d", "--domain", default=DEFAULT_DOMAIN, help="Email domain")
    p.add_argument("-n", "--max",    type=int, default=DEFAULT_MAX_SUFFIX, help="Highest numeric suffix to add.")
    p.add_argument("--no-lower", action="store_true", help="Do NOT force lowercase emails.")
    return p.parse_args()

def main():
    args = parse_args()
    input_path = find_input_path(args.input)
    if input_path is None:
        diagnose_missing(args.input)
        sys.exit(1)

    # Write output next to the script (avoids CWD confusion)
    script_dir = Path(__file__).resolve().parent
    output_path = script_dir / args.output

    with open(input_path, "r", encoding="utf-8-sig", newline="") as f_in, \
         open(output_path, "w", encoding="utf-8", newline="") as f_out:

        reader = csv.DictReader(f_in)
        if not reader.fieldnames:
            print("Error: input CSV has no header row.")
            sys.exit(1)

        # Map headers case-insensitively
        header_map = {h.strip().lower(): h for h in reader.fieldnames}
        if "first names" not in header_map or "last name" not in header_map:
            print("Error: input CSV must contain columns: 'first names' and 'last name'.")
            print("Found headers:", ", ".join(reader.fieldnames))
            sys.exit(1)

        fn_col = header_map["first names"]
        ln_col = header_map["last name"]

        writer = csv.writer(f_out)
        writer.writerow(["first names", "last name", "email"])

        for row in reader:
            first_names = (row.get(fn_col, "") or "").strip()
            last_name   = (row.get(ln_col, "") or "").strip()
            handle = make_handle(first_names, last_name)
            if not handle:
                continue
            for email in generate_emails(handle, args.domain, args.max, lowercase=not args.no_lower):
                writer.writerow([first_names, last_name, email])

    print(f"Reading from : {input_path.resolve()}")
    print(f"Wrote        : {output_path.resolve()}")

if __name__ == "__main__":
    main()
