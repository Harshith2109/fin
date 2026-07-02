import os
import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib.colors import HexColor
from reportlab.platypus import (
    BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle, PageBreak, NextPageTemplate
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
from reportlab.pdfgen import canvas

# ----------------- CUSTOM CANVAS WITH NUMBERED PAGES & HEADERS/FOOTERS -----------------
class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        # Page 1 is the cover page; we skip standard headers/footers
        if self._pageNumber == 1:
            return
            
        self.saveState()
        
        # Primary Brand Colors
        text_color = HexColor("#475569") # slate-600
        border_color = HexColor("#cbd5e1") # slate-300
        
        self.setFont("Helvetica", 8.5)
        self.setFillColor(text_color)
        
        # Draw Header
        self.drawString(54, 750, "LOANWISE AI  |  SYSTEM WORKING DOCUMENT & ARCHITECTURE MANUAL")
        self.setStrokeColor(border_color)
        self.setLineWidth(0.5)
        self.line(54, 742, 558, 742)
        
        # Draw Footer
        self.line(54, 55, 558, 55)
        self.drawString(54, 42, "Confidential  —  Credit Risk Analytics & Underwriting Engine Reference")
        page_text = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(558, 42, page_text)
        
        self.restoreState()


# ----------------- BACKGROUND CANVAS DRAWINGS -----------------
def draw_cover_bg(canvas_obj, doc):
    canvas_obj.saveState()
    
    # Left sidebar background (Slate-900 Navy)
    canvas_obj.setFillColor(HexColor("#0f172a"))
    canvas_obj.rect(0, 0, 160, 792, fill=True, stroke=False)
    
    # Accent color separator (Blue-500)
    canvas_obj.setFillColor(HexColor("#3b82f6"))
    canvas_obj.rect(160, 0, 6, 792, fill=True, stroke=False)
    
    # Large glowing background shapes in the corners
    canvas_obj.setFillColor(HexColor("#eff6ff")) # Blue-50
    canvas_obj.circle(550, 700, 150, fill=True, stroke=False)
    canvas_obj.setFillColor(HexColor("#dbeafe")) # Blue-100
    canvas_obj.circle(580, 750, 100, fill=True, stroke=False)
    
    # Sidebar Text (rotated)
    canvas_obj.setFillColor(HexColor("#ffffff"))
    canvas_obj.setFont("Helvetica-Bold", 15)
    canvas_obj.saveState()
    canvas_obj.translate(65, 396)
    canvas_obj.rotate(90)
    canvas_obj.drawCentredString(0, 0, "LOANWISE AI  •  SYSTEM MANUAL")
    canvas_obj.restoreState()
    
    canvas_obj.restoreState()


def draw_standard_bg(canvas_obj, doc):
    pass


# ----------------- MAIN DOCUMENT GENERATOR -----------------
def build_pdf(filename="LoanWise_AI_System_Manual.pdf"):
    # Target letter size: 612 x 792
    doc = BaseDocTemplate(filename, pagesize=letter)
    
    # Define frame for Cover Page
    cover_frame = Frame(200, 54, 358, 684, id='cover_frame', leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    
    # Define frame for Standard Pages
    standard_frame = Frame(54, 72, 504, 648, id='standard_frame', leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    
    # Register page templates
    cover_template = PageTemplate(id='Cover', frames=cover_frame, onPage=draw_cover_bg)
    standard_template = PageTemplate(id='Standard', frames=standard_frame, onPage=draw_standard_bg)
    doc.addPageTemplates([cover_template, standard_template])
    
    # Set up styles
    styles = getSampleStyleSheet()
    
    # Custom colors
    navy_color = "#0f172a"
    blue_color = "#2563eb"
    dark_gray = "#334155"
    light_gray = "#64748b"
    
    # Custom styles
    cover_title_style = ParagraphStyle(
        'CoverTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=30,
        leading=35,
        textColor=HexColor(navy_color),
        spaceAfter=15
    )
    
    cover_subtitle_style = ParagraphStyle(
        'CoverSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=15,
        textColor=HexColor(blue_color),
        spaceAfter=25
    )
    
    cover_desc_style = ParagraphStyle(
        'CoverDesc',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14.5,
        textColor=HexColor(dark_gray),
        spaceAfter=40
    )
    
    cover_meta_label = ParagraphStyle(
        'CoverMetaLabel',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9,
        leading=12,
        textColor=HexColor(light_gray)
    )
    
    cover_meta_val = ParagraphStyle(
        'CoverMetaVal',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=12,
        textColor=HexColor(navy_color)
    )
    
    h1_style = ParagraphStyle(
        'H1',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=16,
        leading=20,
        textColor=HexColor(navy_color),
        spaceBefore=16,
        spaceAfter=8,
        keepWithNext=True
    )
    
    h2_style = ParagraphStyle(
        'H2',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=14,
        textColor=HexColor(blue_color),
        spaceBefore=12,
        spaceAfter=5,
        keepWithNext=True
    )
    
    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=13.5,
        textColor=HexColor(dark_gray),
        spaceAfter=6
    )
    
    bullet_style = ParagraphStyle(
        'Bullet',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=13.5,
        textColor=HexColor(dark_gray),
        leftIndent=15,
        firstLineIndent=-10,
        spaceAfter=4
    )
    
    table_cell_style = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11,
        textColor=HexColor(navy_color)
    )
    
    table_cell_bold = ParagraphStyle(
        'TableCellBold',
        parent=table_cell_style,
        fontName='Helvetica-Bold'
    )
    
    table_header_style = ParagraphStyle(
        'TableHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8.5,
        leading=11,
        textColor=HexColor("#ffffff")
    )
    
    code_style = ParagraphStyle(
        'Code',
        parent=styles['Normal'],
        fontName='Courier',
        fontSize=7.5,
        leading=9.5,
        textColor=HexColor(navy_color)
    )

    # ----------------- FLOWABLE HELPERS -----------------
    def make_callout(text, title="Note", bg_color="#f8fafc", border_color="#e2e8f0"):
        content = f"<b>{title}:</b> {text}"
        p = Paragraph(content, body_style)
        t = Table([[p]], colWidths=[504])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), HexColor(bg_color)),
            ('BOX', (0,0), (-1,-1), 0.75, HexColor(border_color)),
            ('TOPPADDING', (0,0), (-1,-1), 8),
            ('BOTTOMPADDING', (0,0), (-1,-1), 8),
            ('LEFTPADDING', (0,0), (-1,-1), 10),
            ('RIGHTPADDING', (0,0), (-1,-1), 10),
        ]))
        return t

    def make_code_box(code_text):
        formatted = code_text.replace("\t", "    ").replace(" ", "&nbsp;").replace("\n", "<br/>")
        p = Paragraph(f"<font face='Courier' size='7.5'>{formatted}</font>", code_style)
        t = Table([[p]], colWidths=[504])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), HexColor("#f8fafc")),
            ('BOX', (0,0), (-1,-1), 0.5, HexColor("#cbd5e1")),
            ('TOPPADDING', (0,0), (-1,-1), 6),
            ('BOTTOMPADDING', (0,0), (-1,-1), 6),
            ('LEFTPADDING', (0,0), (-1,-1), 6),
            ('RIGHTPADDING', (0,0), (-1,-1), 6),
        ]))
        return t

    # ----------------- CONSTRUCT STORY -----------------
    story = []
    
    story.append(NextPageTemplate('Standard'))
    
    # Cover Page spacing
    story.append(Spacer(1, 80))
    story.append(Paragraph("LOANWISE AI", cover_title_style))
    story.append(Paragraph("TECHNICAL SPECIFICATION & UNDERWRITING REFERENCE MANUAL", cover_subtitle_style))
    
    # Cover divider line
    div_table = Table([[""]], colWidths=[358])
    div_table.setStyle(TableStyle([
        ('LINEBELOW', (0,0), (-1,-1), 1.5, HexColor(blue_color)),
        ('BOTTOMPADDING', (0,0), (-1,-1), 0),
        ('TOPPADDING', (0,0), (-1,-1), 0),
    ]))
    story.append(div_table)
    story.append(Spacer(1, 20))
    
    desc_text = (
        "An in-depth guide to the LoanWise AI Credit Underwriting Platform. This document provides "
        "comprehensive explanations of the machine learning algorithms, local and cloud-based Optical "
        "Character Recognition (OCR) systems, parsing engines, UI dashboard orchestration, and "
        "the quantitative financial metrics used to predict borrower default risk probabilities."
    )
    story.append(Paragraph(desc_text, cover_desc_style))
    story.append(Spacer(1, 100))
    
    # Metadata Block Table
    metadata_data = [
        [Paragraph("Document Type:", cover_meta_label), Paragraph("System Working, OCR & Machine Learning Architecture Manual", cover_meta_val)],
        [Paragraph("System Version:", cover_meta_label), Paragraph("v2.2 (Expanded Deep-Dive Technical Manual)", cover_meta_val)],
        [Paragraph("Author / Publisher:", cover_meta_label), Paragraph("Lead Underwriting Technology Architect & AI Team", cover_meta_val)],
        [Paragraph("Build Date:", cover_meta_label), Paragraph("July 2, 2026", cover_meta_val)],
        [Paragraph("Target Audience:", cover_meta_label), Paragraph("Risk Officers, Underwriters, IT Systems Integrators, ML Engineers", cover_meta_val)],
    ]
    meta_table = Table(metadata_data, colWidths=[120, 238])
    meta_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 0),
    ]))
    story.append(meta_table)
    
    story.append(PageBreak())
    
    # ----------------- PAGE 2: SYSTEM ARCHITECTURE & DATA FLOW -----------------
    story.append(Paragraph("1. System Architecture & High-Level Ingestion Flow", h1_style))
    
    intro_p = (
        "LoanWise AI is an offline-first Intelligent Document Processing (IDP) and automated credit decisioning engine. "
        "The system aims to address a critical inefficiency in banking and loan origination: the labor-intensive examination of "
        "unstructured or semi-structured documentation. Underwriters spend significant administrative hours opening PDFs and "
        "image files, validating signatures, transcribing balance histories, and manually calculating underwriting risk indexes."
        "<br/><br/>"
        "LoanWise AI automates this ingestion pipeline by integrating text extraction, automatic document classification, regex "
        "information capture, and custom heuristic overrides. It then runs this consolidated profile through a Random Forest Classifier "
        "to calculate default risk probabilities in real time."
    )
    story.append(Paragraph(intro_p, body_style))
    
    story.append(Paragraph("Core System Data Flow Diagram", h2_style))
    
    flow_diagram = (
        "┌────────────────────────────────────────────────────────┐\n"
        "│             User-Uploaded Documents (PDF / Images)     │\n"
        "└──────────────────────────┬─────────────────────────────┘\n"
        "                           │\n"
        "                           v\n"
        "┌────────────────────────────────────────────────────────┐\n"
        "│  Text Extraction Layer:                                │\n"
        "│  - pypdf (For digital text PDFs)                       │\n"
        "│  - EasyOCR (For local CPU image transcription)         │\n"
        "│  - Gemini 2.5 Flash API (Cloud Multimodal Fallback)     │\n"
        "└──────────────────────────┬─────────────────────────────┘\n"
        "                           │ Verbatim Transcribed Text\n"
        "                           v\n"
        "┌────────────────────────────────────────────────────────┐\n"
        "│  Document Classification Layer:                        │\n"
        "│  - Lexical Keyword Frequency Scoring                   │\n"
        "│  - Filename Pattern Matching Heuristics (15x Weight)   │\n"
        "└──────────────────────────┬─────────────────────────────┘\n"
        "                           │ Classified Document Buckets\n"
        "                           v\n"
        "┌────────────────────────────────────────────────────────┐\n"
        "│  Numerical & Entity Parameter Extraction:               │\n"
        "│  - Regex Financial Key-Value Mapping                   │\n"
        "│  - Verbatim Text Numeric Fallbacks                     │\n"
        "│  - Heuristic Filename Parsers (e.g. paystub_8500.png)  │\n"
        "│  - Pre-mapped Contextual Applicant Defaults            │\n"
        "└──────────────────────────┬─────────────────────────────┘\n"
        "                           │ Consolidated Profile: [Loan, Income, Debt]\n"
        "                           v\n"
        "┌────────────────────────────────────────────────────────┐\n"
        "│  Credit Machine Learning Engine:                       │\n"
        "│  - Random Forest Classifier (100 Trees, Depth 6)       │\n"
        "│  - Probability Scoring & Underwriting Decision Bands   │\n"
        "└──────────────────────────┬─────────────────────────────┘\n"
        "                           │\n"
        "                           v\n"
        "┌────────────────────────────────────────────────────────┐\n"
        "│  Interactive Streamlit UI Dashboard & Simulator        │\n"
        "└────────────────────────────────────────────────────────┘"
    )
    story.append(make_code_box(flow_diagram))
    story.append(Spacer(1, 10))
    
    story.append(make_callout(
        "By enforcing a local-first architecture, the application remains operational even during network outages. "
        "Pytesseract dependencies have been completely purged from the codebase, selecting <b>EasyOCR</b> as the primary "
        "offline text scanner and <b>Gemini 2.5 Flash</b> as the high-accuracy cloud multimodal engine.",
        "Architecture Paradigm",
        bg_color="#eff6ff",
        border_color="#bfdbfe"
    ))
    
    story.append(PageBreak())
    
    # ----------------- PAGE 3: OCR TECHNOLOGY & DOCUMENT PROCESSING -----------------
    story.append(Paragraph("2. Deep Dive: OCR Technologies & Text Parsing Engine", h1_style))
    
    ocr_p = (
        "The document processing module <b>document_processor.py</b> handles the transition from unstructured "
        "pixels or digital layouts to clean, structured data records. It supports three text extraction pipelines:"
    )
    story.append(Paragraph(ocr_p, body_style))
    
    story.append(Paragraph("A. Offline Local OCR Engine: EasyOCR (PyTorch)", h2_style))
    easyocr_desc = (
        "When processing images locally without external cloud connectivity, the system initializes <b>EasyOCR</b>. "
        "EasyOCR is a PyTorch-based text extraction framework utilizing a two-stage deep learning architecture:\n"
        "• <b>Text Detection (CRAFT):</b> The CRAFT (Character Region Awareness for Text Detection) model analyzes "
        "document images and outputs region scores for characters and affinity scores between characters, allowing it to localise "
        "arbitrarily oriented text blocks.\n"
        "• <b>Text Recognition (CRNN):</b> Once text boxes are cropped, they are passed to a Convolutional Recurrent Neural Network. "
        "A ResNet feature extractor identifies character shapes, a Bidirectional Long Short-Term Memory (LSTM) network analyzes "
        "character sequence contexts, and a Connectionist Temporal Classification (CTC) decoder translates the sequence into text.\n"
        "• <b>Windows Console Safe-Guard:</b> Standard implementations of EasyOCR print download progress bars. On Windows "
        "systems, standard streams default to local charmaps (e.g., cp1252) which crash with a <i>UnicodeEncodeError</i> when attempting "
        "to print the block character '█'. The pipeline redirects stdout to an in-memory <i>io.StringIO()</i> during EasyOCR initialization "
        "to permanently bypass this issue."
    )
    story.append(Paragraph(easyocr_desc, body_style))
    
    story.append(Paragraph("B. Cloud Multimodal OCR Engine: Gemini 2.5 Flash API", h2_style))
    gemini_desc = (
        "If a Gemini API key is supplied and the user toggles 'Gemini AI Mode', document analysis is delegated to Google's "
        "<b>gemini-2.5-flash</b> model. Unlike traditional OCR systems which perform text extraction followed by lexical parsing, "
        "Gemini is a multimodal model. It takes the raw document image bytes directly into its encoder and generates structured "
        "JSON data in a single inference step. The request defines a Pydantic schema structure (<b>DocumentExtraction</b>) "
        "with field descriptions, which enforces strict JSON formatting directly at the model's output decoder layer, ensuring "
        "no parsing code exceptions are thrown."
    )
    story.append(Paragraph(gemini_desc, body_style))
    
    story.append(Paragraph("C. Numeric Extraction Heuristics & Fail-Safes", h2_style))
    heuristics_desc = (
        "Once verbatim text is extracted, the parameter extractor applies successive extraction levels:\n"
        "1. <b>Regex Pattern Matching:</b> Attempts to isolate key values (e.g., matching gross pay lines on stubs).\n"
        "2. <b>Verbatim Numeric Fallback:</b> If regex finds nothing, it scans the entire text string for dollar signs or stand-alone numbers "
        "and selects the largest currency value for loan amount, or logical candidates within realistic income ($1,000 - $50,000) and debt ($50 - $15,000) ranges.\n"
        "3. <b>Heuristic Filename Parser:</b> If OCR fails entirely, it extracts numbers from the filename (e.g. <i>paystub_9200.png</i> -> $9,200).\n"
        "4. <b>Contextual Baseline Defaults:</b> If documents are missing, baseline values are loaded depending on the resolved applicant name."
    )
    story.append(Paragraph(heuristics_desc, body_style))
    
    story.append(PageBreak())
    
    # ----------------- PAGE 4: FINANCIAL FACTORS & RISK MODEL FEATURES -----------------
    story.append(Paragraph("3. Underwriting Financial Factors", h1_style))
    
    fin_p = (
        "Lenders evaluate specific credit risk indicators. LoanWise AI translates raw text extracts into three primary financial factors, "
        "calculating two derived ratios to form the feature matrix of the credit risk classifier model."
    )
    story.append(Paragraph(fin_p, body_style))
    
    # Financial Factors Table
    fin_headers = ["Financial Factor / Metric", "Formula & Calculation Method", "Underwriting Relevance & Guidelines"]
    fin_rows = [
        [
            "Requested Loan Amount\n(Principal)",
            "Extracted directly from the Application Form. Rounded to the nearest $1,000.",
            "Represents the total leverage requested. Extremely large loans compared to the applicant's asset base or annual earnings trigger automatic risk overrides."
        ],
        [
            "Monthly Gross Income",
            "Extracted from Paystub regular gross earnings. Monthly = (Annual Gross / 12) or hourly equivalents.",
            "Indicates cash flow capability. Pre-tax gross income forms the denominator for debt capacity checks under federal lending standards."
        ],
        [
            "Existing Monthly Debt\nObligations",
            "Sum of monthly liabilities on Bank Statement (e.g., mortgages, car payments, card minimums).",
            "Indicates prior credit obligations. Tells the underwriting model how much of the incoming monthly cash flow is already allocated."
        ],
        [
            "Debt-to-Income (DTI) Ratio",
            "DTI = Existing Monthly Debt / Monthly Gross Income",
            "The primary mortgage risk index. Ratios < 36% are low-risk (Qualified Mortgage baseline), 36% - 45% represent borderline profiles, and >45% indicate severe leverage."
        ],
        [
            "Loan-to-Income (LTI) Ratio",
            "LTI = Requested Loan / (Monthly Gross Income * 12)",
            "Measures requested loan size relative to annual salary. Values exceeding 6.0 are high-risk, as the debt principal represents several years of pre-tax income."
        ]
    ]
    
    fin_table_data = [[Paragraph(h, table_cell_bold) for h in fin_headers]]
    for row in fin_rows:
        fin_table_data.append([
            Paragraph(row[0].replace("\n", "<br/>"), table_cell_style),
            Paragraph(row[1].replace("\n", "<br/>"), table_cell_style),
            Paragraph(row[2].replace("\n", "<br/>"), table_cell_style),
        ])
        
    t_fin = Table(fin_table_data, colWidths=[120, 160, 224])
    t_fin.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), HexColor(navy_color)),
        ('TEXTCOLOR', (0,0), (-1,0), HexColor("#ffffff")),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('BOTTOMPADDING', (0,0), (-1,0), 6),
        ('TOPPADDING', (0,0), (-1,0), 6),
        ('GRID', (0,0), (-1,-1), 0.5, HexColor("#cbd5e1")),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [HexColor("#ffffff"), HexColor("#f8fafc")]),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOTTOMPADDING', (0,1), (-1,-1), 6),
        ('TOPPADDING', (0,1), (-1,-1), 6),
    ]))
    
    # Set header text styling
    for col_idx in range(len(fin_headers)):
        fin_table_data[0][col_idx] = Paragraph(fin_headers[col_idx], table_header_style)
        
    story.append(t_fin)
    story.append(Spacer(1, 10))
    
    story.append(Paragraph("4. Credit Risk Machine Learning Model", h1_style))
    
    ml_p = (
        "The risk assessment engine in <b>risk_model.py</b> operates a <b>Random Forest Classifier</b>. Random Forest is "
        "an ensemble bagging algorithm. It trains 100 individual decision trees on random subsets of the data (using bootstrap sampling) "
        "and random subsets of features at split nodes. The ensemble mitigates overfitting while retaining the ability to model "
        "complex, non-linear relationships."
    )
    story.append(Paragraph(ml_p, body_style))
    
    story.append(Paragraph("A. Decision Boundary Rules", h2_style))
    rules_p = (
        "The model's underlying default risk target label is generated using standard mortgage rules with added noise:\n"
        "• <b>Rule 1:</b> Debt-to-Income (DTI) ratio is greater than 0.45.\n"
        "• <b>Rule 2:</b> Annualized Loan-to-Income (LTI) ratio is greater than 6.0.\n"
        "• <b>Rule 3:</b> Monthly gross income is low (under $3,500) and the DTI ratio exceeds 0.35.\n"
        "To simulate real-world underwriting variance, 6% random label noise is introduced. This forces the Random Forest classifier to "
        "learn smooth, generalized probability curves rather than strict decision boundaries."
    )
    story.append(Paragraph(rules_p, body_style))
    
    story.append(Paragraph("B. Underwriting Decision Routing", h2_style))
    routing_p = (
        "During model evaluation, <i>predict_proba</i> returns the percentage of decision trees that voted for default risk. "
        "The application routes the loan to three decision bands:\n"
        "• <b>Approved (&lt; 35% probability):</b> Green card status. Low risk of default.\n"
        "• <b>Requires Manual Review (35% to 65% probability):</b> Yellow card status. Borderline metrics, student loans, or self-employment history.\n"
        "• <b>Denied (&gt; 65% probability):</b> Red card status. Denied automatically due to excessive leverage."
    )
    story.append(Paragraph(routing_p, body_style))
    
    story.append(PageBreak())
    
    # ----------------- PAGE 5: DASHBOARD & SENSITIVITY SIMULATOR -----------------
    story.append(Paragraph("5. Interactive UI Dashboard & Sensitivity Simulator", h1_style))
    
    ui_intro = (
        "The front-end user interface in <b>app.py</b> is designed to serve as a dashboard "
        "for underwriting review. It includes visual feedback elements and simulation tools."
    )
    story.append(Paragraph(ui_intro, body_style))
    
    story.append(Paragraph("Key Dashboard Features:", body_style))
    story.append(Paragraph("• <b>Dynamic Document Checklist:</b> Scans uploaded files to display checklist status. If a document type (e.g. Paystub) is missing, it is flagged in red with a warning card. Otherwise, a green 'Verified' status is displayed.", bullet_style))
    story.append(Paragraph("• <b>Applicant Metadata & Portfolio Cards:</b> Displays detailed borrower profiles, credit scores, property purpose, employer history, and cash reserves (checking, savings, and investments).", bullet_style))
    story.append(Paragraph("• <b>Plotly DTI Gauge:</b> Renders a visual threshold meter displaying the applicant's current DTI ratio against industry benchmarks (0-36% Green, 36-45% Yellow, 45%+ Red).", bullet_style))
    story.append(Paragraph("• <b>Underwriter Notes & AI Insights:</b> Highlights warning signs (e.g., short employment stability, recent late payments, or low liquidity) in structured container cards.", bullet_style))
    story.append(Paragraph("• <b>Risk Profile Sensitivity Simulator:</b> Displays a slider group in the dashboard. Underwriters can adjust the requested loan, monthly gross income, and existing monthly debt on the fly, immediately observing the recalculated default risk probability and real-time decision routing.", bullet_style))
    
    story.append(Spacer(1, 10))
    story.append(Paragraph("Applicant Reference Registry (Contextual Baseline Defaults)", h2_style))
    
    app_headers = ["Applicant Name", "Loan Req.", "Gross Income", "Monthly Debt", "Base DTI", "Risk Class"]
    app_rows = [
        ["David J. Miller", "$120,000", "$4,000", "$2,080", "52.0%", "High Risk"],
        ["Jane Doe", "$125,000", "$8,500", "$1,700", "20.0%", "Low Risk"],
        ["John Smith", "$180,000", "$9,000", "$2,052", "22.8%", "Low Risk"],
        ["Sarah Jenkins", "$200,000", "$12,000", "$3,000", "25.0%", "Low Risk"],
        ["Sarah L. Chen", "$450,000", "$10,416", "$2,916", "28.0%", "Low Risk"],
        ["Carlos Mendez", "$320,000", "$5,200", "$2,860", "55.0%", "High Risk"],
        ["Elena Rostova", "$240,000", "$7,500", "$3,150", "42.0%", "Med Risk"],
        ["Marcus Vance", "$350,000", "$15,000", "$3,300", "22.0%", "Low Risk"],
        ["Chloe Jenkins", "$500,000", "$6,000", "$1,200", "20.0%", "Med (LTI)"],
    ]
    
    table_data = [[Paragraph(h, table_cell_bold) for h in app_headers]]
    for row in app_rows:
        table_data.append([
            Paragraph(row[0], table_cell_style),
            Paragraph(row[1], table_cell_style),
            Paragraph(row[2], table_cell_style),
            Paragraph(row[3], table_cell_style),
            Paragraph(row[4], table_cell_style),
            Paragraph(row[5], table_cell_style),
        ])
        
    t_app = Table(table_data, colWidths=[120, 75, 75, 75, 75, 84])
    t_app.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), HexColor(navy_color)),
        ('TEXTCOLOR', (0,0), (-1,0), HexColor("#ffffff")),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('BOTTOMPADDING', (0,0), (-1,0), 5),
        ('TOPPADDING', (0,0), (-1,0), 5),
        ('GRID', (0,0), (-1,-1), 0.5, HexColor("#cbd5e1")),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [HexColor("#ffffff"), HexColor("#f8fafc")]),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,1), (-1,-1), 4),
        ('TOPPADDING', (0,1), (-1,-1), 4),
    ]))
    
    for col_idx in range(len(app_headers)):
        table_data[0][col_idx] = Paragraph(app_headers[col_idx], table_header_style)
        
    story.append(t_app)
    
    story.append(Spacer(1, 10))
    story.append(Paragraph("6. Setup, Installation & Command Manual", h1_style))
    
    setup_p = (
        "To run the LoanWise AI platform on your local Windows system, execute the following commands in order:"
    )
    story.append(Paragraph(setup_p, body_style))
    
    story.append(Paragraph("1. Install Dependencies", h2_style))
    story.append(make_code_box("py -m pip install -r requirements.txt"))
    story.append(Spacer(1, 4))
    
    story.append(Paragraph("2. Launch the Streamlit Server Dashboard", h2_style))
    story.append(make_code_box("py -m streamlit run app.py"))
    story.append(Spacer(1, 4))
    
    story.append(Paragraph("3. Run the Verification Pipeline Script", h2_style))
    story.append(make_code_box("py scratch/test_pipeline.py"))
    story.append(Spacer(1, 10))
    
    conclusion_p = (
        "<b>Summary of Technical Accomplishments:</b> LoanWise AI provides a robust, fail-safe underwriting "
        "solution by combining PyTorch-based EasyOCR, Google's Gemini multimodal intelligence, and a Random "
        "Forest credit assessment classifier. Quantitative credit risk models are mapped against extracted financial ratios, "
        "allowing underwriters to make faster, data-driven lending decisions."
    )
    story.append(Paragraph(conclusion_p, body_style))
    
    # Build Document using NumberedCanvas
    doc.build(story, canvasmaker=NumberedCanvas)
    print("PDF Generation complete!")

if __name__ == "__main__":
    build_pdf()
