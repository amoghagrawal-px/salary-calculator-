# Employee Salary Calculator
# PS No. 10 - B.Tech CSE
# Concepts: Functions, Operators, Conditions, Loops
# Added: CSV records file + PDF salary slip (needs:  pip install reportlab)

import csv
import os
import re
from datetime import date

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

HRA_RATE = 0.20   # 20% of basic
DA_RATE = 0.10    # 10% of basic
PF_RATE = 0.12    # 12% of basic

RECORDS_FILE = "salary_records.csv"   # every calculated salary is saved here
INPUT_FILE = "employees.csv"          # optional: employees to process in bulk
SLIPS_FOLDER = "salary_slips"         # PDF slips are saved here

CSV_HEADER = ["Employee ID", "Employee Name", "Basic", "HRA", "DA",
              "Gross", "PF", "Tax", "Net Salary", "Date"]


def get_basic_salary():
    """Keep asking until the user enters a valid positive number."""
    while True:
        value = input("Enter basic salary: ")
        try:
            salary = float(value)
            if salary > 0:
                return salary
            print("Invalid salary. Enter a positive number.")
        except ValueError:
            print("Invalid salary. Enter a positive number.")


def calculate_hra(basic):
    return basic * HRA_RATE


def calculate_da(basic):
    return basic * DA_RATE


def calculate_gross(basic, hra, da):
    return basic + hra + da


def calculate_pf(basic):
    return basic * PF_RATE


def calculate_tax(gross):
    """Tax slab is applied on gross salary."""
    if gross <= 25000:
        return 0
    elif gross <= 50000:
        return gross * 0.05
    else:
        return gross * 0.10


def calculate_net(gross, pf, tax):
    return gross - pf - tax


def print_slip(name, emp_id, basic, hra, da, gross, pf, tax, net):
    print("\n" + "=" * 40)
    print("            SALARY SLIP")
    print("=" * 40)
    print(f"Employee Name : {name}")
    print(f"Employee ID   : {emp_id}")
    print("-" * 40)
    print(f"Basic Salary  : {basic:.0f}")
    print(f"HRA (20%)     : {hra:.0f}")
    print(f"DA (10%)      : {da:.0f}")
    print(f"Gross Salary  : {gross:.0f}")
    print("-" * 40)
    print(f"PF (12%)      : {pf:.0f}")
    print(f"Tax           : {tax:.0f}")
    print("-" * 40)
    print(f"NET SALARY    : {net:.0f}")
    print("=" * 40)
    # Short summary line (matches expected output format)
    print(f"HRA: {hra:.0f} | DA: {da:.0f} | Gross: {gross:.0f}")
    print(f"PF: {pf:.0f} | Tax: {tax:.0f} | Net Salary: {net:.0f}\n")


