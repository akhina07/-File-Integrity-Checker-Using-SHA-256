
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import hashlib
import json
import os
import csv
from datetime import datetime


# --------------------------------------------------
# DATABASE FILES
# --------------------------------------------------

DATABASE = "hash_database.json"
HISTORY_DATABASE = "verification_history.json"

selected_file = ""


# --------------------------------------------------
# SHA-256 HASH GENERATION
# --------------------------------------------------

def calculate_hash(file_path):

    sha256_hash = hashlib.sha256()

    with open(file_path, "rb") as file:
        for block in iter(lambda: file.read(4096), b""):
            sha256_hash.update(block)

    return sha256_hash.hexdigest()


# --------------------------------------------------
# HASH DATABASE FUNCTIONS
# --------------------------------------------------

def load_database():

    if not os.path.exists(DATABASE):
        return {}

    try:
        with open(DATABASE, "r") as file:
            data = json.load(file)

        return data if isinstance(data, dict) else {}

    except (json.JSONDecodeError, OSError):
        messagebox.showerror(
            "Database Error",
            "Unable to read the hash database."
        )
        return {}


def save_database(data):

    with open(DATABASE, "w") as file:
        json.dump(data, file, indent=4)


def get_registered_hash(database, file_path):

    normalized_path = os.path.normcase(os.path.abspath(file_path))

    for stored_path, stored_hash in database.items():

        if os.path.normcase(os.path.abspath(stored_path)) == normalized_path:
            return stored_hash

    return None


# --------------------------------------------------
# VERIFICATION HISTORY FUNCTIONS
# --------------------------------------------------

def load_history():

    if not os.path.exists(HISTORY_DATABASE):
        return []

    try:
        with open(HISTORY_DATABASE, "r") as file:
            data = json.load(file)

        return data if isinstance(data, list) else []

    except (json.JSONDecodeError, OSError):
        messagebox.showerror(
            "History Error",
            "Unable to read verification history."
        )
        return []


def save_history(history):

    with open(HISTORY_DATABASE, "w") as file:
        json.dump(history, file, indent=4)


def add_history_record(file_path, original_hash, current_hash, status):

    record = {
        "file_name": os.path.basename(file_path),
        "file_path": file_path,
        "date_time": datetime.now().strftime("%d-%m-%Y %I:%M:%S %p"),
        "original_hash": original_hash,
        "current_hash": current_hash,
        "status": status
    }

    history = load_history()
    history.append(record)
    save_history(history)

    return record


# --------------------------------------------------
# REPORT EXPORT FUNCTIONS
# --------------------------------------------------

def export_csv(records, report_title="File Verification Report"):

    if not records:
        messagebox.showwarning(
            "No Data",
            "There are no verification records to export."
        )
        return

    save_path = filedialog.asksaveasfilename(
        title="Save CSV Report",
        defaultextension=".csv",
        filetypes=[("CSV Files", "*.csv")],
        initialfile="file_verification_report.csv"
    )

    if not save_path:
        return

    try:
        with open(save_path, "w", newline="", encoding="utf-8-sig") as file:

            writer = csv.writer(file)

            writer.writerow([report_title])
            writer.writerow([
                "Report Generated",
                datetime.now().strftime("%d-%m-%Y %I:%M:%S %p")
            ])
            writer.writerow([])

            writer.writerow([
                "File Name",
                "File Path",
                "Date and Time",
                "Verification Status",
                "Original SHA-256",
                "Current SHA-256"
            ])

            for record in records:

                writer.writerow([
                    record.get("file_name", ""),
                    record.get("file_path", ""),
                    record.get("date_time", ""),
                    record.get("status", ""),
                    record.get("original_hash", ""),
                    record.get("current_hash", "")
                ])

        messagebox.showinfo(
            "Export Successful",
            f"CSV report saved successfully!\n\n{save_path}"
        )

    except OSError as error:

        messagebox.showerror(
            "Export Error",
            f"Unable to save CSV report.\n\n{error}"
        )


