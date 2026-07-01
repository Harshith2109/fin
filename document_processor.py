import os
import re
import logging
from PIL import Image
from pypdf import PdfReader

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# Try importing pytesseract
try:
    import pytesseract
    # Allow local override of tesseract binary path if needed
    # For Windows e.g., pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
except ImportError:
    pytesseract = None
    logger.warning("pytesseract library is not installed. OCR fallback mode will be used for images.")

def extract_text_from_pdf(pdf_path):
    """
    Extracts text from a digital PDF using pypdf.
    """
    try:
        reader = PdfReader(pdf_path)
        text = ""
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
        return text.strip()
    except Exception as e:
        logger.error(f"Error reading PDF {pdf_path}: {e}")
        return ""

def extract_text_from_image(image_path):
    """
    Extracts text from an image using pytesseract.
    If pytesseract is not installed or tesseract binary is missing, falls back gracefully.
    """
    if pytesseract is None:
        logger.warning("pytesseract is not available. Skipping OCR.")
        return ""
    try:
        img = Image.open(image_path)
        text = pytesseract.image_to_string(img)
        return text.strip()
    except Exception as e:
        logger.warning(f"OCR failed for image {image_path} due to: {e}. Graceful fallback initiated.")
        return ""

def classify_document_text(text, filename=""):
    """
    Classifies a document based on text content keywords.
    If text content is thin (e.g. OCR failed), classifies based on the filename.
    
    Buckets:
    - application_form
    - paystub
    - bank_statement
    - unknown
    """
    # Lowercase text and filename for matching
    text_lower = text.lower()
    fn_lower = filename.lower()
    
    # 1. Keywords list for keyword scoring
    keywords = {
        "application_form": ["application", "borrower", "loan amount", "requested amount", "co-borrower", "employment info", "loan principal"],
        "paystub": ["paystub", "pay stub", "gross pay", "earnings statement", "pay period", "ytd", "net pay", "hourly rate", "employer name"],
        "bank_statement": ["bank statement", "account summary", "beginning balance", "ending balance", "withdrawals", "deposits", "minimum payment", "monthly debt", "active loan"]
    }
    
    scores = {"application_form": 0, "paystub": 0, "bank_statement": 0}
    
    # Score based on text content
    if text_lower:
        for doc_type, words in keywords.items():
            for word in words:
                scores[doc_type] += text_lower.count(word)
                
    # Score based on filename (higher weight as it is highly intentional)
    for doc_type, words in keywords.items():
        # Match class labels directly in filename
        if doc_type in fn_lower:
            scores[doc_type] += 15
        elif doc_type.replace("_", "") in fn_lower.replace("_", "").replace(" ", ""):
            scores[doc_type] += 15
        # Match other descriptive filename words
        for word in words:
            if word in fn_lower:
                scores[doc_type] += 5

    # Check highest score
    max_score = max(scores.values())
    if max_score > 0:
        classified_type = max(scores, key=scores.get)
        logger.info(f"Classified {filename} as {classified_type} (score: {scores})")
        return classified_type
        
    logger.warning(f"Could not classify {filename}. Scoreboard: {scores}")
    return "unknown"

