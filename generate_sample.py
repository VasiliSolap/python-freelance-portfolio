import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.chart import BarChart, Reference
from openpyxl.utils import get_column_letter

wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Scraped Data"

# --- Styles ---
header_fill = PatternFill("solid", fgColor="1F4E79")
alt_fill = PatternFill("solid", fgColor="D6E4F0")
header_font = Font(bold=True, color="FFFFFF", size=11)
normal_font = Font(size=10)
center = Alignment(horizontal="center", vertical="center")
left = Alignment(horizontal="left", vertical="center")
thin = Side(style="thin", color="AAAAAA")
border = Border(left=thin, right=thin, top=thin, bottom=thin)

# --- Headers ---
headers = ["#", "Product Name", "Category", "Price", "Rating", "Reviews", "URL"]
widths =  [5,   30,             14,          10,       8,         10,       45]

for col, (header, width) in enumerate(zip(headers, widths), 1):
    cell = ws.cell(row=1, column=col, value=header)
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = center
    cell.border = border
    ws.column_dimensions[get_column_letter(col)].width = width

ws.row_dimensions[1].height = 22

# --- Data ---
products = [
    ["Laptop Pro 15\"",          "Electronics", "$1,299.99", 4.8, 1234, "https://amazon.com/laptop-pro-15"],
    ["Wireless Mouse X200",      "Electronics", "$29.99",    4.6, 8902, "https://amazon.com/wireless-mouse"],
    ["USB-C Hub 7-in-1",         "Electronics", "$49.99",    4.5, 5671, "https://amazon.com/usb-c-hub"],
    ["Mechanical Keyboard RGB",  "Electronics", "$89.99",    4.7, 3456, "https://amazon.com/keyboard-rgb"],
    ["27\" 4K Monitor",          "Electronics", "$349.99",   4.9, 2109, "https://amazon.com/4k-monitor"],
    ["Noise Canceling Headphones","Electronics","$199.99",   4.8, 6789, "https://amazon.com/headphones-nc"],
    ["Webcam HD 1080p",          "Electronics", "$79.99",    4.4, 4321, "https://amazon.com/webcam-hd"],
    ["SSD 1TB External",         "Storage",     "$109.99",   4.7, 7654, "https://amazon.com/ssd-1tb"],
    ["Phone Stand Adjustable",   "Accessories", "$19.99",    4.3, 12345,"https://amazon.com/phone-stand"],
    ["Laptop Sleeve 15\"",       "Accessories", "$24.99",    4.5, 9876, "https://amazon.com/laptop-sleeve"],
    ["Smart Power Strip",        "Electronics", "$39.99",    4.6, 5432, "https://amazon.com/power-strip"],
    ["Desk Lamp LED",            "Office",      "$34.99",    4.7, 8123, "https://amazon.com/desk-lamp"],
]

for i, row_data in enumerate(products, 2):
    fill = alt_fill if i % 2 == 0 else PatternFill("solid", fgColor="FFFFFF")
    ws.cell(row=i, column=1, value=i - 1).alignment = center
    for col, value in enumerate(row_data, 2):
        cell = ws.cell(row=i, column=col, value=value)
        cell.font = normal_font
        cell.fill = fill
        cell.border = border
        cell.alignment = center if col in [1, 3, 4, 5, 6] else left
    ws.row_dimensions[i].height = 18

# --- Chart sheet ---
ws2 = wb.create_sheet("Chart")
chart = BarChart()
chart.type = "col"
chart.title = "Reviews by Product"
chart.y_axis.title = "Number of Reviews"
chart.x_axis.title = "Product"
chart.style = 10
chart.width = 24
chart.height = 14

data = Reference(ws, min_col=6, min_row=1, max_row=len(products) + 1)
cats = Reference(ws, min_col=2, min_row=2, max_row=len(products) + 1)
chart.add_data(data, titles_from_data=True)
chart.set_categories(cats)
ws2.add_chart(chart, "B2")

# --- Freeze header row ---
ws.freeze_panes = "A2"

# --- Auto filter ---
ws.auto_filter.ref = f"A1:G{len(products) + 1}"

wb.save("sample_scraping_output.xlsx")
print("Done! File saved: sample_scraping_output.xlsx")
