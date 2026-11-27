# ==========================================================
# SQITK3073 - MALAYSIAN TAX INPUT PROGRAM
# FILE 1: functions.py
# Semua function untuk program cukai Malaysia (YA 2026)
# ==========================================================

import os
import pandas as pd

# ==========================================================
# KONSTANTA / CONSTANTS
# ==========================================================

USERS_FILE = "users.csv"
RECORDS_FILE = "tax_records.csv"

USER_COLUMNS = ["User_ID", "IC_Number"]

RECORD_COLUMNS = [
    "User_ID",
    "Test_Case_ID",
    "Year_of_Assessment",
    "Annual_Income",
    "Total_Tax_Relief",
    "Chargeable_Income",
    "Tax_Before_Rebate",
    "Tax_Rebate",
    "Final_Tax_Payable",
]

# YA 2026 progressive tax bands (upper_bound, rate)
TAX_BANDS = [
    (5000, 0.00),
    (20000, 0.01),
    (35000, 0.03),
    (50000, 0.06),
    (70000, 0.11),
    (100000, 0.19),
    (400000, 0.25),
    (600000, 0.26),
    (2000000, 0.28),
    (float("inf"), 0.30),
]

INDIVIDUAL_REBATE = 400.00
REBATE_CI_THRESHOLD = 35000.00


# ==========================================================
# FUNCTION 1: INITIALIZE FILES
# Cipta users.csv dan tax_records.csv jika belum wujud
# ==========================================================

def initialize_files():
    """Cipta fail CSV kosong dengan header jika belum wujud."""
    if not os.path.exists(USERS_FILE):
        pd.DataFrame(columns=USER_COLUMNS).to_csv(USERS_FILE, index=False)

    if not os.path.exists(RECORDS_FILE):
        pd.DataFrame(columns=RECORD_COLUMNS).to_csv(RECORDS_FILE, index=False)


# ==========================================================
# FUNCTION 2: VALIDATE AMOUNT
# Semak sama ada input adalah nombor sah (>= 0)
# ==========================================================

def validate_amount(value):
    """
    Return True jika value boleh ditukar kepada float >= 0.
    Return False jika tidak sah.
    """
    try:
        num = float(value)
        return num >= 0
    except (TypeError, ValueError):
        return False


# ==========================================================
# FUNCTION 3: VALIDATE USER ID
# ==========================================================

def validate_user_id(user_id):
    """Return True jika User ID sah (4–20 aksara alfanumerik, _ atau -)."""
    if not isinstance(user_id, str):
        return False
    user_id = user_id.strip()
    if not (4 <= len(user_id) <= 20):
        return False
    return all(ch.isalnum() or ch in ("_", "-") for ch in user_id)


# ==========================================================
# FUNCTION 4: VALIDATE IC
# ==========================================================

def validate_ic(ic):
    """Return True jika IC tepat 12 digit."""
    return isinstance(ic, str) and ic.isdigit() and len(ic) == 12


# ==========================================================
# FUNCTION 5: REGISTER USER
# Daftar pengguna baru ke users.csv
# Return: (success: bool, message: str)
# ==========================================================

def register_user(user_id, ic_number):
    """
    Daftar pengguna baru.
    Semak format User ID dan IC, dan pastikan User ID belum wujud.
    """
    user_id = user_id.strip()
    ic_number = ic_number.strip()

    if not validate_user_id(user_id):
        return False, "Invalid User ID. Use 4-20 alphanumeric characters."

    if not validate_ic(ic_number):
        return False, "Invalid IC. Please enter exactly 12 digits."

    # Pastikan fail wujud
    initialize_files()

    users_df = pd.read_csv(USERS_FILE, dtype=str)

    # Semak User ID duplicate
    if user_id in users_df["User_ID"].values:
        return False, "User ID already exists. Please choose another."

    # Tambah pengguna baru
    new_row = pd.DataFrame([[user_id, ic_number]], columns=USER_COLUMNS)
    new_row.to_csv(USERS_FILE, mode="a", header=False, index=False)

    return True, "Registration successful!"


# ==========================================================
# FUNCTION 6: LOGIN USER
# Sahkan User ID dan 4 digit terakhir IC
# ==========================================================

def login_user(user_id, password):
    """
    Return True jika User ID wujud dan password == 4 digit terakhir IC.
    """
    initialize_files()

    users_df = pd.read_csv(USERS_FILE, dtype=str)
    if users_df.empty:
        return False

    match = users_df[users_df["User_ID"] == user_id.strip()]
    if match.empty:
        return False

    stored_ic = str(match.iloc[0]["IC_Number"])
    if len(stored_ic) < 4:
        return False

    return stored_ic[-4:] == password.strip()


