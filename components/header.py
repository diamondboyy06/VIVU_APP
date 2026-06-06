import flet as ft
import os
import sys
import threading
from database import dem_thong_bao_chua_doc, xoa_vinh_vien_tai_khoan, cap_nhat_mat_khau, kiem_tra_dang_nhap

def tao_header(page: ft.Page):
    """
    Tạo thanh Header (Navigation Bar) dùng chung cho toàn bộ ứng dụng.
    Bao gồm: Menu điều hướng, thanh tìm kiếm, thông báo và cài đặt người dùng.
    """
    class DummyEvent:
        """Lớp giả lập sự kiện để kích hoạt chuyển đổi route."""
        def __init__(self, page):
            self.page = page

    def go(route):
        """Hàm điều hướng nội bộ và cập nhật giao diện."""
        page.route = route
        page.on_route_change(DummyEvent(page))

    # Xác định đường dẫn hiện tại để làm nổi bật nút menu tương ứng
    current_route = page.route
    
    def get_nav_button(label, icon, route, is_fav=False):
        """Tạo một nút điều hướng trên thanh menu."""
        is_active = current_route == route or (route != "/" and current_route.startswith(route))
        if route == "/" and current_route != "/": 
            is_active = False
            
        active_color = ft.Colors.ORANGE_700 if not is_fav else ft.Colors.RED_700
        default_color = ft.Colors.BLACK87 if not is_fav else ft.Colors.RED_400

        return ft.TextButton(
            content=ft.Row(
                [
                    ft.Icon(icon, color=active_color if is_active else default_color, size=24),
                    ft.Text(label, color=active_color if is_active else default_color, size=16, weight="bold" if is_active else "normal"),
                ],
                tight=True,
                spacing=8,
            ),
            on_click=lambda e: go(route),
            style=ft.ButtonStyle(
                padding=ft.padding.all(15),
                shape=ft.RoundedRectangleBorder(radius=10),
                overlay_color=ft.Colors.BLACK12 if not is_active else ft.Colors.ORANGE_50
            )
        )

    # --- HÀM THOÁT ỨNG DỤNG AN TOÀN ---
    def exit_app():
        """Đóng cửa sổ ứng dụng trên Desktop."""
        print("[DEBUG] Đang gửi yêu cầu đóng cửa sổ...")
        page.window.close()

    # --- HÀM HIỆN DIALOG XÁC NHẬN ---
    def hien_xac_nhan(tieu_de, noi_dung, hanh_dong_dong_y, is_exit=False):
        """Hiển thị hộp thoại xác nhận trước khi thực hiện các hành động quan trọng."""
        def close_dlg(e):
            dlg_modal.open = False
            page.update()

        def confirm_dlg(e):
            if is_exit:
                dlg_modal.open = False
                page.update()
                
                # Tạo luồng riêng để thoát sau khi UI đã phản hồi
                def delayed_exit():
                    import time
                    time.sleep(0.1)
                    import os
                    os._exit(0)
                
                threading.Thread(target=delayed_exit, daemon=True).start()
                return
            else:
                dlg_modal.open = False
                page.update()
                hanh_dong_dong_y()

        dlg_modal = ft.AlertDialog(
            modal=True,
            title=ft.Text(tieu_de),
            content=ft.Text(noi_dung),
            actions=[
                ft.TextButton("Đồng ý", on_click=confirm_dlg),
                ft.TextButton("Hủy", on_click=close_dlg),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        page.overlay.append(dlg_modal)
        dlg_modal.open = True
        page.update()

    # --- CÁC HÀM XỬ LÝ TRONG SETTINGS ---
    def logout():
        """Đăng xuất tài khoản và xóa phiên làm việc."""
        page.session.store.remove("user")
        
        # Xóa file session lưu cục bộ
        if os.path.exists("session.json"):
            os.remove("session.json")
            
        page.route = "/login"
        page.on_route_change(DummyEvent(page))

    def delete_account_dialog():
        """Quy trình xác minh và xóa tài khoản vĩnh viễn."""
        password_field = ft.TextField(
            label="Nhập mật khẩu để xác nhận xóa",
            password=True,
            can_reveal_password=True,
            autofocus=True,
        )
        error_text = ft.Text(color=ft.Colors.RED_400, size=12)

        def show_final_confirmation(username):
            """Bước xác nhận cuối cùng cực kỳ quan trọng."""
            def real_delete(e):
                res = xoa_vinh_vien_tai_khoan(username, permanent=True)
                if res == True:
                    final_dlg.open = False
                    page.update()
                    logout()
                elif res == "last_admin":
                    final_dlg.open = False
                    page.open(ft.SnackBar(ft.Text("⚠️ Lỗi: Không thể xóa tài khoản Admin cuối cùng!")))
                    page.update()
                else:
                    final_dlg.open = False
                    page.open(ft.SnackBar(ft.Text("❌ Lỗi hệ thống khi xóa tài khoản!")))
                    page.update()

            final_dlg = ft.AlertDialog(
                modal=True,
                title=ft.Row([ft.Icon(ft.Icons.REPORT_GMAILERRORRED, color=ft.Colors.RED_900), ft.Text("XÁC NHẬN CUỐI CÙNG")], spacing=10),
                content=ft.Text("Hệ thống sẽ xóa sạch mọi dữ liệu và không thể khôi phục. Bạn có CHẮC CHẮN?"),
                actions=[
                    ft.TextButton("Hủy", on_click=lambda _: setattr(final_dlg, 'open', False) or page.update()),
                    ft.ElevatedButton("XÓA NGAY", on_click=real_delete, bgcolor=ft.Colors.RED_900, color=ft.Colors.WHITE),
                ],
                actions_alignment=ft.MainAxisAlignment.END,
            )
            page.overlay.append(final_dlg)
            final_dlg.open = True
            page.update()

        def confirm_password(e):
            """Xác thực mật khẩu trước khi cho phép xóa."""
            input_pwd = password_field.value
            if not input_pwd:
                error_text.value = "Vui lòng nhập mật khẩu!"
                page.update()
                return

            user = page.session.store.get("user")
            if not user: return

            from database import lay_thong_tin_nguoi_dung
            db_user = lay_thong_tin_nguoi_dung(user["username"])
            
            if db_user and db_user["password"] == input_pwd:
                dlg.open = False
                page.update()
                show_final_confirmation(user["username"])
            else:
                error_text.value = "Mật khẩu không chính xác!"
                page.update()

        dlg = ft.AlertDialog(
            title=ft.Row([ft.Icon(ft.Icons.LOCK_OUTLINE, color=ft.Colors.ORANGE), ft.Text("XÁC MINH DANH TÍNH")], spacing=10),
            content=ft.Column([
                ft.Text("Vui lòng nhập mật khẩu của bạn để tiếp tục quy trình xóa tài khoản."),
                ft.Divider(height=10, color=ft.Colors.TRANSPARENT),
                password_field,
                error_text
            ], tight=True, width=450),
            actions=[
                ft.TextButton("Hủy", on_click=lambda _: setattr(dlg, 'open', False) or page.update()),
                ft.ElevatedButton("Tiếp tục", on_click=confirm_password, bgcolor=ft.Colors.ORANGE_600, color=ft.Colors.WHITE),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )

        page.overlay.append(dlg)
        dlg.open = True
        page.update()

    def change_language(e=None):
        """Mở hộp thoại chuyển đổi ngôn ngữ (Chưa phát triển)."""
        dlg = ft.AlertDialog(
            title=ft.Text("Thông báo"),
            content=ft.Text("Hiện tại tính năng đa ngôn ngữ chưa sẵn sàng."),
            actions=[ft.TextButton("Đóng", on_click=lambda _: setattr(dlg, 'open', False) or page.update())],
        )
        page.overlay.append(dlg)
        dlg.open = True
        page.update()

    def change_password_dialog():
        """Mở hộp thoại đổi mật khẩu mới."""
        old_password_field = ft.TextField(label="Mật khẩu cũ", password=True, can_reveal_password=True)
        new_password_field = ft.TextField(label="Mật khẩu mới", password=True, can_reveal_password=True)
        confirm_password_field = ft.TextField(label="Xác nhận mật khẩu mới", password=True, can_reveal_password=True)
        error_text = ft.Text(color=ft.Colors.RED_400, size=12)

        def save_password(e):
            """Xác thực và lưu mật khẩu mới vào CSDL."""
            old_pwd = old_password_field.value
            new_pwd = new_password_field.value
            conf_pwd = confirm_password_field.value
            
            if not old_pwd or not new_pwd or not conf_pwd:
                error_text.value = "Vui lòng nhập đầy đủ các trường!"
                page.update()
                return

            user = page.session.store.get("user")
            
            # Kiểm tra mật khẩu cũ
            if not kiem_tra_dang_nhap(user["username"], old_pwd):
                error_text.value = "Mật khẩu cũ không chính xác!"
                page.update()
                return

            # Kiểm tra khớp mật khẩu mới
            if new_pwd != conf_pwd:
                error_text.value = "Xác nhận mật khẩu không khớp!"
                page.update()
                return
                
            if cap_nhat_mat_khau(user["username"], new_pwd):
                pwd_dlg.open = False
                page.open(ft.SnackBar(ft.Text("✅ Đã đổi mật khẩu thành công!"), bgcolor=ft.Colors.GREEN_700))
                page.update()
            
        pwd_dlg = ft.AlertDialog(
            title=ft.Text("Đổi mật khẩu"),
            content=ft.Column(
                [old_password_field, new_password_field, confirm_password_field, error_text],
                tight=True, spacing=10,
            ),
            actions=[
                ft.TextButton("Lưu", on_click=save_password),
                ft.TextButton("Hủy", on_click=lambda _: setattr(pwd_dlg, 'open', False) or page.update()),
            ]
        )
        page.overlay.append(pwd_dlg)
        pwd_dlg.open = True
        page.update()

    # --- THÔNG TIN NGƯỜI DÙNG HIỆN TẠI ---
    current_user = page.session.store.get("user") or {"username": "Guest", "role": "guest"}
    user_id = current_user["username"]
    user_role = current_user.get("role")
    unread_count = dem_thong_bao_chua_doc(user_id)
    
    # Nút quản lý (Chỉ hiện cho Admin/Moderator)
    is_privileged = user_role in ["admin", "moderator"]
    admin_btn = get_nav_button("Quản lý", ft.Icons.ADMIN_PANEL_SETTINGS, "/admin") if is_privileged else ft.Container()

    # Nhóm các nút điều hướng chính
    nhom_menu_chinh = ft.Row(
        spacing=5,
        controls=[
            get_nav_button("Trang chủ", ft.Icons.HOME, "/"),
            get_nav_button("Gợi ý", ft.Icons.TIPS_AND_UPDATES, "/recommend"),
            get_nav_button("Đi ăn", ft.Icons.RESTAURANT_MENU, "/category/Đi Ăn"),
            get_nav_button("Đi chơi", ft.Icons.ATTRACTIONS, "/category/Đi Chơi"),
            get_nav_button("Địa điểm đã lưu", ft.Icons.FAVORITE, "/favorites", is_fav=True),
            admin_btn
        ]
    )

    def xu_ly_tim_kiem(e):
        """Xử lý hành động tìm kiếm địa điểm."""
        tu_khoa = e.control.value.strip() if hasattr(e.control, 'value') else thanh_tim_kiem.value.strip()
        if tu_khoa:
            go(f"/search/{tu_khoa}")
        else:
            go("/")

    # Ô nhập liệu tìm kiếm
    thanh_tim_kiem = ft.TextField(
        hint_text="Tìm kiếm địa điểm...", width=400, height=45, text_size=15,
        border_radius=25, bgcolor=ft.Colors.GREY_200, border_color=ft.Colors.TRANSPARENT,
        content_padding=ft.padding.only(left=20, right=20),
        on_submit=xu_ly_tim_kiem,
        suffix=ft.IconButton(icon=ft.Icons.SEARCH, on_click=xu_ly_tim_kiem)
    )

    # Nhóm các nút chức năng (Thông báo, Profile, Settings)
    nhom_cong_cu_va_logo = ft.Row(
        spacing=15,
        controls=[
            # Biểu tượng thông báo với badge số lượng chưa đọc
            ft.Stack([
                ft.IconButton(icon=ft.Icons.NOTIFICATIONS_OUTLINED, on_click=lambda e: go("/notifications")),
                ft.Container(
                    content=ft.Text(str(unread_count), size=10, color=ft.Colors.WHITE, weight="bold"),
                    bgcolor=ft.Colors.RED, padding=3, border_radius=10, right=5, top=5,
                    visible=unread_count > 0
                )
            ]),
            
            ft.IconButton(icon=ft.Icons.ACCOUNT_CIRCLE, tooltip="Trang cá nhân", on_click=lambda e: go("/profile")),
            
            # Nút Settings chứa menu thả xuống (Popup Menu)
            ft.PopupMenuButton(
                icon=ft.Icons.SETTINGS,
                items=[
                    ft.PopupMenuItem(
                        content=ft.Row([ft.Icon(ft.Icons.PASSWORD), ft.Text("Đổi mật khẩu")]),
                        on_click=lambda _: hien_xac_nhan("Xác nhận", "Bạn có chắc muốn đổi mật khẩu?", change_password_dialog)
                    ),
                    ft.PopupMenuItem(
                        content=ft.Row([ft.Icon(ft.Icons.LANGUAGE), ft.Text("English")]),
                        on_click=change_language
                    ),
                    ft.PopupMenuItem(
                        content=ft.Row([ft.Icon(ft.Icons.LOGOUT), ft.Text("Đăng xuất")]),
                        on_click=lambda _: hien_xac_nhan("Đăng xuất", "Bạn có muốn thoát phiên làm việc?", logout)
                    ),
                    ft.PopupMenuItem(
                        content=ft.Row([ft.Icon(ft.Icons.DELETE_FOREVER), ft.Text("Xóa tài khoản")]),
                        on_click=lambda _: delete_account_dialog()
                    ),
                    ft.Divider(),
                    ft.PopupMenuItem(
                        content=ft.Row([ft.Icon(ft.Icons.EXIT_TO_APP), ft.Text("Rời ứng dụng")]),
                        on_click=lambda _: hien_xac_nhan("Thoát", "Bạn có muốn đóng ứng dụng?", exit_app, is_exit=True)
                    ),
                ]
            ),
            
            # Logo thương hiệu
            ft.Container(
                content=ft.Text("VIVU", weight="bold", size=22, color=ft.Colors.WHITE, italic=True),
                bgcolor=ft.Colors.ORANGE_600, padding=ft.padding.symmetric(horizontal=15, vertical=5), border_radius=8
            )
        ]
    )

    # Trả về Container Header hoàn chỉnh
    return ft.Container(
        height=70, padding=ft.padding.symmetric(horizontal=30),
        bgcolor=ft.Colors.WHITE, shadow=ft.BoxShadow(blur_radius=5, color=ft.Colors.BLACK12),
        content=ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[ft.Row([nhom_menu_chinh, thanh_tim_kiem], spacing=30), nhom_cong_cu_va_logo]
        )
    )
