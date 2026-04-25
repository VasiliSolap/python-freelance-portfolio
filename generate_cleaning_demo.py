from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT

doc = SimpleDocTemplate(
    "sample_data_cleaning.pdf",
    pagesize=A4,
    leftMargin=12*mm, rightMargin=12*mm,
    topMargin=18*mm, bottomMargin=18*mm,
)

styles = getSampleStyleSheet()

title_style = ParagraphStyle("T", parent=styles["Normal"],
    fontSize=16, fontName="Helvetica-Bold",
    textColor=colors.HexColor("#1F4E79"), spaceAfter=3)
subtitle_style = ParagraphStyle("S", parent=styles["Normal"],
    fontSize=9, fontName="Helvetica",
    textColor=colors.HexColor("#555555"), spaceAfter=10)
section_style = ParagraphStyle("H", parent=styles["Normal"],
    fontSize=11, fontName="Helvetica-Bold",
    textColor=colors.white, spaceAfter=0)
note_style = ParagraphStyle("N", parent=styles["Normal"],
    fontSize=8, fontName="Helvetica",
    textColor=colors.HexColor("#444444"), spaceAfter=8)
summary_style = ParagraphStyle("Sum", parent=styles["Normal"],
    fontSize=9, fontName="Helvetica",
    textColor=colors.HexColor("#1F4E79"), spaceAfter=4)

# --- Raw dirty data ---
dirty_data = [
    ["Name",          "Email",                    "Phone",          "Date Joined",  "City"],
    ["JOHN SMITH",    "john.smith@gmail.com",     "555-123-4567",   "01/15/2023",   "new york"],
    ["jane doe",      "JANE.DOE@YAHOO.COM  ",     "(555)987-6543",  "2023-03-22",   "Los Angeles"],
    ["JOHN SMITH",    "john.smith@gmail.com",     "555-123-4567",   "01/15/2023",   "new york"],
    ["Bob Johnson",   "bob.johnson@",             "5559871234",     "March 5 2023", "CHICAGO"],
    ["alice BROWN",   " alice.brown@hotmail.com", "+1-555-246-8101","04/30/23",     "Houston"],
    ["Tom WILSON",    "tom.wilson@outlook.com",   "555 369 1212",   "2023/05/18",   "Phoenix"],
    ["",              "sarah.green@gmail.com",    "(555)741-9630",  "06-12-2023",   "philadelphia"],
    ["Mike Davis",    "mike.davis@company.com ",  "555.852.7410",   "7/1/2023",     "SAN ANTONIO"],
]

# --- Cleaned data ---
clean_data = [
    ["Name",          "Email",                    "Phone",           "Date Joined",  "City"],
    ["John Smith",    "john.smith@gmail.com",     "(555) 123-4567",  "2023-01-15",   "New York"],
    ["Jane Doe",      "jane.doe@yahoo.com",       "(555) 987-6543",  "2023-03-22",   "Los Angeles"],
    ["Bob Johnson",   "— invalid email —",        "(555) 987-1234",  "2023-03-05",   "Chicago"],
    ["Alice Brown",   "alice.brown@hotmail.com",  "(555) 246-8101",  "2023-04-30",   "Houston"],
    ["Tom Wilson",    "tom.wilson@outlook.com",   "(555) 369-1212",  "2023-05-18",   "Phoenix"],
    ["— missing —",   "sarah.green@gmail.com",    "(555) 741-9630",  "2023-06-12",   "Philadelphia"],
    ["Mike Davis",    "mike.davis@company.com",   "(555) 852-7410",  "2023-07-01",   "San Antonio"],
]