def export_pdf(records, report_title="File Verification Report"):

    if not records:
        messagebox.showwarning(
            "No Data",
            "There are no verification records to export."
        )
        return

    save_path = filedialog.asksaveasfilename(
        title="Save PDF Report",
        defaultextension=".pdf",
        filetypes=[("PDF Files", "*.pdf")],
        initialfile="file_verification_report.pdf"
    )

    if not save_path:
        return

    try:

        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4, landscape
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.enums import TA_CENTER
        from reportlab.lib.units import mm
        from reportlab.platypus import (
            SimpleDocTemplate,
            Paragraph,
            Spacer,
            Table,
            TableStyle
        )

        document = SimpleDocTemplate(
            save_path,
            pagesize=landscape(A4),
            rightMargin=12 * mm,
            leftMargin=12 * mm,
            topMargin=12 * mm,
            bottomMargin=12 * mm
        )

        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            "ReportTitle",
            parent=styles["Title"],
            alignment=TA_CENTER,
            fontSize=17,
            spaceAfter=12
        )

        small_style = ParagraphStyle(
            "SmallText",
            parent=styles["BodyText"],
            fontSize=6,
            leading=8,
            wordWrap="CJK"
        )

        header_style = ParagraphStyle(
            "HeaderText",
            parent=small_style,
            textColor=colors.white,
            fontName="Helvetica-Bold"
        )

        story = []

        story.append(Paragraph(report_title, title_style))

        generated_time = datetime.now().strftime(
            "%d-%m-%Y %I:%M:%S %p"
        )

        story.append(
            Paragraph(
                f"<b>Report Generated:</b> {generated_time}",
                styles["Normal"]
            )
        )

        story.append(
            Paragraph(
                f"<b>Total Records:</b> {len(records)}",
                styles["Normal"]
            )
        )

        story.append(Spacer(1, 12))

        table_data = [[
            Paragraph("File Name", header_style),
            Paragraph("File Path", header_style),
            Paragraph("Date and Time", header_style),
            Paragraph("Status", header_style),
            Paragraph("Original SHA-256", header_style),
            Paragraph("Current SHA-256", header_style)
        ]]

        for record in records:

            row = [
                record.get("file_name", ""),
                record.get("file_path", ""),
                record.get("date_time", ""),
                record.get("status", ""),
                record.get("original_hash", ""),
                record.get("current_hash", "")
            ]

            table_data.append([
                Paragraph(str(value).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"), small_style)
                for value in row
            ])

        report_table = Table(
            table_data,
            colWidths=[
                27 * mm,
                48 * mm,
                31 * mm,
                25 * mm,
                63 * mm,
                63 * mm
            ],
            repeatRows=1
        )

        report_table.setStyle(TableStyle([

            ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),

            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),

            ("VALIGN", (0, 0), (-1, -1), "TOP"),

            ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),

            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.white, colors.whitesmoke])

        ]))

        story.append(report_table)

        document.build(story)

        messagebox.showinfo(
            "Export Successful",
            f"PDF report saved successfully!\n\n{save_path}"
        )

    except ImportError:

        messagebox.showerror(
            "Missing Library",
            "ReportLab is not installed.\n\n"
            "Open the VS Code terminal and run:\n"
            "python -m pip install reportlab"
        )

    except Exception as error:

        messagebox.showerror(
            "PDF Export Error",
            f"Unable to generate PDF report.\n\n{error}"
        )


# --------------------------------------------------
# SELECT A SINGLE FILE
# --------------------------------------------------

def select_file():

    global selected_file

    file_path = filedialog.askopenfilename(
        title="Select a File"
    )

    if file_path:

        selected_file = file_path

        file_label.config(
            text=f"Selected File: {os.path.basename(file_path)}"
        )

        original_hash_label.config(
            text="Original SHA-256: Not checked"
        )

        current_hash_label.config(
            text="Current SHA-256: Not checked"
        )

        status_label.config(
            text="Status: Waiting for verification",
            fg=COLORS["text"]
        )


# --------------------------------------------------
# REGISTER FILE
# --------------------------------------------------

