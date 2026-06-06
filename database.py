import sqlite3
import os
import hashlib
import secrets

def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    hash_val = hashlib.sha256((password + salt).encode('utf-8')).hexdigest()
    return f"{salt}:{hash_val}"

def verify_password(stored_password: str, provided_password: str) -> bool:
    if not stored_password:
        return False
    if ":" not in stored_password:
        # Hỗ trợ cơ sở dữ liệu cũ dùng mật khẩu chưa mã hóa (plain-text)
        return stored_password == provided_password
    salt, hashed = stored_password.split(":", 1)
    hash_val = hashlib.sha256((provided_password + salt).encode('utf-8')).hexdigest()
    return hash_val == hashed

# Hàm khởi tạo cơ sở dữ liệu và các bảng cần thiết
def setup_db():
    db_path = 'vivu_app.db'
    is_new_db = not os.path.exists(db_path)
    
    # Kết nối đến SQLite database
    conn = sqlite3.connect(db_path, timeout=10)
    cursor = conn.cursor()
    print(f"[DATABASE] Đang khởi tạo cơ sở dữ liệu tại: {os.path.abspath(db_path)}")

    # Tạo bảng users: Lưu thông tin người dùng và phân quyền
    cursor.execute('''   
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE, 
            password TEXT,
            phone_number TEXT,
            birthday TEXT,
            role TEXT,
            avatar TEXT,
            cover TEXT,
            bio TEXT,
            status TEXT DEFAULT 'active'
        )
    ''')

    # Tạo bảng places: Lưu thông tin các địa điểm
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS places (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            address TEXT,
            creator TEXT,
            picture TEXT,
            describe TEXT,
            type TEXT NOT NULL,
            p_code TEXT,
            m_code TEXT,
            x_code TEXT,
            g_code TEXT,
            t_code TEXT,
            k_code TEXT,
            v_code TEXT,
            logic_rule TEXT,
            natural_rule TEXT,
            likes INTEGER DEFAULT 0,
            status TEXT DEFAULT 'pending',
            gmaps_link TEXT,
            views INTEGER DEFAULT 0
        )
    ''')

    # Tạo bảng favorites: Lưu danh sách địa điểm yêu thích của từng người dùng
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS favorites (
            user_id TEXT,
            place_id INTEGER,
            PRIMARY KEY (user_id, place_id)
        )
    ''')

    # Tạo bảng notifications: Lưu các thông báo hệ thống gửi cho người dùng
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT,
            message TEXT,
            is_read INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Tạo bảng user_likes: Lưu vết người dùng đã thích địa điểm nào
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_likes (
            user_id TEXT,
            place_id INTEGER,
            PRIMARY KEY (user_id, place_id)
        )
    ''')

    # Tạo bảng reports: Lưu các báo cáo vi phạm bài viết
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            reporter_id TEXT,
            place_id INTEGER,
            reason TEXT,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Tạo bảng appeals: Lưu các khiếu nại của người dùng khi bị khóa tài khoản
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS appeals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            content TEXT,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Tạo bảng place_views: Lưu lượt xem theo ngày của từng địa điểm
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS place_views (
            place_id INTEGER,
            view_date TEXT,
            view_count INTEGER DEFAULT 0,
            PRIMARY KEY (place_id, view_date)
        )
    ''')

    # Tạo bảng comments: Lưu bình luận của người dùng
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS comments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            place_id INTEGER,
            username TEXT,
            content TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Thêm tài khoản mẫu nếu chưa tồn tại
    admin_pw = hash_password('123')
    user_pw = hash_password('123')
    cursor.execute("INSERT OR IGNORE INTO users (username, password, role) VALUES ('admin1', ?, 'admin')", (admin_pw,))
    cursor.execute("INSERT OR IGNORE INTO users (username, password, role) VALUES ('user1', ?, 'customer')", (user_pw,))

    # Thực hiện Migration: Cập nhật cấu trúc bảng nếu phiên bản cũ thiếu cột
    try:
        cursor.execute("ALTER TABLE places ADD COLUMN likes INTEGER DEFAULT 0")
    except: pass
    try:
        cursor.execute("ALTER TABLE users ADD COLUMN bio TEXT")
    except: pass
    try:
        cursor.execute("ALTER TABLE users ADD COLUMN status TEXT DEFAULT 'active'")
    except: pass
    try:
        cursor.execute("ALTER TABLE places ADD COLUMN status TEXT DEFAULT 'active'")
    except: pass
    try:
        cursor.execute("ALTER TABLE places ADD COLUMN natural_rule TEXT")
    except: pass
    try:
        cursor.execute("ALTER TABLE places ADD COLUMN p_code TEXT")
        cursor.execute("ALTER TABLE places ADD COLUMN m_code TEXT")
        cursor.execute("ALTER TABLE places ADD COLUMN x_code TEXT")
        cursor.execute("ALTER TABLE places ADD COLUMN g_code TEXT")
        cursor.execute("ALTER TABLE places ADD COLUMN t_code TEXT")
        cursor.execute("ALTER TABLE places ADD COLUMN k_code TEXT")
        cursor.execute("ALTER TABLE places ADD COLUMN v_code TEXT")
        cursor.execute("ALTER TABLE places ADD COLUMN logic_rule TEXT")
    except: pass
    try:
        cursor.execute("ALTER TABLE places ADD COLUMN gmaps_link TEXT")
    except: pass
    try:
        cursor.execute("ALTER TABLE places ADD COLUMN views INTEGER DEFAULT 0")
    except: pass
    try:
        cursor.execute("ALTER TABLE places ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP")
    except: pass

    # Tự động thêm các địa điểm Đi Chơi mẫu từ danh sách người dùng yêu cầu nếu chưa có
    
    cursor.execute("SELECT COUNT(*) FROM places WHERE type = 'Đi Chơi'")
    if cursor.fetchone()[0] == 0:
        raw_di_choi = [
            ("Vườn Quốc gia Tràm Chim", "Tam Nông, Đồng Tháp", "admin1", "assets/uploads/q1.jpg", "Khu bảo tồn đất ngập nước với hệ sinh thái phong phú và loài Sếu đầu đỏ quý hiếm.", "Đi Chơi", "active"),
            ("Làng Hoa Sa Đéc", "TP. Sa Đéc, Đồng Tháp", "user1", "assets/uploads/q2.jpg", "Thủ phủ hoa kiểng của miền Tây với hàng ngàn loài hoa khoe sắc quanh năm.", "Đi Chơi", "active"),
            ("Khu Di tích Xẻo Quýt", "Cao Lãnh, Đồng Tháp", "admin1", "assets/uploads/q3.jpg", "Căn cứ cách mạng nằm giữa rừng tràm nguyên sinh, không khí trong lành, mát mẻ.", "Đi Chơi", "active"),
            ("Nhà cổ Huỳnh Thủy Lê", "TP. Sa Đéc, Đồng Tháp", "admin1", "assets/uploads/q4.jpg", "Ngôi nhà cổ nổi tiếng gắn liền với tiểu thuyết 'Người Tình' của nữ văn sĩ Marguerite Duras.", "Đi Chơi", "active"),
            ("Đồng Sen Tháp Mười", "Mỹ Hòa, Tháp Mười", "user1", "assets/uploads/q5.jpg", "Không gian sen bát ngát, nơi bạn có thể thưởng thức trà sen và chụp ảnh giữa đồng.", "Đi Chơi", "active"),
            ("Khu du lịch Gáo Giồng", "Cao Lãnh, Đồng Tháp", "admin1", "assets/uploads/q6.jpg", "Lênh đênh trên xuồng ba lá xuyên qua rừng tràm, ngắm nhìn đàn cò bay lượn.", "Đi Chơi", "active"),
            ("Chùa Lá Sen (Phước Kiển Tự)", "Châu Thành, Đồng Tháp", "user1", "assets/uploads/q7.jpg", "Ngôi chùa nổi tiếng với loài sen khổng lồ có thể chịu được sức nặng một người đứng lên.", "Đi Chơi", "active"),
            ("Khu Di tích Gò Tháp", "Tháp Mười, Đồng Tháp", "admin1", "assets/uploads/q8.jpg", "Di tích quốc gia đặc biệt với nền văn hóa Óc Eo và các truyền thuyết về Thiên Hộ Dương.", "Đi Chơi", "active"),
            ("Vườn Quýt Hồng Lai Vung", "Lai Vung, Đồng Tháp", "user1", "assets/uploads/q9.jpg", "Tham quan những vườn quýt trĩu quả chín mọng vào dịp cận Tết.", "Đi Chơi", "active"),
            ("Làng Chiếu Định Yên", "Lấp Vò, Đồng Tháp", "admin1", "assets/uploads/q10.jpg", "Làng nghề truyền thống nổi tiếng với những chiếc chiếu đa sắc màu.", "Đi Chơi", "active"),
            ("Bảo tàng Đồng Tháp", "TP. Cao Lãnh, Đồng Tháp", "user1", "assets/uploads/q11.jpg", "Nơi lưu giữ lịch sử và văn hóa đặc trưng của vùng đất Sen Hồng.", "Đi Chơi", "active"),
            ("Cầu Cao Lãnh", "TP. Cao Lãnh, Đồng Tháp", "admin1", "assets/uploads/q12.jpg", "Cây cầu dây văng hiện đại nối liền hai bờ sông Tiền, điểm check-in lý tưởng buổi chiều.", "Đi Chơi", "active"),
            ("Khu du lịch Mỹ Phước Thành", "TP. Cao Lãnh, Đồng Tháp", "user1", "assets/uploads/q13.jpg", "Khu sinh thái mang đậm chất làng quê Nam Bộ giữa lòng thành phố.", "Đi Chơi", "active"),
            ("Cánh Đồng Hoa Hồng", "Sa Đéc, Đồng Tháp", "admin1", "assets/uploads/q14.jpg", "Hàng ngàn gốc hồng đa chủng loại tạo nên thảm hoa rực rỡ sắc màu.", "Đi Chơi", "active"),
            ("Chùa Kiến An Cung", "Sa Đéc, Đồng Tháp", "user1", "assets/uploads/q15.jpg", "Công trình kiến trúc Hoa đặc sắc với tuổi đời hơn 100 năm.", "Đi Chơi", "active"),
            ("Làng đóng ghe xuồng Rạch Bà Đài", "Lai Vung, Đồng Tháp", "admin1", "assets/uploads/q16.jpg", "Khám phá quy trình đóng những chiếc xuồng, ghe vang danh khắp miền Tây.", "Đi Chơi", "active"),
            ("Khu di tích cụ Phó bảng Nguyễn Sinh Sắc", "Cao Lãnh, Đồng Tháp", "user1", "assets/uploads/q17.jpeg", "Nơi yên nghỉ của thân sinh Chủ tịch Hồ Chí Minh.", "Đi Chơi", "active"),
            ("Miếu Ông Bà Chủ Chợ", "TP. Cao Lãnh, Đồng Tháp", "admin1", "assets/uploads/q18.jpg", "Ngôi miếu linh thiêng gắn liền với lịch sử hình thành chợ Cao Lãnh.", "Đi Chơi", "active"),
            ("Khu du lịch sinh thái Thuận Hiếu", "Tháp Mười, Đồng Tháp", "user1", "assets/uploads/q19.png", "Điểm dã ngoại cuối tuần với các trò chơi dân gian thú vị.", "Đi Chơi", "active"),
            ("Vườn chà là Sa Đéc", "Sa Đéc, Đồng Tháp", "admin1", "assets/uploads/q20.jpg", "Hàng trăm cây chà là ra quả vàng rực, thu hút đông đảo du khách chụp ảnh.", "Đi Chơi", "active"),
            ("Chùa Phước Hưng (Chùa Hương)", "Sa Đéc, Đồng Tháp", "user1", "assets/uploads/q21.jpg", "Ngôi chùa có kiến trúc cổ kính và không gian thanh tịnh.", "Đi Chơi", "active"),
            ("Cửa khẩu quốc tế Thường Phước", "Hồng Ngự, Đồng Tháp", "admin1", "assets/uploads/q22.jpg", "Điểm đầu nguồn sông Tiền chảy vào lãnh thổ Việt Nam.", "Đi Chơi", "active"),
            ("Đình Định Yên", "Lấp Vò, Đồng Tháp", "user1", "assets/uploads/q23.jpeg", "Ngôi đình cổ mang nét kiến trúc đặc thù của đình làng Nam Bộ.", "Đi Chơi", "active"),
            ("Cầu Vàm Cống", "Lấp Vò, Đồng Tháp", "admin1", "assets/uploads/q24.jpg", "Kiến trúc cầu dây văng hoành tráng bắc qua sông Hậu.", "Đi Chơi", "active"),
            ("Tượng  đài khu 1954", "Cao Lãnh, Đồng Tháp", "user1", "assets/uploads/q51.png", "Tượng được chọn từ cuộc thi sáng tác với chủ đề “Con ra thưa với cụ Hồ, Việt Nam chung một ngọn cờ mà thôi.” Tỉnh đã chọn xây dựng hình tượng hai nhân vật: Người mẹ lưu luyến tiễn con đi tập kết, đứng trên đài sen cách điệu; hai bên tượng đài là hai bức phù điêu, thể hiện hình dáng con tàu cách điệu ghi lại sự kiện 100 ngày bộ đội, cán bộ Dân chính Đảng, học sinh tập kết tại Cao Lãnh với những hoạt động thể hiện tình đoàn kết gắn bó giữa quân và dân.", "Đi Chơi", "active")
        ]
        
        ds_di_choi_mau = []
        for idx, (name, address, creator, picture, describe, type_str, status) in enumerate(raw_di_choi):
            if picture.startswith("assets/"):
                picture = picture.replace("assets/", "", 1)
            
            p_code = "P1"
            addr_lower = address.lower()
            if "tam nông" in addr_lower or "tháp mười" in addr_lower:
                p_code = "P8"
            elif "sa đéc" in addr_lower:
                p_code = "P6"
            elif "cao lãnh" in addr_lower:
                p_code = "P5"
            elif "lai vung" in addr_lower or "lấp vò" in addr_lower:
                p_code = "P7"
            elif "châu thành" in addr_lower:
                p_code = "P4"
            elif "hồng ngự" in addr_lower:
                p_code = "P9"
            elif "cai lậy" in addr_lower or "cái bè" in addr_lower:
                p_code = "P3"
            elif "gò công" in addr_lower:
                p_code = "P2"
            
            logic_rule = f"({p_code} ∧ X1 ∧ G2 ∧ T6 ∧ K2 ∧ V10) → Q{201 + idx}"
            
            ds_di_choi_mau.append((
                name, address, creator, picture, describe, type_str,
                p_code, "", "X1", "G2", "T6", "K2", "V10",
                logic_rule, describe, status
            ))
            
        cursor.executemany('''
            INSERT INTO places (
                name, address, creator, picture, describe, type,
                p_code, m_code, x_code, g_code, t_code, k_code, v_code,
                logic_rule, natural_rule, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', ds_di_choi_mau)
    
    conn.commit()

    # Thêm dữ liệu mẫu cho địa điểm nếu bảng đang trống
    cursor.execute("SELECT COUNT(*) FROM places")
    if cursor.fetchone()[0] == 0:
        danh_sach_mau = [
            ("Hủ tiếu Mỹ Tho Thúy Đại", "256 Ấp Bắc, Phường 5, TP. Mỹ Tho", "admin1", "uploads/Q1.jpg", "Mỹ Tho, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian bình dân, vị trí trong hẻm.", "Đi Ăn", "P1", "M1", "X2", "G1", "T1", "K1", "V2", "(P1 ∧ M1 ∧ X2 ∧ G1 ∧ T1 ∧ K1 ∧ V2) → Q1", "Mỹ Tho, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian bình dân, vị trí trong hẻm.", "active"),
            ("Chợ đêm Mỹ Tho", "Đường 30/4, Phường 1, TP. Mỹ Tho", "admin1", "uploads/Q2.jpg", "Mỹ Tho, Ăn vặt - Giải khát, mức giá rẻ, phù hợp bạn bè / nhóm, mở cửa khuya, không gian đường phố, vị trí chợ/khu ẩm thực.", "Đi Ăn", "P1", "M4", "X1", "G3", "T5", "K6", "V8", "(P1 ∧ M4 ∧ X1 ∧ G3 ∧ T5 ∧ K6 ∧ V8) → Q2", "Mỹ Tho, Ăn vặt - Giải khát, mức giá rẻ, phù hợp bạn bè / nhóm, mở cửa khuya, không gian đường phố, vị trí chợ/khu ẩm thực.", "active"),
            ("Cơm tấm Cầu Ngã Ba Mỹ Tho", "71 Ấp Bắc, Phường 10, TP. Mỹ Tho", "admin1", "uploads/Q3.jpg", "Mỹ Tho, Cơm - Phở - Bún, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa trưa, không gian bình dân, vị trí lề đường.", "Đi Ăn", "P1", "M5", "X2", "G1", "T2", "K1", "V1", "(P1 ∧ M5 ∧ X2 ∧ G1 ∧ T2 ∧ K1 ∧ V1) → Q3", "Mỹ Tho, Cơm - Phở - Bún, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa trưa, không gian bình dân, vị trí lề đường.", "active"),
            ("Quán Bún gỏi dà Mỹ Tho", "85 Lê Đại Hành, Phường 1, TP. Mỹ Tho", "admin1", "uploads/Q4.jpg", "Mỹ Tho, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian bình dân, vị trí trong hẻm.", "Đi Ăn", "P1", "M1", "X2", "G1", "T1", "K1", "V2", "(P1 ∧ M1 ∧ X2 ∧ G1 ∧ T1 ∧ K1 ∧ V2) → Q4", "Mỹ Tho, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian bình dân, vị trí trong hẻm.", "active"),
            ("Lẩu bò Năm Toàn", "54 Nguyễn Trãi, Phường 7, TP. Mỹ Tho", "admin1", "uploads/Q5.jpg", "Mỹ Tho, Lẩu - Nướng, mức giá cao, phù hợp gia đình, mở cửa tối, không gian gia đình, vị trí sân vườn.", "Đi Ăn", "P1", "M3", "X3", "G2", "T4", "K2", "V7", "(P1 ∧ M3 ∧ X3 ∧ G2 ∧ T4 ∧ K2 ∧ V7) → Q5", "Mỹ Tho, Lẩu - Nướng, mức giá cao, phù hợp gia đình, mở cửa tối, không gian gia đình, vị trí sân vườn.", "active"),
            ("Nhà hàng Sông Tiền", "Lãnh Binh Cẩn, Phường 1, TP. Mỹ Tho", "admin1", "uploads/Q6.jpg", "Mỹ Tho, Cơm - Phở - Bún, mức giá sang trọng, phù hợp gia đình, mở cửa cả ngày, không gian sang trọng, vị trí bờ sông.", "Đi Ăn", "P1", "M5", "X4", "G2", "T6", "K4", "V3", "(P1 ∧ M5 ∧ X4 ∧ G2 ∧ T6 ∧ K4 ∧ V3) → Q6", "Mỹ Tho, Cơm - Phở - Bún, mức giá sang trọng, phù hợp gia đình, mở cửa cả ngày, không gian sang trọng, vị trí bờ sông.", "active"),
            ("Bánh xèo 46 Mỹ Tho", "46 Nam Kỳ Khởi Nghĩa, Phường 4, TP. Mỹ Tho", "admin1", "uploads/Q7.jpg", "Mỹ Tho, Món đặc sản địa phương, mức giá trung bình, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí sân vườn.", "Đi Ăn", "P1", "M1", "X2", "G2", "T6", "K2", "V7", "(P1 ∧ M1 ∧ X2 ∧ G2 ∧ T6 ∧ K2 ∧ V7) → Q7", "Mỹ Tho, Món đặc sản địa phương, mức giá trung bình, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí sân vườn.", "active"),
            ("Chè bưởi Mỹ Tho", "Khu vực Giếng Nước, Phường 4, TP. Mỹ Tho", "admin1", "uploads/Q8.jpg", "Mỹ Tho, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa chiều, không gian đường phố, vị trí lề đường.", "Đi Ăn", "P1", "M4", "X1", "G1", "T3", "K6", "V1", "(P1 ∧ M4 ∧ X1 ∧ G1 ∧ T3 ∧ K6 ∧ V1) → Q8", "Mỹ Tho, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa chiều, không gian đường phố, vị trí lề đường.", "active"),
            ("Hải sản Hoàng Phố", "123 Tết Mậu Thân, Phường 4, TP. Mỹ Tho", "admin1", "uploads/Q9.png", "Mỹ Tho, Hải sản, mức giá cao, phù hợp bạn bè / nhóm, mở cửa cả ngày, không gian sân vườn, vị trí chợ/khu ẩm thực.", "Đi Ăn", "P1", "M2", "X3", "G3", "T6", "K5", "V8", "(P1 ∧ M2 ∧ X3 ∧ G3 ∧ T6 ∧ K5 ∧ V8) → Q9", "Mỹ Tho, Hải sản, mức giá cao, phù hợp bạn bè / nhóm, mở cửa cả ngày, không gian sân vườn, vị trí chợ/khu ẩm thực.", "active"),
            ("Bò nướng ngói Thảo Yến", "21 Tết Mậu Thân, Phường 4, TP. Mỹ Tho", "admin1", "uploads/Q10.jpeg", "Mỹ Tho, Lẩu - Nướng, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí ven đồng/nông thôn.", "Đi Ăn", "P1", "M3", "X3", "G3", "T4", "K2", "V9", "(P1 ∧ M3 ∧ X3 ∧ G3 ∧ T4 ∧ K2 ∧ V9) → Q10", "Mỹ Tho, Lẩu - Nướng, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí ven đồng/nông thôn.", "active"),
            ("Hủ tiếu Sa tế Hương (Chú 5)", "236 Nam Kỳ Khởi Nghĩa, Phường 1, TP. Mỹ Tho", "admin1", "uploads/Q11.jpeg", "Mỹ Tho, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian bình dân, vị trí lề đường.", "Đi Ăn", "P1", "M1", "X2", "G1", "T1", "K1", "V1", "(P1 ∧ M1 ∧ X2 ∧ G1 ∧ T1 ∧ K1 ∧ V1) → Q11", "Mỹ Tho, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian bình dân, vị trí lề đường.", "active"),
            ("Quán Ốc 28 Mỹ Tho", "28 Lê Thị Hồng Gấm, Phường 6, TP. Mỹ Tho", "admin1", "uploads/Q12.png", "Mỹ Tho, Hải sản, mức giá ăn vặt - giải khát, phù hợp trung bình, mở cửa cả ngày, không gian bình dân, vị trí lề đường.", "Đi Ăn", "P1", "M2", "M4", "X2", "T6", "K1", "V1", "(P1 ∧ M2 ∧ M4 ∧ X2 ∧ T6 ∧ K1 ∧ V1) → Q12", "Mỹ Tho, Hải sản, mức giá ăn vặt - giải khát, phù hợp trung bình, mở cửa cả ngày, không gian bình dân, vị trí lề đường.", "active"),
            ("Lẩu dê 222 Mỹ Tho", "222 Nguyễn Thị Thập, Phường 6, TP. Mỹ Tho", "admin1", "uploads/Q13.jpg", "Mỹ Tho, Lẩu - Nướng, mức giá cao, phù hợp gia đình, mở cửa tối, không gian gia đình, vị trí sân vườn.", "Đi Ăn", "P1", "M3", "X3", "G2", "T4", "K2", "V7", "(P1 ∧ M3 ∧ X3 ∧ G2 ∧ T4 ∧ K2 ∧ V7) → Q13", "Mỹ Tho, Lẩu - Nướng, mức giá cao, phù hợp gia đình, mở cửa tối, không gian gia đình, vị trí sân vườn.", "active"),
            ("Bánh mì Chín Cùi", "Góc Lê Lợi, Phường 1, TP. Mỹ Tho", "admin1", "uploads/Q14.jpg", "Mỹ Tho, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian đường phố, vị trí lề đường.", "Đi Ăn", "P1", "M4", "X1", "G1", "T6", "K6", "V1", "(P1 ∧ M4 ∧ X1 ∧ G1 ∧ T6 ∧ K6 ∧ V1) → Q14", "Mỹ Tho, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian đường phố, vị trí lề đường.", "active"),
            ("Quán ăn sân vườn Làng Việt", "Đường Lý Thường Kiệt, Phường 5, TP. Mỹ Tho", "admin1", "uploads/Q15.jpg", "Mỹ Tho, Cơm - Phở - Bún, mức giá cao, phù hợp gia đình, mở cửa cả ngày, không gian sân vườn, vị trí chợ/khu ẩm thực.", "Đi Ăn", "P1", "M5", "X3", "G2", "T6", "K5", "V8", "(P1 ∧ M5 ∧ X3 ∧ G2 ∧ T6 ∧ K5 ∧ V8) → Q15", "Mỹ Tho, Cơm - Phở - Bún, mức giá cao, phù hợp gia đình, mở cửa cả ngày, không gian sân vườn, vị trí chợ/khu ẩm thực.", "active"),
            ("Hải sản Biển Tân Thành", "Khu du lịch Biển Tân Thành, Gò Công Đông", "admin1", "uploads/Q16.jpg", "Gò Công, Hải sản, mức giá cao, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí ven đồng/nông thôn.", "Đi Ăn", "P2", "M2", "X3", "G2", "T6", "K2", "V9", "(P2 ∧ M2 ∧ X3 ∧ G2 ∧ T6 ∧ K2 ∧ V9) → Q16", "Gò Công, Hải sản, mức giá cao, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí ven đồng/nông thôn.", "active"),
            ("Bánh giá Chợ Giồng", "Khu vực Chợ Vĩnh Bình, Gò Công Tây", "admin1", "uploads/Q17.jpg", "Gò Công, Món đặc sản địa phương, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa sáng, không gian đường phố, vị trí chợ/khu ẩm thực.", "Đi Ăn", "P2", "M1", "X1", "G1", "T1", "K6", "V8", "(P2 ∧ M1 ∧ X1 ∧ G1 ∧ T1 ∧ K6 ∧ V8) → Q17", "Gò Công, Món đặc sản địa phương, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa sáng, không gian đường phố, vị trí chợ/khu ẩm thực.", "active"),
            ("Quán nhậu Phố Biển", "Đường Trương Định, TX Gò Công", "admin1", "uploads/Q18.jpg", "Gò Công, Hải sản, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí ven đồng/nông thôn.", "Đi Ăn", "P2", "M2", "X3", "G3", "T4", "K2", "V9", "(P2 ∧ M2 ∧ X3 ∧ G3 ∧ T4 ∧ K2 ∧ V9) → Q18", "Gò Công, Hải sản, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí ven đồng/nông thôn.", "active"),
            ("Bún thịt mắm tôm chà Gò Công", "Đường Nguyễn Trãi, Phường 2, TX Gò Công", "admin1", "uploads/Q19.jpeg", "Gò Công, Món đặc sản địa phương, mức giá trung bình, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí sân vườn.", "Đi Ăn", "P2", "M1", "X2", "G2", "T6", "K2", "V7", "(P2 ∧ M1 ∧ X2 ∧ G2 ∧ T6 ∧ K2 ∧ V7) → Q19", "Gò Công, Món đặc sản địa phương, mức giá trung bình, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí sân vườn.", "active"),
            ("Bún suông Gò Công", "Đường Võ Duy Linh, Phường 1, TX Gò Công", "admin1", "uploads/Q20.png", "Gò Công, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian bình dân, vị trí lề đường.", "Đi Ăn", "P2", "M1", "X2", "G1", "T1", "K1", "V1", "(P2 ∧ M1 ∧ X2 ∧ G1 ∧ T1 ∧ K1 ∧ V1) → Q20", "Gò Công, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian bình dân, vị trí lề đường.", "active"),
            ("Quán Bò Tơ Gò Công", "Đường Đồng Khởi, Phường 4, TX Gò Công", "admin1", "uploads/Q21.png", "Gò Công, Lẩu - Nướng, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí sân vườn.", "Đi Ăn", "P2", "M3", "X3", "G3", "T4", "K2", "V7", "(P2 ∧ M3 ∧ X3 ∧ G3 ∧ T4 ∧ K2 ∧ V7) → Q21", "Gò Công, Lẩu - Nướng, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí sân vườn.", "active"),
            ("Lẩu gà lá giang Gò Công", "Quốc lộ 50, Bình Xuân, TX Gò Công", "admin1", "uploads/Q22.png", "Gò Công, Lẩu - Nướng, mức giá cao, phù hợp gia đình, mở cửa tối, không gian gia đình, vị trí ven đồng/nông thôn.", "Đi Ăn", "P2", "M3", "X3", "G2", "T4", "K2", "V9", "(P2 ∧ M3 ∧ X3 ∧ G2 ∧ T4 ∧ K2 ∧ V9) → Q22", "Gò Công, Lẩu - Nướng, mức giá cao, phù hợp gia đình, mở cửa tối, không gian gia đình, vị trí ven đồng/nông thôn.", "active"),
            ("Bánh xèo tôm nhảy Gò Công", "Đường Hai Bà Trưng, TX Gò Công", "admin1", "uploads/Q23.jpg", "Gò Công, Món đặc sản địa phương, mức giá trung bình, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí sân vườn.", "Đi Ăn", "P2", "M1", "X2", "G2", "T6", "K2", "V7", "(P2 ∧ M1 ∧ X2 ∧ G2 ∧ T6 ∧ K2 ∧ V7) → Q23", "Gò Công, Món đặc sản địa phương, mức giá trung bình, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí sân vườn.", "active"),
            ("Chè nếp than Gò Công", "Chợ Gò Công, Phường 1, TX Gò Công", "admin1", "uploads/Q24.jpg", "Gò Công, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa chiều, không gian đường phố, vị trí lề đường.", "Đi Ăn", "P2", "M4", "X1", "G1", "T3", "K6", "V1", "(P2 ∧ M4 ∧ X1 ∧ G1 ∧ T3 ∧ K6 ∧ V1) → Q24", "Gò Công, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa chiều, không gian đường phố, vị trí lề đường.", "active"),
            ("Cơm tấm đêm Gò Công", "Góc đường Nguyễn Trọng Dân, TX Gò Công", "admin1", "uploads/Q25.jpg", "Gò Công, Cơm - Phở - Bún, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa khuya, không gian đường phố, vị trí lề đường.", "Đi Ăn", "P2", "M5", "X1", "G1", "T5", "K6", "V1", "(P2 ∧ M5 ∧ X1 ∧ G1 ∧ T5 ∧ K6 ∧ V1) → Q25", "Gò Công, Cơm - Phở - Bún, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa khuya, không gian đường phố, vị trí lề đường.", "active"),
            ("Mekong Rest Stop Cái Bè", "Quốc lộ 1A, An Thái Trung, Cái Bè", "admin1", "uploads/Q26.jpg", "Cai Lậy - Cái Bè, Món đặc sản địa phương, mức giá sang trọng, phù hợp đoàn / du lịch, mở cửa cả ngày, không gian bình dân, vị trí lề đường.", "Đi Ăn", "P3", "M1", "X4", "G4", "T6", "K1", "V1", "(P3 ∧ M1 ∧ X4 ∧ G4 ∧ T6 ∧ K1 ∧ V1) → Q26", "Cai Lậy - Cái Bè, Món đặc sản địa phương, mức giá sang trọng, phù hợp đoàn / du lịch, mở cửa cả ngày, không gian bình dân, vị trí lề đường.", "active"),
            ("Lẩu Dê Cai Lậy", "Khu 4, Thị xã Cai Lậy", "admin1", "uploads/Q27.jpg", "Cai Lậy - Cái Bè, Lẩu - Nướng, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí sân vườn.", "Đi Ăn", "P3", "M3", "X3", "G3", "T4", "K2", "V7", "(P3 ∧ M3 ∧ X3 ∧ G3 ∧ T4 ∧ K2 ∧ V7) → Q27", "Cai Lậy - Cái Bè, Lẩu - Nướng, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí sân vườn.", "active"),
            ("Bún riêu cua ốc Cai Lậy", "Đường 30/4, Phường 1, TX Cai Lậy", "admin1", "uploads/Q28.jpg", "Cai Lậy - Cái Bè, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian bình dân, vị trí trong hẻm.", "Đi Ăn", "P3", "M1", "X2", "G1", "T1", "K1", "V2", "(P3 ∧ M1 ∧ X2 ∧ G1 ∧ T1 ∧ K1 ∧ V2) → Q28", "Cai Lậy - Cái Bè, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian bình dân, vị trí trong hẻm.", "active"),
            ("Quán Cây Bưởi Cai Lậy", "Quốc lộ 1A, Phường 2, TX Cai Lậy", "admin1", "uploads/Q29.jpg", "Cai Lậy - Cái Bè, Món đặc sản địa phương, mức giá cao, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí sân vườn.", "Đi Ăn", "P3", "M1", "X3", "G2", "T6", "K2", "V7", "(P3 ∧ M1 ∧ X3 ∧ G2 ∧ T6 ∧ K2 ∧ V7) → Q29", "Cai Lậy - Cái Bè, Món đặc sản địa phương, mức giá cao, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí sân vườn.", "active"),
            ("Lẩu mắm Cái Bè", "Đường dọc Bờ Kè sông Tiền, Cái Bè", "admin1", "uploads/Q30.jpg", "Cai Lậy - Cái Bè, Món đặc sản địa phương, mức giá cao, phù hợp gia đình, mở cửa tối, không gian gia đình, vị trí ven đồng/nông thôn.", "Đi Ăn", "P3", "M1", "X3", "G2", "T4", "K2", "V9", "(P3 ∧ M1 ∧ X3 ∧ G2 ∧ T4 ∧ K2 ∧ V9) → Q30", "Cai Lậy - Cái Bè, Món đặc sản địa phương, mức giá cao, phù hợp gia đình, mở cửa tối, không gian gia đình, vị trí ven đồng/nông thôn.", "active"),
            ("Ẩm thực thuyền Chợ Nổi Cái Bè", "Khu vực ngã ba sông Chợ Nổi Cái Bè", "admin1", "uploads/Q31.jpeg", "Cai Lậy - Cái Bè, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa sáng, không gian đường phố, vị trí bờ sông.", "Đi Ăn", "P3", "M4", "X1", "G1", "T1", "K6", "V3", "(P3 ∧ M4 ∧ X1 ∧ G1 ∧ T1 ∧ K6 ∧ V3) → Q31", "Cai Lậy - Cái Bè, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa sáng, không gian đường phố, vị trí bờ sông.", "active"),
            ("Nhà hàng Xẻo Mây Cái Bè", "Ấp Hòa Phúc, xã Hòa Khánh, Cái Bè", "admin1", "uploads/Q32.jpg", "Cai Lậy - Cái Bè, Cơm - Phở - Bún, mức giá cao, phù hợp gia đình, mở cửa cả ngày, không gian sang trọng, vị trí khu du lịch.", "Đi Ăn", "P3", "M5", "X3", "G2", "T6", "K4", "V10", "(P3 ∧ M5 ∧ X3 ∧ G2 ∧ T6 ∧ K4 ∧ V10) → Q32", "Cai Lậy - Cái Bè, Cơm - Phở - Bún, mức giá cao, phù hợp gia đình, mở cửa cả ngày, không gian sang trọng, vị trí khu du lịch.", "active"),
            ("Bánh tráng nướng Cái Bè", "Khu vực bờ kè Cái Bè", "admin1", "uploads/Q33.jpg", "Cai Lậy - Cái Bè, Ăn vặt - Giải khát, mức giá rẻ, phù hợp bạn bè / nhóm, mở cửa tối, không gian đường phố, vị trí lề đường.", "Đi Ăn", "P3", "M4", "X1", "G3", "T4", "K6", "V1", "(P3 ∧ M4 ∧ X1 ∧ G3 ∧ T4 ∧ K6 ∧ V1) → Q33", "Cai Lậy - Cái Bè, Ăn vặt - Giải khát, mức giá rẻ, phù hợp bạn bè / nhóm, mở cửa tối, không gian đường phố, vị trí lề đường.", "active"),
            ("Bánh canh giò heo Cai Lậy", "Chợ Cai Lậy, Phường 1, TX Cai Lậy", "admin1", "uploads/Q34.jpg", "Cai Lậy - Cái Bè, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian bình dân, vị trí trong hẻm.", "Đi Ăn", "P3", "M1", "X2", "G1", "T6", "K1", "V2", "(P3 ∧ M1 ∧ X2 ∧ G1 ∧ T6 ∧ K1 ∧ V2) → Q34", "Cai Lậy - Cái Bè, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian bình dân, vị trí trong hẻm.", "active"),
            ("Quán Ốc Đêm Cai Lậy", "Khu 3, Phường 5, TX Cai Lậy", "admin1", "uploads/Q35.jpg", "Cai Lậy - Cái Bè, Ăn vặt - Giải khát, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa khuya, không gian bình dân, vị trí lề đường.", "Đi Ăn", "P3", "M4", "X2", "G3", "T5", "K1", "V1", "(P3 ∧ M4 ∧ X2 ∧ G3 ∧ T5 ∧ K1 ∧ V1) → Q35", "Cai Lậy - Cái Bè, Ăn vặt - Giải khát, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa khuya, không gian bình dân, vị trí lề đường.", "active"),
            ("Lẩu bò Ba Lợi Cai Lậy", "Đường Trương Vĩnh Ký, Phường 1, Cai Lậy", "admin1", "uploads/Q36.jpg", "Cai Lậy - Cái Bè, Lẩu - Nướng, mức giá cao, phù hợp gia đình, mở cửa tối, không gian gia đình, vị trí ven đồng/nông thôn.", "Đi Ăn", "P3", "M3", "X3", "G2", "T4", "K2", "V9", "(P3 ∧ M3 ∧ X3 ∧ G2 ∧ T4 ∧ K2 ∧ V9) → Q36", "Cai Lậy - Cái Bè, Lẩu - Nướng, mức giá cao, phù hợp gia đình, mở cửa tối, không gian gia đình, vị trí ven đồng/nông thôn.", "active"),
            ("Cơm niêu Cái Bè", "Quốc lộ 1A, ngã ba An Hữu, Cái Bè", "admin1", "uploads/Q37.jpg", "Cai Lậy - Cái Bè, Cơm - Phở - Bún, mức giá cao, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí sân vườn.", "Đi Ăn", "P3", "M5", "X3", "G2", "T6", "K2", "V7", "(P3 ∧ M5 ∧ X3 ∧ G2 ∧ T6 ∧ K2 ∧ V7) → Q37", "Cai Lậy - Cái Bè, Cơm - Phở - Bún, mức giá cao, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí sân vườn.", "active"),
            ("Hủ tiếu mực Cai Lậy", "Đường Nguyễn Huệ, Phường 1, Cai Lậy", "admin1", "uploads/Q38.jpg", "Cai Lậy - Cái Bè, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian bình dân, vị trí lề đường.", "Đi Ăn", "P3", "M1", "X2", "G1", "T1", "K1", "V1", "(P3 ∧ M1 ∧ X2 ∧ G1 ∧ T1 ∧ K1 ∧ V1) → Q38", "Cai Lậy - Cái Bè, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian bình dân, vị trí lề đường.", "active"),
            ("Cháo vịt Cai Lậy", "Ngã tư Huyện Đội, Cai Lậy", "admin1", "uploads/Q39.jpg", "Cai Lậy - Cái Bè, Cơm - Phở - Bún, mức giá trung bình, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí sân vườn.", "Đi Ăn", "P3", "M5", "X2", "G2", "T6", "K2", "V7", "(P3 ∧ M5 ∧ X2 ∧ G2 ∧ T6 ∧ K2 ∧ V7) → Q39", "Cai Lậy - Cái Bè, Cơm - Phở - Bún, mức giá trung bình, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí sân vườn.", "active"),
            ("Quán ăn sinh thái Cái Bè", "Làng cổ Đông Hòa Hiệp, Cái Bè", "admin1", "uploads/Q40.jpg", "Cai Lậy - Cái Bè, Cơm - Phở - Bún, mức giá sang trọng, phù hợp bạn bè / nhóm, mở cửa cả ngày, không gian sang trọng, vị trí khu du lịch.", "Đi Ăn", "P3", "M5", "X4", "G3", "T6", "K4", "V10", "(P3 ∧ M5 ∧ X4 ∧ G3 ∧ T6 ∧ K4 ∧ V10) → Q40", "Cai Lậy - Cái Bè, Cơm - Phở - Bún, mức giá sang trọng, phù hợp bạn bè / nhóm, mở cửa cả ngày, không gian sang trọng, vị trí khu du lịch.", "active"),
            ("Bún thịt nướng Châu Thành", "Vòng xoay ngã 3 Trung Lương, Châu Thành", "admin1", "uploads/Q41.jpg", "Châu Thành - Chợ Gạo - Tân Phước, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian bình dân, vị trí lề đường.", "Đi Ăn", "P4", "M1", "X2", "G1", "T1", "K1", "V1", "(P4 ∧ M1 ∧ X2 ∧ G1 ∧ T1 ∧ K1 ∧ V1) → Q41", "Châu Thành - Chợ Gạo - Tân Phước, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian bình dân, vị trí lề đường.", "active"),
            ("Quán chay Châu Thành", "Quốc lộ 1A, Tân Lý Tây, Châu Thành", "admin1", "uploads/Q42.jpg", "Châu Thành - Chợ Gạo - Tân Phước, Món chay, mức giá trung bình, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí ven đồng/nông thôn.", "Đi Ăn", "P4", "M6", "X2", "G2", "T6", "K2", "V9", "(P4 ∧ M6 ∧ X2 ∧ G2 ∧ T6 ∧ K2 ∧ V9) → Q42", "Châu Thành - Chợ Gạo - Tân Phước, Món chay, mức giá trung bình, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí ven đồng/nông thôn.", "active"),
            ("Lẩu cá lóc Chợ Gạo", "Thị trấn Chợ Gạo, huyện Chợ Gạo", "admin1", "uploads/Q43.jpg", "Châu Thành - Chợ Gạo - Tân Phước, Lẩu - Nướng, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí chợ/khu ẩm thực.", "Đi Ăn", "P4", "M3", "X3", "G3", "T4", "K2", "V8", "(P4 ∧ M3 ∧ X3 ∧ G3 ∧ T4 ∧ K2 ∧ V8) → Q43", "Châu Thành - Chợ Gạo - Tân Phước, Lẩu - Nướng, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí chợ/khu ẩm thực.", "active"),
            ("Gà hầm sả Chợ Gạo", "Tỉnh lộ 879, Xuân Đông, Chợ Gạo", "admin1", "uploads/Q44.jpg", "Châu Thành - Chợ Gạo - Tân Phước, Cơm - Phở - Bún, mức giá cao, phù hợp gia đình, mở cửa sáng, không gian gia đình, vị trí chợ/khu ẩm thực.", "Đi Ăn", "P4", "M5", "X3", "G2", "T1", "K2", "V8", "(P4 ∧ M5 ∧ X3 ∧ G2 ∧ T1 ∧ K2 ∧ V8) → Q44", "Châu Thành - Chợ Gạo - Tân Phước, Cơm - Phở - Bún, mức giá cao, phù hợp gia đình, mở cửa sáng, không gian gia đình, vị trí chợ/khu ẩm thực.", "active"),
            ("Bánh bèo Chợ Gạo", "Khu vực chợ Chợ Gạo", "admin1", "uploads/Q45.jpg", "Châu Thành - Chợ Gạo - Tân Phước, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa sáng, không gian đường phố, vị trí chợ/khu ẩm thực.", "Đi Ăn", "P4", "M4", "X1", "G1", "T1", "K6", "V8", "(P4 ∧ M4 ∧ X1 ∧ G1 ∧ T1 ∧ K6 ∧ V8) → Q45", "Châu Thành - Chợ Gạo - Tân Phước, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa sáng, không gian đường phố, vị trí chợ/khu ẩm thực.", "active"),
            ("Quán Khóm Tân Phước", "Thị trấn Mỹ Phước, huyện Tân Phước", "admin1", "uploads/Q46.jpg", "Châu Thành - Chợ Gạo - Tân Phước, Món đặc sản địa phương, mức giá cao, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí ven đồng/nông thôn.", "Đi Ăn", "P4", "M1", "X3", "G2", "T6", "K2", "V9", "(P4 ∧ M1 ∧ X3 ∧ G2 ∧ T6 ∧ K2 ∧ V9) → Q46", "Châu Thành - Chợ Gạo - Tân Phước, Món đặc sản địa phương, mức giá cao, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí ven đồng/nông thôn.", "active"),
            ("Cơm chay Tân Phước", "Đường vào Thiền viện Trúc Lâm Chánh Giác", "admin1", "uploads/Q47.jpg", "Châu Thành - Chợ Gạo - Tân Phước, Món chay, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian đường phố, vị trí lề đường.", "Đi Ăn", "P4", "M6", "X1", "G1", "T6", "K6", "V1", "(P4 ∧ M6 ∧ X1 ∧ G1 ∧ T6 ∧ K6 ∧ V1) → Q47", "Châu Thành - Chợ Gạo - Tân Phước, Món chay, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian đường phố, vị trí lề đường.", "active"),
            ("Cá lăng nấu ngót Chợ Gạo", "Quán ven kênh Chợ Gạo", "admin1", "uploads/Q48.jpg", "Châu Thành - Chợ Gạo - Tân Phước, Cơm - Phở - Bún, mức giá cao, phù hợp gia đình, mở cửa sáng, không gian gia đình, vị trí chợ/khu ẩm thực.", "Đi Ăn", "P4", "M5", "X3", "G2", "T1", "K2", "V8", "(P4 ∧ M5 ∧ X3 ∧ G2 ∧ T1 ∧ K2 ∧ V8) → Q48", "Châu Thành - Chợ Gạo - Tân Phước, Cơm - Phở - Bún, mức giá cao, phù hợp gia đình, mở cửa sáng, không gian gia đình, vị trí chợ/khu ẩm thực.", "active"),
            ("Quán nướng ngói Châu Thành", "Tân Hương, huyện Châu Thành", "admin1", "uploads/Q49.jpg", "Châu Thành - Chợ Gạo - Tân Phước, Lẩu - Nướng, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí sân vườn.", "Đi Ăn", "P4", "M3", "X3", "G3", "T4", "K2", "V7", "(P4 ∧ M3 ∧ X3 ∧ G3 ∧ T4 ∧ K2 ∧ V7) → Q49", "Châu Thành - Chợ Gạo - Tân Phước, Lẩu - Nướng, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí sân vườn.", "active"),
            ("Đặc sản rắn Tân Phước", "Khu vực Đồng Tháp Mười, Tân Phước", "admin1", "uploads/Q50.jpg", "Châu Thành - Chợ Gạo - Tân Phước, Món đặc sản địa phương, mức giá cao, phù hợp bạn bè / nhóm, mở cửa cả ngày, không gian gia đình, vị trí ven đồng/nông thôn.", "Đi Ăn", "P4", "M1", "X3", "G3", "T6", "K2", "V9", "(P4 ∧ M1 ∧ X3 ∧ G3 ∧ T6 ∧ K2 ∧ V9) → Q50", "Châu Thành - Chợ Gạo - Tân Phước, Món đặc sản địa phương, mức giá cao, phù hợp bạn bè / nhóm, mở cửa cả ngày, không gian gia đình, vị trí ven đồng/nông thôn.", "active"),
            ("Lẩu mắm Tám Lợi Cao Lãnh", "54 Tôn Đức Thắng, Phường 1, TP. Cao Lãnh", "admin1", "uploads/Q51.jpg", "Cao Lãnh, Món đặc sản địa phương, mức giá cao, phù hợp gia đình, mở cửa tối, không gian gia đình, vị trí sân vườn.", "Đi Ăn", "P5", "M1", "X3", "G2", "T4", "K2", "V7", "(P5 ∧ M1 ∧ X3 ∧ G2 ∧ T4 ∧ K2 ∧ V7) → Q51", "Cao Lãnh, Món đặc sản địa phương, mức giá cao, phù hợp gia đình, mở cửa tối, không gian gia đình, vị trí sân vườn.", "active"),
            ("Chợ đêm Cao Lãnh", "Đường Phạm Hữu Lầu, Phường 4, TP. Cao Lãnh", "admin1", "uploads/Q52.jpg", "Cao Lãnh, Ăn vặt - Giải khát, mức giá rẻ, phù hợp bạn bè / nhóm, mở cửa khuya, không gian đường phố, vị trí chợ/khu ẩm thực.", "Đi Ăn", "P5", "M4", "X1", "G3", "T5", "K6", "V8", "(P5 ∧ M4 ∧ X1 ∧ G3 ∧ T5 ∧ K6 ∧ V8) → Q52", "Cao Lãnh, Ăn vặt - Giải khát, mức giá rẻ, phù hợp bạn bè / nhóm, mở cửa khuya, không gian đường phố, vị trí chợ/khu ẩm thực.", "active"),
            ("Nhà hàng sinh thái Xẻo Quýt", "Khu di tích Xẻo Quýt, Mỹ Hiệp, Cao Lãnh", "admin1", "uploads/Q53.jpg", "Cao Lãnh, Món đặc sản địa phương, mức giá sang trọng, phù hợp đoàn / du lịch, mở cửa cả ngày, không gian sang trọng, vị trí khu du lịch.", "Đi Ăn", "P5", "M1", "X4", "G4", "T6", "K4", "V10", "(P5 ∧ M1 ∧ X4 ∧ G4 ∧ T6 ∧ K4 ∧ V10) → Q53", "Cao Lãnh, Món đặc sản địa phương, mức giá sang trọng, phù hợp đoàn / du lịch, mở cửa cả ngày, không gian sang trọng, vị trí khu du lịch.", "active"),
            ("Ẩm thực Gáo Giồng", "Khu du lịch sinh thái Gáo Giồng, Cao Lãnh", "admin1", "uploads/Q54.png", "Cao Lãnh, Món đặc sản địa phương, mức giá cao, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí khu du lịch.", "Đi Ăn", "P5", "M1", "X3", "G2", "T6", "K2", "V10", "(P5 ∧ M1 ∧ X3 ∧ G2 ∧ T6 ∧ K2 ∧ V10) → Q54", "Cao Lãnh, Món đặc sản địa phương, mức giá cao, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí khu du lịch.", "active"),
            ("Cơm gà Tiên Tiên Cao Lãnh", "225 Ngô Thì Nhậm, Phường 1, TP. Cao Lãnh", "admin1", "uploads/Q55.jpg", "Cao Lãnh, Cơm - Phở - Bún, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa trưa, không gian bình dân, vị trí trong hẻm.", "Đi Ăn", "P5", "M5", "X2", "G1", "T2", "K1", "V2", "(P5 ∧ M5 ∧ X2 ∧ G1 ∧ T2 ∧ K1 ∧ V2) → Q55", "Cao Lãnh, Cơm - Phở - Bún, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa trưa, không gian bình dân, vị trí trong hẻm.", "active"),
            ("Quán ốc 123 Cao Lãnh", "Đường Lý Thường Kiệt, TP. Cao Lãnh", "admin1", "uploads/Q56.jpg", "Cao Lãnh, Ăn vặt - Giải khát, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa cả ngày, không gian bình dân, vị trí lề đường.", "Đi Ăn", "P5", "M4", "X2", "G3", "T6", "K1", "V1", "(P5 ∧ M4 ∧ X2 ∧ G3 ∧ T6 ∧ K1 ∧ V1) → Q56", "Cao Lãnh, Ăn vặt - Giải khát, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa cả ngày, không gian bình dân, vị trí lề đường.", "active"),
            ("Bò Tơ 5 Sánh Cao Lãnh", "145 Nguyễn Huệ, Phường 2, TP. Cao Lãnh", "admin1", "uploads/Q57.jpg", "Cao Lãnh, Lẩu - Nướng, mức giá cao, phù hợp gia đình, mở cửa tối, không gian gia đình, vị trí sân vườn.", "Đi Ăn", "P5", "M3", "X3", "G2", "T4", "K2", "V7", "(P5 ∧ M3 ∧ X3 ∧ G2 ∧ T4 ∧ K2 ∧ V7) → Q57", "Cao Lãnh, Lẩu - Nướng, mức giá cao, phù hợp gia đình, mở cửa tối, không gian gia đình, vị trí sân vườn.", "active"),
            ("Hủ tiếu Nam Vang Thành Đạt", "Đường Nguyễn Thái Học, TP. Cao Lãnh", "admin1", "uploads/Q58.jpg", "Cao Lãnh, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian bình dân, vị trí trong hẻm.", "Đi Ăn", "P5", "M1", "X2", "G1", "T1", "K1", "V2", "(P5 ∧ M1 ∧ X2 ∧ G1 ∧ T1 ∧ K1 ∧ V2) → Q58", "Cao Lãnh, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian bình dân, vị trí trong hẻm.", "active"),
            ("Bánh xèo Hồng Ngọc", "Đường Tôn Đức Thắng, Phường 1, TP. Cao Lãnh", "admin1", "uploads/Q59.jpg", "Cao Lãnh, Món đặc sản địa phương, mức giá trung bình, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí bờ hồ/ao sen.", "Đi Ăn", "P5", "M1", "X2", "G2", "T6", "K2", "V4", "(P5 ∧ M1 ∧ X2 ∧ G2 ∧ T6 ∧ K2 ∧ V4) → Q59", "Cao Lãnh, Món đặc sản địa phương, mức giá trung bình, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí bờ hồ/ao sen.", "active"),
            ("Quán Làng Nướng Cao Lãnh", "Đường Nguyễn Đình Chiểu, TP. Cao Lãnh", "admin1", "uploads/Q60.png", "Cao Lãnh, Lẩu - Nướng, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian sân vườn, vị trí chợ/khu ẩm thực.", "Đi Ăn", "P5", "M3", "X3", "G3", "T4", "K5", "V8", "(P5 ∧ M3 ∧ X3 ∧ G3 ∧ T4 ∧ K5 ∧ V8) → Q60", "Cao Lãnh, Lẩu - Nướng, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian sân vườn, vị trí chợ/khu ẩm thực.", "active"),
            ("Lẩu cua đồng Cao Lãnh", "Đường Phù Đổng, Phường Mỹ Phú, TP. Cao Lãnh", "admin1", "uploads/Q61.jpg", "Cao Lãnh, Lẩu - Nướng, mức giá cao, phù hợp gia đình, mở cửa tối, không gian gia đình, vị trí sân vườn.", "Đi Ăn", "P5", "M3", "X3", "G2", "T4", "K2", "V7", "(P5 ∧ M3 ∧ X3 ∧ G2 ∧ T4 ∧ K2 ∧ V7) → Q61", "Cao Lãnh, Lẩu - Nướng, mức giá cao, phù hợp gia đình, mở cửa tối, không gian gia đình, vị trí sân vườn.", "active"),
            ("Quán chay Hoa Sen Cao Lãnh", "Đường Đốc Binh Kiều, Phường 2, TP. Cao Lãnh", "admin1", "uploads/Q62.jpg", "Cao Lãnh, Món chay, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian lãng mạn, vị trí bờ hồ/ao sen.", "Đi Ăn", "P5", "M6", "X2", "G1", "T6", "K3", "V4", "(P5 ∧ M6 ∧ X2 ∧ G1 ∧ T6 ∧ K3 ∧ V4) → Q62", "Cao Lãnh, Món chay, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian lãng mạn, vị trí bờ hồ/ao sen.", "active"),
            ("Chuột đồng nướng quay lu Cao Lãnh", "Khu vực ngoại ô Phường 6, TP. Cao Lãnh", "admin1", "uploads/Q63.jpg", "Cao Lãnh, Món đặc sản địa phương, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí sân vườn.", "Đi Ăn", "P5", "M1", "X3", "G3", "T4", "K2", "V7", "(P5 ∧ M1 ∧ X3 ∧ G3 ∧ T4 ∧ K2 ∧ V7) → Q63", "Cao Lãnh, Món đặc sản địa phương, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí sân vườn.", "active"),
            ("Trà sữa Phúc Long Cao Lãnh", "Vincom Plaza, Đường 30/4, TP. Cao Lãnh", "admin1", "uploads/Q64.jpg", "Cao Lãnh, Ăn vặt - Giải khát, mức giá rẻ, phù hợp bạn bè / nhóm, mở cửa chiều, không gian sân vườn, vị trí chợ/khu ẩm thực.", "Đi Ăn", "P5", "M4", "X1", "G3", "T3", "K5", "V8", "(P5 ∧ M4 ∧ X1 ∧ G3 ∧ T3 ∧ K5 ∧ V8) → Q64", "Cao Lãnh, Ăn vặt - Giải khát, mức giá rẻ, phù hợp bạn bè / nhóm, mở cửa chiều, không gian sân vườn, vị trí chợ/khu ẩm thực.", "active"),
            ("Bánh cống Cô Thu", "Cổng công viên Văn Miếu, TP. Cao Lãnh", "admin1", "uploads/Q65.jpg", "Cao Lãnh, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian đường phố, vị trí lề đường.", "Đi Ăn", "P5", "M4", "X1", "G1", "T6", "K6", "V1", "(P5 ∧ M4 ∧ X1 ∧ G1 ∧ T6 ∧ K6 ∧ V1) → Q65", "Cao Lãnh, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian đường phố, vị trí lề đường.", "active"),
            ("Hủ tiếu Bà Sẩm", "188 Trần Hưng Đạo, Phường 1, TP. Sa Đéc", "admin1", "uploads/Q66.jpg", "Sa Đéc, Món đặc sản địa phương, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa sáng, không gian đường phố, vị trí lề đường.", "Đi Ăn", "P6", "M1", "X1", "G1", "T1", "K6", "V1", "(P6 ∧ M1 ∧ X1 ∧ G1 ∧ T1 ∧ K6 ∧ V1) → Q66", "Sa Đéc, Món đặc sản địa phương, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa sáng, không gian đường phố, vị trí lề đường.", "active"),
            ("Khu ẩm thực Làng Bột Sa Đéc", "Khóm 2, Phường 2, TP. Sa Đéc", "admin1", "uploads/Q67.jpg", "Sa Đéc, Món đặc sản địa phương, mức giá trung bình, phù hợp gia đình, mở cửa cả ngày, không gian sân vườn, vị trí chợ/khu ẩm thực.", "Đi Ăn", "P6", "M1", "X2", "G2", "T6", "K5", "V8", "(P6 ∧ M1 ∧ X2 ∧ G2 ∧ T6 ∧ K5 ∧ V8) → Q67", "Sa Đéc, Món đặc sản địa phương, mức giá trung bình, phù hợp gia đình, mở cửa cả ngày, không gian sân vườn, vị trí chợ/khu ẩm thực.", "active"),
            ("Cafe Làng Hoa Sa Đéc", "Đường Hoa Sa Đéc, Tân Quy Đông, TP. Sa Đéc", "admin1", "uploads/Q68.jpg", "Sa Đéc, Ăn vặt - Giải khát, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian sân vườn, vị trí chợ/khu ẩm thực.", "Đi Ăn", "P6", "M4", "X2", "G1", "T6", "K5", "V8", "(P6 ∧ M4 ∧ X2 ∧ G1 ∧ T6 ∧ K5 ∧ V8) → Q68", "Sa Đéc, Ăn vặt - Giải khát, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian sân vườn, vị trí chợ/khu ẩm thực.", "active"),
            ("Quán ăn Rừng Hoa", "Tỉnh lộ 848, Tân Quy Đông, TP. Sa Đéc", "admin1", "uploads/Q69.jpg", "Sa Đéc, Cơm - Phở - Bún, mức giá cao, phù hợp gia đình, mở cửa cả ngày, không gian lãng mạn, vị trí sân vườn.", "Đi Ăn", "P6", "M5", "X3", "G2", "T6", "K3", "V7", "(P6 ∧ M5 ∧ X3 ∧ G2 ∧ T6 ∧ K3 ∧ V7) → Q69", "Sa Đéc, Cơm - Phở - Bún, mức giá cao, phù hợp gia đình, mở cửa cả ngày, không gian lãng mạn, vị trí sân vườn.", "active"),
            ("Bánh tằm bì Sa Đéc", "Chợ Thực phẩm Sa Đéc, TP. Sa Đéc", "admin1", "uploads/Q70.jpg", "Sa Đéc, Món đặc sản địa phương, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian đường phố, vị trí lề đường.", "Đi Ăn", "P6", "M1", "X1", "G1", "T6", "K6", "V1", "(P6 ∧ M1 ∧ X1 ∧ G1 ∧ T6 ∧ K6 ∧ V1) → Q70", "Sa Đéc, Món đặc sản địa phương, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian đường phố, vị trí lề đường.", "active"),
            ("Hủ tiếu chay Kiến An Cung", "Gần chùa Kiến An Cung, Phường 2, TP. Sa Đéc", "admin1", "uploads/Q71.jpg", "Sa Đéc, Món chay, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa sáng, không gian đường phố, vị trí lề đường.", "Đi Ăn", "P6", "M6", "X1", "G1", "T1", "K6", "V1", "(P6 ∧ M6 ∧ X1 ∧ G1 ∧ T1 ∧ K6 ∧ V1) → Q71", "Sa Đéc, Món chay, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa sáng, không gian đường phố, vị trí lề đường.", "active"),
            ("Quán Ốc Phương Sa Đéc", "Bờ kè sông Sa Đéc, Phường 3, TP. Sa Đéc", "admin1", "uploads/Q72.jpg", "Sa Đéc, Ăn vặt - Giải khát, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa cả ngày, không gian bình dân, vị trí lề đường.", "Đi Ăn", "P6", "M4", "X2", "G3", "T6", "K1", "V1", "(P6 ∧ M4 ∧ X2 ∧ G3 ∧ T6 ∧ K1 ∧ V1) → Q72", "Sa Đéc, Ăn vặt - Giải khát, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa cả ngày, không gian bình dân, vị trí lề đường.", "active"),
            ("Bánh xèo dì Dân Sa Đéc", "Đường Nguyễn Sinh Sắc, Phường 2, TP. Sa Đéc", "admin1", "uploads/Q73.jpg", "Sa Đéc, Món đặc sản địa phương, mức giá trung bình, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí sân vườn.", "Đi Ăn", "P6", "M1", "X2", "G2", "T6", "K2", "V7", "(P6 ∧ M1 ∧ X2 ∧ G2 ∧ T6 ∧ K2 ∧ V7) → Q73", "Sa Đéc, Món đặc sản địa phương, mức giá trung bình, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí sân vườn.", "active"),
            ("Chè đậu đỏ Sa Đéc", "Đường Hùng Vương, Phường 1, TP. Sa Đéc", "admin1", "uploads/Q74.jpg", "Sa Đéc, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa chiều, không gian đường phố, vị trí lề đường.", "Đi Ăn", "P6", "M4", "X1", "G1", "T3", "K6", "V1", "(P6 ∧ M4 ∧ X1 ∧ G1 ∧ T3 ∧ K6 ∧ V1) → Q74", "Sa Đéc, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa chiều, không gian đường phố, vị trí lề đường.", "active"),
            ("Cơm gà xối mỡ Hải Yến", "Đường Lý Thường Kiệt, Phường 1, TP. Sa Đéc", "admin1", "uploads/Q75.jpg", "Sa Đéc, Cơm - Phở - Bún, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa trưa, không gian bình dân, vị trí lề đường.", "Đi Ăn", "P6", "M5", "X2", "G1", "T2", "K1", "V1", "(P6 ∧ M5 ∧ X2 ∧ G1 ∧ T2 ∧ K1 ∧ V1) → Q75", "Sa Đéc, Cơm - Phở - Bún, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa trưa, không gian bình dân, vị trí lề đường.", "active"),
            ("Lò nem Giáo Thơ Lai Vung", "Quốc lộ 80, xã Tân Thành, huyện Lai Vung", "admin1", "uploads/Q76.jpg", "Lai Vung - Lấp Vò, Món đặc sản địa phương, mức giá trung bình, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí ven đồng/nông thôn.", "Đi Ăn", "P7", "M1", "X2", "G2", "T6", "K2", "V9", "(P7 ∧ M1 ∧ X2 ∧ G2 ∧ T6 ∧ K2 ∧ V9) → Q76", "Lai Vung - Lấp Vò, Món đặc sản địa phương, mức giá trung bình, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí ven đồng/nông thôn.", "active"),
            ("Lò nem Út Thẳng Lai Vung", "Quốc lộ 80, Long Hậu, huyện Lai Vung", "admin1", "uploads/Q77.jpg", "Lai Vung - Lấp Vò, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian bình dân, vị trí lề đường.", "Đi Ăn", "P7", "M1", "X2", "G1", "T6", "K1", "V1", "(P7 ∧ M1 ∧ X2 ∧ G1 ∧ T6 ∧ K1 ∧ V1) → Q77", "Lai Vung - Lấp Vò, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian bình dân, vị trí lề đường.", "active"),
            ("Cá lóc nướng trui Lai Vung", "Quán ven sông Hậu, xã Tân Dương, Lai Vung", "admin1", "uploads/Q78.jpg", "Lai Vung - Lấp Vò, Món đặc sản địa phương, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí ven đồng/nông thôn.", "Đi Ăn", "P7", "M1", "X3", "G3", "T4", "K2", "V9", "(P7 ∧ M1 ∧ X3 ∧ G3 ∧ T4 ∧ K2 ∧ V9) → Q78", "Lai Vung - Lấp Vò, Món đặc sản địa phương, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí ven đồng/nông thôn.", "active"),
            ("Quán ăn đồng quê Lai Vung", "Ngã ba rạch Nha Mân, Lai Vung", "admin1", "uploads/Q79.jpg", "Lai Vung - Lấp Vò, Cơm - Phở - Bún, mức giá cao, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí sân vườn.", "Đi Ăn", "P7", "M5", "X3", "G2", "T6", "K2", "V7", "(P7 ∧ M5 ∧ X3 ∧ G2 ∧ T6 ∧ K2 ∧ V7) → Q79", "Lai Vung - Lấp Vò, Cơm - Phở - Bún, mức giá cao, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí sân vườn.", "active"),
            ("Lẩu bò Lấp Vò", "Thị trấn Lấp Vò, huyện Lấp Vò", "admin1", "uploads/Q80.jpg", "Lai Vung - Lấp Vò, Lẩu - Nướng, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí ven đồng/nông thôn.", "Đi Ăn", "P7", "M3", "X3", "G3", "T4", "K2", "V9", "(P7 ∧ M3 ∧ X3 ∧ G3 ∧ T4 ∧ K2 ∧ V9) → Q80", "Lai Vung - Lấp Vò, Lẩu - Nướng, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí ven đồng/nông thôn.", "active"),
            ("Gà nướng đất sét Lấp Vò", "Quán lá ven Quốc lộ 80, Lấp Vò", "admin1", "uploads/Q81.jpg", "Lai Vung - Lấp Vò, Món đặc sản địa phương, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí sân vườn.", "Đi Ăn", "P7", "M1", "X3", "G3", "T4", "K2", "V7", "(P7 ∧ M1 ∧ X3 ∧ G3 ∧ T4 ∧ K2 ∧ V7) → Q81", "Lai Vung - Lấp Vò, Món đặc sản địa phương, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí sân vườn.", "active"),
            ("Bún cá Lấp Vò", "Khu vực chợ Lấp Vò", "admin1", "uploads/Q82.jpg", "Lai Vung - Lấp Vò, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian bình dân, vị trí trong hẻm.", "Đi Ăn", "P7", "M1", "X2", "G1", "T1", "K1", "V2", "(P7 ∧ M1 ∧ X2 ∧ G1 ∧ T1 ∧ K1 ∧ V2) → Q82", "Lai Vung - Lấp Vò, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian bình dân, vị trí trong hẻm.", "active"),
            ("Bánh xèo Lai Vung", "Thị trấn Lai Vung, huyện Lai Vung", "admin1", "uploads/Q83.jpg", "Lai Vung - Lấp Vò, Món đặc sản địa phương, mức giá trung bình, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí sân vườn.", "Đi Ăn", "P7", "M1", "X2", "G2", "T6", "K2", "V7", "(P7 ∧ M1 ∧ X2 ∧ G2 ∧ T6 ∧ K2 ∧ V7) → Q83", "Lai Vung - Lấp Vò, Món đặc sản địa phương, mức giá trung bình, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí sân vườn.", "active"),
            ("Cháo cá lóc Lấp Vò", "Đường Vàm Cống, huyện Lấp Vò", "admin1", "uploads/Q84.jpg", "Lai Vung - Lấp Vò, Món đặc sản địa phương, mức giá cao, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí ven đồng/nông thôn.", "Đi Ăn", "P7", "M1", "X3", "G2", "T6", "K2", "V9", "(P7 ∧ M1 ∧ X3 ∧ G2 ∧ T6 ∧ K2 ∧ V9) → Q84", "Lai Vung - Lấp Vò, Món đặc sản địa phương, mức giá cao, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí ven đồng/nông thôn.", "active"),
            ("Trạm dừng chân Lai Vung", "Trạm dừng chân Quốc lộ 80, Lai Vung", "admin1", "uploads/Q85.png", "Lai Vung - Lấp Vò, Cơm - Phở - Bún, mức giá trung bình, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí sân vườn.", "Đi Ăn", "P7", "M5", "X2", "G2", "T6", "K2", "V7", "(P7 ∧ M5 ∧ X2 ∧ G2 ∧ T6 ∧ K2 ∧ V7) → Q85", "Lai Vung - Lấp Vò, Cơm - Phở - Bún, mức giá trung bình, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí sân vườn.", "active"),
            ("Khu ẩm thực Đồng Sen Tháp Mười", "Xã Mỹ Hòa, huyện Tháp Mười", "admin1", "uploads/Q86.jpg", "Tháp Mười - Tam Nông, Món đặc sản địa phương, mức giá cao, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí bờ hồ/ao sen.", "Đi Ăn", "P8", "M1", "X3", "G2", "T6", "K2", "V4", "(P8 ∧ M1 ∧ X3 ∧ G2 ∧ T6 ∧ K2 ∧ V4) → Q86", "Tháp Mười - Tam Nông, Món đặc sản địa phương, mức giá cao, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí bờ hồ/ao sen.", "active"),
            ("Nhà hàng sinh thái Đồng Sen", "Khu du lịch Đồng Sen Tháp Mười", "admin1", "uploads/Q87.jpg", "Tháp Mười - Tam Nông, Cơm - Phở - Bún, mức giá cao, phù hợp gia đình, mở cửa cả ngày, không gian sang trọng, vị trí bờ hồ/ao sen.", "Đi Ăn", "P8", "M5", "X3", "G2", "T6", "K4", "V4", "(P8 ∧ M5 ∧ X3 ∧ G2 ∧ T6 ∧ K4 ∧ V4) → Q87", "Tháp Mười - Tam Nông, Cơm - Phở - Bún, mức giá cao, phù hợp gia đình, mở cửa cả ngày, không gian sang trọng, vị trí bờ hồ/ao sen.", "active"),
            ("Canh chua cá lóc Tháp Mười", "Quán ăn ven ĐT844, Mỹ An, Tháp Mười", "admin1", "uploads/Q88.jpg", "Tháp Mười - Tam Nông, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian bình dân, vị trí trong hẻm.", "Đi Ăn", "P8", "M1", "X2", "G1", "T6", "K1", "V2", "(P8 ∧ M1 ∧ X2 ∧ G1 ∧ T6 ∧ K1 ∧ V2) → Q88", "Tháp Mười - Tam Nông, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian bình dân, vị trí trong hẻm.", "active"),
            ("Sữa sen Tháp Mười", "Thị trấn Mỹ An, huyện Tháp Mười", "admin1", "uploads/Q89.jpg", "Tháp Mười - Tam Nông, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian đường phố, vị trí bờ hồ/ao sen.", "Đi Ăn", "P8", "M4", "X1", "G1", "T6", "K6", "V4", "(P8 ∧ M4 ∧ X1 ∧ G1 ∧ T6 ∧ K6 ∧ V4) → Q89", "Tháp Mười - Tam Nông, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian đường phố, vị trí bờ hồ/ao sen.", "active"),
            ("Lẩu cá linh Tràm Chim", "Thị trấn Tràm Chim, huyện Tam Nông", "admin1", "uploads/Q90.jpg", "Tháp Mười - Tam Nông, Món đặc sản địa phương, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí khu du lịch.", "Đi Ăn", "P8", "M1", "X3", "G3", "T4", "K2", "V10", "(P8 ∧ M1 ∧ X3 ∧ G3 ∧ T4 ∧ K2 ∧ V10) → Q90", "Tháp Mười - Tam Nông, Món đặc sản địa phương, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí khu du lịch.", "active"),
            ("Nhà hàng VQG Tràm Chim", "Vườn quốc gia Tràm Chim, Tam Nông", "admin1", "uploads/Q91.jpg", "Tháp Mười - Tam Nông, Cơm - Phở - Bún, mức giá sang trọng, phù hợp gia đình, mở cửa cả ngày, không gian sang trọng, vị trí khu du lịch.", "Đi Ăn", "P8", "M5", "X4", "G2", "T6", "K4", "V10", "(P8 ∧ M5 ∧ X4 ∧ G2 ∧ T6 ∧ K4 ∧ V10) → Q91", "Tháp Mười - Tam Nông, Cơm - Phở - Bún, mức giá sang trọng, phù hợp gia đình, mở cửa cả ngày, không gian sang trọng, vị trí khu du lịch.", "active"),
            ("Chuột đồng nướng lu Tam Nông", "Xã Phú Cường, huyện Tam Nông", "admin1", "uploads/Q92.jpeg", "Tháp Mười - Tam Nông, Món đặc sản địa phương, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí ven đồng/nông thôn.", "Đi Ăn", "P8", "M1", "X3", "G3", "T4", "K2", "V9", "(P8 ∧ M1 ∧ X3 ∧ G3 ∧ T4 ∧ K2 ∧ V9) → Q92", "Tháp Mười - Tam Nông, Món đặc sản địa phương, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí ven đồng/nông thôn.", "active"),
            ("Khô cá lóc trộn gỏi sầu đâu", "Quán nhậu An Long, Tam Nông", "admin1", "uploads/Q93.jpg", "Tháp Mười - Tam Nông, Món đặc sản địa phương, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa cả ngày, không gian bình dân, vị trí lề đường.", "Đi Ăn", "P8", "M1", "X2", "G3", "T6", "K1", "V1", "(P8 ∧ M1 ∧ X2 ∧ G3 ∧ T6 ∧ K1 ∧ V1) → Q93", "Tháp Mười - Tam Nông, Món đặc sản địa phương, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa cả ngày, không gian bình dân, vị trí lề đường.", "active"),
            ("Quán nhậu ven rừng Tam Nông", "Ven bìa rừng Tràm Chim, Tam Nông", "admin1", "uploads/Q94.jpg", "Tháp Mười - Tam Nông, Lẩu - Nướng, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí sân vườn.", "Đi Ăn", "P8", "M3", "X3", "G3", "T4", "K2", "V7", "(P8 ∧ M3 ∧ X3 ∧ G3 ∧ T4 ∧ K2 ∧ V7) → Q94", "Tháp Mười - Tam Nông, Lẩu - Nướng, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí sân vườn.", "active"),
            ("Quán ốc đồng Tam Nông", "Thị trấn Tràm Chim, huyện Tam Nông", "admin1", "uploads/Q95.jpg", "Tháp Mười - Tam Nông, Ăn vặt - Giải khát, mức giá trung bình, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí sân vườn.", "Đi Ăn", "P8", "M4", "X2", "G2", "T6", "K2", "V7", "(P8 ∧ M4 ∧ X2 ∧ G2 ∧ T6 ∧ K2 ∧ V7) → Q95", "Tháp Mười - Tam Nông, Ăn vặt - Giải khát, mức giá trung bình, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí sân vườn.", "active"),
            ("Bò nướng ngói Phù Đổng Hồng Ngự", "Đường Lê Lợi, Phường An Thạnh, Hồng Ngự", "admin1", "uploads/Q96.jpg", "Hồng Ngự, Lẩu - Nướng, mức giá cao, phù hợp gia đình, mở cửa tối, không gian gia đình, vị trí bờ hồ/ao sen.", "Đi Ăn", "P9", "M3", "X3", "G2", "T4", "K2", "V4", "(P9 ∧ M3 ∧ X3 ∧ G2 ∧ T4 ∧ K2 ∧ V4) → Q96", "Hồng Ngự, Lẩu - Nướng, mức giá cao, phù hợp gia đình, mở cửa tối, không gian gia đình, vị trí bờ hồ/ao sen.", "active"),
            ("Lẩu cua đồng Hồng Ngự", "Đường Nguyễn Tất Thành, TP Hồng Ngự", "admin1", "uploads/Q97.jpg", "Hồng Ngự, Lẩu - Nướng, mức giá cao, phù hợp gia đình, mở cửa tối, không gian gia đình, vị trí bờ hồ/ao sen.", "Đi Ăn", "P9", "M3", "X3", "G2", "T4", "K2", "V4", "(P9 ∧ M3 ∧ X3 ∧ G2 ∧ T4 ∧ K2 ∧ V4) → Q97", "Hồng Ngự, Lẩu - Nướng, mức giá cao, phù hợp gia đình, mở cửa tối, không gian gia đình, vị trí bờ hồ/ao sen.", "active"),
            ("Bún chả cá Hồng Ngự", "Chợ Hồng Ngự, Phường An Thạnh", "admin1", "uploads/Q98.jpg", "Hồng Ngự, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian bình dân, vị trí bờ hồ/ao sen.", "Đi Ăn", "P9", "M1", "X2", "G1", "T1", "K1", "V4", "(P9 ∧ M1 ∧ X2 ∧ G1 ∧ T1 ∧ K1 ∧ V4) → Q98", "Hồng Ngự, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian bình dân, vị trí bờ hồ/ao sen.", "active"),
            ("Cơm tấm Hồng Ngự", "Đường Trần Phú, TP Hồng Ngự", "admin1", "uploads/Q99.jpg", "Hồng Ngự, Cơm - Phở - Bún, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa trưa, không gian bình dân, vị trí bờ hồ/ao sen.", "Đi Ăn", "P9", "M5", "X2", "G1", "T2", "K1", "V4", "(P9 ∧ M5 ∧ X2 ∧ G1 ∧ T2 ∧ K1 ∧ V4) → Q99", "Hồng Ngự, Cơm - Phở - Bún, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa trưa, không gian bình dân, vị trí bờ hồ/ao sen.", "active"),
            ("Cá trê nướng mắm gừng Hồng Ngự", "Quán bè nổi ven sông Tiền, Hồng Ngự", "admin1", "uploads/Q100.jpg", "Hồng Ngự, Món đặc sản địa phương, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí bờ hồ/ao sen.", "Đi Ăn", "P9", "M1", "X3", "G3", "T4", "K2", "V4", "(P9 ∧ M1 ∧ X3 ∧ G3 ∧ T4 ∧ K2 ∧ V4) → Q100", "Hồng Ngự, Món đặc sản địa phương, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí bờ hồ/ao sen.", "active"),
            ("Bún bò Huế Mỹ Tho", "56 Lê Đại Hành, Phường 1, TP. Mỹ Tho", "admin1", "uploads/Q101.jpg", "Mỹ Tho, Cơm - Phở - Bún, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian bình dân, vị trí lề đường.", "Đi Ăn", "P1", "M5", "X2", "G1", "T6", "K1", "V1", "(P1 ∧ M5 ∧ X2 ∧ G1 ∧ T6 ∧ K1 ∧ V1) → Q101", "Mỹ Tho, Cơm - Phở - Bún, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian bình dân, vị trí lề đường.", "active"),
            ("Cơm gà xối mỡ 279 Mỹ Tho", "279 Lý Thường Kiệt, Phường 5, TP. Mỹ Tho", "admin1", "uploads/Q102.jpg", "Mỹ Tho, Cơm - Phở - Bún, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa trưa, không gian đường phố, vị trí lề đường.", "Đi Ăn", "P1", "M5", "X1", "G1", "T2", "K6", "V1", "(P1 ∧ M5 ∧ X1 ∧ G1 ∧ T2 ∧ K6 ∧ V1) → Q102", "Mỹ Tho, Cơm - Phở - Bún, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa trưa, không gian đường phố, vị trí lề đường.", "active"),
            ("Quán nhậu Đảo Ngọc Mỹ Tho", "Bờ kè sông Tiền, Phường 2, TP. Mỹ Tho", "admin1", "uploads/Q103.jpg", "Mỹ Tho, Lẩu - Nướng, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa tối, không gian bình dân, vị trí trong hẻm.", "Đi Ăn", "P1", "M3", "X2", "G3", "T4", "K1", "V2", "(P1 ∧ M3 ∧ X2 ∧ G3 ∧ T4 ∧ K1 ∧ V2) → Q103", "Mỹ Tho, Lẩu - Nướng, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa tối, không gian bình dân, vị trí trong hẻm.", "active"),
            ("Kem xôi dừa Mỹ Tho", "Công viên Lạc Hồng, Phường 1, TP. Mỹ Tho", "admin1", "uploads/Q104.jpg", "Mỹ Tho, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa chiều, không gian đường phố, vị trí lề đường.", "Đi Ăn", "P1", "M4", "X1", "G1", "T3", "K6", "V1", "(P1 ∧ M4 ∧ X1 ∧ G1 ∧ T3 ∧ K6 ∧ V1) → Q104", "Mỹ Tho, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa chiều, không gian đường phố, vị trí lề đường.", "active"),
            ("Bánh canh cua Mỹ Tho", "Đường Nguyễn Huệ, Phường 1, TP. Mỹ Tho", "admin1", "uploads/Q105.jpg", "Mỹ Tho, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian bình dân, vị trí lề đường.", "Đi Ăn", "P1", "M1", "X2", "G1", "T6", "K1", "V1", "(P1 ∧ M1 ∧ X2 ∧ G1 ∧ T6 ∧ K1 ∧ V1) → Q105", "Mỹ Tho, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian bình dân, vị trí lề đường.", "active"),
            ("Lẩu thái Tomyum Mỹ Tho", "112 Hùng Vương, Phường 7, TP. Mỹ Tho", "admin1", "uploads/Q106.jpg", "Mỹ Tho, Lẩu - Nướng, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa tối, không gian bình dân, vị trí trong hẻm.", "Đi Ăn", "P1", "M3", "X2", "G3", "T4", "K1", "V2", "(P1 ∧ M3 ∧ X2 ∧ G3 ∧ T4 ∧ K1 ∧ V2) → Q106", "Mỹ Tho, Lẩu - Nướng, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa tối, không gian bình dân, vị trí trong hẻm.", "active"),
            ("Quán nướng BBQ Mỹ Tho", "Đường Ngô Quyền, Phường 7, TP. Mỹ Tho", "admin1", "uploads/Q107.jpg", "Mỹ Tho, Lẩu - Nướng, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa tối, không gian bình dân, vị trí lề đường.", "Đi Ăn", "P1", "M3", "X2", "G3", "T4", "K1", "V1", "(P1 ∧ M3 ∧ X2 ∧ G3 ∧ T4 ∧ K1 ∧ V1) → Q107", "Mỹ Tho, Lẩu - Nướng, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa tối, không gian bình dân, vị trí lề đường.", "active"),
            ("Chè Thái Mỹ Tho", "Đường Lê Văn Duyệt, Phường 1, TP. Mỹ Tho", "admin1", "uploads/Q108.jpeg", "Mỹ Tho, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa chiều, không gian đường phố, vị trí lề đường.", "Đi Ăn", "P1", "M4", "X1", "G1", "T3", "K6", "V1", "(P1 ∧ M4 ∧ X1 ∧ G1 ∧ T3 ∧ K6 ∧ V1) → Q108", "Mỹ Tho, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa chiều, không gian đường phố, vị trí lề đường.", "active"),
            ("Bánh ướt lòng gà Mỹ Tho", "Hẻm 45 Lê Thị Hồng Gấm, Phường 6, TP. Mỹ Tho", "admin1", "uploads/Q109.png", "Mỹ Tho, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian đường phố, vị trí lề đường.", "Đi Ăn", "P1", "M4", "X1", "G1", "T6", "K6", "V1", "(P1 ∧ M4 ∧ X1 ∧ G1 ∧ T6 ∧ K6 ∧ V1) → Q109", "Mỹ Tho, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian đường phố, vị trí lề đường.", "active"),
            ("Quán ốc Hương Biển Mỹ Tho", "Đường Trần Hưng Đạo, Phường 6, TP. Mỹ Tho", "admin1", "uploads/Q110.jpg", "Mỹ Tho, Hải sản, mức giá rẻ, phù hợp bạn bè / nhóm, mở cửa cả ngày, không gian đường phố, vị trí lề đường.", "Đi Ăn", "P1", "M2", "X1", "G3", "T6", "K6", "V1", "(P1 ∧ M2 ∧ X1 ∧ G3 ∧ T6 ∧ K6 ∧ V1) → Q110", "Mỹ Tho, Hải sản, mức giá rẻ, phù hợp bạn bè / nhóm, mở cửa cả ngày, không gian đường phố, vị trí lề đường.", "active"),
            ("Bún mắm Gò Công", "Chợ Gò Công, Phường 2, TX Gò Công", "admin1", "uploads/Q111.jpg", "Gò Công, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian bình dân, vị trí lề đường.", "Đi Ăn", "P2", "M1", "X2", "G1", "T1", "K1", "V1", "(P2 ∧ M1 ∧ X2 ∧ G1 ∧ T1 ∧ K1 ∧ V1) → Q111", "Gò Công, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian bình dân, vị trí lề đường.", "active"),
            ("Hủ tiếu mực Gò Công", "Đường Lưu Thị Phước, TX Gò Công", "admin1", "uploads/Q112.jpg", "Gò Công, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian bình dân, vị trí trong hẻm.", "Đi Ăn", "P2", "M1", "X2", "G1", "T1", "K1", "V2", "(P2 ∧ M1 ∧ X2 ∧ G1 ∧ T1 ∧ K1 ∧ V2) → Q112", "Gò Công, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian bình dân, vị trí trong hẻm.", "active"),
            ("Lẩu cá bớp Gò Công", "Quốc lộ 50, xã Long Chánh, TX Gò Công", "admin1", "uploads/Q113.jpg", "Gò Công, Lẩu - Nướng, mức giá cao, phù hợp gia đình, mở cửa tối, không gian gia đình, vị trí sân vườn.", "Đi Ăn", "P2", "M3", "X3", "G2", "T4", "K2", "V7", "(P2 ∧ M3 ∧ X3 ∧ G2 ∧ T4 ∧ K2 ∧ V7) → Q113", "Gò Công, Lẩu - Nướng, mức giá cao, phù hợp gia đình, mở cửa tối, không gian gia đình, vị trí sân vườn.", "active"),
            ("Quán ốc Đêm Gò Công", "Đường Nguyễn Khắc Ninh, TX Gò Công", "admin1", "uploads/Q114.jpg", "Gò Công, Ăn vặt - Giải khát, mức giá rẻ, phù hợp bạn bè / nhóm, mở cửa cả ngày, không gian đường phố, vị trí lề đường.", "Đi Ăn", "P2", "M4", "X1", "G3", "T6", "K6", "V1", "(P2 ∧ M4 ∧ X1 ∧ G3 ∧ T6 ∧ K6 ∧ V1) → Q114", "Gò Công, Ăn vặt - Giải khát, mức giá rẻ, phù hợp bạn bè / nhóm, mở cửa cả ngày, không gian đường phố, vị trí lề đường.", "active"),
            ("Trà sữa Mixue Gò Công", "Đường Trương Định, Phường 1, TX Gò Công", "admin1", "uploads/Q115.jpg", "Gò Công, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa chiều, không gian đường phố, vị trí lề đường.", "Đi Ăn", "P2", "M4", "X1", "G1", "T3", "K6", "V1", "(P2 ∧ M4 ∧ X1 ∧ G1 ∧ T3 ∧ K6 ∧ V1) → Q115", "Gò Công, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa chiều, không gian đường phố, vị trí lề đường.", "active"),
            ("Bánh bèo mặn Gò Công", "Hẻm Chợ Gò Công, TX Gò Công", "admin1", "uploads/Q116.jpg", "Gò Công, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian đường phố, vị trí lề đường.", "Đi Ăn", "P2", "M4", "X1", "G1", "T6", "K6", "V1", "(P2 ∧ M4 ∧ X1 ∧ G1 ∧ T6 ∧ K6 ∧ V1) → Q116", "Gò Công, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian đường phố, vị trí lề đường.", "active"),
            ("Cơm niêu Hương Đồng Gò Công", "Đường tránh TX Gò Công, Gò Công", "admin1", "uploads/Q117.jpg", "Gò Công, Cơm - Phở - Bún, mức giá trung bình, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí sân vườn.", "Đi Ăn", "P2", "M5", "X2", "G2", "T6", "K2", "V7", "(P2 ∧ M5 ∧ X2 ∧ G2 ∧ T6 ∧ K2 ∧ V7) → Q117", "Gò Công, Cơm - Phở - Bún, mức giá trung bình, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí sân vườn.", "active"),
            ("Quán chay An Lạc Gò Công", "Đường Hai Bà Trưng, Phường 1, TX Gò Công", "admin1", "uploads/Q118.jpg", "Gò Công, Món chay, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian đường phố, vị trí lề đường.", "Đi Ăn", "P2", "M6", "X1", "G1", "T6", "K6", "V1", "(P2 ∧ M6 ∧ X1 ∧ G1 ∧ T6 ∧ K6 ∧ V1) → Q118", "Gò Công, Món chay, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian đường phố, vị trí lề đường.", "active"),
            ("Bò nướng lu Gò Công", "Đường Đinh Bộ Lĩnh, TX Gò Công", "admin1", "uploads/Q119.png", "Gò Công, Lẩu - Nướng, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí sân vườn.", "Đi Ăn", "P2", "M3", "X3", "G3", "T4", "K2", "V7", "(P2 ∧ M3 ∧ X3 ∧ G3 ∧ T4 ∧ K2 ∧ V7) → Q119", "Gò Công, Lẩu - Nướng, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí sân vườn.", "active"),
            ("Hải sản bình dân Biển Tân Thành", "Dọc đê biển Tân Thành, Gò Công Đông", "admin1", "uploads/Q120.jpg", "Gò Công, Hải sản, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa cả ngày, không gian bình dân, vị trí lề đường.", "Đi Ăn", "P2", "M2", "X2", "G3", "T6", "K1", "V1", "(P2 ∧ M2 ∧ X2 ∧ G3 ∧ T6 ∧ K1 ∧ V1) → Q120", "Gò Công, Hải sản, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa cả ngày, không gian bình dân, vị trí lề đường.", "active"),
            ("Phở bò Phú Lộc Cai Lậy", "Đường Thanh Tâm, Phường 1, TX Cai Lậy", "admin1", "uploads/Q121.jpg", "Cai Lậy - Cái Bè, Cơm - Phở - Bún, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian bình dân, vị trí trong hẻm.", "Đi Ăn", "P3", "M5", "X2", "G1", "T1", "K1", "V2", "(P3 ∧ M5 ∧ X2 ∧ G1 ∧ T1 ∧ K1 ∧ V2) → Q121", "Cai Lậy - Cái Bè, Cơm - Phở - Bún, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian bình dân, vị trí trong hẻm.", "active"),
            ("Bánh xèo miền Tây Cái Bè", "Quốc lộ 1A, thị trấn Cái Bè", "admin1", "uploads/Q122.jpg", "Cai Lậy - Cái Bè, Món đặc sản địa phương, mức giá trung bình, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí ven đồng/nông thôn.", "Đi Ăn", "P3", "M1", "X2", "G2", "T6", "K2", "V9", "(P3 ∧ M1 ∧ X2 ∧ G2 ∧ T6 ∧ K2 ∧ V9) → Q122", "Cai Lậy - Cái Bè, Món đặc sản địa phương, mức giá trung bình, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí ven đồng/nông thôn.", "active"),
            ("Lẩu nấm chay Cai Lậy", "Đường Rạch Gầm, TX Cai Lậy", "admin1", "uploads/Q123.jpg", "Cai Lậy - Cái Bè, Món chay, mức giá trung bình, phù hợp gia đình, mở cửa tối, không gian gia đình, vị trí sân vườn.", "Đi Ăn", "P3", "M6", "X2", "G2", "T4", "K2", "V7", "(P3 ∧ M6 ∧ X2 ∧ G2 ∧ T4 ∧ K2 ∧ V7) → Q123", "Cai Lậy - Cái Bè, Món chay, mức giá trung bình, phù hợp gia đình, mở cửa tối, không gian gia đình, vị trí sân vườn.", "active"),
            ("Quán ốc đêm Cái Bè", "Khu Vực Bờ kè sông Tiền, Cái Bè", "admin1", "uploads/Q124.jpg", "Cai Lậy - Cái Bè, Ăn vặt - Giải khát, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa khuya, không gian bình dân, vị trí lề đường.", "Đi Ăn", "P3", "M4", "X2", "G3", "T5", "K1", "V1", "(P3 ∧ M4 ∧ X2 ∧ G3 ∧ T5 ∧ K1 ∧ V1) → Q124", "Cai Lậy - Cái Bè, Ăn vặt - Giải khát, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa khuya, không gian bình dân, vị trí lề đường.", "active"),
            ("Bánh lọt xào Cai Lậy", "Chợ Cai Lậy, Phường 1, TX Cai Lậy", "admin1", "uploads/Q125.jpg", "Cai Lậy - Cái Bè, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian đường phố, vị trí lề đường.", "Đi Ăn", "P3", "M4", "X1", "G1", "T6", "K6", "V1", "(P3 ∧ M4 ∧ X1 ∧ G1 ∧ T6 ∧ K6 ∧ V1) → Q125", "Cai Lậy - Cái Bè, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian đường phố, vị trí lề đường.", "active"),
            ("Gà nướng muối ớt Cai Lậy", "Ngã tư Huyện Đội, Cai Lậy", "admin1", "uploads/Q126.jpg", "Cai Lậy - Cái Bè, Lẩu - Nướng, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí ven đồng/nông thôn.", "Đi Ăn", "P3", "M3", "X3", "G3", "T4", "K2", "V9", "(P3 ∧ M3 ∧ X3 ∧ G3 ∧ T4 ∧ K2 ∧ V9) → Q126", "Cai Lậy - Cái Bè, Lẩu - Nướng, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí ven đồng/nông thôn.", "active"),
            ("Chè bà ba Cái Bè", "Khu chợ nổi Cái Bè", "admin1", "uploads/Q127.jpg", "Cai Lậy - Cái Bè, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa chiều, không gian đường phố, vị trí lề đường.", "Đi Ăn", "P3", "M4", "X1", "G1", "T3", "K6", "V1", "(P3 ∧ M4 ∧ X1 ∧ G1 ∧ T3 ∧ K6 ∧ V1) → Q127", "Cai Lậy - Cái Bè, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa chiều, không gian đường phố, vị trí lề đường.", "active"),
            ("Hải sản tươi sống Cái Bè", "Nhà hàng sinh thái ven sông Tiền, Cái Bè", "admin1", "uploads/Q128.jpg", "Cai Lậy - Cái Bè, Hải sản, mức giá cao, phù hợp bạn bè / nhóm, mở cửa cả ngày, không gian gia đình, vị trí ven đồng/nông thôn.", "Đi Ăn", "P3", "M2", "X3", "G3", "T6", "K2", "V9", "(P3 ∧ M2 ∧ X3 ∧ G3 ∧ T6 ∧ K2 ∧ V9) → Q128", "Cai Lậy - Cái Bè, Hải sản, mức giá cao, phù hợp bạn bè / nhóm, mở cửa cả ngày, không gian gia đình, vị trí ven đồng/nông thôn.", "active"),
            ("Cơm tấm đêm Cai Lậy", "Đường 30/4, Phường 1, TX Cai Lậy", "admin1", "uploads/Q129.jpg", "Cai Lậy - Cái Bè, Cơm - Phở - Bún, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa khuya, không gian đường phố, vị trí lề đường.", "Đi Ăn", "P3", "M5", "X1", "G1", "T5", "K6", "V1", "(P3 ∧ M5 ∧ X1 ∧ G1 ∧ T5 ∧ K6 ∧ V1) → Q129", "Cai Lậy - Cái Bè, Cơm - Phở - Bún, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa khuya, không gian đường phố, vị trí lề đường.", "active"),
            ("Lẩu cua đồng Cái Bè", "Quốc lộ 1A, ngã ba An Hữu, Cái Bè", "admin1", "uploads/Q130.jpg", "Cai Lậy - Cái Bè, Lẩu - Nướng, mức giá trung bình, phù hợp gia đình, mở cửa tối, không gian gia đình, vị trí ven đồng/nông thôn.", "Đi Ăn", "P3", "M3", "X2", "G2", "T4", "K2", "V9", "(P3 ∧ M3 ∧ X2 ∧ G2 ∧ T4 ∧ K2 ∧ V9) → Q130", "Cai Lậy - Cái Bè, Lẩu - Nướng, mức giá trung bình, phù hợp gia đình, mở cửa tối, không gian gia đình, vị trí ven đồng/nông thôn.", "active"),
            ("Bún riêu Cai Lậy", "Khu phố 1, Phường 5, TX Cai Lậy", "admin1", "uploads/Q131.jpg", "Cai Lậy - Cái Bè, Món đặc sản địa phương, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa sáng, không gian đường phố, vị trí lề đường.", "Đi Ăn", "P3", "M1", "X1", "G1", "T1", "K6", "V1", "(P3 ∧ M1 ∧ X1 ∧ G1 ∧ T1 ∧ K6 ∧ V1) → Q131", "Cai Lậy - Cái Bè, Món đặc sản địa phương, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa sáng, không gian đường phố, vị trí lề đường.", "active"),
            ("Quán sinh tố Cái Bè", "Công viên thị trấn Cái Bè", "admin1", "uploads/Q132.jpg", "Cai Lậy - Cái Bè, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian đường phố, vị trí lề đường.", "Đi Ăn", "P3", "M4", "X1", "G1", "T6", "K6", "V1", "(P3 ∧ M4 ∧ X1 ∧ G1 ∧ T6 ∧ K6 ∧ V1) → Q132", "Cai Lậy - Cái Bè, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian đường phố, vị trí lề đường.", "active"),
            ("Bò né Cai Lậy", "Đường Hùng Vương, TX Cai Lậy", "admin1", "uploads/Q133.jpg", "Cai Lậy - Cái Bè, Cơm - Phở - Bún, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian bình dân, vị trí trong hẻm.", "Đi Ăn", "P3", "M5", "X2", "G1", "T6", "K1", "V2", "(P3 ∧ M5 ∧ X2 ∧ G1 ∧ T6 ∧ K1 ∧ V2) → Q133", "Cai Lậy - Cái Bè, Cơm - Phở - Bún, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian bình dân, vị trí trong hẻm.", "active"),
            ("Mì cay Seoul Cái Bè", "Khu dân cư Cái Bè, thị trấn Cái Bè", "admin1", "uploads/Q134.jpg", "Cai Lậy - Cái Bè, Ăn vặt - Giải khát, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian bình dân, vị trí lề đường.", "Đi Ăn", "P3", "M4", "X2", "G1", "T6", "K1", "V1", "(P3 ∧ M4 ∧ X2 ∧ G1 ∧ T6 ∧ K1 ∧ V1) → Q134", "Cai Lậy - Cái Bè, Ăn vặt - Giải khát, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian bình dân, vị trí lề đường.", "active"),
            ("Bún đậu mắm tôm Cai Lậy", "Đường Tôn Đức Thắng, TX Cai Lậy", "admin1", "uploads/Q135.jpg", "Cai Lậy - Cái Bè, Ăn vặt - Giải khát, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa cả ngày, không gian bình dân, vị trí lề đường.", "Đi Ăn", "P3", "M4", "X2", "G3", "T6", "K1", "V1", "(P3 ∧ M4 ∧ X2 ∧ G3 ∧ T6 ∧ K1 ∧ V1) → Q135", "Cai Lậy - Cái Bè, Ăn vặt - Giải khát, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa cả ngày, không gian bình dân, vị trí lề đường.", "active"),
            ("Lẩu bò Năm Ngọc Châu Thành", "Tân Hương, Châu Thành", "admin1", "uploads/Q136.jpg", "Châu Thành - Chợ Gạo - Tân Phước, Lẩu - Nướng, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí ven đồng/nông thôn.", "Đi Ăn", "P4", "M3", "X3", "G3", "T4", "K2", "V9", "(P4 ∧ M3 ∧ X3 ∧ G3 ∧ T4 ∧ K2 ∧ V9) → Q136", "Châu Thành - Chợ Gạo - Tân Phước, Lẩu - Nướng, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí ven đồng/nông thôn.", "active"),
            ("Hủ tiếu Nam Vang Chợ Gạo", "Thị trấn Chợ Gạo, Chợ Gạo", "admin1", "uploads/Q137.jpg", "Châu Thành - Chợ Gạo - Tân Phước, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian đường phố, vị trí chợ/khu ẩm thực.", "Đi Ăn", "P4", "M1", "X2", "G1", "T1", "K6", "V8", "(P4 ∧ M1 ∧ X2 ∧ G1 ∧ T1 ∧ K6 ∧ V8) → Q137", "Châu Thành - Chợ Gạo - Tân Phước, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian đường phố, vị trí chợ/khu ẩm thực.", "active"),
            ("Gỏi cuốn Châu Thành", "Khu vực ngã 3 Trung Lương, Châu Thành", "admin1", "uploads/Q138.jpg", "Châu Thành - Chợ Gạo - Tân Phước, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian đường phố, vị trí lề đường.", "Đi Ăn", "P4", "M4", "X1", "G1", "T6", "K6", "V1", "(P4 ∧ M4 ∧ X1 ∧ G1 ∧ T6 ∧ K6 ∧ V1) → Q138", "Châu Thành - Chợ Gạo - Tân Phước, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian đường phố, vị trí lề đường.", "active"),
            ("Cháo ếch Singapore Tân Phước", "Thị trấn Mỹ Phước, Tân Phước", "admin1", "uploads/Q139.jpg", "Châu Thành - Chợ Gạo - Tân Phước, Cơm - Phở - Bún, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian bình dân, vị trí trong hẻm.", "Đi Ăn", "P4", "M5", "X2", "G1", "T6", "K1", "V2", "(P4 ∧ M5 ∧ X2 ∧ G1 ∧ T6 ∧ K1 ∧ V2) → Q139", "Châu Thành - Chợ Gạo - Tân Phước, Cơm - Phở - Bún, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian bình dân, vị trí trong hẻm.", "active"),
            ("Bánh canh bột xắt Chợ Gạo", "Chợ Bến Tranh, Chợ Gạo", "admin1", "uploads/Q140.jpg", "Châu Thành - Chợ Gạo - Tân Phước, Món đặc sản địa phương, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa sáng, không gian đường phố, vị trí chợ/khu ẩm thực.", "Đi Ăn", "P4", "M1", "X1", "G1", "T1", "K6", "V8", "(P4 ∧ M1 ∧ X1 ∧ G1 ∧ T1 ∧ K6 ∧ V8) → Q140", "Châu Thành - Chợ Gạo - Tân Phước, Món đặc sản địa phương, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa sáng, không gian đường phố, vị trí chợ/khu ẩm thực.", "active"),
            ("Quán nhậu Lũy Bán Bích Châu Thành", "Vòng xoay cao tốc, Châu Thành", "admin1", "uploads/Q141.jpg", "Châu Thành - Chợ Gạo - Tân Phước, Lẩu - Nướng, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa tối, không gian bình dân, vị trí lề đường.", "Đi Ăn", "P4", "M3", "X2", "G3", "T4", "K1", "V1", "(P4 ∧ M3 ∧ X2 ∧ G3 ∧ T4 ∧ K1 ∧ V1) → Q141", "Châu Thành - Chợ Gạo - Tân Phước, Lẩu - Nướng, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa tối, không gian bình dân, vị trí lề đường.", "active"),
            ("Nước mía sầu riêng Chợ Gạo", "Dọc Quốc lộ 50, Chợ Gạo", "admin1", "uploads/Q142.jpg", "Châu Thành - Chợ Gạo - Tân Phước, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa sáng, không gian đường phố, vị trí chợ/khu ẩm thực.", "Đi Ăn", "P4", "M4", "X1", "G1", "T1", "K6", "V8", "(P4 ∧ M4 ∧ X1 ∧ G1 ∧ T1 ∧ K6 ∧ V8) → Q142", "Châu Thành - Chợ Gạo - Tân Phước, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa sáng, không gian đường phố, vị trí chợ/khu ẩm thực.", "active"),
            ("Lẩu thái hải sản Tân Phước", "Khu trung tâm hành chính Tân Phước", "admin1", "uploads/Q143.png", "Châu Thành - Chợ Gạo - Tân Phước, Hải sản, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí sân vườn.", "Đi Ăn", "P4", "M2", "X3", "G3", "T4", "K2", "V7", "(P4 ∧ M2 ∧ X3 ∧ G3 ∧ T4 ∧ K2 ∧ V7) → Q143", "Châu Thành - Chợ Gạo - Tân Phước, Hải sản, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí sân vườn.", "active"),
            ("Cơm phần 68 Châu Thành", "Quốc lộ 1A, Tân Lý Đông, Châu Thành", "admin1", "uploads/Q144.png", "Châu Thành - Chợ Gạo - Tân Phước, Cơm - Phở - Bún, mức giá trung bình, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí ven đồng/nông thôn.", "Đi Ăn", "P4", "M5", "X2", "G2", "T6", "K2", "V9", "(P4 ∧ M5 ∧ X2 ∧ G2 ∧ T6 ∧ K2 ∧ V9) → Q144", "Châu Thành - Chợ Gạo - Tân Phước, Cơm - Phở - Bún, mức giá trung bình, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí ven đồng/nông thôn.", "active"),
            ("Phở Chợ Gạo", "Đường tỉnh 879, Chợ Gạo", "admin1", "uploads/Q145.jpg", "Châu Thành - Chợ Gạo - Tân Phước, Cơm - Phở - Bún, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian đường phố, vị trí chợ/khu ẩm thực.", "Đi Ăn", "P4", "M5", "X2", "G1", "T1", "K6", "V8", "(P4 ∧ M5 ∧ X2 ∧ G1 ∧ T1 ∧ K6 ∧ V8) → Q145", "Châu Thành - Chợ Gạo - Tân Phước, Cơm - Phở - Bún, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian đường phố, vị trí chợ/khu ẩm thực.", "active"),
            ("Bún măng vịt Châu Thành", "Ngã tư Lương Phú, Châu Thành", "admin1", "uploads/Q146.jpg", "Châu Thành - Chợ Gạo - Tân Phước, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian bình dân, vị trí lề đường.", "Đi Ăn", "P4", "M1", "X2", "G1", "T1", "K1", "V1", "(P4 ∧ M1 ∧ X2 ∧ G1 ∧ T1 ∧ K1 ∧ V1) → Q146", "Châu Thành - Chợ Gạo - Tân Phước, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian bình dân, vị trí lề đường.", "active"),
            ("Bánh mì heo quay Chợ Gạo", "Ngã ba Hòa Tịnh, Chợ Gạo", "admin1", "uploads/Q147.png", "Châu Thành - Chợ Gạo - Tân Phước, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa sáng, không gian đường phố, vị trí chợ/khu ẩm thực.", "Đi Ăn", "P4", "M4", "X1", "G1", "T1", "K6", "V8", "(P4 ∧ M4 ∧ X1 ∧ G1 ∧ T1 ∧ K6 ∧ V8) → Q147", "Châu Thành - Chợ Gạo - Tân Phước, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa sáng, không gian đường phố, vị trí chợ/khu ẩm thực.", "active"),
            ("Kem chuối Tân Phước", "Thị trấn Mỹ Phước, Tân Phước", "admin1", "uploads/Q148.png", "Châu Thành - Chợ Gạo - Tân Phước, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa chiều, không gian đường phố, vị trí lề đường.", "Đi Ăn", "P4", "M4", "X1", "G1", "T3", "K6", "V1", "(P4 ∧ M4 ∧ X1 ∧ G1 ∧ T3 ∧ K6 ∧ V1) → Q148", "Châu Thành - Chợ Gạo - Tân Phước, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa chiều, không gian đường phố, vị trí lề đường.", "active"),
            ("Lẩu cá kèo Châu Thành", "Quốc lộ 1A, Long Định, Châu Thành", "admin1", "uploads/Q149.png", "Châu Thành - Chợ Gạo - Tân Phước, Lẩu - Nướng, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí sân vườn.", "Đi Ăn", "P4", "M3", "X3", "G3", "T4", "K2", "V7", "(P4 ∧ M3 ∧ X3 ∧ G3 ∧ T4 ∧ K2 ∧ V7) → Q149", "Châu Thành - Chợ Gạo - Tân Phước, Lẩu - Nướng, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí sân vườn.", "active"),
            ("Mì Quảng Chợ Gạo", "Quốc lộ 50, An Thạnh Thủy, Chợ Gạo", "admin1", "uploads/Q150.png", "Châu Thành - Chợ Gạo - Tân Phước, Cơm - Phở - Bún, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian đường phố, vị trí chợ/khu ẩm thực.", "Đi Ăn", "P4", "M5", "X2", "G1", "T1", "K6", "V8", "(P4 ∧ M5 ∧ X2 ∧ G1 ∧ T1 ∧ K6 ∧ V8) → Q150", "Châu Thành - Chợ Gạo - Tân Phước, Cơm - Phở - Bún, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian đường phố, vị trí chợ/khu ẩm thực.", "active"),
            ("Bún bò cay Cao Lãnh", "145 Lý Thường Kiệt, Phường 2, TP. Cao Lãnh", "admin1", "uploads/Q151.jpg", "Cao Lãnh, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian bình dân, vị trí trong hẻm.", "Đi Ăn", "P5", "M1", "X2", "G1", "T1", "K1", "V2", "(P5 ∧ M1 ∧ X2 ∧ G1 ∧ T1 ∧ K1 ∧ V2) → Q151", "Cao Lãnh, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian bình dân, vị trí trong hẻm.", "active"),
            ("Ốc đảo Cao Lãnh", "Đường Nguyễn Thái Học, TP. Cao Lãnh", "admin1", "uploads/Q152.jpg", "Cao Lãnh, Ăn vặt - Giải khát, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa cả ngày, không gian bình dân, vị trí lề đường.", "Đi Ăn", "P5", "M4", "X2", "G3", "T6", "K1", "V1", "(P5 ∧ M4 ∧ X2 ∧ G3 ∧ T6 ∧ K1 ∧ V1) → Q152", "Cao Lãnh, Ăn vặt - Giải khát, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa cả ngày, không gian bình dân, vị trí lề đường.", "active"),
            ("Lẩu gà ớt hiểm Cao Lãnh", "Đường Phù Đổng, Mỹ Phú, TP. Cao Lãnh", "admin1", "uploads/Q153.jpg", "Cao Lãnh, Lẩu - Nướng, mức giá cao, phù hợp gia đình, mở cửa tối, không gian gia đình, vị trí sân vườn.", "Đi Ăn", "P5", "M3", "X3", "G2", "T4", "K2", "V7", "(P5 ∧ M3 ∧ X3 ∧ G2 ∧ T4 ∧ K2 ∧ V7) → Q153", "Cao Lãnh, Lẩu - Nướng, mức giá cao, phù hợp gia đình, mở cửa tối, không gian gia đình, vị trí sân vườn.", "active"),
            ("Bánh canh cá lóc Cao Lãnh", "Đường Điện Biên Phủ, Mỹ Phú, TP. Cao Lãnh", "admin1", "uploads/Q154.jpg", "Cao Lãnh, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian bình dân, vị trí trong hẻm.", "Đi Ăn", "P5", "M1", "X2", "G1", "T6", "K1", "V2", "(P5 ∧ M1 ∧ X2 ∧ G1 ∧ T6 ∧ K1 ∧ V2) → Q154", "Cao Lãnh, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian bình dân, vị trí trong hẻm.", "active"),
            ("Cơm thố Cao Lãnh", "Đường Ngô Thì Nhậm, Phường 1, TP. Cao Lãnh", "admin1", "uploads/Q155.jpg", "Cao Lãnh, Cơm - Phở - Bún, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian bình dân, vị trí lề đường.", "Đi Ăn", "P5", "M5", "X2", "G1", "T6", "K1", "V1", "(P5 ∧ M5 ∧ X2 ∧ G1 ∧ T6 ∧ K1 ∧ V1) → Q155", "Cao Lãnh, Cơm - Phở - Bún, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian bình dân, vị trí lề đường.", "active"),
            ("Bún đậu Cao Lãnh", "Đường Phạm Hữu Lầu, Phường 4, TP. Cao Lãnh", "admin1", "uploads/Q156.jpg", "Cao Lãnh, Ăn vặt - Giải khát, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa cả ngày, không gian bình dân, vị trí lề đường.", "Đi Ăn", "P5", "M4", "X2", "G3", "T6", "K1", "V1", "(P5 ∧ M4 ∧ X2 ∧ G3 ∧ T6 ∧ K1 ∧ V1) → Q156", "Cao Lãnh, Ăn vặt - Giải khát, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa cả ngày, không gian bình dân, vị trí lề đường.", "active"),
            ("Quán chay Thiện Tâm Cao Lãnh", "Đường Đốc Binh Kiều, Phường 2, TP. Cao Lãnh", "admin1", "uploads/Q157.jpg", "Cao Lãnh, Món chay, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian đường phố, vị trí lề đường.", "Đi Ăn", "P5", "M6", "X1", "G1", "T6", "K6", "V1", "(P5 ∧ M6 ∧ X1 ∧ G1 ∧ T6 ∧ K6 ∧ V1) → Q157", "Cao Lãnh, Món chay, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian đường phố, vị trí lề đường.", "active"),
            ("Sushi Cao Lãnh", "Vincom Plaza, Đường 30/4, TP. Cao Lãnh", "admin1", "uploads/Q158.jpg", "Cao Lãnh, Cơm - Phở - Bún, mức giá cao, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian lãng mạn, vị trí lề đường.", "Đi Ăn", "P5", "M5", "X3", "G1", "T6", "K3", "V1", "(P5 ∧ M5 ∧ X3 ∧ G1 ∧ T6 ∧ K3 ∧ V1) → Q158", "Cao Lãnh, Cơm - Phở - Bún, mức giá cao, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian lãng mạn, vị trí lề đường.", "active"),
            ("Lẩu bò nghĩa trang Cao Lãnh", "Đường QL30, Xã Mỹ Trà, TP. Cao Lãnh", "admin1", "uploads/Q159.jpg", "Cao Lãnh, Lẩu - Nướng, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa tối, không gian bình dân, vị trí lề đường.", "Đi Ăn", "P5", "M3", "X2", "G3", "T4", "K1", "V1", "(P5 ∧ M3 ∧ X2 ∧ G3 ∧ T4 ∧ K1 ∧ V1) → Q159", "Cao Lãnh, Lẩu - Nướng, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa tối, không gian bình dân, vị trí lề đường.", "active"),
            ("Bánh hỏi mặt võng Cao Lãnh", "Đường Nguyễn Huệ, Phường 1, TP. Cao Lãnh", "admin1", "uploads/Q160.jpg", "Cao Lãnh, Món đặc sản địa phương, mức giá trung bình, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí ven đồng/nông thôn.", "Đi Ăn", "P5", "M1", "X2", "G2", "T6", "K2", "V9", "(P5 ∧ M1 ∧ X2 ∧ G2 ∧ T6 ∧ K2 ∧ V9) → Q160", "Cao Lãnh, Món đặc sản địa phương, mức giá trung bình, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí ven đồng/nông thôn.", "active"),
            ("Lẩu trâu Sa Đéc", "Đường Nguyễn Tất Thành, Phường 1, TP. Sa Đéc", "admin1", "uploads/Q161.jpg", "Sa Đéc, Lẩu - Nướng, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí sân vườn.", "Đi Ăn", "P6", "M3", "X3", "G3", "T4", "K2", "V7", "(P6 ∧ M3 ∧ X3 ∧ G3 ∧ T4 ∧ K2 ∧ V7) → Q161", "Sa Đéc, Lẩu - Nướng, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí sân vườn.", "active"),
            ("Hủ tiếu khô Sa Đéc", "Đường Trần Phú, Khóm 1, TP. Sa Đéc", "admin1", "uploads/Q162.jpg", "Sa Đéc, Món đặc sản địa phương, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa sáng, không gian đường phố, vị trí lề đường.", "Đi Ăn", "P6", "M1", "X1", "G1", "T1", "K6", "V1", "(P6 ∧ M1 ∧ X1 ∧ G1 ∧ T1 ∧ K6 ∧ V1) → Q162", "Sa Đéc, Món đặc sản địa phương, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa sáng, không gian đường phố, vị trí lề đường.", "active"),
            ("Bánh canh cua Sa Đéc", "Đường Nguyễn Sinh Sắc, Phường 2, TP. Sa Đéc", "admin1", "uploads/Q163.jpg", "Sa Đéc, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian bình dân, vị trí trong hẻm.", "Đi Ăn", "P6", "M1", "X2", "G1", "T6", "K1", "V2", "(P6 ∧ M1 ∧ X2 ∧ G1 ∧ T6 ∧ K1 ∧ V2) → Q163", "Sa Đéc, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian bình dân, vị trí trong hẻm.", "active"),
            ("Cơm tấm đêm Sa Đéc", "Công viên Sa Đéc, Phường 1, TP. Sa Đéc", "admin1", "uploads/Q164.jpeg", "Sa Đéc, Cơm - Phở - Bún, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa khuya, không gian đường phố, vị trí lề đường.", "Đi Ăn", "P6", "M5", "X1", "G1", "T5", "K6", "V1", "(P6 ∧ M5 ∧ X1 ∧ G1 ∧ T5 ∧ K6 ∧ V1) → Q164", "Sa Đéc, Cơm - Phở - Bún, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa khuya, không gian đường phố, vị trí lề đường.", "active"),
            ("Quán ốc ven sông Sa Đéc", "Bờ kè sông Tiền, Tân Quy Đông, TP. Sa Đéc", "admin1", "uploads/Q165.jpg", "Sa Đéc, Ăn vặt - Giải khát, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa cả ngày, không gian bình dân, vị trí bờ sông.", "Đi Ăn", "P6", "M4", "X2", "G3", "T6", "K1", "V3", "(P6 ∧ M4 ∧ X2 ∧ G3 ∧ T6 ∧ K1 ∧ V3) → Q165", "Sa Đéc, Ăn vặt - Giải khát, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa cả ngày, không gian bình dân, vị trí bờ sông.", "active"),
            ("Gà nướng lu Sa Đéc", "Đường Hoa Sa Đéc, Tân Quy Đông, TP. Sa Đéc", "admin1", "uploads/Q166.jpg", "Sa Đéc, Lẩu - Nướng, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí ven đồng/nông thôn.", "Đi Ăn", "P6", "M3", "X3", "G3", "T4", "K2", "V9", "(P6 ∧ M3 ∧ X3 ∧ G3 ∧ T4 ∧ K2 ∧ V9) → Q166", "Sa Đéc, Lẩu - Nướng, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí ven đồng/nông thôn.", "active"),
            ("Chè chuối nướng Sa Đéc", "Khu vực chợ Sa Đéc, TP. Sa Đéc", "admin1", "uploads/Q167.jpg", "Sa Đéc, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa chiều, không gian đường phố, vị trí lề đường.", "Đi Ăn", "P6", "M4", "X1", "G1", "T3", "K6", "V1", "(P6 ∧ M4 ∧ X1 ∧ G1 ∧ T3 ∧ K6 ∧ V1) → Q167", "Sa Đéc, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa chiều, không gian đường phố, vị trí lề đường.", "active"),
            ("Lẩu nấm Sa Đéc", "Đường Hùng Vương, Phường 2, TP. Sa Đéc", "admin1", "uploads/Q168.jpg", "Sa Đéc, Món chay, mức giá trung bình, phù hợp gia đình, mở cửa tối, không gian gia đình, vị trí ven đồng/nông thôn.", "Đi Ăn", "P6", "M6", "X2", "G2", "T4", "K2", "V9", "(P6 ∧ M6 ∧ X2 ∧ G2 ∧ T4 ∧ K2 ∧ V9) → Q168", "Sa Đéc, Món chay, mức giá trung bình, phù hợp gia đình, mở cửa tối, không gian gia đình, vị trí ven đồng/nông thôn.", "active"),
            ("Bún chả Sa Đéc", "Đường Hùng Vương, Phường 1, TP. Sa Đéc", "admin1", "uploads/Q169.png", "Sa Đéc, Cơm - Phở - Bún, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian bình dân, vị trí trong hẻm.", "Đi Ăn", "P6", "M5", "X2", "G1", "T6", "K1", "V2", "(P6 ∧ M5 ∧ X2 ∧ G1 ∧ T6 ∧ K1 ∧ V2) → Q169", "Sa Đéc, Cơm - Phở - Bún, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian bình dân, vị trí trong hẻm.", "active"),
            ("Hải sản tươi Sa Đéc", "Đường Tôn Đức Thắng, Phường An Hòa, TP. Sa Đéc", "admin1", "uploads/Q170.jpg", "Sa Đéc, Hải sản, mức giá cao, phù hợp bạn bè / nhóm, mở cửa cả ngày, không gian gia đình, vị trí ven đồng/nông thôn.", "Đi Ăn", "P6", "M2", "X3", "G3", "T6", "K2", "V9", "(P6 ∧ M2 ∧ X3 ∧ G3 ∧ T6 ∧ K2 ∧ V9) → Q170", "Sa Đéc, Hải sản, mức giá cao, phù hợp bạn bè / nhóm, mở cửa cả ngày, không gian gia đình, vị trí ven đồng/nông thôn.", "active"),
            ("Quán dê núi Lấp Vò", "Quốc lộ 80, Bình Thạnh Trung, Lấp Vò", "admin1", "uploads/Q171.jpg", "Lai Vung - Lấp Vò, Lẩu - Nướng, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí sân vườn.", "Đi Ăn", "P7", "M3", "X3", "G3", "T4", "K2", "V7", "(P7 ∧ M3 ∧ X3 ∧ G3 ∧ T4 ∧ K2 ∧ V7) → Q171", "Lai Vung - Lấp Vò, Lẩu - Nướng, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí sân vườn.", "active"),
            ("Bún riêu Lai Vung", "Chợ Lai Vung, Khóm 1, TT Lai Vung", "admin1", "uploads/Q172.jpg", "Lai Vung - Lấp Vò, Món đặc sản địa phương, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa sáng, không gian đường phố, vị trí lề đường.", "Đi Ăn", "P7", "M1", "X1", "G1", "T1", "K6", "V1", "(P7 ∧ M1 ∧ X1 ∧ G1 ∧ T1 ∧ K6 ∧ V1) → Q172", "Lai Vung - Lấp Vò, Món đặc sản địa phương, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa sáng, không gian đường phố, vị trí lề đường.", "active"),
            ("Cơm niêu Lấp Vò", "Tỉnh lộ 848, Tân Mỹ, Lấp Vò", "admin1", "uploads/Q173.jpg", "Lai Vung - Lấp Vò, Cơm - Phở - Bún, mức giá trung bình, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí sân vườn.", "Đi Ăn", "P7", "M5", "X2", "G2", "T6", "K2", "V7", "(P7 ∧ M5 ∧ X2 ∧ G2 ∧ T6 ∧ K2 ∧ V7) → Q173", "Lai Vung - Lấp Vò, Cơm - Phở - Bún, mức giá trung bình, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí sân vườn.", "active"),
            ("Bò né Lai Vung", "Quốc lộ 80, Tân Thành, Lai Vung", "admin1", "uploads/Q174.jpg", "Lai Vung - Lấp Vò, Cơm - Phở - Bún, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian bình dân, vị trí lề đường.", "Đi Ăn", "P7", "M5", "X2", "G1", "T6", "K1", "V1", "(P7 ∧ M5 ∧ X2 ∧ G1 ∧ T6 ∧ K1 ∧ V1) → Q174", "Lai Vung - Lấp Vò, Cơm - Phở - Bún, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian bình dân, vị trí lề đường.", "active"),
            ("Quán nhậu sân vườn Lấp Vò", "Xã Định Yên, huyện Lấp Vò", "admin1", "uploads/Q175.jpg", "Lai Vung - Lấp Vò, Lẩu - Nướng, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa tối, không gian sân vườn, vị trí sân vườn.", "Đi Ăn", "P7", "M3", "X2", "G3", "T4", "K5", "V7", "(P7 ∧ M3 ∧ X2 ∧ G3 ∧ T4 ∧ K5 ∧ V7) → Q175", "Lai Vung - Lấp Vò, Lẩu - Nướng, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa tối, không gian sân vườn, vị trí sân vườn.", "active"),
            ("Cháo trắng hột vịt muối Lai Vung", "Khu trung tâm hành chính Lai Vung", "admin1", "uploads/Q176.png", "Lai Vung - Lấp Vò, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian đường phố, vị trí lề đường.", "Đi Ăn", "P7", "M4", "X1", "G1", "T6", "K6", "V1", "(P7 ∧ M4 ∧ X1 ∧ G1 ∧ T6 ∧ K6 ∧ V1) → Q176", "Lai Vung - Lấp Vò, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian đường phố, vị trí lề đường.", "active"),
            ("Ốc đêm Lấp Vò", "Công viên thị trấn Lấp Vò, Lấp Vò", "admin1", "uploads/Q177.jpg", "Lai Vung - Lấp Vò, Ăn vặt - Giải khát, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa khuya, không gian bình dân, vị trí lề đường.", "Đi Ăn", "P7", "M4", "X2", "G3", "T5", "K1", "V1", "(P7 ∧ M4 ∧ X2 ∧ G3 ∧ T5 ∧ K1 ∧ V1) → Q177", "Lai Vung - Lấp Vò, Ăn vặt - Giải khát, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa khuya, không gian bình dân, vị trí lề đường.", "active"),
            ("Bánh canh bột lọc Lai Vung", "Xã Long Hậu, huyện Lai Vung", "admin1", "uploads/Q178.jpg", "Lai Vung - Lấp Vò, Món đặc sản địa phương, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian đường phố, vị trí lề đường.", "Đi Ăn", "P7", "M1", "X1", "G1", "T6", "K6", "V1", "(P7 ∧ M1 ∧ X1 ∧ G1 ∧ T6 ∧ K6 ∧ V1) → Q178", "Lai Vung - Lấp Vò, Món đặc sản địa phương, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian đường phố, vị trí lề đường.", "active"),
            ("Lẩu cá thác lác Lấp Vò", "Quốc lộ 80, xã Vĩnh Thạnh, Lấp Vò", "admin1", "uploads/Q179.jpg", "Lai Vung - Lấp Vò, Lẩu - Nướng, mức giá cao, phù hợp gia đình, mở cửa tối, không gian gia đình, vị trí sân vườn.", "Đi Ăn", "P7", "M3", "X3", "G2", "T4", "K2", "V7", "(P7 ∧ M3 ∧ X3 ∧ G2 ∧ T4 ∧ K2 ∧ V7) → Q179", "Lai Vung - Lấp Vò, Lẩu - Nướng, mức giá cao, phù hợp gia đình, mở cửa tối, không gian gia đình, vị trí sân vườn.", "active"),
            ("Trà chanh chém gió Lai Vung", "Khu dân cư Lai Vung, TT Lai Vung", "admin1", "uploads/Q180.jpg", "Lai Vung - Lấp Vò, Ăn vặt - Giải khát, mức giá rẻ, phù hợp bạn bè / nhóm, mở cửa chiều, không gian đường phố, vị trí lề đường.", "Đi Ăn", "P7", "M4", "X1", "G3", "T3", "K6", "V1", "(P7 ∧ M4 ∧ X1 ∧ G3 ∧ T3 ∧ K6 ∧ V1) → Q180", "Lai Vung - Lấp Vò, Ăn vặt - Giải khát, mức giá rẻ, phù hợp bạn bè / nhóm, mở cửa chiều, không gian đường phố, vị trí lề đường.", "active"),
            ("Bún nước lèo Tháp Mười", "Chợ Tháp Mười, TT Mỹ An, Tháp Mười", "admin1", "uploads/Q181.jpg", "Tháp Mười - Tam Nông, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian bình dân, vị trí trong hẻm.", "Đi Ăn", "P8", "M1", "X2", "G1", "T1", "K1", "V2", "(P8 ∧ M1 ∧ X2 ∧ G1 ∧ T1 ∧ K1 ∧ V2) → Q181", "Tháp Mười - Tam Nông, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian bình dân, vị trí trong hẻm.", "active"),
            ("Lẩu cua biển Tháp Mười", "Đường N2, TT Mỹ An, Tháp Mười", "admin1", "uploads/Q182.jpg", "Tháp Mười - Tam Nông, Hải sản, mức giá cao, phù hợp gia đình, mở cửa tối, không gian gia đình, vị trí ven đồng/nông thôn.", "Đi Ăn", "P8", "M2", "X3", "G2", "T4", "K2", "V9", "(P8 ∧ M2 ∧ X3 ∧ G2 ∧ T4 ∧ K2 ∧ V9) → Q182", "Tháp Mười - Tam Nông, Hải sản, mức giá cao, phù hợp gia đình, mở cửa tối, không gian gia đình, vị trí ven đồng/nông thôn.", "active"),
            ("Cơm bình dân Tam Nông", "Khu vực bến xe Tràm Chim, Tam Nông", "admin1", "uploads/Q183.jpg", "Tháp Mười - Tam Nông, Cơm - Phở - Bún, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian đường phố, vị trí lề đường.", "Đi Ăn", "P8", "M5", "X1", "G1", "T6", "K6", "V1", "(P8 ∧ M5 ∧ X1 ∧ G1 ∧ T6 ∧ K6 ∧ V1) → Q183", "Tháp Mười - Tam Nông, Cơm - Phở - Bún, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian đường phố, vị trí lề đường.", "active"),
            ("Cháo lươn Tháp Mười", "Quốc lộ N2, xã Đốc Binh Kiều, Tháp Mười", "admin1", "uploads/Q184.jpg", "Tháp Mười - Tam Nông, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian bình dân, vị trí trong hẻm.", "Đi Ăn", "P8", "M1", "X2", "G1", "T6", "K1", "V2", "(P8 ∧ M1 ∧ X2 ∧ G1 ∧ T6 ∧ K1 ∧ V2) → Q184", "Tháp Mười - Tam Nông, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian bình dân, vị trí trong hẻm.", "active"),
            ("Ốc luộc Tam Nông", "Khu vực thị trấn Tràm Chim, Tam Nông", "admin1", "uploads/Q185.png", "Tháp Mười - Tam Nông, Ăn vặt - Giải khát, mức giá rẻ, phù hợp bạn bè / nhóm, mở cửa cả ngày, không gian đường phố, vị trí lề đường.", "Đi Ăn", "P8", "M4", "X1", "G3", "T6", "K6", "V1", "(P8 ∧ M4 ∧ X1 ∧ G3 ∧ T6 ∧ K6 ∧ V1) → Q185", "Tháp Mười - Tam Nông, Ăn vặt - Giải khát, mức giá rẻ, phù hợp bạn bè / nhóm, mở cửa cả ngày, không gian đường phố, vị trí lề đường.", "active"),
            ("Lẩu gà lá giang Tháp Mười", "Tỉnh lộ 844, xã Trường Xuân, Tháp Mười", "admin1", "uploads/Q186.jpg", "Tháp Mười - Tam Nông, Lẩu - Nướng, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí ven đồng/nông thôn.", "Đi Ăn", "P8", "M3", "X3", "G3", "T4", "K2", "V9", "(P8 ∧ M3 ∧ X3 ∧ G3 ∧ T4 ∧ K2 ∧ V9) → Q186", "Tháp Mười - Tam Nông, Lẩu - Nướng, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí ven đồng/nông thôn.", "active"),
            ("Bánh xèo miền Tây Tam Nông", "Quán ven khu du lịch Tràm Chim, Tam Nông", "admin1", "uploads/Q187.png", "Tháp Mười - Tam Nông, Món đặc sản địa phương, mức giá trung bình, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí sân vườn.", "Đi Ăn", "P8", "M1", "X2", "G2", "T6", "K2", "V7", "(P8 ∧ M1 ∧ X2 ∧ G2 ∧ T6 ∧ K2 ∧ V7) → Q187", "Tháp Mười - Tam Nông, Món đặc sản địa phương, mức giá trung bình, phù hợp gia đình, mở cửa cả ngày, không gian gia đình, vị trí sân vườn.", "active"),
            ("Quán nhậu bờ kè Tháp Mười", "Bờ kè kênh Nguyễn Văn Tiếp, Tháp Mười", "admin1", "uploads/Q188.png", "Tháp Mười - Tam Nông, Lẩu - Nướng, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa tối, không gian bình dân, vị trí lề đường.", "Đi Ăn", "P8", "M3", "X2", "G3", "T4", "K1", "V1", "(P8 ∧ M3 ∧ X2 ∧ G3 ∧ T4 ∧ K1 ∧ V1) → Q188", "Tháp Mười - Tam Nông, Lẩu - Nướng, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa tối, không gian bình dân, vị trí lề đường.", "active"),
            ("Sinh tố hoa quả Tam Nông", "Công viên thị trấn Tràm Chim, Tam Nông", "admin1", "uploads/Q189.jpg", "Tháp Mười - Tam Nông, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian lãng mạn, vị trí lề đường.", "Đi Ăn", "P8", "M4", "X1", "G1", "T6", "K3", "V1", "(P8 ∧ M4 ∧ X1 ∧ G1 ∧ T6 ∧ K3 ∧ V1) → Q189", "Tháp Mười - Tam Nông, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian lãng mạn, vị trí lề đường.", "active"),
            ("Phở bò Tháp Mười", "Đường ĐT845, Mỹ An, Tháp Mười", "admin1", "uploads/Q190.jpg", "Tháp Mười - Tam Nông, Cơm - Phở - Bún, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian bình dân, vị trí trong hẻm.", "Đi Ăn", "P8", "M5", "X2", "G1", "T1", "K1", "V2", "(P8 ∧ M5 ∧ X2 ∧ G1 ∧ T1 ∧ K1 ∧ V2) → Q190", "Tháp Mười - Tam Nông, Cơm - Phở - Bún, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian bình dân, vị trí trong hẻm.", "active"),
            ("Hủ tiếu Nam Vang Hồng Ngự", "Đường Trần Hưng Đạo, Phường An Thạnh, Hồng Ngự", "admin1", "uploads/Q191.jpg", "Hồng Ngự, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian bình dân, vị trí bờ hồ/ao sen.", "Đi Ăn", "P9", "M1", "X2", "G1", "T1", "K1", "V4", "(P9 ∧ M1 ∧ X2 ∧ G1 ∧ T1 ∧ K1 ∧ V4) → Q191", "Hồng Ngự, Món đặc sản địa phương, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa sáng, không gian bình dân, vị trí bờ hồ/ao sen.", "active"),
            ("Lẩu cá bớp Hồng Ngự", "Đường Võ Nguyên Giáp, Phường An Thạnh, Hồng Ngự", "admin1", "uploads/Q192.jpg", "Hồng Ngự, Lẩu - Nướng, mức giá cao, phù hợp gia đình, mở cửa tối, không gian gia đình, vị trí bờ hồ/ao sen.", "Đi Ăn", "P9", "M3", "X3", "G2", "T4", "K2", "V4", "(P9 ∧ M3 ∧ X3 ∧ G2 ∧ T4 ∧ K2 ∧ V4) → Q192", "Hồng Ngự, Lẩu - Nướng, mức giá cao, phù hợp gia đình, mở cửa tối, không gian gia đình, vị trí bờ hồ/ao sen.", "active"),
            ("Cơm gà Hồng Ngự", "Đường Nguyễn Trãi, TP Hồng Ngự", "admin1", "uploads/Q193.jpg", "Hồng Ngự, Cơm - Phở - Bún, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa trưa, không gian bình dân, vị trí bờ hồ/ao sen.", "Đi Ăn", "P9", "M5", "X2", "G1", "T2", "K1", "V4", "(P9 ∧ M5 ∧ X2 ∧ G1 ∧ T2 ∧ K1 ∧ V4) → Q193", "Hồng Ngự, Cơm - Phở - Bún, mức giá trung bình, phù hợp cá nhân / một mình, mở cửa trưa, không gian bình dân, vị trí bờ hồ/ao sen.", "active"),
            ("Bánh xèo chay Hồng Ngự", "Gần miếu bà chúa Xứ, TP Hồng Ngự", "admin1", "uploads/Q194.jpg", "Hồng Ngự, Món chay, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian đường phố, vị trí bờ hồ/ao sen.", "Đi Ăn", "P9", "M6", "X1", "G1", "T6", "K6", "V4", "(P9 ∧ M6 ∧ X1 ∧ G1 ∧ T6 ∧ K6 ∧ V4) → Q194", "Hồng Ngự, Món chay, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian đường phố, vị trí bờ hồ/ao sen.", "active"),
            ("Ốc đêm Hồng Ngự", "Khu vực bờ kè sông Sở Thượng, Hồng Ngự", "admin1", "uploads/Q195.jpg", "Hồng Ngự, Ăn vặt - Giải khát, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa khuya, không gian bình dân, vị trí bờ hồ/ao sen.", "Đi Ăn", "P9", "M4", "X2", "G3", "T5", "K1", "V4", "(P9 ∧ M4 ∧ X2 ∧ G3 ∧ T5 ∧ K1 ∧ V4) → Q195", "Hồng Ngự, Ăn vặt - Giải khát, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa khuya, không gian bình dân, vị trí bờ hồ/ao sen.", "active"),
            ("Chè thập cẩm Hồng Ngự", "Chợ đêm Hồng Ngự, Phường An Thạnh", "admin1", "uploads/Q196.jpg", "Hồng Ngự, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa chiều, không gian đường phố, vị trí bờ hồ/ao sen.", "Đi Ăn", "P9", "M4", "X1", "G1", "T3", "K6", "V4", "(P9 ∧ M4 ∧ X1 ∧ G1 ∧ T3 ∧ K6 ∧ V4) → Q196", "Hồng Ngự, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa chiều, không gian đường phố, vị trí bờ hồ/ao sen.", "active"),
            ("Nướng BBQ Hồng Ngự", "Đường Tôn Đức Thắng, Phường An Thạnh, Hồng Ngự", "admin1", "uploads/Q197.jpg", "Hồng Ngự, Lẩu - Nướng, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí bờ hồ/ao sen.", "Đi Ăn", "P9", "M3", "X3", "G3", "T4", "K2", "V4", "(P9 ∧ M3 ∧ X3 ∧ G3 ∧ T4 ∧ K2 ∧ V4) → Q197", "Hồng Ngự, Lẩu - Nướng, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí bờ hồ/ao sen.", "active"),
            ("Cháo trắng lá dứa Hồng Ngự", "Góc đường Lê Lợi, TP Hồng Ngự", "admin1", "uploads/Q198.jpg", "Hồng Ngự, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian đường phố, vị trí bờ hồ/ao sen.", "Đi Ăn", "P9", "M4", "X1", "G1", "T6", "K6", "V4", "(P9 ∧ M4 ∧ X1 ∧ G1 ∧ T6 ∧ K6 ∧ V4) → Q198", "Hồng Ngự, Ăn vặt - Giải khát, mức giá rẻ, phù hợp cá nhân / một mình, mở cửa cả ngày, không gian đường phố, vị trí bờ hồ/ao sen.", "active"),
            ("Hải sản bình dân Hồng Ngự", "Đường Nguyễn Tất Thành, TP Hồng Ngự", "admin1", "uploads/Q199.jpg", "Hồng Ngự, Hải sản, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa cả ngày, không gian bình dân, vị trí bờ hồ/ao sen.", "Đi Ăn", "P9", "M2", "X2", "G3", "T6", "K1", "V4", "(P9 ∧ M2 ∧ X2 ∧ G3 ∧ T6 ∧ K1 ∧ V4) → Q199", "Hồng Ngự, Hải sản, mức giá trung bình, phù hợp bạn bè / nhóm, mở cửa cả ngày, không gian bình dân, vị trí bờ hồ/ao sen.", "active"),
            ("Lẩu Thái tôm Hồng Ngự", "Đường Hùng Vương, Phường An Thạnh, Hồng Ngự", "admin1", "uploads/Q200.jpg", "Hồng Ngự, Lẩu - Nướng, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí bờ hồ/ao sen.", "Đi Ăn", "P9", "M3", "X3", "G3", "T4", "K2", "V4", "(P9 ∧ M3 ∧ X3 ∧ G3 ∧ T4 ∧ K2 ∧ V4) → Q200", "Hồng Ngự, Lẩu - Nướng, mức giá cao, phù hợp bạn bè / nhóm, mở cửa tối, không gian gia đình, vị trí bờ hồ/ao sen.", "active")
        ]
        cursor.executemany('''
            INSERT INTO places (
                name, address, creator, picture, describe, type,
                p_code, m_code, x_code, g_code, t_code, k_code, v_code,
                logic_rule, natural_rule, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', danh_sach_mau)

    conn.commit()
    conn.close()


# Hàm lấy danh sách địa điểm (có thể bao gồm hoặc không bao gồm các mục đã xóa tạm)
def lay_danh_sach_dia_diem(include_deleted=False):
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    danh_sach = []
    
    try:
        if include_deleted:
            cursor.execute("SELECT * FROM places ORDER BY id DESC")
        else:
            cursor.execute("SELECT * FROM places WHERE status = 'active' ORDER BY id DESC")
            
        for row in cursor.fetchall():
            d = dict(row)
            danh_sach.append({
                "id": d["id"], "ten": d["name"], "dia_chi": d["address"], "nguoi_tao": d["creator"],
                "anh": d["picture"], "mota": d["describe"], "loai": d["type"], "likes": d.get("likes", 0),
                "status": d.get("status", "active"), "gmaps_link": d.get("gmaps_link", ""),
                "views": d.get("views", 0), "created_at": d.get("created_at", "")
            })
    finally:
        conn.close()
    return danh_sach


# Hàm xóa địa điểm (xóa tạm thời bằng cách đổi status hoặc xóa vĩnh viễn)
def xoa_dia_diem(id_dia_diem, permanent=False):
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    cursor = conn.cursor()
    try:
        if permanent:
            cursor.execute("DELETE FROM places WHERE id = ?", (id_dia_diem,))
        else:
            cursor.execute("UPDATE places SET status = 'deleted' WHERE id = ?", (id_dia_diem,))
        conn.commit()
        return True
    except: 
        return False
    finally: 
        conn.close()


# Hàm khôi phục địa điểm đã bị xóa tạm
def khoi_phuc_dia_diem(id_dia_diem):
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE places SET status = 'active' WHERE id = ?", (id_dia_diem,))
        conn.commit()
        return True
    except: 
        return False
    finally: 
        conn.close()


# Hàm lấy danh sách tất cả người dùng
def lay_tat_ca_nguoi_dung(include_deleted=False):
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    try:
        if include_deleted:
            cursor.execute("SELECT * FROM users")
        else:
            cursor.execute("SELECT * FROM users WHERE status = 'active'")
        return [dict(row) for row in cursor.fetchall()]
    finally: 
        conn.close()


# Hàm xóa tài khoản người dùng (xóa tạm hoặc vĩnh viễn)
def xoa_vinh_vien_tai_khoan(username, permanent=False):
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    cursor = conn.cursor()
    try:
        # Kiểm tra nếu là admin cuối cùng thì không cho xóa
        cursor.execute("SELECT role FROM users WHERE username = ?", (username,))
        row = cursor.fetchone()
        if row and row[0] == 'admin':
            cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'admin' AND status = 'active'")
            if cursor.fetchone()[0] <= 1: 
                return "last_admin"
        
        if permanent:
            cursor.execute("DELETE FROM users WHERE username = ?", (username,))
        else:
            cursor.execute("UPDATE users SET status = 'deleted' WHERE username = ?", (username,))
        conn.commit()
        return True
    except: 
        return False
    finally: 
        conn.close()


# Hàm khôi phục tài khoản người dùng bị xóa tạm
def khoi_phuc_tai_khoan(username):
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE users SET status = 'active' WHERE username = ?", (username,))
        conn.commit()
        return True
    except: 
        return False
    finally: 
        conn.close()


# Hàm kiểm tra thông tin đăng nhập
def kiem_tra_dang_nhap(username, password):
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    try:
        # Tìm kiếm người dùng theo username
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        row = cursor.fetchone()
        if row:
            user_dict = dict(row)
            stored_pw = user_dict.get("password", "")
            if verify_password(stored_pw, password):
                return user_dict
        return None
    finally: 
        conn.close()


# Hàm gửi khiếu nại từ người dùng
def gui_khieu_nai(username, content):
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO appeals (username, content) VALUES (?, ?)", (username, content))
        conn.commit()
        return True
    except: 
        return False
    finally: 
        conn.close()


# Hàm lấy danh sách các khiếu nại đang chờ xử lý
def lay_danh_sach_khieu_nai():
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM appeals WHERE status = 'pending' ORDER BY created_at DESC")
        return [dict(row) for row in cursor.fetchall()]
    finally: 
        conn.close()


# Hàm đánh dấu khiếu nại đã được giải quyết
def giai_quyet_khieu_nai(appeal_id):
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE appeals SET status = 'resolved' WHERE id = ?", (appeal_id,))
        conn.commit()
        return True
    except: 
        return False
    finally: 
        conn.close()


# Hàm kiểm tra xem người dùng đã thích địa điểm này chưa
def kiem_tra_da_thich(user_id, id_dia_diem):
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    cursor = conn.cursor()
    cursor.execute("SELECT 1 FROM user_likes WHERE user_id = ? AND place_id = ?", (user_id, id_dia_diem))
    result = cursor.fetchone()
    conn.close()
    return result is not None


# Hàm xử lý việc thích hoặc bỏ thích một địa điểm
def thich_dia_diem(user_id, id_dia_diem):
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    cursor = conn.cursor()
    try:
        # Nếu đã thích thì xóa (bỏ thích)
        cursor.execute("SELECT 1 FROM user_likes WHERE user_id = ? AND place_id = ?", (user_id, id_dia_diem))
        if cursor.fetchone():
            cursor.execute("DELETE FROM user_likes WHERE user_id = ? AND place_id = ?", (user_id, id_dia_diem))
            cursor.execute("UPDATE places SET likes = MAX(0, likes - 1) WHERE id = ?", (id_dia_diem,))
            conn.commit()
            return "unliked"
        else:
            # Nếu chưa thích thì thêm mới
            cursor.execute("INSERT INTO user_likes (user_id, place_id) VALUES (?, ?)", (user_id, id_dia_diem))
            cursor.execute("UPDATE places SET likes = likes + 1 WHERE id = ?", (id_dia_diem,))
            conn.commit()
            return "liked"
    finally: 
        conn.close()


# Hàm thêm địa điểm vào danh sách yêu thích của người dùng
def them_vao_yeu_thich(user_id, id_dia_diem):
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT OR IGNORE INTO favorites (user_id, place_id) VALUES (?, ?)", (user_id, id_dia_diem))
        conn.commit()
        return True
    except: 
        return False
    finally: 
        conn.close()


# Hàm xóa địa điểm khỏi danh sách yêu thích
def bo_yeu_thich(user_id, id_dia_diem):
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM favorites WHERE user_id = ? AND place_id = ?", (user_id, id_dia_diem))
        conn.commit()
        return True
    except: 
        return False
    finally: 
        conn.close()


# Hàm kiểm tra địa điểm có nằm trong danh sách yêu thích của người dùng không
def kiem_tra_yeu_thich(user_id, id_dia_diem):
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    cursor = conn.cursor()
    cursor.execute("SELECT 1 FROM favorites WHERE user_id = ? AND place_id = ?", (user_id, id_dia_diem))
    res = cursor.fetchone()
    conn.close()
    return res is not None


# Hàm lấy danh sách các địa điểm yêu thích của người dùng
def lay_danh_sach_yeu_thich(user_id):
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    danh_sach = []
    try:
        cursor.execute("""
            SELECT p.* FROM places p 
            JOIN favorites f ON p.id = f.place_id 
            WHERE f.user_id = ? AND p.status = 'active'
        """, (user_id,))
        for row in cursor.fetchall():
            d = dict(row)
            danh_sach.append({
                "id": d["id"],
                "ten": d["name"],
                "dia_chi": d["address"],
                "nguoi_tao": d["creator"],
                "anh": d["picture"],
                "mota": d["describe"],
                "loai": d["type"],
                "likes": d.get("likes", 0),
                "gmaps_link": d.get("gmaps_link", ""),
                "views": d.get("views", 0),
                "created_at": d.get("created_at", "")
            })
    finally:
        conn.close()
    return danh_sach


# Hàm thêm một địa điểm mới vào cơ sở dữ liệu
def them_dia_diem_moi(ten, dia_chi, nguoi_tao, anh, mota, loai, rules=None, gmaps_link=None):
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    cursor = conn.cursor()
    try:
        # Nếu có các quy tắc hệ chuyên gia đi kèm
        if rules:
            cursor.execute("""
                INSERT INTO places (name, address, creator, picture, describe, type, 
                                  p_code, m_code, x_code, g_code, t_code, k_code, v_code, logic_rule, gmaps_link) 
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (ten, dia_chi, nguoi_tao, anh, mota, loai, 
                  rules.get('P'), rules.get('M'), rules.get('X'), rules.get('G'), 
                  rules.get('T'), rules.get('K'), rules.get('V'), rules.get('logic'), gmaps_link))
        else:
            cursor.execute("""
                INSERT INTO places (name, address, creator, picture, describe, type, gmaps_link) 
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (ten, dia_chi, nguoi_tao, anh, mota, loai, gmaps_link))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error them_dia_diem_moi: {e}")
        return False
    finally: 
        conn.close()


# Hàm cập nhật thông tin cho một địa điểm hiện có
def cap_nhat_dia_diem(id_dia_diem, ten, dia_chi, anh, mota, loai, rules=None, gmaps_link=None):
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    cursor = conn.cursor()
    try:
        if rules:
            cursor.execute("""
                UPDATE places SET name=?, address=?, picture=?, describe=?, type=?,
                                 p_code=?, m_code=?, x_code=?, g_code=?, t_code=?, k_code=?, v_code=?, logic_rule=?, gmaps_link=?
                WHERE id=?
            """, (ten, dia_chi, anh, mota, loai, 
                  rules.get('P'), rules.get('M'), rules.get('X'), rules.get('G'), 
                  rules.get('T'), rules.get('K'), rules.get('V'), rules.get('logic'), gmaps_link, id_dia_diem))
        else:
            cursor.execute("""
                UPDATE places SET name=?, address=?, picture=?, describe=?, type=?, gmaps_link=? 
                WHERE id=?
            """, (ten, dia_chi, anh, mota, loai, gmaps_link, id_dia_diem))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error cap_nhat_dia_diem: {e}")
        return False
    finally: 
        conn.close()


# Hàm lấy thông tin chi tiết của một địa điểm theo ID
def lay_thong_tin_dia_diem(id_dia_diem):
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM places WHERE id = ?", (id_dia_diem,))
        row = cursor.fetchone()
        if row:
            d = dict(row)
            return {
                "id": d["id"],
                "ten": d["name"],
                "dia_chi": d["address"],
                "nguoi_tao": d["creator"],
                "anh": d["picture"],
                "mota": d["describe"],
                "loai": d["type"], "likes": d.get("likes", 0),
                "status": d.get("status", "active"),
                "natural_rule": d.get("natural_rule", ""),
                "logic_rule": d.get("logic_rule", ""),
                "P": d.get("p_code", ""),
                "M": d.get("m_code", ""),
                "X": d.get("x_code", ""),
                "G": d.get("g_code", ""),
                "T": d.get("t_code", ""),
                "K": d.get("k_code", ""),
                "V": d.get("v_code", ""),
                "gmaps_link": d.get("gmaps_link", ""),
                "views": d.get("views", 0),
                "created_at": d.get("created_at", "")
            }
        return None
    finally: 
        conn.close()


# Hàm lấy thông tin của một người dùng dựa trên username
def lay_thong_tin_nguoi_dung(username):
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        row = cursor.fetchone()
        return dict(row) if row else None
    finally: 
        conn.close()


# Hàm lấy tất cả ID các địa điểm mà người dùng đã thích
def lay_tat_ca_id_da_thich(user_id):
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    cursor = conn.cursor()
    cursor.execute("SELECT place_id FROM user_likes WHERE user_id = ?", (user_id,))
    res = [row[0] for row in cursor.fetchall()]
    conn.close()
    return res


# Hàm lấy tất cả ID các địa điểm người dùng đã thêm vào yêu thích
def lay_tat_ca_id_yeu_thich(user_id):
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    cursor = conn.cursor()
    cursor.execute("SELECT place_id FROM favorites WHERE user_id = ?", (user_id,))
    res = [row[0] for row in cursor.fetchall()]
    conn.close()
    return res


# Hàm đăng ký tài khoản người dùng mới
def dang_ky_tai_khoan(username, password, phone, birthday):
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    cursor = conn.cursor()
    try:
        hashed_pw = hash_password(password)
        cursor.execute("""
            INSERT INTO users (username, password, phone_number, birthday, role) 
            VALUES (?, ?, ?, ?, 'customer')
        """, (username, hashed_pw, phone, birthday))
        conn.commit()
        return True
    except: 
        return False
    finally: 
        conn.close()


# Hàm cập nhật mật khẩu cho người dùng
def cap_nhat_mat_khau(username, new_password):
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    cursor = conn.cursor()
    try:
        hashed_pw = hash_password(new_password)
        cursor.execute("UPDATE users SET password = ? WHERE username = ?", (hashed_pw, username))
        conn.commit()
        return True
    except: 
        return False
    finally: 
        conn.close()


# Hàm gửi thông báo hệ thống đến người dùng
def gui_thong_bao(user_id, message):
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO notifications (user_id, message) VALUES (?, ?)", (user_id, message))
        conn.commit()
        return True
    except: 
        return False
    finally: 
        conn.close()


# Hàm lấy danh sách thông báo của một người dùng
def lay_danh_sach_thong_bao(user_id):
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM notifications WHERE user_id = ? ORDER BY created_at DESC", (user_id,))
        return [dict(row) for row in cursor.fetchall()]
    finally: 
        conn.close()


# Hàm đếm số lượng thông báo chưa đọc của người dùng
def dem_thong_bao_chua_doc(user_id):
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM notifications WHERE user_id = ? AND is_read = 0", (user_id,))
    c = cursor.fetchone()[0]
    conn.close()
    return c


# Hàm đánh dấu tất cả thông báo của người dùng là đã đọc
def danh_dau_da_doc_het(user_id):
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    cursor = conn.cursor()
    cursor.execute("UPDATE notifications SET is_read = 1 WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()


# Hàm lấy các số liệu thống kê tổng quát của hệ thống (dành cho Admin)
def lay_thong_ke():
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    cursor = conn.cursor()
    s = {}
    try:
        cursor.execute("SELECT COUNT(*) FROM users WHERE status='active'")
        s['total_users'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM places WHERE status='active'")
        s['total_places'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT SUM(likes) FROM places WHERE status='active'")
        res = cursor.fetchone()
        s['total_likes'] = res[0] if res and res[0] else 0
        
        cursor.execute("SELECT COUNT(*) FROM reports WHERE status = 'pending'")
        s['pending_reports'] = cursor.fetchone()[0]
    finally: 
        conn.close()
    return s


# Hàm lấy danh sách các báo cáo vi phạm bài viết
def lay_danh_sach_bao_cao():
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    try:
        cursor.execute("""
            SELECT r.*, p.name as place_name 
            FROM reports r 
            LEFT JOIN places p ON r.place_id = p.id 
            ORDER BY r.created_at DESC
        """)
        return [dict(row) for row in cursor.fetchall()]
    finally: 
        conn.close()


# Hàm đánh dấu báo cáo vi phạm đã được xử lý
def giai_quyet_bao_cao(report_id):
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE reports SET status = 'resolved' WHERE id = ?", (report_id,))
        conn.commit()
        return True
    except: 
        return False
    finally: 
        conn.close()


# Hàm cập nhật đường dẫn ảnh (avatar hoặc ảnh bìa) cho người dùng
def cap_nhat_anh_nguoi_dung(username, field, file_path):
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    cursor = conn.cursor()
    try:
        # field có thể là 'avatar' hoặc 'cover'
        cursor.execute(f"UPDATE users SET {field} = ? WHERE username = ?", (file_path, username))
        conn.commit()
        return True
    except: 
        return False
    finally: 
        conn.close()


# Hàm cập nhật thông tin cá nhân bổ sung của người dùng
def cap_nhat_thong_tin_ca_nhan(username, phone, birthday, bio):
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    cursor = conn.cursor()
    try:
        cursor.execute("""
            UPDATE users SET phone_number = ?, birthday = ?, bio = ? 
            WHERE username = ?
        """, (phone, birthday, bio, username))
        conn.commit()
        return True
    except: 
        return False
    finally: 
        conn.close()


# Hàm người dùng gửi báo cáo vi phạm cho một bài viết (địa điểm)
def gui_bao_cao_bai_viet(reporter_id, place_id, reason):
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO reports (reporter_id, place_id, reason) VALUES (?, ?, ?)", (reporter_id, place_id, reason))
        conn.commit()
        return True
    except: 
        return False
    finally: 
        conn.close()


# Hàm thay đổi quyền hạn của một người dùng (Admin/Moderator/Customer)
def cap_nhat_quyen_han(username, new_role):
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE users SET role = ? WHERE username = ?", (new_role, username))
        conn.commit()
        return True
    except: 
        return False
    finally: 
        conn.close()


# Hàm kiểm tra địa điểm đã có trong danh sách yêu thích chưa
def kiem_tra_yeu_thich_ton_tai(user_id, place_id):
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    cursor = conn.cursor()
    cursor.execute("SELECT 1 FROM favorites WHERE user_id = ? AND place_id = ?", (user_id, place_id))
    r = cursor.fetchone()
    conn.close()
    return r is not None


# Hàm lấy danh sách các bài viết (địa điểm) đang chờ Admin duyệt
def lay_danh_sach_cho_duyet():
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM places WHERE status = 'pending' ORDER BY id DESC")
        danh_sach = []
        for row in cursor.fetchall():
            d = dict(row)
            danh_sach.append({
                "id": d["id"], "ten": d["name"], "dia_chi": d["address"], "nguoi_tao": d["creator"],
                "anh": d["picture"], "mota": d["describe"], "loai": d["type"], "likes": d.get("likes", 0),
                "status": d.get("status", "pending"), "gmaps_link": d.get("gmaps_link", ""),
                "views": d.get("views", 0), "created_at": d.get("created_at", "")
            })
        return danh_sach
    finally:
        conn.close()


# Hàm phê duyệt hoặc từ chối một bài viết (đổi status)
def duyet_bai_viet(id_dia_diem, status='active'):
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE places SET status = ? WHERE id = ?", (status, id_dia_diem))
        conn.commit()
        return True
    except: 
        return False
    finally: 
        conn.close()


def tang_luot_xem(place_id):
    from datetime import date
    today_str = date.today().isoformat()
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE places SET views = COALESCE(views, 0) + 1 WHERE id = ?", (place_id,))
        cursor.execute("""
            INSERT INTO place_views (place_id, view_date, view_count)
            VALUES (?, ?, 1)
            ON CONFLICT(place_id, view_date) DO UPDATE SET view_count = view_count + 1
        """, (place_id, today_str))
        conn.commit()
    except Exception as e:
        print(f"Error tang_luot_xem: {e}")
    finally:
        conn.close()


def lay_xu_huong_trong_ngay(limit=5):
    from datetime import date
    today_str = date.today().isoformat()
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    danh_sach = []
    try:
        cursor.execute("""
            SELECT p.*, pv.view_count AS today_views FROM places p
            JOIN place_views pv ON p.id = pv.place_id
            WHERE pv.view_date = ? AND p.status = 'active'
            ORDER BY pv.view_count DESC, p.views DESC
            LIMIT ?
        """, (today_str, limit))
        rows = cursor.fetchall()
        
        ids_da_lay = []
        for row in rows:
            d = dict(row)
            ids_da_lay.append(d['id'])
            danh_sach.append({
                "id": d["id"], "ten": d["name"], "dia_chi": d["address"], "nguoi_tao": d["creator"],
                "anh": d["picture"], "mota": d["describe"], "loai": d["type"], "likes": d.get("likes", 0),
                "status": d.get("status", "active"), "gmaps_link": d.get("gmaps_link", ""),
                "views": d.get("views", 0), "today_views": d.get("today_views", 0)
            })
            
        if len(danh_sach) < limit:
            con_lai = limit - len(danh_sach)
            placeholder = ",".join(["?"] * len(ids_da_lay)) if ids_da_lay else "0"
            cursor.execute(f"""
                SELECT *, 0 AS today_views FROM places
                WHERE id NOT IN ({placeholder}) AND status = 'active'
                ORDER BY views DESC, id DESC
                LIMIT ?
            """, (*ids_da_lay, con_lai))
            for row in cursor.fetchall():
                d = dict(row)
                danh_sach.append({
                    "id": d["id"], "ten": d["name"], "dia_chi": d["address"], "nguoi_tao": d["creator"],
                    "anh": d["picture"], "mota": d["describe"], "loai": d["type"], "likes": d.get("likes", 0),
                    "status": d.get("status", "active"), "gmaps_link": d.get("gmaps_link", ""),
                    "views": d.get("views", 0), "today_views": 0
                })
    except Exception as e:
        print(f"Error lay_xu_huong_trong_ngay: {e}")
    finally:
        conn.close()
    return danh_sach


def them_binh_luan(place_id, username, content):
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO comments (place_id, username, content)
            VALUES (?, ?, ?)
        """, (place_id, username, content))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error them_binh_luan: {e}")
        return False
    finally:
        conn.close()


def lay_danh_sach_binh_luan(place_id):
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    danh_sach = []
    try:
        cursor.execute("""
            SELECT * FROM comments 
            WHERE place_id = ? 
            ORDER BY datetime(created_at) DESC
        """, (place_id,))
        for row in cursor.fetchall():
            danh_sach.append(dict(row))
    except Exception as e:
        print(f"Error lay_danh_sach_binh_luan: {e}")
    finally:
        conn.close()
    return danh_sach


def lay_xu_huong_thong_ke(kieu_thoi_gian='ngay', limit=5):
    from datetime import date, timedelta
    conn = sqlite3.connect('vivu_app.db', timeout=10)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    danh_sach = []
    
    today = date.today()
    if kieu_thoi_gian == 'ngay':
        start_date_str = today.isoformat()
    elif kieu_thoi_gian == 'tuan':
        start_date_str = (today - timedelta(days=7)).isoformat()
    elif kieu_thoi_gian == 'thang':
        start_date_str = (today - timedelta(days=30)).isoformat()
    elif kieu_thoi_gian == 'nam':
        start_date_str = (today - timedelta(days=365)).isoformat()
    else:
        start_date_str = today.isoformat()
        
    try:
        if kieu_thoi_gian == 'ngay':
            query = """
                SELECT p.id, p.name AS ten, p.likes, p.views AS total_views, pv.view_count AS period_views
                FROM places p
                JOIN place_views pv ON p.id = pv.place_id
                WHERE pv.view_date = ? AND p.status = 'active'
                ORDER BY pv.view_count DESC, p.likes DESC, p.id DESC
                LIMIT ?
            """
            cursor.execute(query, (start_date_str, limit))
        else:
            query = """
                SELECT p.id, p.name AS ten, p.likes, p.views AS total_views, SUM(pv.view_count) AS period_views
                FROM places p
                JOIN place_views pv ON p.id = pv.place_id
                WHERE pv.view_date >= ? AND p.status = 'active'
                GROUP BY p.id
                ORDER BY period_views DESC, p.likes DESC, p.id DESC
                LIMIT ?
            """
            cursor.execute(query, (start_date_str, limit))
            
        rows = cursor.fetchall()
        for row in rows:
            danh_sach.append(dict(row))
            
        ids_da_lay = [item['id'] for item in danh_sach]
        if len(danh_sach) < limit:
            con_lai = limit - len(danh_sach)
            placeholder = ",".join(["?"] * len(ids_da_lay)) if ids_da_lay else "0"
            cursor.execute(f"""
                SELECT id, name AS ten, likes, views AS total_views, 0 AS period_views
                FROM places
                WHERE id NOT IN ({placeholder}) AND status = 'active'
                ORDER BY views DESC, likes DESC, id DESC
                LIMIT ?
            """, (*ids_da_lay, con_lai))
            for row in cursor.fetchall():
                danh_sach.append(dict(row))
    except Exception as e:
        print(f"Error lay_xu_huong_thong_ke: {e}")
    finally:
        conn.close()
    return danh_sach


# Khối lệnh chạy thử khi thực thi file này trực tiếp
if __name__ == '__main__':
    setup_db()
