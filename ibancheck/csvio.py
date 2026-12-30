"""Reading a column of IBANs out of a file, and writing the answers back.

The file is read, never guessed at: a missing column is named, a short row is
refused with its line number, and anything written back that came out of the
file is prefixed with an apostrophe when it starts with =, +, - or @ so that a
spreadsheet cannot run it as a formula.
"""

from __future__ import annotations

import csv
import io
from dataclasses import dataclass

DANGEROUS_START = ("=", "+", "-", "@", "\t", "\r", "\n")


class FileProblem(Exception):
    """Something about the file itself, said in a sentence for the person."""


@dataclass
class Row:
    line: int
    value: str


def read_column(path: str, column: str) -> list[Row]:
    try:
        with io.open(path, encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.reader(handle))
    except FileNotFoundError:
        raise FileProblem(f"there is no file at {path}")
    except UnicodeDecodeError:
        raise FileProblem(f"{path} is not text this can read; save it as UTF-8 CSV")
    except OSError as error:
        raise FileProblem(f"{path} could not be opened: {error.strerror}")

    if not rows:
        raise FileProblem(f"{path} is empty")

    header = [cell.strip() for cell in rows[0]]
    if column not in header:
        raise FileProblem(
            f"{path} has no column {column!r}; its columns are {', '.join(repr(cell) for cell in header)}"
        )
    index = header.index(column)

    out = []
    for number, cells in enumerate(rows[1:], start=2):
        if not any(cell.strip() for cell in cells):
            continue
        if len(cells) <= index:
            raise FileProblem(f"line {number} has {len(cells)} cells, so there is no column {column!r} on it")
        out.append(Row(number, cells[index]))
    return out


def safe(cell: str) -> str:
    """Text that came out of the file, made safe for a spreadsheet."""
    if cell.startswith(DANGEROUS_START):
        return "'" + cell
    return cell


def write_report(path: str, rows: list[dict]) -> None:
    fields = ["line", "typed", "ok", "kind", "country", "iban", "formatted", "reason"]
    with io.open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({field: safe(str(row.get(field, ""))) for field in fields})