def register_file():

    if not selected_file:

        messagebox.showwarning(
            "No File Selected",
            "Please select a file first."
        )
        return

    try:

        file_hash = calculate_hash(selected_file)

        database = load_database()
        database[selected_file] = file_hash
        save_database(database)

        original_hash_label.config(
            text=f"Original SHA-256: {file_hash}"
        )

        current_hash_label.config(
            text="Current SHA-256: Not checked"
        )

        status_label.config(
            text="Status: File registered successfully",
            fg=COLORS["teal"]
        )

        messagebox.showinfo(
            "Registration Successful",
            "The original SHA-256 hash has been saved."
        )

    except OSError as error:

        messagebox.showerror(
            "File Error",
            f"Unable to read the selected file.\n\n{error}"
        )


# --------------------------------------------------
# VERIFY A SINGLE FILE
# --------------------------------------------------

def verify_file():

    if not selected_file:

        messagebox.showwarning(
            "No File Selected",
            "Please select a file first."
        )
        return

    database = load_database()

    original_hash = get_registered_hash(
        database,
        selected_file
    )

    if original_hash is None:

        messagebox.showwarning(
            "File Not Registered",
            "This file has not been registered.\n"
            "Please register it before verification."
        )
        return

    try:

        current_hash = calculate_hash(selected_file)

        original_hash_label.config(
            text=f"Original SHA-256: {original_hash}"
        )

        current_hash_label.config(
            text=f"Current SHA-256: {current_hash}"
        )

        if original_hash == current_hash:

            status = "UNMODIFIED"

            status_label.config(
                text="Status: UNMODIFIED - File is unchanged",
                fg=COLORS["green"]
            )

        else:

            status = "MODIFIED"

            status_label.config(
                text="Status: MODIFIED - File has been changed",
                fg=COLORS["red"]
            )

        add_history_record(
            selected_file,
            original_hash,
            current_hash,
            status
        )

    except OSError as error:

        status_label.config(
            text="Status: ERROR - Unable to read file",
            fg=COLORS["red"]
        )

        messagebox.showerror(
            "Verification Error",
            f"Unable to verify the file.\n\n{error}"
        )


# --------------------------------------------------
# MULTIPLE FILE VERIFICATION
# --------------------------------------------------

def verify_multiple_files():

    file_paths = filedialog.askopenfilenames(
        title="Select Multiple Files to Verify"
    )

    if not file_paths:
        return

    database = load_database()

    results = []

    for file_path in file_paths:

        original_hash = get_registered_hash(
            database,
            file_path
        )

        current_hash = ""

        if original_hash is None:

            status = "NOT REGISTERED"

        else:

            try:

                current_hash = calculate_hash(file_path)

                if original_hash == current_hash:
                    status = "UNMODIFIED"
                else:
                    status = "MODIFIED"

            except OSError:

                status = "ERROR"

        record = add_history_record(
            file_path,
            original_hash if original_hash else "",
            current_hash,
            status
        )

        results.append(record)

    show_batch_results(results)



# --------------------------------------------------
# INTERFACE THEME AND REUSABLE UI HELPERS
# --------------------------------------------------

COLORS = {
    "background": "#0B1220",
    "sidebar": "#101B2D",
    "panel": "#162338",
    "panel_light": "#1D2D45",
    "border": "#2A3B55",
    "text": "#E8F0FA",
    "muted": "#9BAEC5",
    "teal": "#25C6B7",
    "teal_dark": "#15998F",
    "blue": "#4D8DFF",
    "green": "#35C98A",
    "red": "#FF6875",
    "orange": "#F2B65D",
    "white": "#FFFFFF"
}

FONT = "Segoe UI"


def style_toplevel(window):
    """Apply the dark theme to secondary windows."""
    window.configure(bg=COLORS["background"])

    style = ttk.Style(window)
    style.theme_use("clam")

    style.configure(
        "Treeview",
        background=COLORS["panel"],
        foreground=COLORS["text"],
        fieldbackground=COLORS["panel"],
        rowheight=30,
        borderwidth=0,
        font=(FONT, 9)
    )

    style.configure(
        "Treeview.Heading",
        background=COLORS["panel_light"],
        foreground=COLORS["teal"],
        font=(FONT, 9, "bold"),
        relief="flat",
        padding=(8, 8)
    )

    style.map(
        "Treeview",
        background=[("selected", COLORS["teal_dark"])],
        foreground=[("selected", COLORS["white"])]
    )

    style.configure(
        "Vertical.TScrollbar",
        background=COLORS["panel_light"],
        troughcolor=COLORS["background"],
        bordercolor=COLORS["background"],
        arrowcolor=COLORS["muted"]
    )


