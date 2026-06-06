import re
import os

tapluat_path = r'D:\HK2_25_26\nhap mon tri tue nhan tao\py_he_chuyen_gia\tapLuat.txt'
main_path = r'D:\HK2_25_26\nhap mon tri tue nhan tao\py_he_chuyen_gia\Bao_cao\main.tex'

with open(tapluat_path, 'r', encoding='utf-8') as f:
    text = f.read()

rules_latex = '\\section{Xây dựng tập luật}\nCấu trúc của một luật trong hệ thống được xây dựng dựa trên logic mệnh đề để kết hợp phép hội (AND - $\\wedge$) và phép kéo theo (IMPLICATION - $\\to$). Dưới đây là danh sách tập luật được trình bày chi tiết theo ngôn ngữ tự nhiên và biểu diễn logic:\n\n'

lines = text.strip().split('\n')
for line in lines:
    line = line.strip()
    if not line: continue
    
    if re.match(r'^\d+\.', line):
        # Bold the number
        number = line[:line.find('.')+1]
        rest = line[line.find('.')+1:].strip()
        rules_latex += f'\\textbf{{{number}}} {rest}\n\n'
    elif '→' in line or '∧' in line:
        line = line.replace('∧', '\\wedge').replace('→', '\\to')
        rules_latex += f'${line}$\n\n'
    else:
        rules_latex += f'{line}\n\n'

with open(main_path, 'r', encoding='utf-8') as f:
    main_tex = f.read()

if r'\section{Xây dựng tập luật}' in main_tex:
    print('Already added')
else:
    insert_pos = main_tex.find('\\chapter{CÀI ĐẶT CHƯƠNG TRÌNH}')
    if insert_pos != -1:
        new_main_tex = main_tex[:insert_pos] + rules_latex + main_tex[insert_pos:]
        with open(main_path, 'w', encoding='utf-8') as f:
            f.write(new_main_tex)
        print('Success')
    else:
        print('Target not found')
