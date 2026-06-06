import sqlite3
import csv
import os

def import_data():
    db_path = 'vivu_app.db'
    csv_path = 'locations.csv'
    img_dir = 'assets/uploads'
    
    if not os.path.exists(csv_path):
        print(f"[ERROR] Không tìm thấy file {csv_path}")
        return

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Xóa dữ liệu cũ trong bảng places để tránh trùng lặp và reset counter
    cursor.execute("DELETE FROM places")
    cursor.execute("DELETE FROM sqlite_sequence WHERE name='places'")
    
    # Đọc dữ liệu từ file CSV
    # Cấu trúc: QID;Name;Address;P;M;X;G;T;K;V;LogicRule;NaturalRule
    with open(csv_path, 'r', encoding='utf-8-sig') as f:
        reader = csv.reader(f, delimiter=';')
        count = 0
        for row in reader:
            if not row or len(row) < 12:
                continue
                
            qid = row[0].strip()
            name = row[1].strip()
            address = row[2].strip()
            p_code = row[3].strip()
            m_code = row[4].strip()
            x_code = row[5].strip()
            g_code = row[6].strip()
            t_code = row[7].strip()
            k_code = row[8].strip()
            v_code = row[9].strip()
            logic_rule = row[10].strip()
            natural_rule = row[11].strip()
            
            # Tìm file ảnh tương ứng (thử các đuôi phổ biến)
            picture = ""
            for ext in ['.jpg', '.png', '.jpeg', '.webp']:
                if os.path.exists(os.path.join(img_dir, f"{qid}{ext}")):
                    picture = f"uploads/{qid}{ext}"
                    break
            
            # Nếu không tìm thấy ảnh cụ thể, để mặc định ảnh Q1 hoặc trống
            if not picture:
                picture = f"uploads/{qid}.jpg"

            # Thêm vào database
            cursor.execute('''
                INSERT INTO places (
                    name, address, creator, picture, describe, type,
                    p_code, m_code, x_code, g_code, t_code, k_code, v_code,
                    logic_rule, natural_rule, status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                name, address, 'admin1', picture, natural_rule, 'Đi Ăn',
                p_code, m_code, x_code, g_code, t_code, k_code, v_code,
                logic_rule, natural_rule, 'active'
            ))
            count += 1
            
    conn.commit()
    conn.close()
    print(f"[SUCCESS] Đã nạp thành công {count} địa điểm vào cơ sở dữ liệu.")

if __name__ == "__main__":
    import_data()