def make_button(parent, text, command, primary=False, width=None):
    """Create a consistently styled application button."""
    bg = COLORS["teal"] if primary else COLORS["panel_light"]
    fg = COLORS["background"] if primary else COLORS["text"]

    button = tk.Button(
        parent,
        text=text,
        command=command,
        bg=bg,
        fg=fg,
        activebackground=COLORS["teal_dark"],
        activeforeground=COLORS["white"],
        disabledforeground=COLORS["muted"],
        font=(FONT, 10, "bold"),
        relief="flat",
        bd=0,
        padx=16,
        pady=10,
        cursor="hand2",
        width=width
    )
    return button


def make_heading(parent, text, size=13, color=None, bold=True):
    return tk.Label(
        parent,
        text=text,
        bg=COLORS["panel"],
        fg=color or COLORS["text"],
        font=(FONT, size, "bold" if bold else "normal"),
        anchor="w"
    )


def create_treeview(parent, columns, headings, widths):
    """Create a themed table with vertical and horizontal scrollbars."""
    table_frame = tk.Frame(parent, bg=COLORS["background"])
    table_frame.pack(fill="both", expand=True, padx=20, pady=12)

    tree = ttk.Treeview(
        table_frame,
        columns=columns,
        show="headings"
    )

    for column, heading, width in zip(columns, headings, widths):
        tree.heading(column, text=heading)
        tree.column(column, width=width, minwidth=100, anchor="w")

    vertical_scrollbar = ttk.Scrollbar(
        table_frame,
        orient="vertical",
        command=tree.yview
    )
    horizontal_scrollbar = ttk.Scrollbar(
        table_frame,
        orient="horizontal",
        command=tree.xview
    )

    tree.configure(
        yscrollcommand=vertical_scrollbar.set,
        xscrollcommand=horizontal_scrollbar.set
    )

    tree.grid(row=0, column=0, sticky="nsew")
    vertical_scrollbar.grid(row=0, column=1, sticky="ns")
    horizontal_scrollbar.grid(row=1, column=0, sticky="ew")

    table_frame.rowconfigure(0, weight=1)
    table_frame.columnconfigure(0, weight=1)

    return tree


# --------------------------------------------------
# DISPLAY MULTIPLE FILE RESULTS
# --------------------------------------------------

