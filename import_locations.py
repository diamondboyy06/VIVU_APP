import sqlite3
import csv
import os

# Hàm import_locations: Nhập dữ liệu địa điểm từ file CSV vào cơ sở dữ liệu SQLite
def import_locations(csv_path):
    # Kiểm tra sự tồn tại của file CSV trước khi xử lý
    if not os.path.exists(csv_path):
        print(f"Lỗi: Không tìm thấy file {csv_path}!")
        return

    conn = sqlite3.connect('vivu_app.db')
    cursor = conn.cursor()

    try:
        # Danh sách các bảng mã (encoding) cần thử để đọc file CSV tiếng Việt chính xác
        # Thử utf-8-sig (Excel UTF-8) trước, sau đó là utf-8 và các bảng mã khác
        encoding_to_try = ['utf-8-sig', 'utf-8', 'cp1252', 'windows-1258']
        data_rows = []
        
        # Thử từng bảng mã cho đến khi đọc được dữ liệu
        for enc in encoding_to_try:
            try:
                with open(csv_path, 'r', encoding=enc) as f:
                    first_line = f.readline()
                    if not first_line: 
                        continue
                    f.seek(0)
                    
                    # Tự động nhận diện dấu phân cách (delimiter) là ';' hoặc ',' hoặc '\t'
                    dialect = ';' if ';' in first_line else (',' if ',' in first_line else '\t')
                    
                    reader = csv.reader(f, delimiter=dialect)
                    header = next(reader) # Đọc dòng tiêu đề
                    data_rows = list(reader) # Chuyển đổi thành list dữ liệu
                    print(f"[*] Đọc thành công với bảng mã {enc} và dấu phân cách '{dialect}'")
                    break
            except:
                continue
        
        # Nếu không có dữ liệu sau khi thử tất cả bảng mã
        if not data_rows:
            print("[-] Không tìm thấy dữ liệu để nhập.")
            return

        count = 0
        # Duyệt qua từng dòng dữ liệu từ CSV
        for row in data_rows:
            # Đảm bảo dòng có đủ số cột tối thiểu
            if len(row) < 11: 
                continue
            
            # Kiểm tra và bỏ qua nếu dòng này là dòng tiêu đề (Header) dựa trên cột đầu tiên
            id_val = row[0].strip().upper()
            if "ID" in id_val or "KÝ HIỆU" in id_val or "KÍ HIỆU" in id_val:
                print(f"[SKIP] Bỏ qua dòng tiêu đề: {row[0]}")
                continue
            
            # Ánh xạ dữ liệu từ các cột của CSV
            # Cấu trúc giả định: ID(Qn); Tên; Địa chỉ; P; M; X; G; T; K; V; Luật logic; Luật tự nhiên
            qn_id = row[0]
            name = row[1]
            address = row[2]
            p_code = row[3]
            m_code = row[4]
            x_code = row[5]
            g_code = row[6]
            t_code = row[7]
            k_code = row[8]
            v_code = row[9]
            logic = row[10]
            natural = row[11] if len(row) > 11 else ""

            # Kiểm tra xem địa điểm theo tên đã tồn tại trong database chưa
            cursor.execute("SELECT id FROM places WHERE name = ?", (name,))
            res = cursor.fetchone()
            
            if res:
                # Nếu đã tồn tại: Cập nhật thông tin chuyên gia cho địa điểm này
                print(f"[UPDATE] Đang cập nhật: {name}")
                cursor.execute("""
                    UPDATE places SET 
                    p_code=?, m_code=?, x_code=?, g_code=?, t_code=?, k_code=?, v_code=?, logic_rule=?, natural_rule=?, status='active'
                    WHERE id=?
                """, (p_code, m_code, x_code, g_code, t_code, k_code, v_code, logic, natural, res[0]))
            else:
                # Nếu chưa tồn tại: Thêm mới địa điểm vào hệ thống
                print(f"[INSERT] Đang thêm mới: {name}")
                # Tạo một ảnh mẫu ngẫu nhiên dựa trên số thứ tự
                img_default = f"https://picsum.photos/800/600?{count}"
                cursor.execute("""
                    INSERT INTO places 
                    (name, address, creator, picture, describe, type, p_code, m_code, x_code, g_code, t_code, k_code, v_code, logic_rule, natural_rule, status)
                    VALUES (?, ?, 'admin1', ?, ?, 'Đi Ăn', ?, ?, ?, ?, ?, ?, ?, ?, ?, 'active')
                """, (name, address, img_default, f"Địa điểm {name} tại {address}", p_code, m_code, x_code, g_code, t_code, k_code, v_code, logic, natural))
            
            count += 1

        # Lưu thay đổi vào database
        conn.commit()
        print(f"[SUCCESS] Đã hoàn thành nhập/cập nhật {count} địa điểm.")
        
    except Exception as e:
        # Xử lý các lỗi phát sinh trong quá trình import
        print(f"[ERROR] Lỗi trong quá trình import: {e}")
    finally:
        conn.close()

# Điểm khởi chạy của script khi chạy độc lập
if __name__ == "__main__":
    import_locations('locations.csv')
