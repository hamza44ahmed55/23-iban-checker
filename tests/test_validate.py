"""What the checker promises, written before the rest of the package was trusted.

The numbers here are published examples from the registry's own documentation and
invented variations of them; none of them is anybody's account.
"""

import unittest

from ibancheck import mod97, registry
from ibancheck.validate import format_iban, normalise, validate


class RegistryTests(unittest.TestCase):
    def test_every_country_says_how_long_its_account_is(self):
        for code, (name, length, structure) in registry.COUNTRIES.items():
            with self.subTest(country=code):
                self.assertEqual(len(code), 2)
                self.assertTrue(code.isalpha() and code.isupper())
                self.assertTrue(name)
                self.assertGreaterEqual(length, 8)
                total = sum(size for _, size in registry.runs(structure))
                self.assertEqual(total, length - 4, f"{code}: the runs must add up to the length less four")

    def test_every_run_says_what_may_sit_in_it(self):
        for code, (_, _, structure) in registry.COUNTRIES.items():
            with self.subTest(country=code):
                for kind, size in registry.runs(structure):
                    self.assertIn(kind, "nac")
                    self.assertGreater(size, 0)

    def test_the_registry_carries_its_source_and_the_date_it_was_read(self):
        self.assertIn("SWIFT", registry.SOURCE["source"])
        self.assertEqual(registry.SOURCE["read"], "2026-12-30")
        self.assertEqual(registry.SOURCE["url"], "https://en.wikipedia.org/wiki/International_Bank_Account_Number")

    def test_egypt_is_printed_without_spaces_and_britain_in_fours(self):
        self.assertEqual(format_iban("EG380019000500000000263180002"), "EG380019000500000000263180002")
        self.assertEqual(format_iban("GB82WEST12345698765432"), "GB82 WEST 1234 5698 7654 32")


class CheckDigitTests(unittest.TestCase):
    def test_the_published_example_leaves_a_remainder_of_one(self):
        self.assertTrue(mod97.checksum_ok("GB82WEST12345698765432"))

    def test_the_check_digits_can_be_worked_out_from_the_account(self):
        self.assertEqual(mod97.check_digits("DE", "370400440532013000"), "89")
        self.assertEqual(mod97.check_digits("GB", "WEST12345698765432"), "82")

    def test_letters_stand_for_numbers(self):
        self.assertEqual(mod97.to_digits("ABZ1"), "1011351")

    def test_a_remainder_is_worked_out_without_building_a_huge_number(self):
        self.assertEqual(mod97.remainder("97"), 0)
        self.assertEqual(mod97.remainder("98"), 1)


class ValidIbanTests(unittest.TestCase):
    def test_published_examples_from_several_countries_are_accepted(self):
        for text, country in [
            ("GB82 WEST 1234 5698 7654 32", "GB"),
            ("DE89 3704 0044 0532 0130 00", "DE"),
            ("NL91ABNA0417164300", "NL"),
            ("SA0380000000608010167519", "SA"),
            ("AE070331234567890123456", "AE"),
            ("EG380019000500000000263180002", "EG"),
        ]:
            with self.subTest(iban=text):
                result = validate(text)
                self.assertTrue(result.ok, result.reason)
                self.assertEqual(result.kind, "iban")
                self.assertEqual(result.country, country)

    def test_the_spaces_dashes_and_dots_a_person_types_are_the_same_number(self):
        self.assertEqual(normalise("gb82-west 1234.5698 7654 32"), "GB82WEST12345698765432")
        self.assertEqual(validate("gb82 west 1234 5698 7654 32").iban, "GB82WEST12345698765432")

    def test_a_valid_number_is_printed_the_way_its_country_prints_it(self):
        self.assertEqual(validate("GB82WEST12345698765432").formatted, "GB82 WEST 1234 5698 7654 32")
        self.assertEqual(validate("EG380019000500000000263180002").formatted, "EG380019000500000000263180002")


class RefusalTests(unittest.TestCase):
    def test_an_empty_field_says_so(self):
        self.assertEqual(validate("").reason, "the field is empty")
        self.assertEqual(validate("   ").reason, "the field is empty")

    def test_something_that_is_not_a_letter_or_a_digit_is_named_in_the_order_typed(self):
        result = validate("GB82WEST1234569876543$")
        self.assertFalse(result.ok)
        self.assertIn("'$'", result.reason)

    def test_too_short_to_be_an_iban(self):
        result = validate("GB8")
        self.assertIn("at least four", result.reason)

    def test_the_country_code_must_be_two_letters(self):
        self.assertIn("two letters", validate("1B82WEST12345698765432").reason)

    def test_a_country_that_is_not_in_the_registry_is_named_as_such(self):
        result = validate("XX0000000000000000")
        self.assertIn("XX", result.reason)
        self.assertIn("not a country code", result.reason)

    def test_a_number_of_the_wrong_length_says_how_long_the_country_needs(self):
        result = validate("EG38001900050000000026318000")
        self.assertFalse(result.ok)
        self.assertIn("29", result.reason)
        self.assertIn("28", result.reason)

    def test_a_letter_where_the_country_uses_digits_is_refused_at_its_position(self):
        result = validate("GB82WEST1234569876543A")
        self.assertFalse(result.ok)
        self.assertIn("character 22", result.reason)
        self.assertIn("a digit", result.reason)

    def test_a_letter_in_a_german_account_number_is_refused_before_the_checksum_is_consulted(self):
        result = validate("DE8937040044053201300A")
        self.assertIn("character 22", result.reason)
        self.assertIn("a digit", result.reason)

    def test_the_check_digits_must_be_digits(self):
        result = validate("GBXXWEST12345698765432")
        self.assertIn("check digits", result.reason)


class ChecksumTests(unittest.TestCase):
    def test_one_wrong_character_is_caught(self):
        self.assertFalse(validate("GB82WEST12345698765433").ok)

    def test_two_swapped_characters_are_caught(self):
        self.assertFalse(validate("GB82WEST12345698765423").ok)

    def test_a_failed_check_says_what_the_check_digits_would_be(self):
        result = validate("GB82WEST12345698765433")
        self.assertIn("would be 55", result.reason)

    def test_a_failed_check_says_it_cannot_name_the_wrong_character(self):
        result = validate("GB82WEST12345698765433")
        self.assertIn("cannot say which character", result.reason)
        self.assertGreater(result.alternatives, 1)

    def test_the_wrong_character_is_never_guessed(self):
        result = validate("GB82WEST12345698765433")
        self.assertFalse(result.ok)
        self.assertFalse(hasattr(result, "suggested"))


if __name__ == "__main__":
    unittest.main()