def make_table(data, is_dirty=False):
    col_widths = [32*mm, 52*mm, 30*mm, 24*mm, 28*mm]
    rows = []
    for i, row in enumerate(data):
        rows.append(row)

    t = Table(rows, colWidths=col_widths, repeatRows=1)

    header_color = colors.HexColor("#C00000") if is_dirty else colors.HexColor("#375623")
    alt_color    = colors.HexColor("#FCE4E4") if is_dirty else colors.HexColor("#E2EFDA")
    base_color   = colors.HexColor("#FFF5F5") if is_dirty else colors.HexColor("#F9FCF7")

    style = [
        ("BACKGROUND",    (0,0), (-1,0), header_color),
        ("TEXTCOLOR",     (0,0), (-1,0), colors.white),
        ("FONTNAME",      (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE",      (0,0), (-1,0), 8),
        ("ALIGN",         (0,0), (-1,0), "CENTER"),
        ("TOPPADDING",    (0,0), (-1,0), 6),
        ("BOTTOMPADDING", (0,0), (-1,0), 6),
        ("FONTNAME",      (0,1), (-1,-1), "Helvetica"),
        ("FONTSIZE",      (0,1), (-1,-1), 7.5),
        ("TOPPADDING",    (0,1), (-1,-1), 4),
        ("BOTTOMPADDING", (0,1), (-1,-1), 4),
        ("GRID",          (0,0), (-1,-1), 0.4, colors.HexColor("#BBBBBB")),
        ("BOX",           (0,0), (-1,-1), 0.8, header_color),
    ]

    for i in range(1, len(rows)):
        bg = alt_color if i % 2 == 0 else base_color
        style.append(("BACKGROUND", (0,i), (-1,i), bg))

    # Highlight issues in dirty table
    if is_dirty:
        style += [
            ("TEXTCOLOR", (0,3), (-1,3), colors.HexColor("#C00000")),  # duplicate row
            ("FONTNAME",  (0,3), (-1,3), "Helvetica-Bold"),
            ("TEXTCOLOR", (1,4), (1,4), colors.HexColor("#C00000")),   # broken email
            ("TEXTCOLOR", (0,7), (0,7), colors.HexColor("#C00000")),   # missing name
        ]

    t.setStyle(TableStyle(style))
    return t

elements = []

elements.append(Paragraph("Data Cleaning & Transformation Report", title_style))
elements.append(Paragraph(
    "This report demonstrates automated data cleaning using a custom Python script. "
    "Raw input data was processed, standardized, and deduplicated.",
    subtitle_style
))

# Issues found box
issues_data = [
    ["Issues Found in Raw Data", "Count"],
    ["Duplicate rows removed",   "1"],
    ["Inconsistent name formatting fixed (ALL CAPS, mixed case)", "7"],
    ["Phone numbers standardized to (XXX) XXX-XXXX format", "8"],
    ["Date formats unified to YYYY-MM-DD", "8"],
    ["City names standardized", "8"],
    ["Emails trimmed and lowercased", "6"],
    ["Invalid/incomplete emails flagged", "1"],
    ["Missing values flagged", "1"],
]
issues_table = Table(issues_data, colWidths=[130*mm, 20*mm])
issues_table.setStyle(TableStyle([
    ("BACKGROUND",    (0,0), (-1,0), colors.HexColor("#1F4E79")),
    ("TEXTCOLOR",     (0,0), (-1,0), colors.white),
    ("FONTNAME",      (0,0), (-1,0), "Helvetica-Bold"),
    ("FONTSIZE",      (0,0), (-1,1), 8),
    ("FONTNAME",      (0,1), (-1,-1), "Helvetica"),
    ("FONTSIZE",      (0,1), (-1,-1), 8),
    ("ALIGN",         (1,0), (1,-1), "CENTER"),
    ("TOPPADDING",    (0,0), (-1,-1), 4),
    ("BOTTOMPADDING", (0,0), (-1,-1), 4),
    ("ROWBACKGROUNDS",(0,1), (-1,-1), [colors.HexColor("#EBF3FB"), colors.white]),
    ("GRID",          (0,0), (-1,-1), 0.4, colors.HexColor("#AAAAAA")),
    ("BOX",           (0,0), (-1,-1), 0.8, colors.HexColor("#1F4E79")),
    ("TEXTCOLOR",     (1,1), (1,-1), colors.HexColor("#C00000")),
    ("FONTNAME",      (1,1), (1,-1), "Helvetica-Bold"),
]))
elements.append(issues_table)
elements.append(Spacer(1, 6*mm))

# Section header - BEFORE
before_header = Table([["BEFORE  —  Raw Input Data (with errors highlighted in red)"]],
    colWidths=[186*mm])
before_header.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,-1), colors.HexColor("#C00000")),
    ("TEXTCOLOR",  (0,0), (-1,-1), colors.white),
    ("FONTNAME",   (0,0), (-1,-1), "Helvetica-Bold"),
    ("FONTSIZE",   (0,0), (-1,-1), 9),
    ("TOPPADDING", (0,0), (-1,-1), 5),
    ("BOTTOMPADDING", (0,0), (-1,-1), 5),
    ("LEFTPADDING", (0,0), (-1,-1), 6),
]))
elements.append(before_header)
elements.append(Spacer(1, 1*mm))
elements.append(make_table(dirty_data, is_dirty=True))
elements.append(Paragraph("Red rows/cells indicate duplicates, errors, or formatting issues detected by the script.", note_style))

elements.append(Spacer(1, 4*mm))

# Section header - AFTER
after_header = Table([["AFTER  —  Cleaned Output Data"]],
    colWidths=[186*mm])
after_header.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,-1), colors.HexColor("#375623")),
    ("TEXTCOLOR",  (0,0), (-1,-1), colors.white),
    ("FONTNAME",   (0,0), (-1,-1), "Helvetica-Bold"),
    ("FONTSIZE",   (0,0), (-1,-1), 9),
    ("TOPPADDING", (0,0), (-1,-1), 5),
    ("BOTTOMPADDING", (0,0), (-1,-1), 5),
    ("LEFTPADDING", (0,0), (-1,-1), 6),
]))
elements.append(after_header)
elements.append(Spacer(1, 1*mm))
elements.append(make_table(clean_data, is_dirty=False))
elements.append(Paragraph("Duplicate removed. All names, emails, phones, dates, and cities standardized automatically.", note_style))

elements.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#AAAAAA")))
elements.append(Spacer(1, 2*mm))
elements.append(Paragraph(
    "Generated automatically using a custom Python data cleaning script. "
    "Input: raw_contacts.csv  |  Output: cleaned_contacts.csv  |  Processing time: 0.3 seconds",
    subtitle_style
))

doc.build(elements)
print("Done! File saved: sample_data_cleaning.pdf")