def show_batch_results(results):

    results_window = tk.Toplevel(root)
    results_window.title("Multiple File Verification Results")
    results_window.geometry("1180x650")
    results_window.minsize(850, 480)
    style_toplevel(results_window)

    header = tk.Frame(results_window, bg=COLORS["background"])
    header.pack(fill="x", padx=24, pady=(22, 8))

    tk.Label(
        header,
        text="BATCH VERIFICATION RESULTS",
        bg=COLORS["background"],
        fg=COLORS["teal"],
        font=(FONT, 10, "bold")
    ).pack(anchor="w")

    tk.Label(
        header,
        text="Verification summary",
        bg=COLORS["background"],
        fg=COLORS["text"],
        font=(FONT, 21, "bold")
    ).pack(anchor="w", pady=(4, 0))

    counts = {
        "UNMODIFIED": sum(1 for item in results if item["status"] == "UNMODIFIED"),
        "MODIFIED": sum(1 for item in results if item["status"] == "MODIFIED"),
        "NOT REGISTERED": sum(1 for item in results if item["status"] == "NOT REGISTERED"),
        "ERROR": sum(1 for item in results if item["status"] == "ERROR")
    }

    summary_frame = tk.Frame(results_window, bg=COLORS["background"])
    summary_frame.pack(fill="x", padx=20, pady=10)

    summary_items = [
        ("TOTAL FILES", len(results), COLORS["blue"]),
        ("UNMODIFIED", counts["UNMODIFIED"], COLORS["green"]),
        ("MODIFIED", counts["MODIFIED"], COLORS["red"]),
        ("NOT REGISTERED", counts["NOT REGISTERED"], COLORS["orange"]),
        ("ERRORS", counts["ERROR"], COLORS["red"])
    ]

    for title, value, color in summary_items:
        card = tk.Frame(
            summary_frame,
            bg=COLORS["panel"],
            highlightbackground=COLORS["border"],
            highlightthickness=1,
            padx=14,
            pady=12
        )
        card.pack(side="left", fill="both", expand=True, padx=5)

        tk.Label(
            card,
            text=title,
            bg=COLORS["panel"],
            fg=COLORS["muted"],
            font=(FONT, 8, "bold")
        ).pack(anchor="w")

        tk.Label(
            card,
            text=str(value),
            bg=COLORS["panel"],
            fg=color,
            font=(FONT, 22, "bold")
        ).pack(anchor="w", pady=(3, 0))

    columns = ("file_name", "status", "original_hash", "current_hash")
    headings = ("FILE NAME", "VERIFICATION STATUS", "ORIGINAL SHA-256", "CURRENT SHA-256")
    widths = (180, 170, 350, 350)

    tree = create_treeview(results_window, columns, headings, widths)

    tree.tag_configure("unchanged", foreground=COLORS["green"])
    tree.tag_configure("modified", foreground=COLORS["red"])
    tree.tag_configure("not_registered", foreground=COLORS["orange"])
    tree.tag_configure("error", foreground=COLORS["red"])

    for item in results:
        status = item["status"]
        tag = {
            "UNMODIFIED": "unchanged",
            "MODIFIED": "modified",
            "NOT REGISTERED": "not_registered",
            "ERROR": "error"
        }.get(status, "error")

        tree.insert(
            "",
            "end",
            values=(
                item.get("file_name", ""),
                status,
                item.get("original_hash", ""),
                item.get("current_hash", "")
            ),
            tags=(tag,)
        )

    button_frame = tk.Frame(results_window, bg=COLORS["background"])
    button_frame.pack(fill="x", padx=24, pady=(4, 18))

    make_button(
        button_frame,
        "Export CSV",
        lambda: export_csv(results, "Multiple File Verification Report")
    ).pack(side="left", padx=5)

    make_button(
        button_frame,
        "Export PDF",
        lambda: export_pdf(results, "Multiple File Verification Report"),
        primary=True
    ).pack(side="left", padx=5)

    make_button(
        button_frame,
        "Close",
        results_window.destroy
    ).pack(side="right", padx=5)


# --------------------------------------------------
# VIEW VERIFICATION HISTORY
# --------------------------------------------------

