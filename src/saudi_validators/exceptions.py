"""Custom exception types for saudi-validators."""

from __future__ import annotations


class SaudiValidatorError(ValueError):
    """Base exception for all validation and calculation errors in saudi-validators."""


class IBANValidationError(SaudiValidatorError):
    """Raised when a Saudi IBAN fails structural or checksum validation."""


class VATValidationError(SaudiValidatorError):
    """Raised when a Saudi VAT registration number fails validation."""


class PhoneValidationError(SaudiValidatorError):
    """Raised when a Saudi mobile phone number fails validation."""


class CalculationError(SaudiValidatorError):
    """Raised when a financial or business calculation receives invalid inputs."""
