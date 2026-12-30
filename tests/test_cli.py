"""The command line: what it prints, what it counts and what it returns."""

import contextlib
import io
import os
import tempfile
import unittest

from ibancheck import cli


def run(*argv):
    out = io.StringIO()
    err = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = cli.main(list(argv))
    return code, out.getvalue(), err.getvalue()


class CheckTests(unittest.TestCase):
    def test_a_valid_number_exits_zero_and_names_the_country(self):
        code, out, _ = run("check", "GB82 WEST 1234 5698 7654 32")
        self.assertEqual(code, 0)
        self.assertIn("valid IBAN in United Kingdom", out)

    def test_a_bad_number_exits_one_and_says_why(self):
        code, out, _ = run("check", "GB82WEST12345698765433")
        self.assertEqual(code, 1)
        self.assertIn("check digits", out)


class CountriesTests(unittest.TestCase):
    def test_the_registry_prints_with_its_source(self):
        code, out, _ = run("countries")
        self.assertEqual(code, 0)
        self.assertIn("SWIFT", out)
        self.assertIn("2026-12-30", out)
        self.assertIn("EG Egypt", out)


class BulkTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp()
        self.path = os.path.join(self.folder, "numbers.csv")
        with io.open(self.path, "w", encoding="utf-8", newline="") as handle:
            handle.write(
                "name,iban\n"
                "one,GB82WEST12345698765432\n"
                "two,DE89370400440532013000\n"
                "three,GB82WEST12345698765433\n"
            )

    def test_it_counts_what_is_valid_and_what_is_not(self):
        code, out, _ = run("bulk", self.path)
        self.assertEqual(code, 1)
        self.assertIn("3 numbers: 2 valid, 1 not", out)

    def test_the_report_is_written_when_it_is_asked_for(self):
        out_path = os.path.join(self.folder, "report.csv")
        run("bulk", self.path, "--csv-out", out_path)
        with io.open(out_path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("line,typed,ok", text)
        self.assertIn("GB82WEST12345698765433", text)

    def test_a_file_that_cannot_be_read_exits_two(self):
        code, _, err = run("bulk", os.path.join(self.folder, "nope.csv"))
        self.assertEqual(code, 2)
        self.assertIn("could not read the file", err)

    def test_a_missing_column_is_named(self):
        path = os.path.join(self.folder, "other.csv")
        with io.open(path, "w", encoding="utf-8", newline="") as handle:
            handle.write("name,number\none,GB82WEST12345698765432\n")
        code, _, err = run("bulk", path)
        self.assertEqual(code, 2)
        self.assertIn("no column 'iban'", err)


if __name__ == "__main__":
    unittest.main()
