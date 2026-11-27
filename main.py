# ==========================================================
# SQITK3073 - MALAYSIAN TAX INPUT PROGRAM
# FILE 2: main.py
# Program utama yang berinteraksi dengan pengguna
# ==========================================================

# Import semua function daripada functions.py.
from functions import *

# Cipta fail CSV jika fail belum wujud.
initialize_files()


# ==========================================================
# FUNCTION 1: DISPLAY MAIN MENU
# ==========================================================

def display_main_menu():

    # Paparkan tajuk program.
    print("\n====================================")
    print("      MALAYSIAN TAX INPUT PROGRAM")
    print("====================================")

    # Paparkan pilihan menu kepada pengguna.
    print("1. Register")
    print("2. Login")
    print("3. Exit")

    # Minta pengguna memilih menu.
    choice = input("Enter your choice (1-3): ")

    # Pulangkan pilihan pengguna.
    return choice


# ==========================================================
# FUNCTION 2: REGISTRATION MENU
# ==========================================================

def registration_menu():

    # Paparkan tajuk pendaftaran.
    print("\n========== USER REGISTRATION ==========")

    # Minta pengguna memasukkan User ID.
    user_id = input("Enter User ID: ").strip()

    # Minta pengguna memasukkan nombor IC 12 digit.
    ic_number = input("Enter IC Number (12 digits): ").strip()

    # Panggil function register_user daripada functions.py.
    success, message = register_user(user_id, ic_number)

    # Paparkan mesej pendaftaran berjaya atau gagal.
    print(message)

    # Jika pendaftaran berjaya.
    if success:
        # Terangkan cara mendapatkan password.
        print("Your password is the last 4 digits of your IC.")
        
        # TERUS BUKA TAX MENU TANPA PERLU LOGIN
        tax_menu(user_id)

# ==========================================================
# FUNCTION 3: LOGIN MENU
# ==========================================================

def login_menu():

    # Paparkan tajuk login.
    print("\n============== LOGIN ==============")

    # Minta pengguna memasukkan User ID.
    user_id = input("Enter User ID: ").strip()

    # Minta empat digit terakhir nombor IC.
    password = input("Enter Password (Last 4 IC digits): ").strip()

    # Semak maklumat login menggunakan function login_user.
    success = login_user(user_id, password)

    # Jika maklumat login adalah betul.
    if success:

        # Paparkan mesej berjaya.
        print("\nLogin successful!")

        # Buka menu pengguna yang telah login.
        tax_menu(user_id)

    # Jika User ID atau password tidak betul.
    else:

        # Paparkan mesej gagal.
        print("\nInvalid User ID or Password.")


# ==========================================================
# FUNCTION 4: DISPLAY TAX CALCULATION RESULTS
# ==========================================================

def display_tax_results(results):

    # Paparkan tajuk keputusan cukai.
    print("\n========== TAX CALCULATION RESULTS ==========")

    # Paparkan pendapatan bercukai.
    print(
        f"Chargeable Income : "
        f"RM{results['Chargeable Income']:,.2f}"
    )

    # Paparkan cukai sebelum rebate.
    print(
        f"Tax Before Rebate : "
        f"RM{results['Tax Before Rebate']:,.2f}"
    )

    # Paparkan jumlah rebate.
    print(
        f"Tax Rebate        : "
        f"RM{results['Tax Rebate']:,.2f}"
    )

    # Paparkan jumlah cukai akhir.
    print(
        f"Final Tax Payable : "
        f"RM{results['Final Tax Payable']:,.2f}"
    )

    # Paparkan garisan penutup.
    print("=============================================")


# ==========================================================
# FUNCTION 5: TAX CALCULATION MENU
# ==========================================================

