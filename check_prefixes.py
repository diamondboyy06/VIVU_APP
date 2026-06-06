import sqlite3

def check_prefixes():
    conn = sqlite3.connect('vivu_app.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM places")
    places = cursor.fetchall()
    conn.close()

    field_prefix_map = {
        'p_code': 'P',
        'm_code': 'M',
        'x_code': 'X',
        'g_code': 'G',
        't_code': 'T',
        'k_code': 'K',
        'v_code': 'V'
    }

    errors = []
    for p in places:
        for col, prefix in field_prefix_map.items():
            val = p[col]
            if val and not val.startswith(prefix):
                errors.append({
                    "id": p['id'],
                    "name": p['name'],
                    "column": col,
                    "value": val
                })
    
    if not errors:
        print("All codes have correct prefixes.")
    else:
        print(f"Found {len(errors)} prefix errors:")
        for err in errors:
            print(f"Place ID {err['id']} ({err['name']}): Column {err['column']} has value '{err['value']}' (expected prefix {field_prefix_map[err['column']]})")

if __name__ == "__main__":
    check_prefixes()
