"""The command line: one number, a column of them, or the registry itself."""

from __future__ import annotations

import argparse
import sys

from . import csvio, registry
from .validate import validate


def _print(result) -> None:
    if result.ok:
        print(f"{result.formatted} is a valid IBAN in {result.country_name}.")
        print(f"  country        {result.country} ({result.country_name})")
        print(f"  characters     {len(result.iban)}")
        return
    print(f"{result.iban or '(empty)'} is not a valid IBAN.")
    print(f"  {result.reason}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="run_iban_check.py", description="Check an IBAN before money moves.")
    sub = parser.add_subparsers(dest="command", required=True)

    one = sub.add_parser("check", help="check one IBAN")
    one.add_argument("iban")

    bulk = sub.add_parser("bulk", help="check a column of IBANs in a CSV file")
    bulk.add_argument("path")
    bulk.add_argument("--column", default="iban")
    bulk.add_argument("--csv-out", dest="csv_out")

    sub.add_parser("countries", help="print the registry this tool carries")

    args = parser.parse_args(argv)

    if args.command == "check":
        result = validate(args.iban)
        _print(result)
        return 0 if result.ok else 1

    if args.command == "countries":
        for line in registry.describe():
            print(line)
        return 0

    try:
        rows = csvio.read_column(args.path, args.column)
    except csvio.FileProblem as problem:
        print(f"could not read the file: {problem}", file=sys.stderr)
        return 2

    report = []
    bad = 0
    for row in rows:
        result = validate(row.value)
        if not result.ok:
            bad += 1
        report.append(
            {
                "line": row.line,
                "typed": row.value,
                "ok": "yes" if result.ok else "no",
                "kind": result.kind,
                "country": result.country,
                "iban": result.iban,
                "formatted": result.formatted,
                "reason": result.reason,
            }
        )

    print(f"{len(report)} numbers: {len(report) - bad} valid, {bad} not")
    for entry in report:
        if entry["ok"] == "no":
            print(f"  line {entry['line']}: {entry['typed'] or '(empty)'}")
            print(f"    {entry['reason']}")

    if args.csv_out:
        csvio.write_report(args.csv_out, report)
        print(f"report written to {args.csv_out}")

    return 0 if bad == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