def view_history():

    history = load_history()

    history_window = tk.Toplevel(root)
    history_window.title("Verification History")
    history_window.geometry("1180x650")
    history_window.minsize(850, 480)
    style_toplevel(history_window)

    header = tk.Frame(history_window, bg=COLORS["background"])
    header.pack(fill="x", padx=24, pady=(22, 8))

    tk.Label(
        header,
        text="ACTIVITY LOG",
        bg=COLORS["background"],
        fg=COLORS["teal"],
        font=(FONT, 10, "bold")
    ).pack(anchor="w")

    tk.Label(
        header,
        text="File verification history",
        bg=COLORS["background"],
        fg=COLORS["text"],
        font=(FONT, 21, "bold")
    ).pack(anchor="w", pady=(4, 0))

    tk.Label(
        header,
        text=f"{len(history)} verification record(s) stored",
        bg=COLORS["background"],
        fg=COLORS["muted"],
        font=(FONT, 9)
    ).pack(anchor="w", pady=(3, 0))

    columns = (
        "file_name",
        "date_time",
        "status",
        "original_hash",
        "current_hash"
    )
    headings = (
        "FILE NAME",
        "DATE AND TIME",
        "STATUS",
        "ORIGINAL SHA-256",
        "CURRENT SHA-256"
    )
    widths = (160, 175, 140, 310, 310)

    tree = create_treeview(history_window, columns, headings, widths)

    tree.tag_configure("unchanged", foreground=COLORS["green"])
    tree.tag_configure("modified", foreground=COLORS["red"])
    tree.tag_configure("other", foreground=COLORS["orange"])

    for record in reversed(history):
        status = record.get("status", "")
        if status == "UNMODIFIED":
            tag = "unchanged"
        elif status == "MODIFIED":
            tag = "modified"
        else:
            tag = "other"

        tree.insert(
            "",
            "end",
            values=(
                record.get("file_name", ""),
                record.get("date_time", ""),
                status,
                record.get("original_hash", ""),
                record.get("current_hash", "")
            ),
            tags=(tag,)
        )

    if not history:
        tk.Label(
            history_window,
            text="No verification history available yet.",
            bg=COLORS["background"],
            fg=COLORS["muted"],
            font=(FONT, 11)
        ).pack(pady=8)

    button_frame = tk.Frame(history_window, bg=COLORS["background"])
    button_frame.pack(fill="x", padx=24, pady=(4, 18))

    make_button(
        button_frame,
        "Export CSV",
        lambda: export_csv(history, "Complete File Verification History")
    ).pack(side="left", padx=5)

    make_button(
        button_frame,
        "Export PDF",
        lambda: export_pdf(history, "Complete File Verification History"),
        primary=True
    ).pack(side="left", padx=5)

    make_button(
        button_frame,
        "Clear History",
        lambda: clear_history(history_window)
    ).pack(side="left", padx=5)

    make_button(
        button_frame,
        "Close",
        history_window.destroy
    ).pack(side="right", padx=5)


# --------------------------------------------------
# CLEAR VERIFICATION HISTORY
# --------------------------------------------------

def clear_history(history_window):

    answer = messagebox.askyesno(
        "Clear History",
        "Are you sure you want to clear all verification history?"
    )

    if answer:
        save_history([])

        messagebox.showinfo(
            "History Cleared",
            "Verification history has been cleared."
        )

        history_window.destroy()


# --------------------------------------------------
# MAIN APPLICATION WINDOW - MODERN DASHBOARD
# --------------------------------------------------

root = tk.Tk()
root.title("File Integrity Verification System | SHA-256")
root.geometry("1180x760")
root.minsize(980, 650)
root.configure(bg=COLORS["background"])

# Main grid layout
root.rowconfigure(0, weight=1)
root.columnconfigure(1, weight=1)

# ---------------- SIDEBAR ----------------

sidebar = tk.Frame(root, bg=COLORS["sidebar"], width=235)
sidebar.grid(row=0, column=0, sticky="ns")
sidebar.grid_propagate(False)

brand_frame = tk.Frame(sidebar, bg=COLORS["sidebar"])
brand_frame.pack(fill="x", padx=22, pady=(28, 32))

tk.Label(
    brand_frame,
    text="◈",
    bg=COLORS["sidebar"],
    fg=COLORS["teal"],
    font=(FONT, 30, "bold")
).pack(anchor="w")

tk.Label(
    brand_frame,
    text="INTEGRITY",
    bg=COLORS["sidebar"],
    fg=COLORS["text"],
    font=(FONT, 17, "bold")
).pack(anchor="w")

tk.Label(
    brand_frame,
    text="SHA-256 SECURITY TOOL",
    bg=COLORS["sidebar"],
    fg=COLORS["muted"],
    font=(FONT, 8, "bold")
).pack(anchor="w", pady=(2, 0))

tk.Label(
    sidebar,
    text="WORKSPACE",
    bg=COLORS["sidebar"],
    fg=COLORS["muted"],
    font=(FONT, 8, "bold")
).pack(anchor="w", padx=22, pady=(0, 10))


def sidebar_button(text, command, active=False):
    bg = COLORS["panel_light"] if active else COLORS["sidebar"]
    fg = COLORS["teal"] if active else COLORS["muted"]

    button = tk.Button(
        sidebar,
        text=text,
        command=command,
        bg=bg,
        fg=fg,
        activebackground=COLORS["panel_light"],
        activeforeground=COLORS["teal"],
        font=(FONT, 10, "bold"),
        anchor="w",
        relief="flat",
        bd=0,
        padx=20,
        pady=13,
        cursor="hand2"
    )
    button.pack(fill="x", padx=12, pady=3)
    return button


