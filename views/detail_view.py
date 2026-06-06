import flet as ft
from database import lay_thong_tin_dia_diem
from components.header import tao_header

def DetailView(page: ft.Page, place_id: int):
    """
    View hiển thị chi tiết thông tin về một địa điểm.
    Cho phép người dùng xem ảnh, mô tả, địa chỉ và thực hiện các thao tác (nếu có quyền).
    """
    class DummyEvent:
        """Lớp giả lập sự kiện cho điều hướng."""
        def __init__(self, page):
            self.page = page

    def go(route):
        """Hàm điều hướng nội bộ giữa các view."""
        page.route = route
        page.on_route_change(DummyEvent(page))

    # Tăng lượt xem địa điểm
    from database import tang_luot_xem
    tang_luot_xem(place_id)

    # Lấy thông tin chi tiết địa điểm từ CSDL
    dia_diem = lay_thong_tin_dia_diem(place_id)

    # Trường hợp không tìm thấy dữ liệu
    if not dia_diem:
        return ft.View(route=page.route, controls=[ft.Text("⚠️ Lỗi: Không tìm thấy địa điểm")])

    # Định dạng ngày giờ bài viết đăng
    created_at_val = dia_diem.get("created_at", "")
    time_str = "Mới đăng"
    if created_at_val:
        try:
            parts = created_at_val.split(" ")
            if len(parts) == 2:
                ymd = parts[0].split("-")
                hms = parts[1].split(":")
                if len(ymd) == 3 and len(hms) >= 2:
                    time_str = f"{hms[0]}:{hms[1]} {ymd[2]}/{ymd[1]}/{ymd[0]}"
                else:
                    time_str = created_at_val
            else:
                time_str = created_at_val
        except:
            time_str = created_at_val

    # ========================================================
    # 1. KIỂM TRA QUYỀN TRUY CẬP (SỬA/XÓA)
    # ========================================================
    current_user = page.session.store.get("user")
    user_role = current_user.get("role") if current_user else "guest"
    username = current_user.get("username") if current_user else "guest"
    
    # Người tạo bài viết hoặc Admin/Moderator mới có quyền can thiệp
    is_owner = (username == dia_diem["nguoi_tao"])
    is_privileged = user_role in ["admin", "moderator"]
    co_quyen = is_owner or is_privileged

    # ========================================================
    # 2. CÁC HÀM XỬ LÝ SỰ KIỆN
    # ========================================================
    def handle_delete(e):
        """Xử lý yêu cầu xóa bài viết."""
        from database import xoa_dia_diem
        if xoa_dia_diem(place_id):
            page.open(ft.SnackBar(ft.Text("✅ Đã xóa bài viết thành công!"), bgcolor=ft.Colors.GREEN_700))
            go("/")
        else:
            page.open(ft.SnackBar(ft.Text("❌ Lỗi khi xóa bài viết!"), bgcolor=ft.Colors.RED_700))
            page.update()

    thong_bao_text = ft.Text("", color=ft.Colors.RED_700, size=16, weight="bold")

    def handle_navigation(e):
        """Xử lý sự kiện khi nhấn nút Dẫn đường bằng Google Maps."""
        gmaps = dia_diem.get("gmaps_link")
        if gmaps and gmaps.strip():
            page.launch_url(gmaps)
        else:
            thong_bao_text.value = "📍 Người đăng chưa thêm liên kết Google Maps cho địa điểm này!"
            page.update()

    # Nhóm nút Chỉnh sửa và Xóa (chỉ hiện cho người có quyền)
    nut_thao_tac = ft.Row(
        visible=co_quyen,
        alignment=ft.MainAxisAlignment.END,
        controls=[
            ft.TextButton("Chỉnh sửa", icon=ft.Icons.EDIT, on_click=lambda e: go(f"/edit/{place_id}")),
            ft.TextButton("Xóa bài", icon=ft.Icons.DELETE, icon_color=ft.Colors.RED, on_click=handle_delete),
        ]
    )

    # ========================================================
    # 2.5. PHẦN XỬ LÝ BÌNH LUẬN
    # ========================================================
    from database import lay_danh_sach_binh_luan, them_binh_luan
    
    txt_comment = ft.TextField(
        hint_text="Viết bình luận của bạn...",
        expand=True,
        border_radius=10,
        multiline=False,
        on_submit=lambda e: gui_binh_luan(None)
    )
    
    list_comments = ft.Column(spacing=15)
    
    def nap_binh_luan():
        binh_luan_list = lay_danh_sach_binh_luan(place_id)
        comments_views = []
        if not binh_luan_list:
            comments_views.append(
                ft.Text("Chưa có bình luận nào. Hãy là người đầu tiên bình luận!", color=ft.Colors.GREY_500, italic=True)
            )
        else:
            for bl in binh_luan_list:
                comments_views.append(
                    ft.Container(
                        bgcolor=ft.Colors.GREY_50,
                        padding=12,
                        border_radius=10,
                        content=ft.Column([
                            ft.Row([
                                ft.Text(bl["username"], weight="bold", size=14, color=ft.Colors.BLUE_800),
                                ft.Text(bl["created_at"], size=11, color=ft.Colors.GREY_500)
                            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                            ft.Text(bl["content"], size=14, color=ft.Colors.GREY_800)
                        ], spacing=4)
                    )
                )
        list_comments.controls = comments_views
        
    def gui_binh_luan(e):
        if not txt_comment.value or not txt_comment.value.strip():
            return
        
        c_user = page.session.store.get("user")
        c_username = c_user.get("username") if c_user else "Khách ẩn danh"
        
        if them_binh_luan(place_id, c_username, txt_comment.value.strip()):
            txt_comment.value = ""
            nap_binh_luan()
            page.update()
            
    # Tải danh sách bình luận ban đầu
    nap_binh_luan()

    # ========================================================
    # 3. LẮP RÁP GIAO DIỆN CHI TIẾT
    # ========================================================
    the_chi_tiet = ft.Container(
        bgcolor=ft.Colors.WHITE, border_radius=20, padding=40, margin=40,
        shadow=ft.BoxShadow(blur_radius=15, color=ft.Colors.BLACK12),
        content=ft.Column(
            spacing=20,
            controls=[
                # Thanh công cụ phía trên
                ft.Row([
                    ft.TextButton("← Quay lại Bảng tin", on_click=lambda e: go("/")),
                    nut_thao_tac
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                
                # Ảnh đại diện địa điểm
                ft.Image(
                    src=dia_diem["anh"], 
                    width=800, 
                    height=450, 
                    fit="cover", 
                    border_radius=15
                ),
                
                # Thông tin văn bản
                ft.Text(dia_diem["ten"], size=35, weight="bold", color=ft.Colors.BLUE_900),
                # Người đăng & Ngày đăng
                ft.Row([
                    ft.Row([
                        ft.Icon(ft.Icons.PERSON, color=ft.Colors.GREY_600, size=20),
                        ft.Text(f"Người đăng: {dia_diem['nguoi_tao']}", size=16, color=ft.Colors.GREY_700, weight="w500"),
                    ], spacing=5),
                    ft.Row([
                        ft.Icon(ft.Icons.CALENDAR_MONTH, color=ft.Colors.GREY_600, size=20),
                        ft.Text(f"Đăng lúc: {time_str}", size=16, color=ft.Colors.GREY_700),
                    ], spacing=5)
                ], spacing=20),
                ft.Row([
                    ft.Text(f"📍 Địa chỉ: {dia_diem['dia_chi']}", size=18, color=ft.Colors.GREY_600, expand=True),
                    ft.Row([
                        ft.Icon(ft.Icons.VISIBILITY, color=ft.Colors.GREY_500, size=20),
                        ft.Text(f"{dia_diem.get('views', 0)} lượt xem", size=16, color=ft.Colors.GREY_600, weight="bold"),
                    ], spacing=5)
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                ft.Text(dia_diem["mota"], size=18, color=ft.Colors.GREY_800),
                
                ft.Divider(height=20, color=ft.Colors.TRANSPARENT),
                
                # Nút chức năng phụ
                ft.Button(
                    "Xem trên Google Maps 🗺️" if (dia_diem.get("gmaps_link") and dia_diem.get("gmaps_link").strip()) else "Địa điểm chưa có Google Maps 📍", 
                    icon=ft.Icons.MAP, 
                    bgcolor=ft.Colors.ORANGE_600 if (dia_diem.get("gmaps_link") and dia_diem.get("gmaps_link").strip()) else ft.Colors.GREY_400, 
                    color=ft.Colors.WHITE,
                    height=50, 
                    on_click=handle_navigation
                ),
                thong_bao_text,
                
                ft.Divider(height=30, thickness=1, color=ft.Colors.GREY_300),
                
                # Tiêu đề mục bình luận
                ft.Row([
                    ft.Icon(ft.Icons.COMMENT, color=ft.Colors.BLUE_800),
                    ft.Text("BÌNH LUẬN", size=20, weight="bold", color=ft.Colors.BLUE_800)
                ], spacing=8),
                
                # Ô nhập bình luận mới
                ft.Row([
                    txt_comment,
                    ft.IconButton(
                        icon=ft.Icons.SEND, 
                        icon_color=ft.Colors.BLUE_800,
                        on_click=gui_binh_luan
                    )
                ], spacing=10),
                
                ft.Divider(height=10, color=ft.Colors.TRANSPARENT),
                
                # Danh sách bình luận
                list_comments
            ]
        )
    )

    # Bố cục căn giữa trang
    bo_cuc_giua = ft.Row(
        expand=True,
        alignment=ft.MainAxisAlignment.CENTER,
        controls=[
            ft.ListView(
                width=880,
                controls=[the_chi_tiet],
                spacing=0,
                padding=0,
            )
        ]
    )

    return ft.View(
        route=page.route, 
        bgcolor=ft.Colors.GREY_100,
        controls=[tao_header(page), bo_cuc_giua],
        padding=0
    )
