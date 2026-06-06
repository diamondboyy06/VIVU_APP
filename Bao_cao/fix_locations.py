import csv
import re

csv_path = r'D:\HK2_25_26\nhap mon tri tue nhan tao\py_he_chuyen_gia\locations.csv'
main_path = r'D:\HK2_25_26\nhap mon tri tue nhan tao\py_he_chuyen_gia\Bao_cao\main.tex'

locations_latex = ""
with open(csv_path, 'r', encoding='utf-8') as f:
    reader = csv.reader(f, delimiter=';')
    for row in reader:
        if len(row) < 12: continue
        qid = row[0]
        name = row[1]
        address = row[2]
        desc = row[11]
        
        # Clean up description
        desc = desc.strip()
        
        locations_latex += f"    \\item \\textbf{{{name}:}}\n"
        locations_latex += f"    \\begin{{figure}}[H]\n"
        locations_latex += f"        \\centering\n"
        locations_latex += f"        % \\includegraphics[width=0.8\\textwidth]{{image/{qid}}}\n"
        locations_latex += f"        \\caption{{{name}}}\n"
        locations_latex += f"    \\end{{figure}}\n"
        locations_latex += f"    {desc} Địa chỉ: {address}.\n\n"

with open(main_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Find the section and replace its content
section_start = content.find('\\section{Thu thập tri thức chuyên gia}')
chapter_3_start = content.find('\\chapter{XÂY DỰNG TẬP LUẬT VÀ SỰ KIỆN}')

if section_start != -1 and chapter_3_start != -1:
    header = content[section_start:content.find('\\begin{itemize}', section_start)]
    header += "\\begin{itemize}\n"
    
    new_content = content[:section_start] + header + locations_latex + " \\end{itemize}\n\n" + content[chapter_3_start:]
    
    with open(main_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    print("Successfully updated 200 locations.")
else:
    print("Could not find insertion points.")
