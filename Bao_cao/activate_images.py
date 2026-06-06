import re

main_path = r'D:\HK2_25_26\nhap mon tri tue nhan tao\py_he_chuyen_gia\Bao_cao\main.tex'

with open(main_path, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Cập nhật graphicspath trong preamble (nếu có) hoặc thêm mới
if '\\graphicspath' in content:
    content = re.sub(r'\\graphicspath\{.*\d*\}', r'\\graphicspath{{image/}}', content)
else:
    # Chèn vào sau \usepackage{graphicx}
    content = content.replace('\\usepackage{graphicx}', '\\usepackage{graphicx}\n\\graphicspath{{image/}}')

# 2. Bỏ dấu comment cho TOÀN BỘ các dòng \includegraphics
# Tìm các dòng dạng: % \includegraphics... và đổi thành \includegraphics...
new_content = re.sub(r'%\s*\\includegraphics', r'\\includegraphics', content)

with open(main_path, 'w', encoding='utf-8') as f:
    f.write(new_content)

print("Đã cập nhật đường dẫn ảnh và kích hoạt toàn bộ hình ảnh trong báo cáo.")
