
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
            fg="black"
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
            fg="blue"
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
                fg="green"
            )

        else:

            status = "MODIFIED"

            status_label.config(
                text="Status: MODIFIED - File has been changed",
                fg="red"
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
            fg="red"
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
# DISPLAY MULTIPLE FILE RESULTS
# --------------------------------------------------

def show_batch_results(results):

    results_window = tk.Toplevel(root)

    results_window.title(
        "Multiple File Verification Results"
    )

    results_window.geometry("1100x550")
    results_window.minsize(750, 400)

    heading = tk.Label(
        results_window,
        text="Multiple File Verification Results",
        font=("Arial", 17, "bold")
    )
    heading.pack(pady=12)

    unchanged_count = sum(
        1 for item in results
        if item["status"] == "UNMODIFIED"
    )

    modified_count = sum(
        1 for item in results
        if item["status"] == "MODIFIED"
    )

    not_registered_count = sum(
        1 for item in results
        if item["status"] == "NOT REGISTERED"
    )

    error_count = sum(
        1 for item in results
        if item["status"] == "ERROR"
    )

    summary = (
        f"Total Files: {len(results)}     "
        f"Unmodified: {unchanged_count}     "
        f"Modified: {modified_count}     "
        f"Not Registered: {not_registered_count}     "
        f"Errors: {error_count}"
    )

    summary_label = tk.Label(
        results_window,
        text=summary,
        font=("Arial", 10, "bold"),
        wraplength=1000
    )
    summary_label.pack(pady=8)

    table_frame = tk.Frame(results_window)

    table_frame.pack(
        fill="both",
        expand=True,
        padx=12,
        pady=10
    )

    columns = (
        "file_name",
        "status",
        "original_hash",
        "current_hash"
    )

    tree = ttk.Treeview(
        table_frame,
        columns=columns,
        show="headings"
    )

    tree.heading("file_name", text="File Name")
    tree.heading("status", text="Verification Status")
    tree.heading("original_hash", text="Original SHA-256")
    tree.heading("current_hash", text="Current SHA-256")

    tree.column("file_name", width=160, minwidth=120)
    tree.column("status", width=140, minwidth=120)
    tree.column("original_hash", width=350, minwidth=250)
    tree.column("current_hash", width=350, minwidth=250)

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

    tree.tag_configure("unchanged", foreground="green")
    tree.tag_configure("modified", foreground="red")
    tree.tag_configure("not_registered", foreground="orange")
    tree.tag_configure("error", foreground="red")

    for item in results:

        status = item["status"]

        if status == "UNMODIFIED":
            tag = "unchanged"
        elif status == "MODIFIED":
            tag = "modified"
        elif status == "NOT REGISTERED":
            tag = "not_registered"
        else:
            tag = "error"

        tree.insert(
            "",
            "end",
            values=(
                item["file_name"],
                status,
                item["original_hash"],
                item["current_hash"]
            ),
            tags=(tag,)
        )

    # Export buttons
    export_frame = tk.Frame(results_window)
    export_frame.pack(pady=8)

    csv_button = tk.Button(
        export_frame,
        text="Export CSV",
        command=lambda: export_csv(
            results,
            "Multiple File Verification Report"
        ),
        width=15
    )
    csv_button.pack(side="left", padx=8)

    pdf_button = tk.Button(
        export_frame,
        text="Export PDF",
        command=lambda: export_pdf(
            results,
            "Multiple File Verification Report"
        ),
        width=15
    )
    pdf_button.pack(side="left", padx=8)

    close_button = tk.Button(
        export_frame,
        text="Close",
        command=results_window.destroy,
        width=15
    )
    close_button.pack(side="left", padx=8)


# --------------------------------------------------
# VIEW VERIFICATION HISTORY
# --------------------------------------------------

def view_history():

    history = load_history()

    history_window = tk.Toplevel(root)

    history_window.title("Verification History")
    history_window.geometry("1100x520")
    history_window.minsize(750, 350)

    heading = tk.Label(
        history_window,
        text="File Verification History",
        font=("Arial", 17, "bold")
    )
    heading.pack(pady=12)

    table_frame = tk.Frame(history_window)

    table_frame.pack(
        fill="both",
        expand=True,
        padx=12,
        pady=10
    )

    columns = (
        "file_name",
        "date_time",
        "status",
        "original_hash",
        "current_hash"
    )

    tree = ttk.Treeview(
        table_frame,
        columns=columns,
        show="headings"
    )

    tree.heading("file_name", text="File Name")
    tree.heading("date_time", text="Date and Time")
    tree.heading("status", text="Status")
    tree.heading("original_hash", text="Original SHA-256")
    tree.heading("current_hash", text="Current SHA-256")

    tree.column("file_name", width=140)
    tree.column("date_time", width=170)
    tree.column("status", width=130)
    tree.column("original_hash", width=300)
    tree.column("current_hash", width=300)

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

    tree.tag_configure("unchanged", foreground="green")
    tree.tag_configure("modified", foreground="red")
    tree.tag_configure("other", foreground="orange")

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

        empty_label = tk.Label(
            history_window,
            text="No verification history available.",
            font=("Arial", 11)
        )
        empty_label.pack(pady=5)

    button_frame = tk.Frame(history_window)
    button_frame.pack(pady=10)

    # Export complete history
    csv_button = tk.Button(
        button_frame,
        text="Export CSV",
        command=lambda: export_csv(
            history,
            "Complete File Verification History"
        ),
        width=15
    )
    csv_button.pack(side="left", padx=8)

    pdf_button = tk.Button(
        button_frame,
        text="Export PDF",
        command=lambda: export_pdf(
            history,
            "Complete File Verification History"
        ),
        width=15
    )
    pdf_button.pack(side="left", padx=8)

    clear_button = tk.Button(
        button_frame,
        text="Clear History",
        command=lambda: clear_history(history_window),
        width=15
    )
    clear_button.pack(side="left", padx=8)

    close_button = tk.Button(
        button_frame,
        text="Close",
        command=history_window.destroy,
        width=15
    )
    close_button.pack(side="left", padx=8)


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
# MAIN APPLICATION WINDOW
# --------------------------------------------------

root = tk.Tk()

root.title(
    "File Integrity Verification System Using SHA-256"
)

root.geometry("750x570")
root.minsize(650, 500)

title_label = tk.Label(
    root,
    text="File Integrity Verification System",
    font=("Arial", 20, "bold")
)
title_label.pack(pady=18)

subtitle_label = tk.Label(
    root,
    text="Using SHA-256 Cryptographic Hash Algorithm",
    font=("Arial", 11)
)
subtitle_label.pack(pady=3)

# File selection
select_button = tk.Button(
    root,
    text="Select File",
    command=select_file,
    width=20
)
select_button.pack(pady=12)

file_label = tk.Label(
    root,
    text="No file selected",
    font=("Arial", 10),
    wraplength=650
)
file_label.pack(pady=5)

# Registration and single-file verification
button_frame = tk.Frame(root)
button_frame.pack(pady=12)

register_button = tk.Button(
    button_frame,
    text="Register File",
    command=register_file,
    width=18
)
register_button.grid(row=0, column=0, padx=8)

verify_button = tk.Button(
    button_frame,
    text="Verify File",
    command=verify_file,
    width=18
)
verify_button.grid(row=0, column=1, padx=8)

# Hash display
hash_frame = tk.LabelFrame(
    root,
    text="Hash Information",
    padx=12,
    pady=12
)
hash_frame.pack(
    fill="x",
    padx=25,
    pady=12
)

original_hash_label = tk.Label(
    hash_frame,
    text="Original SHA-256: Not checked",
    anchor="w",
    justify="left",
    wraplength=650
)
original_hash_label.pack(fill="x", pady=8)

current_hash_label = tk.Label(
    hash_frame,
    text="Current SHA-256: Not checked",
    anchor="w",
    justify="left",
    wraplength=650
)
current_hash_label.pack(fill="x", pady=8)

status_label = tk.Label(
    root,
    text="Status: Waiting for file selection",
    font=("Arial", 11, "bold"),
    fg="black",
    wraplength=650
)
status_label.pack(pady=12)

# Additional features
features_frame = tk.LabelFrame(
    root,
    text="Additional Features",
    padx=10,
    pady=12
)
features_frame.pack(
    fill="x",
    padx=25,
    pady=10
)

batch_button = tk.Button(
    features_frame,
    text="Verify Multiple Files",
    command=verify_multiple_files,
    width=22
)
batch_button.pack(pady=6)

history_button = tk.Button(
    features_frame,
    text="View Verification History",
    command=view_history,
    width=22
)
history_button.pack(pady=6)

root.mainloop()
