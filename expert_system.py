import json

# Lớp ExpertSystem: Hệ chuyên gia hỗ trợ gợi ý địa điểm dựa trên tập luật
class ExpertSystem:
    # Hàm khởi tạo: Nạp dữ liệu luật từ file JSON
    def __init__(self, data_path='rules_clean.json'):
        try:
            with open(data_path, 'r', encoding='utf-8') as f:
                self.data = json.load(f)
        except Exception as e:
            # Nếu không tìm thấy file, khởi tạo dữ liệu trống
            print(f"[EXPERT SYSTEM] Lỗi nạp dữ liệu: {e}")
            self.data = {"P":[], "M":[], "X":[], "G":[], "T":[], "K":[], "V":[], "RULES":[]}

    # Hàm recommend: Gợi ý các địa điểm khớp 100% với các tiêu chí người dùng đã chọn
    def recommend(self, criteria):
        """
        criteria: dict chứa các mã tiêu chí như { 'P': 'P1', 'M': 'M1', ... }
        Trả về danh sách các địa điểm thỏa mãn tất cả các tiêu chí đã chọn.
        """
        import sqlite3
        conn = sqlite3.connect('vivu_app.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # Chỉ lấy các địa điểm đang hoạt động (active)
        cursor.execute("SELECT * FROM places WHERE status = 'active'")
        rows = cursor.fetchall()
        
        # Ánh xạ từ mã tiêu chí sang tên cột trong cơ sở dữ liệu
        field_map = {
            'P': 'p_code', 'M': 'm_code', 'X': 'x_code', 
            'G': 'g_code', 'T': 't_code', 'K': 'k_code', 'V': 'v_code'
        }
        
        results = []
        # Duyệt qua từng địa điểm trong DB để kiểm tra độ khớp
        for row in rows:
            d = dict(row)
            is_match = True
            
            # Kiểm tra tất cả tiêu chí người dùng đã chọn (không None/rỗng)
            for key, value in criteria.items():
                if value: 
                    # Nếu địa điểm không khớp với mã tiêu chí đã chọn -> Bỏ qua địa điểm này
                    if d.get(field_map.get(key)) != value:
                        is_match = False
                        break
            
            # Nếu khớp hoàn toàn, thêm vào danh sách kết quả
            if is_match:
                results.append({
                    "id": d["id"], 
                    "ten": d["name"], 
                    "dia_chi": d["address"], 
                    "nguoi_tao": d["creator"],
                    "anh": d["picture"], 
                    "mota": d["describe"], 
                    "loai": d["type"], 
                    "likes": d.get("likes", 0),
                    "logic_rule": d.get("logic_rule", ""),
                    "natural_rule": d.get("natural_rule", "")
                })
        
        conn.close()
        return results

    # Hàm get_options: Lấy danh sách các lựa chọn cho một danh mục tiêu chí cụ thể
    def get_options(self, category):
        # category có thể là 'P', 'M', 'X', 'G', 'T', 'K', 'V'
        return self.data.get(category, [])
