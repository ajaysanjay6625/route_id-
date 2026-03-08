#!/usr/bin/env python3
from flask import Flask, render_template, request, jsonify
import pandas as pd
import re
import os

# --> Change this path if your Excel file is in a different location
EXCEL_PATH = r"C:\Users\ajays\OneDrive\Desktop\route id.xlsx"

app = Flask(__name__, static_folder='static', template_folder='templates')


def normalize_pc(pc: str) -> str:
    """Remove spaces/dashes and uppercase for comparison."""
    if pc is None:
        return ""
    pc = str(pc)
    return re.sub(r"[\s\-]+", "", pc).upper()


def load_mapping(path):
    """Load Excel and build normalized postal -> {postal, route} mapping.
       Auto-detects common column names, falls back to first two columns.
    """
    if not os.path.exists(path):
        print(f"WARNING: Excel file not found at {path}. Starting with empty mapping.")
        return {}

    df = pd.read_excel(path, dtype=str)
    cols = [c.lower() for c in df.columns]

    def find_col(key_words, default_index=None):
        for i, c in enumerate(cols):
            for kw in key_words:
                if kw in c:
                    return df.columns[i]
        if default_index is not None and default_index < len(df.columns):
            return df.columns[default_index]
        return None

    postal_col = find_col(['postal', 'postcode', 'zip', 'zip code'], default_index=0)
    route_col = find_col(['route', 'route id', 'routeid', 'id'], default_index=1)

    if postal_col is None or route_col is None:
        postal_col = df.columns[0]
        route_col = df.columns[1] if len(df.columns) > 1 else df.columns[0]

    mapping = {}
    for _, row in df.iterrows():
        pc = str(row[postal_col]) if pd.notna(row[postal_col]) else ''
        rid = str(row[route_col]) if pd.notna(row[route_col]) else ''
        norm = normalize_pc(pc)
        if norm:
            mapping[norm] = {'postal': pc, 'route': rid}

    print(f"Loaded {len(mapping)} mappings from Excel ({path})")
    return mapping


MAPPING = load_mapping(EXCEL_PATH)


def extract_postal_and_route(text):
    """Try to extract a postal code from free-form text (using regex + matching
       against Excel list). Prioritizes Canadian postal codes (A1A 1A1).
       Returns (postal, route) or (None, None).
    """
    if not text:
        return None, None
    text = str(text)

    # 1) Prioritize Canadian postal-code pattern (A1A 1A1 or A1A1A1)
    canada_re = re.compile(r'([A-Za-z]\d[A-Za-z][ \-]?\d[A-Za-z]\d)', re.IGNORECASE)
    for match in canada_re.findall(text):
        n = normalize_pc(match)
        if n in MAPPING:
            e = MAPPING[n]
            return e['postal'], e['route']

    # 2) candidate tokens (alphanumeric, allow space/dash) — fallback heuristic
    tokens = re.findall(r"[A-Za-z0-9][A-Za-z0-9\-\s]{1,12}[A-Za-z0-9]", text)
    # also capture short numeric-only sequences (ZIP-like) as a last resort
    tokens += re.findall(r"\d{3,6}", text)

    for t in tokens:
        n = normalize_pc(t)
        if n in MAPPING:
            e = MAPPING[n]
            return e['postal'], e['route']

    # 3) fallback: look for any known postal as substring (normalized)
    text_norm = normalize_pc(text)
    for pc_norm, e in MAPPING.items():
        if pc_norm in text_norm or text_norm in pc_norm:
            return e['postal'], e['route']

    return None, None


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/lookup', methods=['POST'])
def lookup():
    data = request.get_json(force=True)
    q = data.get('q', '') if isinstance(data, dict) else ''
    postal, route = extract_postal_and_route(q)
    if postal:
        return jsonify({'found': True, 'postal_code': postal, 'route_id': route})
    return jsonify({'found': False, 'message': 'Postal code not found.'}), 404


if __name__ == '__main__':
    # Runs on http://127.0.0.1:5000
    app.run(debug=True)
