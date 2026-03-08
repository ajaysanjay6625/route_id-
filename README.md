Quick start — Route ID lookup + 3"x1" printable label

Requirements
- Python 3.8+
- Excel file with postal codes and route IDs (default path used in app: `C:\Users\ajays\OneDrive\Desktop\route id.xlsx`)

Install & run
1. Create a venv and activate (Windows PowerShell):
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
2. Install deps:
   pip install -r requirements.txt
3. Run the app:
   python app.py
4. Open http://127.0.0.1:5000 in a browser.

Usage
- Type or scan a full address or postal code into the search box.
- The app extracts postal codes (regex + matches Excel) and finds the Route ID.
- Click "Print Label" to open the print dialog. The page is styled to print a 3in x 1in label.

Notes / tips
- Barcode scanners normally act as a keyboard and send Enter after the scan — the input is auto-focused.
- If your Excel columns use non-standard names, edit `EXCEL_PATH` or change the column-detection logic in `app.py`.
- For accurate label printing, use 100% scale and disable headers/footers in the browser print dialog.
