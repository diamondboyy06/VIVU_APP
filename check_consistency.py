import sqlite3
import json

def check_codes_consistency():
    with open('rules_clean.json', 'r', encoding='utf-8') as f:
        rules_data = json.load(f)
    
    valid_codes = {}
    for cat in ['P', 'M', 'X', 'G', 'T', 'K', 'V']:
        valid_codes[cat] = {opt['id'] for opt in rules_data.get(cat, [])}
    
    conn = sqlite3.connect('vivu_app.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM places WHERE status = 'active'")
    places = cursor.fetchall()
    conn.close()

    field_map = {
        'P': 'p_code', 'M': 'm_code', 'X': 'x_code', 
        'G': 'g_code', 'T': 't_code', 'K': 'k_code', 'V': 'v_code'
    }

    inconsistent = []
    for p in places:
        for cat, col in field_map.items():
            val = p[col]
            if val and val not in valid_codes[cat]:
                inconsistent.append({
                    "id": p['id'],
                    "name": p['name'],
                    "category": cat,
                    "invalid_value": val
                })
    
    if not inconsistent:
        print("All codes in 'places' table are valid according to rules_clean.json.")
    else:
        print(f"Found {len(inconsistent)} inconsistencies:")
        for inc in inconsistent:
            print(f"Place ID {inc['id']} ({inc['name']}): Category {inc['category']} has invalid code '{inc['invalid_value']}'")

if __name__ == "__main__":
    check_codes_consistency()
