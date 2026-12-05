# saudi-validators

Lightweight Python library for Saudi data validation and business calculators: Saudi IBANs, ZATCA VAT numbers and VAT calculations, Saudi mobile numbers, GOSI contributions, payment processing fees, break-even and profit metrics, and Umm al-Qura Hijri dates.

> **Disclaimer:** Regulatory rates, bank codes, numbering rules, and fee schedules can change without notice. This library is provided for developer convenience and is **not** a substitute for official authorities (SAMA, ZATCA, GOSI, CST) or your payment provider contract.

## Installation

Requires Python 3.10+.

```bash
pip install saudi-validators
```

The only runtime dependency is [`hijridate`](https://pypi.org/project/hijridate/) (MIT licensed) for Umm al-Qura calendar conversions.

## Usage

### 1. Saudi IBAN (`saudi_validators.iban`)

Validates structure (`SA` + 2 check digits + 2-digit bank code + 18 alphanumeric account characters per the SWIFT IBAN Registry) and ISO 7064 MOD 97-10 checksum. Spaces, hyphens, and Arabic-Indic (`٠-٩`) / Persian (`۰-۹`) digits are normalized automatically.

```python
from saudi_validators import format_iban, get_iban_bank, is_valid_iban, validate_iban

iban = "SA03 8000 0000 6080 1016 7519"
is_valid_iban(iban)      # True
validate_iban(iban)      # "SA0380000000608010167519"
format_iban(iban)        # "SA03 8000 0000 6080 1016 7519"

bank = get_iban_bank(iban)
bank.name_en             # "Al Rajhi Bank"
bank.name_ar             # "مصرف الراجحي"
bank.bic                 # "RJHISARI"
```

An IBAN with a valid checksum and an unlisted 2-digit bank code is still valid; `get_iban_bank` returns `None`.

### 2. Saudi VAT Number & VAT Calculator (`saudi_validators.vat`)

Validates registration numbers strictly against the official ZATCA rule (15 digits, starting with `3` and ending with `3`) and calculates or extracts Saudi VAT (defaulting to the official 15% standard rate effective 2020-07-01) using `Decimal` arithmetic rounded to halalas (`ROUND_HALF_UP`).

```python
from saudi_validators import add_vat, extract_vat, is_valid_vat, validate_vat

is_valid_vat("300-1234-5678-9003")  # True
validate_vat("٣٠٠١٢٣٤٥٦٧٨٩٠٠٣")     # "300123456789003"

added = add_vat(100)
added.vat_amount    # Decimal('15.00')
added.gross_amount  # Decimal('115.00')

extracted = extract_vat(100)
extracted.net_amount  # Decimal('86.96')
extracted.vat_amount  # Decimal('13.04')
```

### 3. Saudi Mobile Number (`saudi_validators.phone`)

Validates and normalizes Saudi mobile numbers (`5` followed by 8 digits after removing the country/trunk prefix) across `05XXXXXXXX`, `5XXXXXXXX`, `+9665XXXXXXXX`, `009665XXXXXXXX`, and `9665XXXXXXXX`. Spaces, hyphens, parentheses, and Arabic/Persian digits are normalized automatically.

```python
from saudi_validators import is_valid_mobile, normalize_mobile

is_valid_mobile("050 123-4567")                            # True
is_valid_mobile("011 123 4567")                            # False (landline)
normalize_mobile("٠٥٠١٢٣٤٥٦٧", format="e164")             # "+966501234567"
normalize_mobile("+966501234567", format="local")          # "0501234567"
normalize_mobile("501234567", format="international")      # "+966 50 123 4567"
```

### 4. GOSI Contributions (`saudi_validators.gosi`)

Calculates monthly employee and employer GOSI contributions using `Decimal` arithmetic rounded to halalas (2 decimal places). Contributory wage is `basic_salary + housing_allowance`, capped at 45,000 SAR. No minimum wage floor is enforced automatically; pass `min_contributory_wage` if needed.

```python
from datetime import date
from saudi_validators import calculate_gosi

result = calculate_gosi(
    basic_salary=10_000,
    housing_allowance=2_500,
    is_saudi=True,
    is_legacy_system=False,
    calculation_date=date(2026, 7, 1),
)

result.contributory_wage  # Decimal('12500.00')
result.employee_total     # Decimal('1343.75')  (10% annuities + 0.75% SANED)
result.employer_total     # Decimal('1593.75')  (10% annuities + 0.75% SANED + 2% hazards)
result.total              # Decimal('2937.50')
```

> **Note on post-2025 GOSI rates:** Annuities rates after June 30, 2025 under the new GOSI system are calculated from the official 0.5% annual increase rule per side and should be reviewed against current GOSI announcements.

### 5. Payment Processing Fees (`saudi_validators.fees`)

Provides a general fee calculator (`calculate_payment_fee`) with optional cap and optional VAT on fees (disabled by default), plus presets **only** for publicly published schedules.

```python
from decimal import Decimal
from saudi_validators import calculate_payment_fee, calculate_preset_fee

# Published preset: Al Rajhi Bank mada POS
res = calculate_preset_fee(amount=500, preset="mada_pos_alrajhi")
res.fee         # Decimal('4.00')
res.net_amount  # Decimal('496.00')

# Published preset: Paylink Start (mada) with 15% VAT on the fee
res_vat = calculate_preset_fee(amount=200, preset="paylink_mada_start", vat_rate=Decimal("0.15"))
res_vat.fee         # Decimal('3.00')
res_vat.fee_vat     # Decimal('0.45')
res_vat.net_amount  # Decimal('196.55')

# Custom contracted rates (e.g. Tabby, Tamara, or custom gateway agreements)
# Tabby and Tamara do not publish standard public rates; pass your contracted rates directly.
bnpl = calculate_payment_fee(
    amount=1000,
    percentage_rate=Decimal("0.05"),
    fixed_fee=Decimal("1.50"),
)
```

### 6. Business Calculators (`saudi_validators.business`)

Pure `Decimal` calculators with no default assumptions.

```python
from saudi_validators import break_even_revenue, break_even_units, net_profit, profit_margin

break_even_units(fixed_costs=50_000, price_per_unit=100, variable_cost_per_unit=60)    # Decimal('1250')
break_even_revenue(fixed_costs=50_000, price_per_unit=100, variable_cost_per_unit=60)  # Decimal('125000')
net_profit(100_000, 40_000, 25_000)                                                    # Decimal('35000')
profit_margin(100_000, 40_000, 25_000)                                                 # Decimal('0.35')
```

### 7. Umm al-Qura Hijri Dates (`saudi_validators.hijri`)

Converts between Gregorian and Umm al-Qura Hijri dates using `hijridate`, with Latin or Arabic-Indic (`٠-٩`) digit formatting.

```python
from datetime import date
from saudi_validators import format_hijri, to_gregorian, to_hijri

h = to_hijri(date(2026, 10, 19))
format_hijri(h)                    # "1448/05/08"
format_hijri(h, digits="arabic")   # "١٤٤٨/٠٥/٠٨"
to_gregorian(1448, 5, 8)           # datetime.date(2026, 10, 19)
```

## Data Sources

All reference tables and rates are stored in `src/saudi_validators/data/` alongside their source references and verification date (`2026-12-05`):

- **Saudi Bank Codes:** Arab National Bank (ANB) Bulk Payment API documentation — https://developer.anb.com.sa/apis/api/bulk-payment
- **Saudi IBAN Structure & Official Example:** SWIFT IBAN Registry (`SA`, 24 characters, `2!n` bank code + `18!c` account number, ISO 7064 MOD 97-10)
- **Saudi VAT Rules & 15% Standard Rate (effective 2020-07-01):**
  - ZATCA About VAT: https://zatca.gov.sa/en/RulesRegulations/VAT/Pages/About-Vat.aspx
  - ZATCA Guideline on Amending the Standard VAT Rate to 15% (PDF): https://zatca.gov.sa/ar/HelpCenter/guidelines/Documents/VAT15.pdf
- **Saudi Mobile Numbering Plan:**
  - CST National Numbering Plan Regulation: https://www.cst.gov.sa/en/regulations-and-licenses/regulations/Document-1573
  - CST National Numbering Plan Document (PDF): https://www.cst.gov.sa/-/media/cst-website-app/data/media/files/National-Numbering-Plan.ashx
- **GOSI Contribution Rates & New System Schedule:**
  - https://awareness.gosi.gov.sa/businessJourney.html
  - https://awareness.gosi.gov.sa/pdf/Contributions.pdf
  - https://beta.gosi.gov.sa/new-system
- **Payment Fee Presets:**
  - Al Rajhi Bank POS mada pricing (`mada_pos_alrajhi`): https://www.alrajhibank.com.sa/-/media/Project/AlrajhiPWS/Shared/Home/Business/Cash-Management/Reprice-Debit-and-Credit-for-POS-1.pdf
  - Paylink Start plan (`paylink_mada_start`, `paylink_card_start`): https://register.paylink.sa/
- **Umm al-Qura Calendar:** `hijridate` (MIT License)

---

## نظرة سريعة بالعربي

مكتبة بايثون مفتوحة المصدر للتحقق من البيانات السعودية وحسابات الأعمال:

- **الآيبان السعودي (`iban`)**: التحقق بخوارزمية ISO 7064 MOD 97-10، دعم الأرقام العربية والفارسية، تنسيق الآيبان، واستخراج اسم البنك من جدول البنك العربي الوطني.
- **الرقم الضريبي وحاسبة القيمة المضافة (`vat`)**: التحقق من الرقم الضريبي وفق قاعدة هيئة الزكاة والضريبة والجمارك (15 رقماً، يبدأ بـ 3 وينتهي بـ 3)، بالإضافة إلى دوال `add_vat` و `extract_vat` بدقة `Decimal` ونسبة 15% الافتراضية القابلة للتخصيص.
- **رقم الجوال السعودي (`phone`)**: التحقق والتطبيع (`e164`، `local`، `international`) للصيغ المقبولة (`05`، `5`، `+9665`، `009665`، `9665`) مع دعم الأرقام العربية والفارسية ورفض الأرقام الأرضية ومفاتيح الدول الأخرى.
- **التأمينات الاجتماعية (`gosi`)**: حساب حصتي الموظف وصاحب العمل بدقة `Decimal` للسعودي وغير السعودي، للنظام السابق والنظام الجديد (بعد 2024-07-03).
- **رسوم الدفع (`fees`)**: حاسبة عامة لرسوم الدفع مع قوالب للأسعار المنشورة رسمياً فقط (مدى نقاط البيع من الراجحي، وباي لنك). مزودو التقسيط مثل تابي وتمارا لا يملكون نسباً علنية ويجب إدخال نسب العقد مباشرة.
- **حسابات الأعمال (`business`)**: نقطة التعادل بالوحدات والإيرادات، صافي الربح، وهامش الربح.
- **التاريخ الهجري (`hijri`)**: التحويل بين الميلادي والهجري بتقويم أم القرى عبر مكتبة `hijridate`، مع تنسيق التاريخ بالأرقام اللاتينية (`1448/05/08`) أو العربية (`١٤٤٨/٠٥/٠٨`).

> **تنبيه:** النسب واللوائح ورسوم الدفع قابلة للتغيير من الجهات المختصة ومزودي الخدمة، وهذه المكتبة ليست بديلاً عن الجهات الرسمية.

## License

MIT License — see [LICENSE](LICENSE).
