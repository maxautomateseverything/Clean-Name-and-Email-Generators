# Name Cleaner & Email Generator

This project contains two Python scripts that help clean a list of names from a CSV file and generate possible email addresses from them. The clean name script is general to any CSV file with a Full Name first column, however, the email generation script is personalised for my needs. It only generates emails in the following format: 
- firstname.lastname@domain,
- ...
- firstnamne.lastname(chosen_suffix)@domain.

## 1. clean_names.py
###  Purpose

Reads a CSV file with a name column containing full names (e.g., Dr John Michael Smith, Professor Eve Jane Smith).

Removes:

Titles (Dr, Mr, Professor, etc.)

Middle names / initials

Produces a new CSV with:

first names (just the first name)

last name (just the last word of the surname, hyphenated names preserved)

### Usage
```
python clean_names.py input_file.csv
```
### Output

Creates clean_names.csv in the same folder as the script.

### Notes

Handles multiple middle names (they are discarded).

Keeps hyphenated last names (e.g., Johnson-Smith).

Does not keep multi-word surnames like de la Cruz (only keeps Cruz).
Extendable if needed.

## 2. generate_possible_emails.py
### Purpose

Reads clean_names.csv (with first names and last name columns).

For each person, generates multiple possible email addresses:

First.Last@domain

First.Last1@domain

…

First.Last99@domain (configurable limit)

### Usage
```
python generate_possible_emails.py
```
### Options

Change the domain:

```
python generate_possible_emails.py -d example.org
```


Limit number of variations (default = 99):
```
python generate_possible_emails.py -n 50
```

Custom input/output:
```
python generate_possible_emails.py -i my_clean_names.csv -o my_emails.csv
```
### Output

Creates possible_emails.csv in the same folder as the script.

Columns:

- first names

- last name

- email

### Notes

Emails are lowercased by default (standard practice). Use --no-lower to preserve case.

Apostrophes and spaces in names are removed (O’Neill → oneill).

Hyphens in surnames are preserved (Smith-Jones → smith-jones).

## Typical Workflow

1. Place your original CSV (with a name column) in the same folder as the scripts.

2. Run name cleaner:

```
python clean_names.py gastroenterology_topdoctor.csv
```

→ Produces clean_names.csv.

3. Run email generator:
```
python generate_possible_emails.py
```

→ Produces possible_emails.csv.

### Requirements

Python 3.7 or newer

No external dependencies (only built-in Python libraries)

✅ That’s it! You now have clean first/last names and a full list of possible email addresses for each person.