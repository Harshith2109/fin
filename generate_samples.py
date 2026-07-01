import os
from PIL import Image, ImageDraw, ImageFont

def generate_text_samples(dest_dir):
    """
    Generates plain text mock documents containing standard loan metrics.
    """
    os.makedirs(dest_dir, exist_ok=True)
    
    # 1. Application Form Text
    app_text = (
        "LOAN APPLICATION & UNDERWRITING INTAKE FORM\n"
        "===========================================\n"
        "Borrower Name: Jane Doe\n"
        "Social Security Number: XXX-XX-6789\n"
        "Employment Status: Full-Time Salaried\n"
        "Employer Name: Acme Tech Solutions LLC\n"
        "Requested Loan Amount: $125,000.00 USD\n"
        "Loan Purpose: Debt Consolidation / Home Improvements\n"
        "Proposed Term: 36 Months Fixed\n"
        "Submission Date: 2026-06-30\n"
    )
    with open(os.path.join(dest_dir, "sample_application_form_125000.txt"), "w", encoding="utf-8") as f:
        f.write(app_text)
        
    # 2. Paystub Text
    paystub_text = (
        "ACME TECH SOLUTIONS LLC - DETAILED PAY STUB\n"
        "===========================================\n"
        "Employee: Jane Doe\n"
        "Pay Period: 2026-06-01 to 2026-06-30\n"
        "Hourly Rate: N/A (Salaried Exempt)\n"
        "Regular Hours worked: 160.00\n"
        "Gross Pay earnings: $8,500.00\n"
        "Federal Tax Withholding: $1,250.00\n"
        "FICA / State Tax: $650.00\n"
        "Net Pay Amount: $6,600.00\n"
        "YTD Gross earnings: $51,000.00\n"
    )
    with open(os.path.join(dest_dir, "sample_paystub_8500.txt"), "w", encoding="utf-8") as f:
        f.write(paystub_text)
        
    # 3. Bank Statement Text
    bank_text = (
        "FIRST NATIONAL BANK - MONTHLY FINANCIAL SUMMARY\n"
        "===============================================\n"
        "Account Holder: Jane Doe\n"
        "Statement Period: June 2026\n"
        "Beginning Balance: $14,250.45\n"
        "Total Deposits: $8,500.00\n"
        "Total Withdrawals: $7,120.00\n"
        "Ending Balance: $15,630.45\n"
        "----\n"
        "RECURRING MONTHLY DEBT SERVICE:\n"
        "Mortgage Payment: $1,200.00\n"
        "Auto Loan Payment: $350.00\n"
        "Credit Card Minimum Payment: $150.00\n"
        "Existing Monthly Debt: $1,700.00\n"
    )
    with open(os.path.join(dest_dir, "sample_bank_statement_1700.txt"), "w", encoding="utf-8") as f:
        f.write(bank_text)
        
    print(f"Generated text mock documents in {dest_dir}")

def generate_image_samples(dest_dir):
    """
    Generates PNG mock documents containing visible text layout for OCR testing.
    """
    os.makedirs(dest_dir, exist_ok=True)
    
    # We will generate three images with clear text
    image_specs = [
        (
            "sample_application_form_180000.png",
            [
                "UNIFIED LOAN INTAKE SHEET",
                "--------------------------------",
                "Borrower: John Smith",
                "Requested Loan Amount: $180,000",
                "Employment Info: Senior Engineer",
                "Loan Purpose: Home Equity Refinance"
            ]
        ),
        (
            "sample_paystub_9200.png",
            [
                "GLOBAL SERVICES INC. - STATEMENT OF EARNINGS",
                "--------------------------------------------",
                "Employee Name: John Smith",
                "Pay Date: 2026-06-15",
                "Earnings Class: Salaried",
                "Gross Pay: $9,200.00",
                "Federal Tax Deductions: $1,800.00",
                "Net Income Pay: $7,400.00"
            ]
        ),
        (
            "sample_bank_statement_2100.png",
            [
                "METROPOLIS UNION BANK - DEPOSIT ACCOUNT STATEMENT",
                "--------------------------------------------------",
                "Account Holder: John Smith",
                "Statement Month: June 2026",
                "Summary of Debts and Payments:",
                "Monthly Debt: $2,100.00",
                "Minimum Credit Card Debt: $250.00",
                "Auto Installment Debt: $450.00",
                "Mortgage Debt: $1,400.00"
            ]
        )
    ]
    
    for filename, lines in image_specs:
        # Create a blank white image
        img = Image.new("RGB", (650, 400), color=(255, 255, 255))
        draw = ImageDraw.Draw(img)
        
        # Load default font
        try:
            font = ImageFont.load_default()
        except Exception:
            font = None
            
        # Draw background grids/boxes to make it look like a document scan
        draw.rectangle([10, 10, 640, 390], outline=(200, 200, 200), width=2)
        draw.line([10, 60, 640, 60], fill=(180, 180, 180), width=1)
        
        # Draw text lines
        y_text = 30
        for line in lines:
            draw.text((30, y_text), line, fill=(20, 20, 20), font=font)
            y_text += 40
            
        img.save(os.path.join(dest_dir, filename))
        
    print(f"Generated image OCR mock documents in {dest_dir}")

def generate_all_samples(dest_dir="sample_docs"):
    generate_text_samples(dest_dir)
    generate_image_samples(dest_dir)

if __name__ == "__main__":
    import sys
    target = sys.argv[1] if len(sys.argv) > 1 else "sample_docs"
    generate_all_samples(target)
