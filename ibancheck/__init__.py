"""Check an IBAN before money moves: length, structure and the mod-97 check digits."""

from .validate import Result, validate, normalise, format_iban

__all__ = ["Result", "validate", "normalise", "format_iban"]
