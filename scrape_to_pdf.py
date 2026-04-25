import requests
import unicodedata
from bs4 import BeautifulSoup


def clean(text):
    text = text.replace("Â£", "GBP ").replace("£", "GBP ")
    text = unicodedata.normalize("NFKD", text)
    return text.encode("ascii", "ignore").decode("ascii")
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT

# --- Scrape books.toscrape.com ---
print("Scraping books.toscrape.com...")

BASE_URL = "https://books.toscrape.com/catalogue/"
books = []

for page in range(1, 4):
    url = f"https://books.toscrape.com/catalogue/page-{page}.html"
    response = requests.get(url, timeout=10)
    soup = BeautifulSoup(response.text, "html.parser")

    for book in soup.select("article.product_pod"):
        title = clean(book.h3.a["title"])
        price = clean(book.select_one(".price_color").text.strip())
        rating_map = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
        rating_word = book.select_one(".star-rating")["class"][1]
        rating = rating_map.get(rating_word, 0)
        availability = book.select_one(".availability").text.strip()
        link = "https://books.toscrape.com/catalogue/" + book.h3.a["href"]
        books.append([title, price, f"{rating}/5", availability, link])

print(f"  Scraped {len(books)} books")

# --- Build PDF ---
doc = SimpleDocTemplate(
    "sample_scraping_output.pdf",
    pagesize=A4,
    leftMargin=15*mm,
    rightMargin=15*mm,
    topMargin=20*mm,
    bottomMargin=20*mm,
)

styles = getSampleStyleSheet()

title_style = ParagraphStyle(
    "Title", parent=styles["Normal"],
    fontSize=16, fontName="Helvetica-Bold",
    textColor=colors.HexColor("#1F4E79"),
    alignment=TA_LEFT, spaceAfter=4
)
subtitle_style = ParagraphStyle(
    "Subtitle", parent=styles["Normal"],
    fontSize=10, fontName="Helvetica",
    textColor=colors.HexColor("#555555"),
    alignment=TA_LEFT, spaceAfter=12
)
url_style = ParagraphStyle(
    "URL", parent=styles["Normal"],
    fontSize=7, fontName="Helvetica",
    textColor=colors.HexColor("#2E75B6"),
)

elements = []
elements.append(Paragraph("Web Scraping Report", title_style))
elements.append(Paragraph(
    f"Source: books.toscrape.com  |  Total records: {len(books)}  |  Pages scraped: 3",
    subtitle_style
))

# Table header
header = ["#", "Book Title", "Price", "Rating", "Availability"]
col_widths = [10*mm, 85*mm, 20*mm, 28*mm, 28*mm]

table_data = [header]
for i, (title, price, rating, avail, link) in enumerate(books, 1):
    short_title = Paragraph(title[:60] + ("..." if len(title) > 60 else ""), styles["Normal"])
    table_data.append([str(i), short_title, price, rating, avail])

table = Table(table_data, colWidths=col_widths, repeatRows=1)
table.setStyle(TableStyle([
    # Header
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E79")),
    ("TEXTCOLOR",  (0, 0), (-1, 0), colors.white),
    ("FONTNAME",   (0, 0), (-1, 0), "Helvetica-Bold"),
    ("FONTSIZE",   (0, 0), (-1, 0), 9),
    ("ALIGN",      (0, 0), (-1, 0), "CENTER"),
    ("BOTTOMPADDING", (0, 0), (-1, 0), 7),
    ("TOPPADDING",    (0, 0), (-1, 0), 7),
    # Alternating rows
    *[("BACKGROUND", (0, i), (-1, i), colors.HexColor("#D6E4F0") if i % 2 == 0 else colors.white)
      for i in range(1, len(table_data))],
    # Data cells
    ("FONTNAME",   (0, 1), (-1, -1), "Helvetica"),
    ("FONTSIZE",   (0, 1), (-1, -1), 8),
    ("ALIGN",      (0, 1), (0, -1), "CENTER"),
    ("ALIGN",      (2, 1), (4, -1), "CENTER"),
    ("TOPPADDING",    (0, 1), (-1, -1), 5),
    ("BOTTOMPADDING", (0, 1), (-1, -1), 5),
    # Grid
    ("GRID",  (0, 0), (-1, -1), 0.4, colors.HexColor("#AAAAAA")),
    ("BOX",   (0, 0), (-1, -1), 0.8, colors.HexColor("#1F4E79")),
]))

elements.append(table)
elements.append(Spacer(1, 8*mm))
elements.append(Paragraph(
    "This report was generated automatically using a custom Python web scraping script.",
    subtitle_style
))

doc.build(elements)
print("Done! File saved: sample_scraping_output.pdf")
