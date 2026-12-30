"""The IBAN registry, as published, with where it came from.

An IBAN is a country code, two check digits and a national bank account number
(the BBAN). Every country fixes the length of its own BBAN and what may sit in
it, so the rules are data with a source and a date rather than something
guessed at: the SWIFT IBAN Registry, Release 99 of December 2024, as
summarised in the Wikipedia article, read on 2026-12-30.
"""

from __future__ import annotations

SOURCE = {
    "what": "the length and the structure of the national account number, for every country in the registry",
    "source": "SWIFT IBAN Registry, Release 99 (December 2024), as summarised in Wikipedia, International Bank Account Number",
    "url": "https://en.wikipedia.org/wiki/International_Bank_Account_Number",
    "note": "swift.com answers automated requests with 403, so the link is the summary this list was read from",
    "read": "2026-12-30",
}

# country code -> (name, total length in characters, the BBAN as runs of
# n digits, a capital letters, c either. The BBAN is everything after the
# country code and the two check digits, so the runs always add up to the
# length less four, which the tests check for every country.
COUNTRIES = {
    "AL": ("Albania", 28, "8n16c"),
    "AD": ("Andorra", 24, "8n12c"),
    "AT": ("Austria", 20, "16n"),
    "AZ": ("Azerbaijan", 28, "4a20c"),
    "BH": ("Bahrain", 22, "4a14c"),
    "BY": ("Belarus", 28, "4c4n16c"),
    "BE": ("Belgium", 16, "12n"),
    "BA": ("Bosnia and Herzegovina", 20, "16n"),
    "BR": ("Brazil", 29, "23n1a1c"),
    "BG": ("Bulgaria", 22, "4a6n8c"),
    "BI": ("Burundi", 27, "5n5n11n2n"),
    "CR": ("Costa Rica", 22, "18n"),
    "HR": ("Croatia", 21, "17n"),
    "CY": ("Cyprus", 28, "8n16c"),
    "CZ": ("Czech Republic", 24, "20n"),
    "DK": ("Denmark", 18, "14n"),
    "DJ": ("Djibouti", 27, "5n5n11n2n"),
    "DO": ("Dominican Republic", 28, "4c20n"),
    "TL": ("East Timor", 23, "19n"),
    "EG": ("Egypt", 29, "25n"),
    "SV": ("El Salvador", 28, "4a20n"),
    "EE": ("Estonia", 20, "16n"),
    "FO": ("Faroe Islands", 18, "14n"),
    "FI": ("Finland", 18, "14n"),
    "FR": ("France", 27, "10n11c2n"),
    "GE": ("Georgia", 22, "2a16n"),
    "DE": ("Germany", 22, "18n"),
    "GI": ("Gibraltar", 23, "4a15c"),
    "GR": ("Greece", 27, "7n16c"),
    "GL": ("Greenland", 18, "14n"),
    "GT": ("Guatemala", 28, "4c20c"),
    "HN": ("Honduras", 28, "4a20n"),
    "HU": ("Hungary", 28, "24n"),
    "IS": ("Iceland", 26, "22n"),
    "IQ": ("Iraq", 23, "4a15n"),
    "IE": ("Ireland", 22, "4a6n8n"),
    "IL": ("Israel", 23, "19n"),
    "IT": ("Italy", 27, "1a10n12c"),
    "JO": ("Jordan", 30, "4a4n18c"),
    "KZ": ("Kazakhstan", 20, "3n13c"),
    "XK": ("Kosovo", 20, "4n10n2n"),
    "KW": ("Kuwait", 30, "4a22c"),
    "LV": ("Latvia", 21, "4a13c"),
    "LB": ("Lebanon", 28, "4n20c"),
    "LY": ("Libya", 25, "21n"),
    "LI": ("Liechtenstein", 21, "5n12c"),
    "LT": ("Lithuania", 20, "16n"),
    "LU": ("Luxembourg", 20, "3n13c"),
    "MT": ("Malta", 31, "4a5n18c"),
    "MR": ("Mauritania", 27, "23n"),
    "MU": ("Mauritius", 30, "4a19n3a"),
    "MD": ("Moldova", 24, "2c18c"),
    "MC": ("Monaco", 27, "10n11c2n"),
    "ME": ("Montenegro", 22, "18n"),
    "NL": ("Netherlands", 18, "4a10n"),
    "NI": ("Nicaragua", 28, "4a20n"),
    "MK": ("North Macedonia", 19, "3n10c2n"),
    "NO": ("Norway", 15, "11n"),
    "OM": ("Oman", 23, "3n16c"),
    "PK": ("Pakistan", 24, "4a16c"),
    "PS": ("Palestinian territories", 29, "4a21c"),
    "PL": ("Poland", 28, "24n"),
    "PT": ("Portugal", 25, "21n"),
    "QA": ("Qatar", 29, "4a21c"),
    "RO": ("Romania", 24, "4a16c"),
    "RU": ("Russia", 33, "14n15c"),
    "LC": ("Saint Lucia", 32, "4a24c"),
    "SM": ("San Marino", 27, "1a10n12c"),
    "SA": ("Saudi Arabia", 24, "2n18c"),
    "RS": ("Serbia", 22, "18n"),
    "SC": ("Seychelles", 31, "4a20n3a"),
    "SK": ("Slovakia", 24, "20n"),
    "SI": ("Slovenia", 19, "15n"),
    "SO": ("Somalia", 23, "4n3n12n"),
    "ES": ("Spain", 24, "20n"),
    "SD": ("Sudan", 18, "14n"),
    "SE": ("Sweden", 24, "20n"),
    "CH": ("Switzerland", 21, "5n12c"),
    "ST": ("São Tomé and Príncipe", 25, "21n"),
    "TN": ("Tunisia", 24, "20n"),
    "TR": ("Turkey", 26, "5n1n16c"),
    "UA": ("Ukraine", 29, "6n19c"),
    "AE": ("United Arab Emirates", 23, "3n16n"),
    "GB": ("United Kingdom", 22, "4a14n"),
    "VA": ("Vatican City", 22, "3n15n"),
    "VG": ("Virgin Islands, British", 24, "4a16n"),
    "YE": ("Yemen", 30, "4a4n18c"),
}

# How the registry prints a number: groups of four, except for the four
# countries that print their own way. Egypt is printed with no spaces at all.
GROUPING = {
    "BI": (4, 5, 5, 11, 2),
    "EG": (),
    "LY": (4, 3, 3, 15),
    "SV": (2, 2, 4, 20),
}


def country(code: str):
    return COUNTRIES.get(code)


def runs(structure: str) -> list[tuple[str, int]]:
    """Turn "5n11c2n" into [("n", 5), ("c", 11), ("n", 2)]."""
    out = []
    number = ""
    for character in structure:
        if character.isdigit():
            number += character
        else:
            out.append((character, int(number)))
            number = ""
    return out


def describe() -> list[str]:
    lines = [
        f"{len(COUNTRIES)} countries in the registry, each with its own length and structure",
        f"source: {SOURCE['source']} ({SOURCE['url']}), read {SOURCE['read']}",
    ]
    for code in sorted(COUNTRIES):
        name, length, structure = COUNTRIES[code]
        lines.append(f"  {code} {name}: {length} characters, the account is {structure}")
    return lines
