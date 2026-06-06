import json
import re

# Hàm process_rules: Đọc file CSV chứa các ký hiệu và luật, sau đó chuyển đổi sang định dạng JSON sạch (rules_clean.json)
def process_rules(csv_path):
    try:
        # Danh sách các bảng mã cần thử để đọc file CSV chính xác
        encoding_to_try = ['utf-8-sig', 'utf-8', 'cp1252', 'windows-1258']
        lines = []
        
        # Thử nạp file với từng bảng mã
        for enc in encoding_to_try:
            try:
                with open(csv_path, 'r', encoding=enc) as f:
                    lines = f.readlines()
                    if len(lines) > 0:
                        print(f"[*] Đọc file luật thành công với bảng mã {enc}")
                        break
            except:
                continue
        
        # Nếu không đọc được dòng nào
        if not lines:
            print("[-] File luật trống hoặc không đọc được.")
            return None

        # Khởi tạo cấu trúc dữ liệu để phân loại các ký hiệu
        # P: Phân loại, M: Món ăn, X: Xuất xứ, G: Giá cả, T: Thời gian, K: Không gian, V: View, Q: Địa điểm
        data = {
            "P": [], "M": [], "X": [], "G": [], "T": [], "K": [], "V": [], "Q": [], "RULES": []
        }
        
        # Duyệt qua từng dòng trong file CSV
        for line in lines:
            line = line.strip()
            # Bỏ qua dòng trống hoặc dòng chú thích bắt đầu bằng ';;'
            if not line or line.startswith(';;'):
                continue
            
            # Tách dòng thành các phần dựa trên dấu ';'
            parts = line.split(';')
            parts = [p.strip() for p in parts if p.strip()]
            
            # Bỏ qua nếu dòng không có đủ thông tin tối thiểu
            if len(parts) < 2:
                continue
            
            symbol = parts[0]
            
            # Sử dụng Regex để nhận diện và phân loại ký hiệu vào đúng danh mục
            if re.match(r'^P\d+$', symbol): 
                data["P"].append({"id": symbol, "name": parts[1], "desc": parts[2] if len(parts)>2 else ""})
            elif re.match(r'^M\d+$', symbol): 
                data["M"].append({"id": symbol, "name": parts[1], "desc": parts[2] if len(parts)>2 else ""})
            elif re.match(r'^X\d+$', symbol): 
                data["X"].append({"id": symbol, "name": parts[1], "desc": parts[2] if len(parts)>2 else ""})
            elif re.match(r'^G\d+$', symbol): 
                data["G"].append({"id": symbol, "name": parts[1], "desc": parts[2] if len(parts)>2 else ""})
            elif re.match(r'^T\d+$', symbol): 
                data["T"].append({"id": symbol, "name": parts[1], "desc": parts[2] if len(parts)>2 else ""})
            elif re.match(r'^K\d+$', symbol): 
                data["K"].append({"id": symbol, "name": parts[1], "desc": parts[2] if len(parts)>2 else ""})
            elif re.match(r'^V\d+$', symbol): 
                data["V"].append({"id": symbol, "name": parts[1], "desc": parts[2] if len(parts)>2 else ""})
            elif re.match(r'^Q\d+$', symbol): 
                data["Q"].append({"id": symbol, "name": parts[1], "desc": parts[2] if len(parts)>2 else ""})
            # Nhận diện dòng chứa luật (thường có ký hiệu '->', '→' hoặc dấu suy ra đặc biệt)
            elif '(' in symbol and ('->' in line or '→' in line or '\xda' in line):
                # Tách phần mô tả sau dấu chấm phẩy
                # Ví dụ: (P1 ∧ M1 ∧ X2 ∧ G1 ∧ T1 ∧ K1 ∧ V2) → Q1;NẾU Mỹ Tho ∧ ...;Hủ tiếu Mỹ Tho Thúy Đại
                desc = ""
                if len(parts) > 2:
                    desc = parts[2].strip()
                elif len(parts) > 1:
                    desc = parts[1].strip()
                data["RULES"].append({"rule": symbol.strip(), "desc": desc})

        # Xuất kết quả ra file JSON để hệ chuyên gia sử dụng
        with open('rules_clean.json', 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
        
        # Tính tổng số mục đã xử lý
        total_items = sum(len(v) for v in data.values())
        print(f"[SUCCESS] Đã xử lý {total_items} mục vào file rules_clean.json")
        return data
        
    except Exception as e:
        # Thông báo lỗi nếu quá trình xử lý thất bại
        print(f"[ERROR] Lỗi khi xử lý file luật: {e}")
        return None

# Thực thi khi chạy script trực tiếp
if __name__ == "__main__":
    process_rules('rules.csv')