def tax_calculation_menu(user_id):

    # Paparkan tajuk bahagian pengiraan cukai.
    print("\n========== INCOME TAX CALCULATION ==========")

    # Ulang sehingga pengguna memasukkan pendapatan yang sah.
    while True:

        # Minta pengguna memasukkan pendapatan tahunan.
        income_input = input("Enter Annual Income (RM): ")

        # Semak sama ada input pendapatan adalah sah.
        if validate_amount(income_input):

            # Tukarkan input kepada nombor perpuluhan.
            annual_income = float(income_input)

            # Keluar daripada loop jika input betul.
            break

        # Paparkan error jika input salah.
        else:
            print("Invalid income. Enter a positive number or zero.")

    # Ulang sehingga pengguna memasukkan pelepasan yang sah.
    while True:

        # Minta pengguna memasukkan jumlah pelepasan cukai.
        relief_input = input("Enter Total Tax Relief (RM): ")

        # Semak sama ada input pelepasan adalah sah.
        if validate_amount(relief_input):

            # Tukarkan input kepada nombor perpuluhan.
            tax_relief = float(relief_input)

            # Keluar daripada loop.
            break

        # Paparkan error jika input salah.
        else:
            print("Invalid tax relief. Enter a positive number or zero.")

    # Kira cukai menggunakan function daripada functions.py.
    results = calculate_tax(annual_income, tax_relief)

    # Paparkan keputusan cukai kepada pengguna.
    display_tax_results(results)

    # Cipta dictionary rekod cukai.
    record = create_tax_record(
        user_id,
        annual_income,
        tax_relief
    )

    # Tunjukkan data dalam bentuk Python list.
    print("\n--- DATA AS LIST ---")
    record_list = list(record.values())
    print(record_list)

    # Tunjukkan data dalam bentuk dictionary.
    print("\n--- DATA AS DICTIONARY ---")
    print(record)

    # Tukarkan dictionary kepada pandas DataFrame.
    print("\n--- DATA AS PANDAS DATAFRAME ---")
    import pandas as pd
    record_df = pd.DataFrame([record])
    print(record_df.to_string(index=False))

    # Tanya sama ada pengguna mahu menyimpan rekod.
    save_choice = input("\nSave this tax record? (Y/N): ").upper()

    # Jika pengguna memilih Y.
    if save_choice == "Y":

        # Simpan rekod dan dapatkan mesej berjaya.
        message = save_tax_record(record)

        # Paparkan mesej berjaya.
        print(message)

    # Jika pengguna tidak mahu menyimpan rekod.
    else:
        print("Tax record was not saved.")


# ==========================================================
# FUNCTION 6: DISPLAY SAVED TAX RECORDS
# ==========================================================

def view_records_menu(user_id):

    # Paparkan tajuk rekod terdahulu.
    print("\n========== SAVED TAX RECORDS ==========")

    # Dapatkan rekod pengguna daripada CSV.
    records = view_tax_records(user_id)

    # Jika tiada rekod yang dijumpai.
    if records.empty:

        # Paparkan mesej tiada rekod.
        print("No tax records found.")

    # Jika rekod pengguna wujud.
    else:

        # Paparkan DataFrame dalam bentuk jadual.
        print(records.to_string(index=False))


# ==========================================================
# FUNCTION 7: DISPLAY FIVE TEST CASES
# ==========================================================

def test_cases_menu():

    # Paparkan tajuk test cases.
    print("\n========== FIVE TAX TEST CASES ==========")

    # Jalankan semua test cases daripada functions.py.
    results = run_test_cases()

    # Paparkan lima test cases dalam bentuk DataFrame.
    print(results.to_string(index=False))

    # Maklumkan data telah disimpan ke CSV.
    print("\nAll five test cases saved to tax_records.csv")


# ==========================================================
# FUNCTION 8: TAX MENU AFTER LOGIN
# ==========================================================

def tax_menu(user_id):

    # Ulang menu sehingga pengguna memilih Logout.
    while True:

        # Paparkan menu yang boleh digunakan selepas login.
        print("\n============== TAX MENU ==============")
        print("1. Calculate Income Tax")
        print("2. View My Tax Records")
        print("3. Run Five Test Cases")
        print("4. Logout")

        # Dapatkan pilihan pengguna.
        choice = input("Enter your choice (1-4): ")

        # Jika pengguna memilih pengiraan cukai.
        if choice == "1":
            tax_calculation_menu(user_id)

        # Jika pengguna mahu melihat rekod lama.
        elif choice == "2":
            view_records_menu(user_id)

        # Jika pengguna mahu menjalankan test cases.
        elif choice == "3":
            test_cases_menu()

        # Jika pengguna memilih Logout.
        elif choice == "4":

            # Paparkan mesej logout.
            print("Logged out successfully.")

            # Keluar daripada menu pengguna.
            break

        # Jika pengguna memasukkan pilihan yang salah.
        else:
            print("Invalid choice. Please select 1-4.")


# ==========================================================
# FUNCTION 9: MAIN PROGRAM
# ==========================================================

def main():

    # Ulang menu utama sehingga pengguna memilih Exit.
    while True:

        # Paparkan menu dan dapatkan pilihan pengguna.
        choice = display_main_menu()

        # Pilihan 1 membuka menu pendaftaran.
        if choice == "1":
            registration_menu()

        # Pilihan 2 membuka menu login.
        elif choice == "2":
            login_menu()

        # Pilihan 3 menamatkan program.
        elif choice == "3":

            # Paparkan mesej penutup program.
            print("Thank you for using Malaysian Tax Input Program.")

            # Keluar daripada loop.
            break

        # Jika pilihan tidak sah.
        else:
            print("Invalid choice. Please select 1-3.")


# ==========================================================
# START PROGRAM
# ==========================================================

# Semak sama ada fail ini dijalankan secara langsung.
if __name__ == "__main__":

    # Jalankan function utama.
    main()
