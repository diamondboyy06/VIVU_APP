import flet as ft
from views.home_view import HomeView
from views.profile_view import ProfileView
from views.add_view import AddView
from views.detail_view import DetailView
from views.edit_view import EditView
from views.favorites_view import FavoritesView
from views.all_photos_view import AllPhotosView
from views.notifications_view import NotificationsView
from views.login_view import LoginView
from views.register_view import RegisterView
from views.admin_view import AdminView
from views.recommend_view import RecommendView


# Hàm xử lý sự kiện thay đổi đường dẫn (route) của ứng dụng
def route_change(e: ft.RouteChangeEvent):
    page = e.page
    route = page.route 
    
    print(f"[ROUTER] Chuyển hướng đến: {route}")
    
    # Xóa tất cả các view hiện tại để chuẩn bị hiển thị view mới
    page.views.clear()
    
    # Cập nhật ngay lập tức để xóa trang cũ, tránh hiện tượng chồng lấp hoặc treo trang
    page.update()

    # Lấy thông tin người dùng hiện tại từ bộ nhớ session
    current_user = page.session.store.get("user")
    print(f"[ROUTER] Người dùng hiện tại: {current_user['username'] if current_user else 'Chưa đăng nhập'}")

    # Danh sách các đường dẫn công khai, người dùng có thể truy cập mà không cần đăng nhập
    public_routes = ["/login", "/register"]

    # Kiểm tra quyền truy cập: Nếu chưa đăng nhập và cố gắng truy cập trang yêu cầu bảo mật
    if not current_user and route not in public_routes:
        print("[ROUTER] Chưa đăng nhập, buộc về /login")
        page.route = "/login"
        page.views.append(LoginView(page))
        page.update()
        return

    # Sử dụng TemplateRoute của Flet để phân tích các tham số trong URL (nếu có)
    troute = ft.TemplateRoute(route)

    # Điều hướng dựa trên đường dẫn hiện tại
    try:
        if troute.match("/login"):
            page.views.append(LoginView(page))
            
        elif troute.match("/register"):
            page.views.append(RegisterView(page))
            
        elif troute.match("/"):
            print("[ROUTER] Đang khởi tạo HomeView")
            page.views.append(HomeView(page))
            
        elif troute.match("/category/:loai"):
            # Trang chủ lọc theo danh mục (category)
            page.views.append(HomeView(page, loai=troute.loai))
            
        elif troute.match("/search/:tu_khoa"):
            # Trang chủ hiển thị kết quả tìm kiếm theo từ khóa
            page.views.append(HomeView(page, tu_khoa=troute.tu_khoa))
            
        elif troute.match("/profile"):
            # Trang cá nhân của người dùng hiện tại
            page.views.append(ProfileView(page, ten_tai_khoan=current_user["username"]))
            
        elif troute.match("/add"):
            # Trang thêm địa điểm mới
            page.views.append(AddView(page, nguoi_tao=current_user["username"]))
            
        elif troute.match("/detail/:id"):
            # Trang chi tiết của một địa điểm cụ thể dựa trên ID
            page.views.append(DetailView(page, place_id=int(troute.id)))
            
        elif troute.match("/edit/:id"):
            # Trang chỉnh sửa thông tin địa điểm
            page.views.append(EditView(page, place_id=int(troute.id)))
            
        elif troute.match("/favorites"):
            # Trang danh sách các địa điểm yêu thích của người dùng
            page.views.append(FavoritesView(page))
            
        elif troute.match("/profile/photos/:user"):
            # Trang hiển thị tất cả ảnh của một người dùng cụ thể
            page.views.append(AllPhotosView(page, ten_tai_khoan=troute.user))
            
        elif troute.match("/notifications"):
            # Trang thông báo của người dùng
            page.views.append(NotificationsView(page))
            
        elif troute.match("/recommend"):
            # Trang gợi ý địa điểm thông minh
            page.views.append(RecommendView(page))
            
        elif troute.match("/admin"):
            # Trang quản trị dành cho Admin hoặc Moderator
            if current_user and current_user.get("role") in ["admin", "moderator"]:
                page.views.append(AdminView(page))
            else:
                # Nếu không có quyền, chuyển hướng về trang chủ
                print(f"[ROUTER] Không có quyền admin/mod (Role: {current_user.get('role')}), chuyển hướng về /")
                page.route = "/"
                page.views.append(HomeView(page))
                
    except Exception as ex:
        # Xử lý lỗi trong quá trình điều hướng và hiển thị lỗi ra console
        print(f"[ROUTER ERROR] Lỗi khi tạo view cho {route}: {ex}")
        import traceback
        traceback.print_exc()

    # Cập nhật giao diện người dùng sau khi đã thêm view mới
    page.update()
