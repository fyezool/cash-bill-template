import subprocess
import os
import json
import argparse
from num2words import num2words
import shutil

# --- UPDATED LaTeX Template in Landscape Format ---
LATEX_TEMPLATE = r"""
\documentclass[10pt, a4paper, landscape]{{article}}

\usepackage[
    a4paper,
    landscape,
    margin=1.5cm
]{{geometry}}
\usepackage{{helvet}}
\renewcommand{{\familydefault}}{{\sfdefault}}
\usepackage{{tabularx}}
\usepackage{{qrcode}}
\usepackage{{ragged2e}}
\usepackage{{array}}
\usepackage{{booktabs}}

\pagestyle{{empty}}
\setlength{{\parindent}}{{0pt}}

\begin{{document}}

% --- HEADER: MERCHANT INFORMATION (Centered Layout) ---
\begin{{center}}
    {{\Large\bfseries {company_name}}} \\
    \vspace{{2mm}}
    {{\small RegNo: {reg_no} | TIN: {tin_no} | MSIC Code: {msic_code}}} \\
    {{\small {company_address}}} \\
    {{\small Tel : {company_phones} Email : {company_email}}}
\end{{center}}

\vspace{{6mm}}

% --- CUSTOMER & SALES INFO ---
\noindent
\begin{{minipage}}[t]{{0.35\textwidth}}
    \begin{{flushleft}}
        \textbf{{Bill To:}} {customer_name} \\
        \textbf{{TEL:}} {customer_phone}
    \end{{flushleft}}
\end{{minipage}}%
\hfill%
\begin{{minipage}}[t]{{0.35\textwidth}}
    \begin{{flushright}}
        {{\large\bfseries CASH SALES}} \\[2mm]
        \begin{{tabular}}{{@{{}} r @{{\hspace{{3mm}}}} l @{{}}}}
             No. & {receipt_no} \\
             Date & {receipt_date} \\
             Payment Method & {payment_method}
        \end{{tabular}}
    \end{{flushright}}
\end{{minipage}}

\vspace{{6mm}}

% --- ITEMS TABLE ---
\bgroup
\renewcommand{{\arraystretch}}{{1.2}}
\begin{{tabularx}}{{\textwidth}}{{|
    >{{\centering}}p{{0.8cm}}|
    X|
    >{{\centering}}p{{1.0cm}}|
    >{{\centering}}p{{1.0cm}}|
    >{{\centering}}p{{1.5cm}}|
    >{{\centering}}p{{1.5cm}}|
    >{{\centering\arraybackslash}}p{{1.8cm}}|
}}
\hline
\textbf{{NO}} & \textbf{{DESCRIPTION}} & \textbf{{QTY}} & \textbf{{UOM}} & \textbf{{U. PRICE}} & \textbf{{DISCOUNT}} & \textbf{{AMOUNT}} \\
\hline
{items_table}
\hline
\end{{tabularx}}
\egroup

\vspace{{8mm}}

% --- BOTTOM SECTION: AMOUNT IN WORDS, PAYMENT INFO, AND TOTALS ---
\noindent
\begin{{minipage}}[t]{{0.45\textwidth}}
    \begin{{flushleft}}
        \textit{{{amount_in_words}}} \\[4mm]

        Payment made payable to \textbf{{{company_name}}} \\
        {bank_name} \\
        A/C No : \textbf{{{bank_account}}} \\
        Good sold are not refundable.
    \end{{flushleft}}
\end{{minipage}}%
\hfill%
\begin{{minipage}}[t]{{0.45\textwidth}}
    \begin{{flushright}}
        \begin{{tabular}}{{l r}}
            TOTAL AMOUNT & {total_amount:.2f} \\
            ROUNDING ADJ & {rounding_adj:.2f} \\
            \hline
            \textbf{{NET AMOUNT}} & \textbf{{RM \hspace{{10mm}} {net_amount:.2f}}} \\
        \end{{tabular}}
    \end{{flushright}}
\end{{minipage}}

\vspace{{8mm}}

% --- QR CODE AND FOOTER ---
\noindent
\begin{{minipage}}[b]{{0.25\textwidth}}
    \qrcode[height=2.5cm]{{Payment made payable to {company_name}, Bank: {bank_name}, A/C No: {bank_account}}}
\end{{minipage}}%
\hfill%
\begin{{minipage}}[b]{{0.65\textwidth}}
    \begin{{flushright}}
        \textit{{This is a computer generated receipt,}} \\
        \textbf{{no signature is required}} \\
        \vspace{{3mm}}
        \rule{{0.6\textwidth}}{{0.4pt}} \\
        \textbf{{{company_name}}}
    \end{{flushright}}
\end{{minipage}}

\end{{document}}
"""

