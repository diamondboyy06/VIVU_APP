import re

main_path = r'D:\HK2_25_26\nhap mon tri tue nhan tao\py_he_chuyen_gia\Bao_cao\main.tex'

with open(main_path, 'r', encoding='utf-8') as f:
    content = f.read()

def clean_img(match):
    qid = match.group(1)
    # Remove any potential invisible characters and keep only Q and numbers
    qid_clean = re.sub(r'[^Q0-9]', '', qid)
    # If it's a Q-id, use the clean version, otherwise keep original (like for start screen icons etc)
    if qid_clean.startswith('Q'):
        return f'\\includegraphics[width=0.8\\textwidth]{{{qid_clean}}}'
    else:
        return match.group(0)

# Pattern matches \includegraphics[width=0.8\textwidth]{image/something} 
# or \includegraphics[width=0.8\textwidth]{something}
new_content = re.sub(r'\\includegraphics\[width=0\.8\\textwidth\]\{(?:image/)?([^}]+)\}', clean_img, content)

with open(main_path, 'w', encoding='utf-8') as f:
    f.write(new_content)

print("Đã chuẩn hóa tên file ảnh từ Q1 đến Q200 thành công.")
