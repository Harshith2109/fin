# 🛡️ Intelligent Loan Application Risk Analyzer

An end-to-end Document AI and Credit Risk Analytics platform that accepts user-uploaded documents (Application Forms, Paystubs, Bank Statements), classifies them, extracts critical financial figures via regex/OCR, consolidates the metrics, and makes an underwriting default risk prediction using a Random Forest machine learning classifier.

---

## 🏗️ System Architecture

The application contains three core layers integrated into a single Streamlit orchestration engine:

```
┌────────────────────────────────────────────────────────┐
│                      Streamlit UI                      │
│   (Upload Sidebar, Risk Dashboard, Real-Time Slider)   │
└──────────────────────────┬─────────────────────────────┘
                           │ Uploads
                           ▼
┌────────────────────────────────────────────────────────┐
│                   Document Processor                   │
│   (pypdf / pytesseract / Keyword Classifier / Regex)  │
└──────────────────────────┬─────────────────────────────┘
                           │ Consolidated Financials
                           ▼
┌────────────────────────────────────────────────────────┐
│                 Risk Machine Learning                  │
│     (Random Forest Classifier / DTI Underwriting)      │
└────────────────────────────────────────────────────────┘
```

1. **Document Pipeline**: 
   - Accepts multiple file uploads (`.png`, `.jpg`, `.jpeg`, `.pdf`, `.txt`).
   - Classifies uploads into one of three buckets: `application_form`, `paystub`, or `bank_statement` based on text keyword search scores.
   - Extracts numbers associated with dollar values (e.g. Requested Loan, Gross Income, Monthly Debt).
   - If Tesseract is not installed on the system, the parser initiates a **graceful heuristic fallback** to extract figures from filenames (e.g., `paystub_8500.png` -> `$8,500`) to guarantee the system never crashes.
   - If a document is completely missing, **safe conservative default baseline configurations** are mapped.

2. **Machine Learning Classifier**:
   - Synthesizes a historical dataset of 1,200 applications with features: `requested_loan_amount`, `monthly_gross_income`, `existing_monthly_debt`, and derived `dti` (Debt-to-Income) ratio.
   - Fits a `RandomForestClassifier` (achieving ~94% accuracy) to identify high default-risk applicants.
   - Categorizes risk score probabilities into three actionable bands:
     - **Low Risk (Green)**: Approved automatically.
     - **Medium Risk (Yellow)**: Requires Manual Underwriting Review.
     - **High Risk (Red)**: Denied automatically.

3. **Streamlit UI Dashboard**:
   - Injects custom CSS styling (Outfit font family, glassmorphism cards, glowing border highlights).
   - visualizes DTI thresholds using interactive Plotly gauge indicators.
   - Includes a **Risk Profile Sensitivity Simulator** allowing underwriters to manually override numbers and observe model probability changes in real-time.

---

## 📁 File Structure

- **`requirements.txt`**: Declares package versions for pandas, scikit-learn, pillow, pytesseract, pypdf, streamlit, and plotly.
- **`app.py`**: Web app UI, file uploaders, dashboard rendering, simulator cards, and metric plots.
- **`document_processor.py`**: Extraction, classification scoring, regex value isolating, and aggregate default configurations.
- **`risk_model.py`**: Mock dataset trainer, model fitting metrics reporting, and prediction probability bands.
- **`generate_samples.py`**: Programmatic helper to write test text and PNG images into the workspace directory.

---

## 🛠️ Installation & Setup

Ensure you have Python/Py launcher installed on your Windows system.

### 1. Clone & Navigate to Workspace
```powershell
cd "c:\RV\2-SEM\FIN\project"
```

### 2. Install Python Dependencies
```powershell
py -m pip install -r requirements.txt
```

*(Optional)* To test local image OCR processing, install [Tesseract OCR Engine](https://github.com/UB-Mannheim/tesseract/wiki) and append it to your system PATH environment variable. If Tesseract is absent, the system will log a warning and fall back to filename-based heuristics.

---

## 🚀 Running the Platform

### 1. Spin up the Streamlit Server
Launch the application locally:
```powershell
py -m streamlit run app.py
```
Open **[http://localhost:8501](http://localhost:8501)** in your web browser.

### 2. Generate Sample Underwriting Documents
To test the pipeline immediately:
- In the sidebar, click the **✨ Generate Sample Documents** button.
- This creates a directory named `sample_docs/` in the workspace containing:
  - `sample_application_form_125000.txt` (Text format)
  - `sample_application_form_180000.png` (Image format)
  - `sample_paystub_8500.txt`
  - `sample_paystub_9200.png`
  - `sample_bank_statement_1700.txt`
  - `sample_bank_statement_2100.png`
- Drag and drop these files in the sidebar upload zone to see the extraction and machine learning predictions run end-to-end.