# ---------------------------------------------------------------- CSV part
def save_to_csv(name, emp_id, basic, hra, da, gross, pf, tax, net):
    """Append one employee's result to salary_records.csv (header added once)."""
    file_is_new = not os.path.exists(RECORDS_FILE)
    with open(RECORDS_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if file_is_new:
            writer.writerow(CSV_HEADER)
        writer.writerow([emp_id, name, f"{basic:.2f}", f"{hra:.2f}", f"{da:.2f}",
                         f"{gross:.2f}", f"{pf:.2f}", f"{tax:.2f}", f"{net:.2f}",
                         date.today().isoformat()])


def read_employees_from_csv(path):
    """Read employees.csv (columns: emp_id, name, basic_salary).
    Rows with a missing field or an invalid salary are skipped with a message."""
    employees = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for line_no, row in enumerate(csv.DictReader(f), start=2):
            try:
                emp_id = row["emp_id"].strip()
                name = row["name"].strip()
                basic = float(row["basic_salary"])
                if not emp_id or not name or basic <= 0:
                    raise ValueError
                employees.append((name, emp_id, basic))
            except (KeyError, AttributeError, ValueError):
                print(f"Skipping line {line_no}: invalid row.")
    return employees


# ---------------------------------------------------------------- PDF part
def generate_pdf(name, emp_id, basic, hra, da, gross, pf, tax, net):
    """Create a PDF salary slip and return its file path."""
    os.makedirs(SLIPS_FOLDER, exist_ok=True)
    safe_id = re.sub(r"[^A-Za-z0-9_-]", "_", emp_id)
    path = os.path.join(SLIPS_FOLDER, f"Salary_Slip_{safe_id}.pdf")

    styles = getSampleStyleSheet()
    title = ParagraphStyle("t", parent=styles["Title"], fontSize=20, spaceAfter=2)
    sub = ParagraphStyle("s", parent=styles["Normal"], alignment=1,
                         textColor=colors.grey, spaceAfter=10)

    def rs(x):
        return f"Rs. {x:,.2f}"

    doc = SimpleDocTemplate(path, pagesize=A4, leftMargin=20 * mm,
                            rightMargin=20 * mm, topMargin=20 * mm, bottomMargin=20 * mm)
    story = [
        Paragraph("SALARY SLIP", title),
        Paragraph(f"Generated on {date.today().strftime('%d %B %Y')}", sub),
    ]

    info = Table([["Employee Name", name], ["Employee ID", emp_id]],
                 colWidths=[45 * mm, 125 * mm])
    info.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("BOX", (0, 0), (-1, -1), 0.8, colors.black),
        ("INNERGRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))
    story += [info, Spacer(1, 8 * mm)]

    # Earnings on the left, deductions on the right
    data = [
        ["EARNINGS", "Amount", "DEDUCTIONS", "Amount"],
        ["Basic Salary", rs(basic), "PF (12% of basic)", rs(pf)],
        ["HRA (20%)", rs(hra), "Income Tax", rs(tax)],
        ["DA (10%)", rs(da), "", ""],
        ["Gross Salary", rs(gross), "Total Deductions", rs(pf + tax)],
    ]
    t = Table(data, colWidths=[45 * mm, 40 * mm, 45 * mm, 40 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F3A5F")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
        ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#EEF2F7")),
        ("ALIGN", (1, 0), (1, -1), "RIGHT"),
        ("ALIGN", (3, 0), (3, -1), "RIGHT"),
        ("BOX", (0, 0), (-1, -1), 0.8, colors.black),
        ("LINEAFTER", (1, 0), (1, -1), 0.8, colors.black),
        ("INNERGRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))
    story += [t, Spacer(1, 8 * mm)]

    net_table = Table([["NET SALARY (Take-home)", rs(net)]], colWidths=[85 * mm, 85 * mm])
    net_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#E8F5E9")),
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 13),
        ("ALIGN", (1, 0), (1, 0), "RIGHT"),
        ("BOX", (0, 0), (-1, -1), 1, colors.black),
        ("PADDING", (0, 0), (-1, -1), 9),
    ]))
    story += [net_table, Spacer(1, 10 * mm),
              Paragraph("Net Salary = Gross - PF - Tax. This is a computer-generated "
                        "slip and does not need a signature.", styles["Italic"])]
    doc.build(story)
    return path


# ---------------------------------------------------------------- main flow
def process_employee(name, emp_id, basic):
    """Calculate everything, show the slip, save CSV row and PDF."""
    hra = calculate_hra(basic)
    da = calculate_da(basic)
    gross = calculate_gross(basic, hra, da)
    pf = calculate_pf(basic)
    tax = calculate_tax(gross)
    net = calculate_net(gross, pf, tax)

    print_slip(name, emp_id, basic, hra, da, gross, pf, tax, net)
    save_to_csv(name, emp_id, basic, hra, da, gross, pf, tax, net)
    pdf_path = generate_pdf(name, emp_id, basic, hra, da, gross, pf, tax, net)
    print(f"Saved to {RECORDS_FILE} and PDF slip created: {pdf_path}")


def main():
    print("===== Employee Salary Calculator =====")
    print("1. Enter employee details manually")
    print(f"2. Process all employees from {INPUT_FILE}")
    choice = input("Choose 1 or 2: ").strip()

    if choice == "2":
        if not os.path.exists(INPUT_FILE):
            print(f"{INPUT_FILE} not found. Create it with columns: emp_id,name,basic_salary")
            return
        for name, emp_id, basic in read_employees_from_csv(INPUT_FILE):
            process_employee(name, emp_id, basic)
        print("Thank you!")
        return

    while True:
        name = input("\nEnter employee name: ")
        emp_id = input("Enter employee ID: ")
        basic = get_basic_salary()
        process_employee(name, emp_id, basic)

        again = input("Calculate for another employee? (y/n): ").strip().lower()
        if again != "y":
            print("Thank you!")
            break


main()
