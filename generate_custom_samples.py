import os

def generate_custom_samples(dest_dir="sample_docs"):
    os.makedirs(dest_dir, exist_ok=True)
    
    # 1. Custom Application Form (Sarah Jenkins, $200,000)
    app_text = (
        "LOAN APPLICATION & UNDERWRITING INTAKE FORM\n"
        "===========================================\n"
        "Borrower Name: Sarah Jenkins\n"
        "Social Security Number: XXX-XX-4455\n"
        "Employment Status: Full-Time Salaried\n"
        "Employer Name: Apex Global Consulting\n"
        "Requested Loan Amount: $200,000.00 USD\n"
        "Loan Purpose: Business Expansion\n"
        "Proposed Term: 60 Months Fixed\n"
        "Submission Date: 2026-07-01\n"
    )
    with open(os.path.join(dest_dir, "custom_application_form_200000.txt"), "w", encoding="utf-8") as f:
        f.write(app_text)
        
    # 2. Custom Paystub (Sarah Jenkins, $12,000 monthly income)
    paystub_text = (
        "APEX GLOBAL CONSULTING - DETAILED PAY STUB\n"
        "===========================================\n"
        "Employee: Sarah Jenkins\n"
        "Pay Period: 2026-06-01 to 2026-06-30\n"
        "Hourly Rate: N/A\n"
        "Regular Hours worked: 160.00\n"
        "Gross Pay earnings: $12,000.00\n"
        "Federal Tax Withholding: $2,100.00\n"
        "FICA / State Tax: $950.00\n"
        "Net Pay Amount: $8,950.00\n"
        "YTD Gross earnings: $72,000.00\n"
    )
    with open(os.path.join(dest_dir, "custom_paystub_12000.txt"), "w", encoding="utf-8") as f:
        f.write(paystub_text)
        
    # 3. Custom Bank Statement (Sarah Jenkins, $3,000 monthly debt)
    bank_text = (
        "TRUST UNION BANK - DEPOSIT ACCOUNT STATEMENT\n"
        "===============================================\n"
        "Account Holder: Sarah Jenkins\n"
        "Statement Period: June 2026\n"
        "Beginning Balance: $32,150.00\n"
        "Ending Balance: $38,500.00\n"
        "----\n"
        "RECURRING MONTHLY DEBT SERVICE:\n"
        "Mortgage Payment: $2,100.00\n"
        "Auto Loan Payment: $600.00\n"
        "Credit Card Minimum Payment: $300.00\n"
        "Existing Monthly Debt: $3,000.00\n"
    )
    with open(os.path.join(dest_dir, "custom_bank_statement_3000.txt"), "w", encoding="utf-8") as f:
        f.write(bank_text)
        
    print(f"Successfully generated custom samples in '{dest_dir}' directory!")

if __name__ == "__main__":
    generate_custom_samples()
