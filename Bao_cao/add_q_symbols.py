import csv
import re

csv_path = r'D:\HK2_25_26\nhap mon tri tue nhan tao\py_he_chuyen_gia\locations.csv'
main_path = r'D:\HK2_25_26\nhap mon tri tue nhan tao\py_he_chuyen_gia\Bao_cao\main.tex'

q_symbols = "\\item \\textbf{Địa điểm (Q):}\n    \\begin{itemize}[label=-]\n"
with open(csv_path, 'r', encoding='utf-8') as f:
    reader = csv.reader(f, delimiter=';')
    for row in reader:
        if len(row) >= 2:
            qid = row[0].strip()
            name = row[1].strip()
            q_symbols += f"        \\item {name} → {qid}\n"
q_symbols += "    \\end{itemize}"

with open(main_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Find the end of the symbol list (the last \item before \end{itemize})
target = r"""    \item \textbf{Vị trí (V):} Lề đường (V1), Trong hẻm (V2), Bờ sông (V3), Bờ hồ (V4), Sân thượng (V5), Trong tòa nhà (V6), Sân vườn (V7), Chợ (V8), Ven đồng (V9), Khu du lịch (V10)."""

if target in content:
    new_content = content.replace(target, target + "\n    " + q_symbols)
    with open(main_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    print("Successfully added Q symbols to main.tex.")
else:
    print("Target string not found in main.tex.")
