import csv
import sys

def generate_latex():
    csv_path = 'locations.csv'
    db_path = 'database.py'
    
    data_items = []
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.reader(f, delimiter=';')
        for row in reader:
            if len(row) < 12: continue
            qid, name, address, p, m, x, g, t, k, v, logic, natural = [r.replace('"', '\\"') for r in row[:12]]
            picture = f"uploads/{qid}.jpg"
            data_items.append(f'            ("{name}", "{address}", "admin1", "{picture}", "{natural}", "Đi Ăn", "{p}", "{m}", "{x}", "{g}", "{t}", "{k}", "{v}", "{logic}", "{natural}", "active")')
    
    new_list_code = "danh_sach_mau = [\n" + ",\n".join(data_items) + "\n        ]"
    
    with open(db_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Tìm đoạn danh_sach_mau cũ để thay thế
    import re
    # Pattern to match from 'danh_sach_mau = [' to the closing ']'
    pattern = r'danh_sach_mau = \[\s*# --- ĐI ĂN.*?        \]'
    
    # If standard pattern not found, look for simpler one
    if not re.search(pattern, content, re.S):
        pattern = r'danh_sach_mau = \[.*?\]'

    new_content = re.sub(pattern, new_list_code, content, flags=re.S)
    
    # Cập nhật cả câu lệnh INSERT để khớp với số lượng cột mới (16 cột)
    insert_pattern = r'cursor\.execute\(\'\'\'\s*INSERT INTO places \(.*?\)\s*VALUES \(.*?\)\s*\'\'\', item\)'
    new_insert = """cursor.execute('''
                INSERT INTO places (
                    name, address, creator, picture, describe, type,
                    p_code, m_code, x_code, g_code, t_code, k_code, v_code,
                    logic_rule, natural_rule, status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', item)"""
    
    new_content = re.sub(insert_pattern, new_insert, new_content, flags=re.S)

    with open(db_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    print("Successfully hardcoded 200 locations into database.py")

if __name__ == "__main__":
    generate_latex()
