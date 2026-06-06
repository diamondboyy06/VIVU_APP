# -*- coding: utf-8 -*-
import sqlite3
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

conn = sqlite3.connect('vivu_app.db')
conn.row_factory = sqlite3.Row
c = conn.cursor()

c.execute("SELECT COUNT(*) as total FROM places WHERE status='active'")
print("Total active:", c.fetchone()["total"])

c.execute("PRAGMA table_info(places)")
cols = [row["name"] for row in c.fetchall()]
print("Columns:", cols)

c.execute("SELECT id, name, p_code, m_code, x_code, g_code, t_code, k_code, v_code, logic_rule FROM places WHERE status='active' LIMIT 10")
rows = c.fetchall()
print("\nFirst 10 places:")
for r in rows:
    d = dict(r)
    print(f"  ID={d['id']}, P={d['p_code']}, M={d['m_code']}, X={d['x_code']}, G={d['g_code']}, T={d['t_code']}, K={d['k_code']}, V={d['v_code']}, name={d['name']}")

print("\n--- Query: P2, M4, X1, G1, T4, K6, V8 ---")
c.execute("""
    SELECT id, name, p_code, m_code, x_code, g_code, t_code, k_code, v_code 
    FROM places 
    WHERE status='active' 
    AND p_code='P2' AND m_code='M4' AND x_code='X1' 
    AND g_code='G1' AND t_code='T4' AND k_code='K6' AND v_code='V8'
""")
exact = c.fetchall()
print(f"Exact match count: {len(exact)}")
for r in exact:
    print("  ", dict(r))

print("\n--- Count per criterion ---")
for code_col, val in [('p_code','P2'), ('m_code','M4'), ('x_code','X1'), 
                       ('g_code','G1'), ('t_code','T4'), ('k_code','K6'), ('v_code','V8')]:
    c.execute(f"SELECT COUNT(*) as cnt FROM places WHERE status='active' AND {code_col}=?", (val,))
    cnt = c.fetchone()["cnt"]
    print(f"  {code_col}={val}: {cnt} places")

print("\n--- v_code distribution ---")
c.execute("SELECT v_code, COUNT(*) as cnt FROM places WHERE status='active' GROUP BY v_code ORDER BY cnt DESC")
for r in c.fetchall():
    print(f"  v_code={r['v_code']}: {r['cnt']}")

print("\n--- logic_rule samples with P2 ---")
c.execute("SELECT id, name, logic_rule FROM places WHERE status='active' AND logic_rule LIKE '%P2%' LIMIT 10")
for r in c.fetchall():
    print(f"  ID={r['id']}, rule={r['logic_rule']}, name={r['name']}")

conn.close()
