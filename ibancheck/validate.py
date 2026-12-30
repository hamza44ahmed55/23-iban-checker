"""What an IBAN is, what is wrong with it, and whether one character explains it.

A bank form that answers "invalid IBAN" leaves the person with nothing to do, and
the mistake usually reaches the sender days later as a returned transfer. This
answers with the reason and, when exactly one single character would make the
number valid, that character: never a guess among several.
"""

from __future__ import annotations

from dataclasses import dataclass

from . import mod97, registry

DIGITS = "0123456789"
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
ALPHANUMERIC = DIGITS + LETTERS
SEPARATORS = " -.\u00a0"


@dataclass(frozen=True)
class Result:
    ok: bool
    kind: str  # iban or invalid
    iban: str = ""
    country: str = ""
    country_name: str = ""
    formatted: str = ""
    reason: str = ""
    alternatives: int = 0


def normalise(text: str) -> str:
    """The characters that carry meaning, in capitals.

    Spaces, dashes, dots and the non-breaking space banks put in a printed IBAN
    are dropped, because they are the same number. Anything else that is not a
    letter or a digit is kept, so the caller can say what it is instead of
    silently throwing it away.
    """
    if text is None:
        return ""
    kept = "".join(character for character in str(text) if character not in SEPARATORS)
    return kept.upper()


def format_iban(iban: str) -> str:
    """Printed the way the registry prints it: groups of four, with four exceptions."""
    groups = registry.GROUPING.get(iban[:2])
    if groups is None:
        groups = (4,) * (len(iban) // 4) + ((len(iban) % 4,) if len(iban) % 4 else ())
    if not groups:
        return iban
    out = []
    position = 0
    for size in groups:
        out.append(iban[position:position + size])
        position += size
    if position < len(iban):
        out.append(iban[position:])
    return " ".join(part for part in out if part)


def validate(text: str) -> Result:
    iban = normalise(text)
    if not iban:
        return Result(False, "invalid", reason="the field is empty")

    offending = "".join(dict.fromkeys(c for c in iban if c not in ALPHANUMERIC))
    if offending:
        return Result(
            False,
            "invalid",
            iban=iban,
            reason=f"contains something that is not a letter or a digit: {offending!r}",
        )

    if len(iban) < 4:
        return Result(
            False,
            "invalid",
            iban=iban,
            reason=f"{len(iban)} character{chr(115) if len(iban) != 1 else chr(0)}: an IBAN is at least four, two letters for the country and two digits for the check",
        )

    country = iban[:2]
    if not (country[0] in LETTERS and country[1] in LETTERS):
        return Result(
            False,
            "invalid",
            iban=iban,
            reason=f"an IBAN starts with two letters for the country; this starts with {iban[:2]!r}",
        )

    entry = registry.country(country)
    if entry is None:
        return Result(
            False,
            "invalid",
            iban=iban,
            country=country,
            reason=(
                f"{country} is not a country code in the IBAN registry this tool carries "
                f"({len(registry.COUNTRIES)} countries)"
            ),
        )

    name, length, structure = entry
    if not (iban[2] in DIGITS and iban[3] in DIGITS):
        return Result(
            False,
            "invalid",
            iban=iban,
            country=country,
            country_name=name,
            reason=f"the two characters after the country code are the check digits and must be digits; this has {iban[2:4]!r}",
        )

    if len(iban) != length:
        return Result(
            False,
            "invalid",
            iban=iban,
            country=country,
            country_name=name,
            reason=(
                f"an IBAN in {name} is {length} characters: {country}, two check digits, then {length - 4}; "
                f"this has {len(iban)}"
            ),
        )

    problem = _structure_problem(iban, structure)
    if problem is not None:
        position, wanted, found = problem
        return Result(
            False,
            "invalid",
            iban=iban,
            country=country,
            country_name=name,
            reason=(
                f"character {position} of the account number should be {wanted}; {name} uses {structure} "
                f"there and this has {found!r}"
            ),
        )

    if not mod97.checksum_ok(iban):
        return _explain_bad_checksum(iban, name)

    return Result(
        True,
        "iban",
        iban=iban,
        country=country,
        country_name=name,
        formatted=format_iban(iban),
    )


def _structure_problem(iban: str, structure: str):
    """Where the account number stops matching the country's published shape."""
    position = 5  # the first character after country code and check digits, counting from 1
    index = 4
    for kind, size in registry.runs(structure):
        for offset in range(size):
            if index + offset >= len(iban):
                return None
            character = iban[index + offset]
            if kind == "n" and character not in DIGITS:
                return position + offset, "a digit", character
            if kind == "a" and character not in LETTERS:
                return position + offset, "a letter", character
        position += size
        index += size
    return None


def _explain_bad_checksum(iban: str, name: str) -> Result:
    """Say what a failed check can and cannot tell the person.

    It can say what the check digits would be if the rest of the number is right.
    It cannot say which character is wrong: several other single changes leave a
    remainder of 1 as well, so a "fix" chosen by the tool would be a guess about
    somebody's account number.
    """
    wanted = mod97.check_digits(iban[:2], iban[4:])
    alternatives = _alternative_readings(iban)
    if alternatives:
        tail = (
            f"{alternatives} other single character changes would pass the check too, "
            f"so it cannot say which character is wrong: compare it with the number on the paper"
        )
    else:
        tail = "no single character change makes it pass, so more than one character is wrong"
    return Result(
        False,
        "invalid",
        iban=iban,
        country=iban[:2],
        country_name=name,
        reason=f"the check digits do not match the rest of the number: if the rest is right they would be {wanted}. {tail}",
        alternatives=alternatives,
    )


def _alternative_readings(iban: str) -> int:
    """How many one-character changes would also pass, structure included."""
    structure = registry.COUNTRIES[iban[:2]][2]
    runs = registry.runs(structure)
    found = 0
    for index in range(2, len(iban)):
        for replacement in ALPHANUMERIC:
            if replacement == iban[index]:
                continue
            candidate = iban[:index] + replacement + iban[index + 1:]
            if _structure_problem(candidate, structure) is not None:
                continue
            if mod97.checksum_ok(candidate):
                found += 1
    return found
