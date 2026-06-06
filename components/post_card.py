import flet as ft
from components.more_menu import MoreMenu
from database import xoa_dia_diem, thich_dia_diem, them_vao_yeu_thich, bo_yeu_thich, kiem_tra_yeu_thich, gui_thong_bao, kiem_tra_da_thich

def tao_bai_dang_fb(dia_diem, page: ft.Page):
    """
    Tạo một thẻ bài đăng địa điểm với phong cách tương tự Facebook.
    Bao gồm thông tin người đăng, ảnh, nội dung, lượt thích, lưu yêu thích và menu tùy chỉnh.
    """
    class DummyEvent:
        """Lớp giả lập sự kiện điều hướng."""
        def __init__(self, page):
            self.page = page
            self.route = page.route

    def go(route):
        """Hàm điều hướng nội bộ."""
        page.route = route
        page.on_route_change(DummyEvent(page))

    # Lấy thông tin người dùng hiện tại từ session
    current_user = page.session.store.get("user") or {"username": "Guest", "role": "guest"}
    user_id = current_user["username"]
    user_role = current_user.get("role")
    
    # Kiểm tra quyền thao tác trên bài viết
    is_author = user_id == dia_diem["nguoi_tao"]
    co_quyen_quan_tri = user_role in ["admin", "moderator"]
    co_quyen = is_author or co_quyen_quan_tri

    # Trạng thái ban đầu: Yêu thích và Đã thích
    is_fav = dia_diem.get("is_fav", False)
    is_liked = dia_diem.get("is_liked", False)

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
    # 1. CÁC HÀM XỬ LÝ SỰ KIỆN TRÊN BÀI ĐĂNG
    # ========================================================
    def handle_delete(e):
        """Xử lý hành động xóa địa điểm."""
        if xoa_dia_diem(dia_diem["id"]):
            page.on_route_change(DummyEvent(page)) # Tải lại dữ liệu
        else:
            print("[ERROR] Lỗi khi xóa bài đăng")

    def handle_edit(e):
        """Chuyển sang view chỉnh sửa bài đăng."""
        go(f"/edit/{dia_diem['id']}")

    def handle_like(e):
        """Xử lý khi người dùng thích hoặc bỏ thích bài viết."""
        nonlocal is_liked
        ket_qua = thich_dia_diem(user_id, dia_diem["id"])
        
        if ket_qua == "liked":
            is_liked = True
            dia_diem["likes"] = dia_diem.get("likes", 0) + 1
            btn_like.icon = ft.Icons.FAVORITE
            btn_like.icon_color = ft.Colors.RED
            
            # Gửi thông báo cho người đăng (không gửi nếu tự thích bài mình)
            if user_id != dia_diem["nguoi_tao"]:
                gui_thong_bao(dia_diem["nguoi_tao"], f"❤️ {user_id} đã thích bài viết '{dia_diem['ten']}' của bạn!")
        
        elif ket_qua == "unliked":
            is_liked = False
            dia_diem["likes"] = max(0, dia_diem.get("likes", 0) - 1)
            btn_like.icon = ft.Icons.FAVORITE_BORDER
            btn_like.icon_color = ft.Colors.GREY_600
        
        # Cập nhật số lượng hiển thị trên nút
        btn_like.text = f"Thích ({dia_diem['likes']})"
        page.update()

    def handle_favorite(e):
        """Xử lý việc thêm hoặc xóa địa điểm khỏi danh sách lưu trữ (Bookmark)."""
        nonlocal is_fav
        msg = ""
        color = ft.Colors.BLUE_GREY_800
        
        if is_fav:
            # Bỏ lưu nếu đang được yêu thích
            if bo_yeu_thich(user_id, dia_diem["id"]):
                is_fav = False
                btn_fav.icon = ft.Icons.BOOKMARK_OUTLINE
                btn_fav.text = "Lưu"
                msg = "🗑️ Đã bỏ lưu khỏi danh sách yêu thích."
        else:
            # Lưu nếu chưa yêu thích
            if them_vao_yeu_thich(user_id, dia_diem["id"]):
                is_fav = True
                btn_fav.icon = ft.Icons.BOOKMARK
                btn_fav.text = "Đã lưu"
                msg = "✅ Đã lưu vào danh sách yêu thích!"
                color = ft.Colors.AMBER_700

        # Hiển thị thông báo (Snack Bar) cho người dùng
        if msg:
            if hasattr(page, "snack_bar") and page.snack_bar:
                page.snack_bar.open = False
            try:
                page.open(ft.SnackBar(ft.Text(msg), bgcolor=color, duration=2000))
            except:
                page.snack_bar = ft.SnackBar(ft.Text(msg), bgcolor=color)
                page.snack_bar.open = True
        
        page.update()

    # ========================================================
    # 2. XÂY DỰNG CÁC NÚT CHỨC NĂNG
    # ========================================================
    # Menu 3 chấm (Sửa/Xóa/Báo cáo)
    menu_button = MoreMenu(
        page, 
        dia_diem['id'], 
        dia_diem['ten'], 
        dia_diem['nguoi_tao'],
        on_edit=handle_edit,
        on_delete=handle_delete
    )

    # Nút Like
    btn_like = ft.TextButton(
        f"Thích ({dia_diem.get('likes', 0)})",
        icon=ft.Icons.FAVORITE if is_liked else ft.Icons.FAVORITE_BORDER,
        icon_color=ft.Colors.RED if is_liked else ft.Colors.GREY_600,
        on_click=handle_like
    )

    # Nút Lưu (Bookmark)
    btn_fav = ft.TextButton(
        "Đã lưu" if is_fav else "Lưu",
        icon=ft.Icons.BOOKMARK if is_fav else ft.Icons.BOOKMARK_OUTLINE,
        icon_color=ft.Colors.AMBER_700 if is_fav else ft.Colors.GREY_600,
        on_click=handle_favorite
    )

    # ========================================================
    # 3. LẮP RÁP THẺ BÀI ĐĂNG (CARD)
    # ========================================================
    return ft.Card(
        elevation=1, 
        margin=ft.padding.only(bottom=20), 
        bgcolor=ft.Colors.WHITE,
        content=ft.Container(
            width=680, 
            padding=ft.padding.all(0),
            content=ft.Column(
                spacing=0,
                controls=[
                    # Phần Header: Tác giả và Menu 3 chấm
                    ft.ListTile(
                        leading=ft.CircleAvatar(
                            content=ft.Icon(ft.Icons.PERSON), 
                            bgcolor=ft.Colors.GREY_300, 
                            color=ft.Colors.GREY_800
                        ),
                        title=ft.Text(dia_diem["nguoi_tao"], weight="bold", size=15, no_wrap=True),
                        subtitle=ft.Text(f"{time_str} • 🌍", size=13, color=ft.Colors.GREY_600),
                        trailing=menu_button
                    ),
                    
                    # Phần Nội dung: Tên địa điểm và Địa chỉ
                    ft.Container(
                        padding=ft.padding.only(left=15, right=15, bottom=10),
                        content=ft.Column(
                            spacing=5,
                            controls=[
                                ft.Text(dia_diem["ten"], size=16, weight="w500"),
                                ft.Text(f"📍 {dia_diem['dia_chi']}", size=14, color=ft.Colors.BLUE_700),
                            ]
                        )
                    ),
                    
                    # Phần Ảnh: Hình ảnh địa điểm (Chiếm toàn bộ chiều rộng)
                    ft.Image(
                        src=dia_diem["anh"], 
                        fit="cover", 
                        width=680, 
                        height=450
                    ),
                    
                    ft.Divider(height=1, color=ft.Colors.GREY_300),
                    
                    # Phần Footer: Các nút tương tác (Like, Lưu, Chi tiết)
                    ft.Container(
                        padding=ft.padding.symmetric(horizontal=10, vertical=5),
                        content=ft.Row(
                            alignment=ft.MainAxisAlignment.SPACE_EVENLY,
                            controls=[
                                btn_like,
                                btn_fav,
                                ft.TextButton(
                                    "Chi tiết", 
                                    icon=ft.Icons.INFO_OUTLINE, 
                                    icon_color=ft.Colors.GREY_600,
                                    on_click=lambda e: go(f"/detail/{dia_diem['id']}")
                                ),
                            ]
                        )
                    )
                ]
            )
        )
    )
