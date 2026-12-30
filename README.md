# مدقق الآيبان · IBAN checker

One wrong character in an IBAN does not fail in front of the person who typed
it. The transfer leaves, the money is held, and the sender finds out days later
that the account does not exist. The bank's answer is "invalid IBAN", which says
nothing about which character is wrong.

**The idea:** an IBAN is arithmetic, not a string — a country code, two check
digits that are the remainder of the rest divided by 97, and a national account
number whose length and shape every country publishes — so a wrong number can be
refused in the page before anything moves, with the reason. The same check
belongs in a payment form, a payroll import and an accounts spreadsheet.

**Live page:** https://hamza44ahmed55.github.io/23-iban-checker/

## What it does

```bash
# one number
python3 run_iban_check.py check "GB82 WEST 1234 5698 7654 32"

# a column of them, with the reason for every line that fails
python3 run_iban_check.py bulk examples/ibans-synthetic.csv --csv-out report.csv

# the registry it checks against, and where it came from
python3 run_iban_check.py countries
```

The answer is a reason, not a verdict:

```
GB82WEST12345698765433 is not a valid IBAN.
  the check digits do not match the rest of the number: if the rest is right they would be 55.
  11 other single character changes would pass the check too, so it cannot say which character is wrong:
  compare it with the number on the paper
```

Exit codes: `0` every number is valid, `1` at least one is not, `2` the file could not be read.

## What it accepts, and what it refuses

- **Spaces, dashes, dots, lower case and the non-breaking space banks print** are
  the same number, and come out in capitals without them.
- **The length belongs to the country.** An Egyptian IBAN is 29 characters, a
  British one 22, a German one 22. A number of the wrong length is refused with
  the length that country needs, before anything else is looked at.
- **The shape belongs to the country too.** After the country code and the check
  digits, some countries use digits only, some use letters as well. A letter where
  the country uses a digit is refused at its position, before the check digits are
  consulted at all.
- **A number that is the right length and shape still has to pass the check
  digits**, which catch every single mistyped character and every two swapped
  characters.
- **The wrong character is never guessed.** When the check fails the tool says
  what the check digits would be if the rest is right, and how many other single
  character changes would also pass. It does not pick one, because that would be a
  guess about somebody's account number.
- **A file is read, never guessed at.** A missing column is named, a short row is
  refused with its line number, and text that came out of the file is written into
  the report with a leading apostrophe when it starts with `=`, `+`, `-` or `@`, so
  a spreadsheet cannot run it as a formula.

## The registry is data with a source

The 87 countries, their IBAN lengths and the shape of their national account
number are in `ibancheck/registry.py` with the source and the date it was read:
the SWIFT IBAN Registry, Release 99 of December 2024, as summarised in the
Wikipedia article on the International Bank Account Number, read on 2026-12-30.
`run_iban_check.py countries` prints the whole registry with that source, and the
tests check that every country's runs add up to its length less four, so a typo in
the data fails the suite instead of the user.

## The tests

```bash
python3 -m unittest discover -s tests -t .     # 39 tests
node tests/test_validate_js.js                 # 13 checks on the page's own copy
```

The page carries its own copy of the rules so it runs without the tool, and its
checks use the same numbers as the Python tests, including one that reads
`ibancheck/registry.py` and fails if the page's registry has drifted from it.

## What this is not

It does not ask a bank whether an account exists, whether it is open, or whose it
is. It checks the number against the published registry and the check digits,
which is the part that can be checked without asking anybody anything. A number
that passes is a number that is *well formed*, not an account that will receive
money.

MIT licensed.