def sanitize_latex(text):
    """Escape special LaTeX characters in text."""
    if not isinstance(text, str):
        return text
    replacements = {
        '\\': r'\textbackslash{}',
        '&': r'\&',
        '%': r'\%',
        '$': r'\$',
        '#': r'\#',
        '_': r'\_',
        '{': r'\{',
        '}': r'\}',
        '~': r'\textasciitilde{}',
        '^': r'\textasciicircum{}'
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    return text

def generate_receipt_pdf(data, output_filename):
    """Generate a PDF receipt from the provided data."""
    # Handle backward compatibility
    if 'tax_id' in data and 'tin_no' not in data:
        data['tin_no'] = data.pop('tax_id')

    # Sanitize all text data for LaTeX
    sanitized_data = {k: sanitize_latex(v) for k, v in data.items() if k != 'items'}

    # Generate items table
    items_table_rows = []
    total_amount = 0.0

    for i, item in enumerate(data['items'], 1):
        amount = item['qty'] * item['u_price']
        total_amount += amount

        # Handle discount display
        discount_str = f"{item['discount']:.2f}" if 'discount' in item and item['discount'] > 0 else ""

        row = (f"{i} & "
               f"{sanitize_latex(item['desc'])} & "
               f"{item['qty']:.2f} & "
               f"{sanitize_latex(item['uom'])} & "
               f"{item['u_price']:.2f} & "
               f"{discount_str} & "
               f"{amount:.2f} \\\\")
        items_table_rows.append(row)

    sanitized_data['items_table'] = "\n".join(items_table_rows)

    # Calculate totals
    rounding_adj = data.get('rounding_adj', 0.0)
    sanitized_data['total_amount'] = total_amount
    sanitized_data['rounding_adj'] = rounding_adj
    sanitized_data['net_amount'] = total_amount + rounding_adj

    # Generate amount in words if not provided
    if 'amount_in_words' not in sanitized_data or not sanitized_data['amount_in_words'].strip():
        integer_part = int(sanitized_data['net_amount'])
        words = num2words(integer_part).upper().replace("-", " ")
        sanitized_data['amount_in_words'] = f"MALAYSIAN RINGGIT {words} ONLY"

    # Generate LaTeX content
    latex_content = LATEX_TEMPLATE.format(**sanitized_data)

    # Create temporary directory for LaTeX compilation
    temp_dir = "/app/temp"
    os.makedirs(temp_dir, exist_ok=True)

    base_filename = "receipt"
    tex_filename = os.path.join(temp_dir, f"{base_filename}.tex")

    # Write LaTeX file
    with open(tex_filename, 'w', encoding='utf-8') as f:
        f.write(latex_content)

    print(f"Generating PDF: {output_filename}...")

    # Compile LaTeX to PDF (run twice for proper formatting)
    command = ["pdflatex", "-interaction=nonstopmode", f"-output-directory={temp_dir}", tex_filename]

    try:
        # First compilation
        subprocess.run(command, check=True, capture_output=True, text=True, encoding='utf-8')
        # Second compilation (for references, QR codes, etc.)
        subprocess.run(command, check=True, capture_output=True, text=True, encoding='utf-8')

        # Move the generated PDF to the output location
        shutil.move(os.path.join(temp_dir, f"{base_filename}.pdf"), output_filename)
        print(f"Successfully created {output_filename}")

    except subprocess.CalledProcessError as e:
        print(f"ERROR: LaTeX compilation failed.")

        # Try to read the log file for debugging
        log_path = os.path.join(temp_dir, f"{base_filename}.log")
        if os.path.exists(log_path):
            with open(log_path, 'r', encoding='utf-8') as log_file:
                print(f"--- LaTeX Log ---\n{log_file.read()}\n--- End Log ---")
        else:
            print(f"Stdout: {e.stdout}")
            print(f"Stderr: {e.stderr}")

    finally:
        # Clean up temporary files
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate a PDF receipt from a JSON data file.")
    parser.add_argument("--data", type=str, required=True, help="Path to the JSON data file.")
    args = parser.parse_args()

    # Load receipt data
    with open(args.data, 'r', encoding='utf-8') as f:
        receipt_data = json.load(f)

    # Ensure output directory exists
    output_dir = "/app/output"
    os.makedirs(output_dir, exist_ok=True)

    # Create safe filename from receipt number
    safe_receipt_no = receipt_data['receipt_no'].replace('/', '_').replace('\\', '_')
    output_pdf_file = os.path.join(output_dir, f"Receipt_{safe_receipt_no}.pdf")

    # Generate the PDF
    generate_receipt_pdf(receipt_data, output_pdf_file)