tk.Label(
    sidebar,
    text="⌂   Dashboard",
    bg=COLORS["panel_light"],
    fg=COLORS["teal"],
    font=(FONT, 10, "bold"),
    anchor="w",
    padx=20,
    pady=13
).pack(fill="x", padx=12, pady=3)
sidebar_button("▣   Select a File", select_file)
sidebar_button("▤   Batch Verification", verify_multiple_files)
sidebar_button("◷   Verification History", view_history)

# Sidebar footer
footer = tk.Frame(sidebar, bg=COLORS["sidebar"])
footer.pack(side="bottom", fill="x", padx=22, pady=22)

tk.Frame(
    footer,
    bg=COLORS["border"],
    height=1
).pack(fill="x", pady=(0, 14))

tk.Label(
    footer,
    text="CRYPTOGRAPHIC INTEGRITY",
    bg=COLORS["sidebar"],
    fg=COLORS["teal"],
    font=(FONT, 8, "bold")
).pack(anchor="w")

tk.Label(
    footer,
    text="SHA-256 • File Verification",
    bg=COLORS["sidebar"],
    fg=COLORS["muted"],
    font=(FONT, 8)
).pack(anchor="w", pady=(4, 0))


# ---------------- MAIN CONTENT AREA ----------------

content = tk.Frame(root, bg=COLORS["background"])
content.grid(row=0, column=1, sticky="nsew", padx=30, pady=25)
content.columnconfigure(0, weight=1)

# Page heading
top_bar = tk.Frame(content, bg=COLORS["background"])
top_bar.grid(row=0, column=0, sticky="ew", pady=(0, 22))

tk.Label(
    top_bar,
    text="FILE INTEGRITY MONITOR",
    bg=COLORS["background"],
    fg=COLORS["teal"],
    font=(FONT, 9, "bold")
).pack(anchor="w")

tk.Label(
    top_bar,
    text="File Integrity Verification",
    bg=COLORS["background"],
    fg=COLORS["text"],
    font=(FONT, 23, "bold")
).pack(anchor="w", pady=(5, 2))

tk.Label(
    top_bar,
    text="Register files and verify their integrity using SHA-256 cryptographic hashes.",
    bg=COLORS["background"],
    fg=COLORS["muted"],
    font=(FONT, 9)
).pack(anchor="w")


# ---------------- FILE SELECTION CARD ----------------

file_card = tk.Frame(
    content,
    bg=COLORS["panel"],
    highlightbackground=COLORS["border"],
    highlightthickness=1,
    padx=20,
    pady=18
)
file_card.grid(row=1, column=0, sticky="ew", pady=(0, 16))
file_card.columnconfigure(0, weight=1)

tk.Label(
    file_card,
    text="SELECTED FILE",
    bg=COLORS["panel"],
    fg=COLORS["teal"],
    font=(FONT, 9, "bold")
).grid(row=0, column=0, sticky="w")

file_label = tk.Label(
    file_card,
    text="No file selected. Choose a file to begin.",
    bg=COLORS["panel"],
    fg=COLORS["text"],
    font=(FONT, 10),
    anchor="w",
    justify="left",
    wraplength=650
)
file_label.grid(row=1, column=0, sticky="ew", pady=(8, 0))

make_button(
    file_card,
    "Browse Files",
    select_file,
    primary=True
).grid(row=0, column=1, rowspan=2, padx=(18, 0), sticky="e")


# ---------------- ACTION BUTTONS ----------------

action_card = tk.Frame(
    content,
    bg=COLORS["background"]
)
action_card.grid(row=2, column=0, sticky="ew", pady=(0, 16))

tk.Label(
    action_card,
    text="FILE ACTIONS",
    bg=COLORS["background"],
    fg=COLORS["muted"],
    font=(FONT, 9, "bold")
).pack(anchor="w", pady=(0, 9))

