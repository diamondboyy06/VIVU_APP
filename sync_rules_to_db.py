# -*- coding: utf-8 -*-
"""
Script: Đồng bộ dữ liệu DB theo tập luật trong tapLuat.txt
- Đọc 200 luật từ tapLuat.txt
- Parse mã code từ mỗi luật (P, M, X, G, T, K, V)
- Cập nhật bảng places trong DB cho đúng với tập luật
"""
import sqlite3
import re
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def parse_rules_from_file(filepath):
    """Đọc và parse tất cả luật từ tapLuat.txt"""
    rules = []
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # Tìm tất cả dòng có dạng: Px ∧ Mx ∧ Xx ∧ Gx ∧ Tx ∧ Kx ∧ Vx → Qx
    pattern = r'(P\d+)\s*∧\s*(M\d+)\s*∧\s*(X\d+)\s*∧\s*(G\d+)\s*∧\s*(T\d+)\s*∧\s*(K\d+)\s*∧\s*(V\d+)\s*→\s*(Q\d+)'
    matches = re.findall(pattern, content)

    for m in matches:
        p, mo, x, g, t, k, v, q = m
        q_num = int(q[1:])  # Lấy số từ Q24 -> 24
        rules.append({
            'q_num': q_num,
            'p_code': p,
            'm_code': mo,
            'x_code': x,
            'g_code': g,
            't_code': t,
            'k_code': k,
            'v_code': v,
            'q_code': q
        })

    return rules

def sync_db_with_rules(db_path, rules_path):
    rules = parse_rules_from_file(rules_path)
    print(f"Parsed {len(rules)} rules from tapLuat.txt")

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    updated = 0
    skipped = 0
    not_found = 0
    mismatches = []

    for rule in rules:
        # Tìm địa điểm trong DB theo logic_rule chứa Q{n}
        q_code = rule['q_code']
        # Tìm theo logic_rule chứa "→ Q{n}" hoặc "-> Q{n}"
        c.execute("""
            SELECT id, name, p_code, m_code, x_code, g_code, t_code, k_code, v_code, logic_rule
            FROM places 
            WHERE id = ?
        """, (rule['q_num'],))
        row = c.fetchone()

        if not row:
            print(f"  [NOT FOUND] ID={rule['q_num']} ({q_code})")
            not_found += 1
            continue

        d = dict(row)
        # Kiểm tra xem có cần update không
        needs_update = False
        diff = []
        for field, db_key in [('p_code','p_code'), ('m_code','m_code'), ('x_code','x_code'),
                               ('g_code','g_code'), ('t_code','t_code'), ('k_code','k_code'), ('v_code','v_code')]:
            if d[db_key] != rule[field]:
                diff.append(f"{db_key}: DB={d[db_key]} -> Rule={rule[field]}")
                needs_update = True

        if needs_update:
            mismatches.append({
                'id': d['id'],
                'name': d['name'],
                'diff': diff
            })
            # Tạo logic_rule và natural_rule mới
            new_logic = f"({rule['p_code']} ∧ {rule['m_code']} ∧ {rule['x_code']} ∧ {rule['g_code']} ∧ {rule['t_code']} ∧ {rule['k_code']} ∧ {rule['v_code']}) → {rule['q_code']}"

            c.execute("""
                UPDATE places SET
                    p_code=?, m_code=?, x_code=?, g_code=?, t_code=?, k_code=?, v_code=?,
                    logic_rule=?
                WHERE id=?
            """, (
                rule['p_code'], rule['m_code'], rule['x_code'],
                rule['g_code'], rule['t_code'], rule['k_code'], rule['v_code'],
                new_logic, d['id']
            ))
            updated += 1
        else:
            skipped += 1

    conn.commit()
    conn.close()

    print(f"\n=== KET QUA ===")
    print(f"  Tong luật: {len(rules)}")
    print(f"  Updated: {updated}")
    print(f"  Already correct (skipped): {skipped}")
    print(f"  Not found: {not_found}")

    if mismatches:
        print(f"\n=== DANH SACH DA DUOC SUA ({len(mismatches)}) ===")
        for m in mismatches:
            print(f"  ID={m['id']}, name={m['name']}")
            for d in m['diff']:
                print(f"    {d}")

    print("\nDone! DB da duoc cap nhat theo tap luat trong tapLuat.txt")

if __name__ == '__main__':
    sync_db_with_rules('vivu_app.db', 'tapLuat.txt')
