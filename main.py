import flet as ft
from database import setup_db
from router import route_change


# Hàm khởi tạo ứng dụng chính
def main(page: ft.Page):
    # Thiết lập tiêu đề và kích thước cửa sổ ứng dụng
    page.title = "ViVu App - Bảng tin địa điểm"
    page.window.width = 1920
    page.window.height = 1032
    page.padding = 0
    page.theme_mode = ft.ThemeMode.LIGHT

    # Cấu hình giao diện và hiệu ứng chuyển trang
    # Tối ưu hóa hiệu ứng chuyển trang để không bị mỏi mắt bằng cách tắt hoạt ảnh (animation)
    page.theme = ft.Theme(
        page_transitions=ft.PageTransitionsTheme(
            android=ft.PageTransitionTheme.NONE,
            ios=ft.PageTransitionTheme.NONE,
            macos=ft.PageTransitionTheme.NONE,
            linux=ft.PageTransitionTheme.NONE,
            windows=ft.PageTransitionTheme.NONE,
        )
    )

    # 1. Thực hiện khởi tạo cấu trúc cơ sở dữ liệu SQLite
    setup_db()

    # 2. Đăng ký hàm xử lý sự kiện khi thay đổi đường dẫn (routing)
    page.on_route_change = route_change

    # 3. Kiểm tra thông tin "Ghi nhớ đăng nhập" từ file cấu hình cục bộ (session.json)
    import json
    import os
    session_file = "session.json"

    # Nếu file tồn tại, đọc dữ liệu người dùng để tự động đăng nhập
    if os.path.exists(session_file):
        try:
            with open(session_file, "r", encoding="utf-8") as f:
                remembered_user = json.load(f)
                if remembered_user:
                    print(f"[*] Tự động đăng nhập cho: {remembered_user['username']}")
                    # Lưu thông tin người dùng vào session của Flet
                    page.session.store.set("user", remembered_user)
        except Exception as e:
            print(f"Lỗi đọc session: {e}")

    # 4. Kiểm tra trạng thái đăng nhập hiện tại để điều hướng đến trang phù hợp
    if not page.session.store.get("user"):
        # Nếu chưa đăng nhập, chuyển hướng đến trang Đăng nhập
        page.route = "/login"
    else:
        # Nếu đã đăng nhập, chuyển hướng đến trang Chủ
        page.route = "/"

    # Lớp giả lập sự kiện để gọi hàm route_change ngay khi khởi động
    class DummyEvent:


        
        def __init__(self, page):
            self.page = page
            self.route = page.route

    # Kích hoạt thay đổi route lần đầu tiên
    route_change(DummyEvent(page))

# Điểm vào của chương trình
if __name__ == "__main__":
    # Khởi chạy ứng dụng với thư mục tài nguyên và upload được định nghĩa
    ft.run(main, assets_dir="assets", upload_dir="assets/uploads")