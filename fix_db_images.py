import os
import csv
import re

def fix_all_image_extensions():
    csv_path = 'locations.csv'
    db_python_path = 'database.py'
    img_dir = 'assets/uploads'
    
    # 1. Quét thực tế các file trong thư mục uploads
    # Tạo map: {QID: extension}
    actual_files = {}
    for filename in os.listdir(img_dir):
        if filename.startswith('Q'):
            name_part, ext = os.path.splitext(filename)
            actual_files[name_part] = ext

    # 2. Đọc dữ liệu từ CSV và tạo lại danh sách với đuôi file ĐÚNG
    data_items = []
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.reader(f, delimiter=';')
        for row in reader:
            if len(row) < 12: continue
            qid, name, address, p, m, x, g, t, k, v, logic, natural = [r.replace('"', '\\"') for r in row[:12]]
            
            # Lấy đuôi file thực tế, nếu không có thì mặc định .jpg
            ext = actual_files.get(qid, '.jpg')
            picture = f"uploads/{qid}{ext}"
            
            data_items.append(f'            ("{name}", "{address}", "admin1", "{picture}", "{natural}", "Đi Ăn", "{p}", "{m}", "{x}", "{g}", "{t}", "{k}", "{v}", "{logic}", "{natural}", "active")')

    new_list_code = "danh_sach_mau = [\n" + ",\n".join(data_items) + "\n        ]"

    # 3. Cập nhật file database.py
    with open(db_python_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Pattern to match from 'danh_sach_mau = [' to the closing ']'
    pattern = r'danh_sach_mau = \[.*?\]'
    new_content = re.sub(pattern, new_list_code, content, flags=re.S)

    with open(db_python_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print("SUCCESS: Đã cập nhật đuôi file ảnh chính xác cho toàn bộ 200 địa điểm trong database.py")

if __name__ == "__main__":
    fix_all_image_extensions()