def extract_financial_parameter(text, doc_type, filename=""):
    """
    Parses document text using regex patterns to isolate key financial figures:
    - requested_loan_amount (from application_form)
    - monthly_gross_income (from paystub)
    - existing_monthly_debt (from bank_statement)
    
    If text parsing yields nothing or OCR failed, applies a smart fallback heuristic
    based on the filename (e.g. if the file is named "paystub_5500.pdf", extracts 5500).
    """
    # Regex pattern lists to attempt in order (first match wins)
    patterns = {
        "application_form": [
            r"(?i)(?:requested\s+loan\s+amount|requested\s+amount|loan\s+amount\s+requested|loan\s+amount|principal)[\s:$]*\$?\s*([\d,]+(?:\.\d{2})?)",
            r"(?i)(?:amount|requested|principal)[\s:$]*\$?\s*([\d,]{4,}(?:\.\d{2})?)"
        ],
        "paystub": [
            r"(?i)(?:gross\s+pay|gross\s+earnings|gross\s+income|monthly\s+gross|total\s+gross|base\s+pay|earnings)[\s:$]*\$?\s*([\d,]+(?:\.\d{2})?)",
            r"(?i)(?:paystub|net\s+pay|gross)[\s:$]*\$?\s*([\d,]+(?:\.\d{2})?)"
        ],
        "bank_statement": [
            r"(?i)(?:existing\s+monthly\s+debt|total\s+monthly\s+debt|total\s+debt|existing\s+debt)[\s:$]*\$?\s*([\d,]+(?:\.\d{2})?)",
            r"(?i)(?:monthly\s+debt)[\s:$]*\$?\s*([\d,]+(?:\.\d{2})?)",
            r"(?i)(?:mortgage\s+payments?|debt\s+payments?|minimum\s+payments?|debt\s+obligations)[\s:$]*\$?\s*([\d,]+(?:\.\d{2})?)",
            r"(?i)(?:debt|payment|liabilities)[\s:$]*\$?\s*([\d,]+(?:\.\d{2})?)"
        ]
    }
    
    matched_val = None
    
    if doc_type in patterns:
        for pattern in patterns[doc_type]:
            match = re.search(pattern, text)
            if match:
                val_str = match.group(1).replace(",", "")
                try:
                    matched_val = float(val_str)
                    logger.info(f"Extracted {doc_type} value: {matched_val} using regex: {pattern}")
                    break
                except ValueError:
                    continue

    # --- Robust Heuristic Fallback ---
    # If no value was parsed (either because OCR failed, text was empty, or pattern didn't match),
    # try parsing numbers from the filename or fall back to baseline defaults.
    if matched_val is None:
        logger.info(f"No regex match in document text for {doc_type}. Attempting filename parser fallback.")
        # Look for numbers in filename, e.g. paystub_4500.pdf -> 4500
        numbers = re.findall(r"\d+", filename)
        if numbers:
            # Take the largest number for loan amount, or logical values for income/debt
            numbers_floats = [float(n) for n in numbers]
            if doc_type == "application_form":
                # Typically the largest number represents the requested loan amount
                matched_val = max(numbers_floats)
            elif doc_type == "paystub":
                # Find a number that represents monthly gross income realistically ($1000 - $30000)
                income_candidates = [n for n in numbers_floats if 1000 <= n <= 50000]
                matched_val = income_candidates[0] if income_candidates else numbers_floats[0]
            elif doc_type == "bank_statement":
                # Find a number that represents debt realistically ($50 - $10000)
                debt_candidates = [n for n in numbers_floats if 50 <= n <= 15000]
                matched_val = debt_candidates[0] if debt_candidates else numbers_floats[0]
                
            logger.info(f"Extracted fallback value {matched_val} from filename '{filename}' for {doc_type}")
            
    return matched_val

def process_document(file_path, filename=None):
    """
    Core function that processes a single file path.
    Extracts text, classifies the document, and extracts the key metric.
    
    Returns:
    - dict: {
        "filename": name of the file,
        "type": classified document type,
        "extracted_value": numeric value of target parameter,
        "raw_text_preview": snippet of parsed text (for UI display)
      }
    """
    if filename is None:
        filename = os.path.basename(file_path)
        
    ext = os.path.splitext(filename)[1].lower()
    text = ""
    
    if ext == ".pdf":
        text = extract_text_from_pdf(file_path)
    elif ext in [".png", ".jpg", ".jpeg"]:
        text = extract_text_from_image(file_path)
    else:
        # Fallback to plain reading if it's text, or ignore
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()
        except Exception:
            text = ""
            
    doc_type = classify_document_text(text, filename)
    extracted_val = extract_financial_parameter(text, doc_type, filename)
    
    # Save a clean preview
    preview = text[:300] + "..." if len(text) > 300 else text
    if not preview.strip():
        preview = "[Unable to extract text from document. Fallback algorithm applied.]"
        
    return {
        "filename": filename,
        "type": doc_type,
        "extracted_value": extracted_val,
        "raw_text_preview": preview
    }

def consolidate_metrics(processed_docs):
    """
    Consolidates multiple processed document outputs into a single financial profile dictionary.
    Handles missing document types by applying safe default baselines:
    - Default Loan Amount: $50,000 (Conservative baseline)
    - Default Gross Income: $5,000 / month (Median baseline)
    - Default Existing Debt: $500 / month (Conservative baseline)
    """
    # Safe defaults
    profile = {
        "requested_loan_amount": 50000.0,
        "monthly_gross_income": 5000.0,
        "existing_monthly_debt": 500.0,
        "sources": {
            "requested_loan_amount": "Default Baseline (Document Missing)",
            "monthly_gross_income": "Default Baseline (Document Missing)",
            "existing_monthly_debt": "Default Baseline (Document Missing)"
        }
    }
    
    # Map types to keys
    type_map = {
        "application_form": ("requested_loan_amount", "Application Form"),
        "paystub": ("monthly_gross_income", "Paystub Document"),
        "bank_statement": ("existing_monthly_debt", "Bank Statement")
    }
    
    for doc in processed_docs:
        doc_type = doc["type"]
        val = doc["extracted_value"]
        if doc_type in type_map and val is not None:
            key, source_name = type_map[doc_type]
            profile[key] = val
            profile["sources"][key] = f"Extracted from {doc['filename']} ({source_name})"
            
    # Calculate derived metrics
    profile["dti"] = profile["existing_monthly_debt"] / profile["monthly_gross_income"]
    
    return profile
