"""A column of numbers out of a file, and the report that comes back."""

import io
import os
import tempfile
import unittest

from ibancheck import csvio


class ReadColumnTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp()

    def write(self, text, name="numbers.csv"):
        path = os.path.join(self.folder, name)
        with io.open(path, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)
        return path

    def test_a_column_is_read_with_its_line_numbers(self):
        path = self.write("name,iban\none,GB82WEST12345698765432\ntwo,DE89370400440532013000\n")
        rows = csvio.read_column(path, "iban")
        self.assertEqual([row.line for row in rows], [2, 3])
        self.assertEqual(rows[0].value, "GB82WEST12345698765432")

    def test_a_column_that_is_not_there_is_named_with_the_ones_that_are(self):
        path = self.write("name,number\none,GB82WEST12345698765432\n")
        with self.assertRaises(csvio.FileProblem) as caught:
            csvio.read_column(path, "iban")
        self.assertIn("no column 'iban'", str(caught.exception))
        self.assertIn("'number'", str(caught.exception))

    def test_a_short_row_is_refused_with_its_line_number(self):
        path = self.write("name,iban\none,GB82WEST12345698765432\ntwo\n")
        with self.assertRaises(csvio.FileProblem) as caught:
            csvio.read_column(path, "iban")
        self.assertIn("line 3", str(caught.exception))

    def test_a_missing_file_is_a_sentence_not_a_traceback(self):
        with self.assertRaises(csvio.FileProblem) as caught:
            csvio.read_column(os.path.join(self.folder, "nope.csv"), "iban")
        self.assertIn("no file", str(caught.exception))

    def test_blank_lines_are_skipped(self):
        path = self.write("name,iban\none,GB82WEST12345698765432\n\n,\n")
        self.assertEqual(len(csvio.read_column(path, "iban")), 1)


class ReportTests(unittest.TestCase):
    def test_text_from_the_file_cannot_become_a_spreadsheet_formula(self):
        self.assertEqual(csvio.safe("=1+1"), "'=1+1")
        self.assertEqual(csvio.safe("@SUM(A1)"), "'@SUM(A1)")
        self.assertEqual(csvio.safe("-5"), "'-5")
        self.assertEqual(csvio.safe("GB82WEST12345698765432"), "GB82WEST12345698765432")

    def test_the_report_has_a_row_for_every_number(self):
        folder = tempfile.mkdtemp()
        out = os.path.join(folder, "report.csv")
        csvio.write_report(out, [{"line": 2, "typed": "GB82WEST12345698765432", "ok": "yes", "kind": "iban",
                                  "country": "GB", "iban": "GB82WEST12345698765432",
                                  "formatted": "GB82 WEST 1234 5698 7654 32", "reason": ""}])
        with io.open(out, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("line,typed,ok,kind,country,iban,formatted,reason", text)
        self.assertIn("GB82 WEST 1234 5698 7654 32", text)


if __name__ == "__main__":
    unittest.main()
