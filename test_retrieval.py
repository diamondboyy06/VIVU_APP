import sqlite3
import json

class ExpertSystem:
    def __init__(self, data_path='rules_clean.json'):
        try:
            with open(data_path, 'r', encoding='utf-8') as f:
                self.data = json.load(f)
        except Exception as e:
            self.data = {"P":[], "M":[], "X":[], "G":[], "T":[], "K":[], "V":[], "RULES":[]}

    def recommend(self, criteria):
        conn = sqlite3.connect('vivu_app.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM places WHERE status = 'active'")
        rows = cursor.fetchall()
        
        field_map = {
            'P': 'p_code', 'M': 'm_code', 'X': 'x_code', 
            'G': 'g_code', 'T': 't_code', 'K': 'k_code', 'V': 'v_code'
        }
        
        results = []
        for row in rows:
            d = dict(row)
            is_match = True
            for key, value in criteria.items():
                if value: 
                    if d.get(field_map.get(key)) != value:
                        is_match = False
                        break
            if is_match:
                results.append(d['id'])
        conn.close()
        return results

def test_all_places():
    conn = sqlite3.connect('vivu_app.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM places WHERE status = 'active'")
    places = cursor.fetchall()
    conn.close()

    es = ExpertSystem()
    failed = []
    for p in places:
        criteria = {
            'P': p['p_code'],
            'M': p['m_code'],
            'X': p['x_code'],
            'G': p['g_code'],
            'T': p['t_code'],
            'K': p['k_code'],
            'V': p['v_code']
        }
        results = es.recommend(criteria)
        if p['id'] not in results:
            failed.append(p['id'])
    
    if not failed:
        print("All places can be retrieved using their exact criteria.")
    else:
        print(f"Failed to retrieve {len(failed)} places: {failed}")

if __name__ == "__main__":
    test_all_places()
