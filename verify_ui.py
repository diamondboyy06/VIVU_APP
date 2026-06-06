import sqlite3
import json

def verify_ui_reachability():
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

    unreachable = []
    for p in places:
        is_reachable = True
        reasons = []
        for cat, col in field_map.items():
            val = p[col]
            if val not in valid_codes[cat]:
                is_reachable = False
                reasons.append(f"{cat}:{val}")
        
        if not is_reachable:
            unreachable.append({
                "id": p['id'],
                "name": p['name'],
                "reasons": reasons
            })
    
    if not unreachable:
        print("Success: All 200 places are now UI-reachable.")
    else:
        print(f"Failure: {len(unreachable)} places are still unreachable:")
        for u in unreachable:
            print(f"Place ID {u['id']} ({u['name']}): {', '.join(u['reasons'])}")

if __name__ == "__main__":
    verify_ui_reachability()