action_buttons = tk.Frame(action_card, bg=COLORS["background"])
action_buttons.pack(anchor="w")

register_button = make_button(
    action_buttons,
    "Register Original Hash",
    register_file
)
register_button.pack(side="left", padx=(0, 10))

verify_button = make_button(
    action_buttons,
    "Verify File Integrity",
    verify_file,
    primary=True
)
verify_button.pack(side="left")


# ---------------- HASH INFORMATION CARD ----------------

hash_card = tk.Frame(
    content,
    bg=COLORS["panel"],
    highlightbackground=COLORS["border"],
    highlightthickness=1,
    padx=20,
    pady=18
)
hash_card.grid(row=3, column=0, sticky="ew", pady=(0, 16))
hash_card.columnconfigure(0, weight=1)

tk.Label(
    hash_card,
    text="SHA-256 HASH INFORMATION",
    bg=COLORS["panel"],
    fg=COLORS["teal"],
    font=(FONT, 9, "bold")
).grid(row=0, column=0, sticky="w", pady=(0, 12))

tk.Label(
    hash_card,
    text="ORIGINAL REGISTERED HASH",
    bg=COLORS["panel"],
    fg=COLORS["muted"],
    font=(FONT, 8, "bold")
).grid(row=1, column=0, sticky="w")

original_hash_label = tk.Label(
    hash_card,
    text="Not checked",
    bg=COLORS["panel_light"],
    fg=COLORS["text"],
    font=("Consolas", 9),
    anchor="w",
    justify="left",
    wraplength=760,
    padx=12,
    pady=10
)
original_hash_label.grid(row=2, column=0, sticky="ew", pady=(5, 12))

tk.Label(
    hash_card,
    text="CURRENT FILE HASH",
    bg=COLORS["panel"],
    fg=COLORS["muted"],
    font=(FONT, 8, "bold")
).grid(row=3, column=0, sticky="w")

current_hash_label = tk.Label(
    hash_card,
    text="Not checked",
    bg=COLORS["panel_light"],
    fg=COLORS["text"],
    font=("Consolas", 9),
    anchor="w",
    justify="left",
    wraplength=760,
    padx=12,
    pady=10
)
current_hash_label.grid(row=4, column=0, sticky="ew", pady=(5, 0))


# ---------------- VERIFICATION STATUS ----------------

status_card = tk.Frame(
    content,
    bg=COLORS["panel"],
    highlightbackground=COLORS["border"],
    highlightthickness=1,
    padx=20,
    pady=15
)
status_card.grid(row=4, column=0, sticky="ew", pady=(0, 16))

tk.Label(
    status_card,
    text="VERIFICATION STATUS",
    bg=COLORS["panel"],
    fg=COLORS["muted"],
    font=(FONT, 8, "bold")
).pack(anchor="w")

status_label = tk.Label(
    status_card,
    text="Waiting for file selection",
    bg=COLORS["panel"],
    fg=COLORS["text"],
    font=(FONT, 11, "bold"),
    anchor="w",
    wraplength=760
)
status_label.pack(anchor="w", pady=(6, 0))


# ---------------- QUICK ACCESS ----------------

quick_access = tk.Frame(content, bg=COLORS["background"])
quick_access.grid(row=5, column=0, sticky="ew")

tk.Label(
    quick_access,
    text="QUICK ACCESS",
    bg=COLORS["background"],
    fg=COLORS["muted"],
    font=(FONT, 9, "bold")
).pack(anchor="w", pady=(0, 9))

quick_buttons = tk.Frame(quick_access, bg=COLORS["background"])
quick_buttons.pack(anchor="w")

make_button(
    quick_buttons,
    "Verify Multiple Files",
    verify_multiple_files
).pack(side="left", padx=(0, 10))

make_button(
    quick_buttons,
    "View Verification History",
    view_history
).pack(side="left")


# ---------------- FOOTER ----------------

tk.Label(
    content,
    text="File Integrity Verification System  |  SHA-256",
    bg=COLORS["background"],
    fg=COLORS["muted"],
    font=(FONT, 8)
).grid(row=6, column=0, sticky="w", pady=(22, 0))


root.mainloop()
