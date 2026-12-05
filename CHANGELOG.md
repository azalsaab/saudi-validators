# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.2.0] - 2026-12-05

### Added

- **VAT Calculator (`saudi_validators.vat`)**: Added `add_vat`, `extract_vat`, and `VATCalculationResult` using exact `Decimal` arithmetic (`ROUND_HALF_UP` to halalas) with the official ZATCA 15% standard rate (effective `2020-07-01`) and an optional custom `rate` parameter.
- **Saudi Mobile Number (`saudi_validators.phone`)**: Added `is_valid_mobile`, `normalize_mobile` (`"e164"`, `"local"`, `"international"`), `PhoneValidationError`, and `SAUDI_MOBILE_SPEC` supporting `05XXXXXXXX`, `5XXXXXXXX`, `+9665XXXXXXXX`, `009665XXXXXXXX`, and `9665XXXXXXXX` with Arabic/Persian digit normalization.
- **Hijri Arabic Digits (`saudi_validators.hijri`)**: Added optional `digits` parameter (`"latin"` default, `"arabic"` using U+0660–U+0669) to `format_hijri` and `HijriDate.format`.

## [0.1.0] - 2026-12-05

### Added

- **Saudi IBAN (`saudi_validators.iban`)**: Validation (`is_valid_iban`, `validate_iban`), bank lookup (`get_iban_bank`), and 4-character grouping (`format_iban`) with ISO 7064 MOD 97-10 verification, Arabic/Persian digit normalization, and the ANB Saudi bank code table.
- **Saudi VAT (`saudi_validators.vat`)**: ZATCA VAT registration number validation (`is_valid_vat`, `validate_vat`) checking length (15 digits), leading `3`, and trailing `3` with Arabic/Persian digit normalization.
- **GOSI Contributions (`saudi_validators.gosi`)**: Decimal-based GOSI calculation (`calculate_gosi`) supporting Saudi and non-Saudi employees, legacy and new (post-2024-07-03) pension schedules, SANED, occupational hazards, the 45,000 SAR wage cap, and an optional minimum wage parameter.
- **Payment Fees (`saudi_validators.fees`)**: General transaction fee calculator (`calculate_payment_fee`) with optional cap and optional VAT on fees, plus published presets (`mada_pos_alrajhi`, `paylink_mada_start`, `paylink_card_start`) via `calculate_preset_fee`.
- **Business Calculators (`saudi_validators.business`)**: Decimal-based `break_even_units`, `break_even_revenue`, `net_profit`, and `profit_margin`.
- **Hijri Dates (`saudi_validators.hijri`)**: Umm al-Qura Gregorian/Hijri conversion (`to_hijri`, `to_gregorian`, `format_hijri`) backed by `hijridate`.
- **Data Modules (`saudi_validators.data`)**: Separated reference tables and rate schedules with source URLs and verification dates (`2026-12-05`).
