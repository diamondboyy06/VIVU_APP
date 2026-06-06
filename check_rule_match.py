import sqlite3
import re

def check_rule_matches_columns():
    conn = sqlite3.connect('vivu_app.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM places")
    places = cursor.fetchall()
    conn.close()

    field_map = {
        'P': 'p_code', 'M': 'm_code', 'X': 'x_code', 
        'G': 'g_code', 'T': 't_code', 'K': 'k_code', 'V': 'v_code'
    }

    errors = []
    for p in places:
        rule = p['logic_rule']
        # Extract codes from rule, e.g., (P1 ∧ M1 ∧ X2 ∧ G1 ∧ T1 ∧ K1 ∧ V2) -> Q1
        codes_in_rule = re.findall(r'[PMXGTKV]\d+', rule)
        
        # We expect 7 codes in the premise
        expected_codes = {
            'P': p['p_code'], 'M': p['m_code'], 'X': p['x_code'],
            'G': p['g_code'], 'T': p['t_code'], 'K': p['k_code'], 'V': p['v_code']
        }
        
        for code in codes_in_rule:
            prefix = code[0]
            if prefix in expected_codes:
                if expected_codes[prefix] != code:
                    errors.append({
                        "id": p['id'],
                        "name": p['name'],
                        "category": prefix,
                        "code_in_rule": code,
                        "code_in_column": expected_codes[prefix]
                    })
    
    if not errors:
        print("All rules match their respective columns.")
    else:
        print(f"Found {len(errors)} mismatches between rule string and columns:")
        for err in errors:
            print(f"Place ID {err['id']} ({err['name']}): Category {err['category']} has '{err['code_in_rule']}' in rule but '{err['code_in_column']}' in column.")

if __name__ == "__main__":
    check_rule_matches_columns()
