"""The arithmetic behind an IBAN: ISO 13616, which is ISO 7064 MOD 97-10.

The letters of an IBAN stand for numbers (A is 10, B is 11, up to Z is 35), the
first four characters move to the end, and the whole thing is read as one very
large number. A valid IBAN leaves a remainder of 1 when that number is divided
by 97. Two properties matter for the reasons this tool gives:

* every single mistyped character changes the remainder, so one wrong digit is
  always caught;
* swapping two different adjacent characters also changes it, which is why the
  check catches the 1234 typed as 1324.

What it cannot do is say *where* the mistake is: many different numbers leave a
remainder of 1, so a wrong IBAN is not a puzzle with one answer.
"""

from __future__ import annotations

LETTERS = {character: str(10 + index) for index, character in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ")}


def to_digits(text: str) -> str:
    """Letters to their numbers, digits as themselves: B is 11, 7 is 7."""
    return "".join(LETTERS.get(character, character) for character in text)


def remainder(text: str) -> int:
    """The remainder of the number `text` stands for, divided by 97.

    The conversion is done a character at a time so that a 34 character IBAN
    never becomes a 70 digit integer, which is fine in Python but not in every
    language this algorithm is written in.
    """
    value = 0
    for character in to_digits(text):
        value = (value * 10 + int(character)) % 97
    return value


def checksum_ok(iban: str) -> bool:
    """A whole IBAN is valid when, first four characters moved to the end, it leaves 1."""
    return remainder(iban[4:] + iban[:4]) == 1


def check_digits(country: str, bban: str) -> str:
    """The two check digits that belong in front of `bban` for `country`.

    The registry says: put 00 where the check digits go, work out the remainder,
    and subtract it from 98.
    """
    return f"{98 - remainder(bban + country + '00'):02d}"