# ==========================================================
# FUNCTION 7: CALCULATE TAX BEFORE REBATE
# Guna kadar cukai progresif YA 2026
# ==========================================================

def calculate_tax_before_rebate(chargeable_income):
    """Kira cukai sebelum rebate menggunakan tax bands progresif."""
    tax = 0.0
    lower = 0.0

    for upper, rate in TAX_BANDS:
        if chargeable_income > lower:
            portion = min(chargeable_income, upper) - lower
            tax += portion * rate
            lower = upper
        else:
            break

    return tax


# ==========================================================
# FUNCTION 8: CALCULATE TAX
# Return dictionary dengan semua nilai cukai
# ==========================================================

def calculate_tax(annual_income, tax_relief):
    """
    Kira cukai pendapatan individu Malaysia (YA 2026).
    Return dict:
      - 'Chargeable Income'
      - 'Tax Before Rebate'
      - 'Tax Rebate'
      - 'Final Tax Payable'
    """
    chargeable_income = max(0.0, annual_income - tax_relief)

    tax_before_rebate = calculate_tax_before_rebate(chargeable_income)

    # Rebate RM400 jika Chargeable Income <= 35,000
    if chargeable_income <= REBATE_CI_THRESHOLD:
        rebate = min(INDIVIDUAL_REBATE, tax_before_rebate)
    else:
        rebate = 0.0

    final_tax = max(0.0, tax_before_rebate - rebate)

    return {
        "Chargeable Income": round(chargeable_income, 2),
        "Tax Before Rebate": round(tax_before_rebate, 2),
        "Tax Rebate": round(rebate, 2),
        "Final Tax Payable": round(final_tax, 2),
    }


# ==========================================================
# FUNCTION 9: CREATE TAX RECORD
# Bina dictionary rekod cukai lengkap
# ==========================================================

def create_tax_record(user_id, annual_income, tax_relief,
                      test_case_id="", year=2026):
    """
    Bina dictionary rekod cukai untuk disimpan ke CSV.
    Gunakan calculate_tax() untuk dapatkan nilai cukai.
    """
    results = calculate_tax(annual_income, tax_relief)

    return {
        "User_ID": user_id,
        "Test_Case_ID": test_case_id,
        "Year_of_Assessment": year,
        "Annual_Income": round(annual_income, 2),
        "Total_Tax_Relief": round(tax_relief, 2),
        "Chargeable_Income": results["Chargeable Income"],
        "Tax_Before_Rebate": results["Tax Before Rebate"],
        "Tax_Rebate": results["Tax Rebate"],
        "Final_Tax_Payable": results["Final Tax Payable"],
    }


# ==========================================================
# FUNCTION 10: SAVE TAX RECORD
# Simpan satu rekod ke tax_records.csv
# ==========================================================

def save_tax_record(record):
    """Append satu dictionary rekod ke tax_records.csv."""
    initialize_files()

    df = pd.DataFrame([record], columns=RECORD_COLUMNS)
    df.to_csv(RECORDS_FILE, mode="a", header=False, index=False)

    return "Tax record saved successfully!"


# ==========================================================
# FUNCTION 11: VIEW TAX RECORDS
# Ambil semua rekod pengguna daripada tax_records.csv
# ==========================================================

def view_tax_records(user_id):
    """Return DataFrame rekod cukai untuk user_id."""
    initialize_files()

    df = pd.read_csv(RECORDS_FILE)

    if df.empty:
        return df

    return df[df["User_ID"] == user_id].reset_index(drop=True)


# ==========================================================
# FUNCTION 12: GET TEST CASE INPUTS
# ==========================================================

def get_test_case_inputs():
    """Return senarai 5 test case input: (case_id, income, relief)."""
    return [
        ("T01", 9000.0, 9000.0),
        ("T02", 40000.0, 9000.0),
        ("T03", 65000.0, 14000.0),
        ("T04", 120000.0, 18000.0),
        ("T05", 83000.0, 12000.0),
    ]


# ==========================================================
# FUNCTION 13: RUN TEST CASES
# Jalankan T01–T05 dan simpan ke tax_records.csv
# ==========================================================

def run_test_cases(user_id="TEST", year=2026):
    """
    Kira 5 test cases, simpan ke CSV, return DataFrame untuk display.
    """
    initialize_files()

    records = []
    for case_id, income, relief in get_test_case_inputs():
        record = create_tax_record(user_id, income, relief,
                                   test_case_id=case_id, year=year)
        records.append(record)

    df = pd.DataFrame(records, columns=RECORD_COLUMNS)
    df.to_csv(RECORDS_FILE, mode="a", header=False, index=False)

    return df