import flet as ft
from database import (
    lay_thong_ke, lay_tat_ca_nguoi_dung, xoa_vinh_vien_tai_khoan,
    lay_danh_sach_dia_diem, xoa_dia_diem, lay_danh_sach_bao_cao, giai_quyet_bao_cao,
    gui_thong_bao, cap_nhat_quyen_han, khoi_phuc_dia_diem, khoi_phuc_tai_khoan,
    lay_danh_sach_khieu_nai, giai_quyet_khieu_nai, lay_danh_sach_cho_duyet, duyet_bai_viet,
    lay_xu_huong_thong_ke
)
from components.header import tao_header

class AdminView(ft.View):
    """
    View dành cho quản trị viên và kiểm duyệt viên.
    Cung cấp các công cụ quản lý thành viên, bài viết, báo cáo và khiếu nại.
    """
    def __init__(self, page: ft.Page):
        super().__init__(
            route="/admin",
            bgcolor=ft.Colors.GREY_100,
            padding=0
        )
        self.my_page = page
        
        # Lấy thông tin vai trò của người dùng hiện tại từ session
        current_user = self.my_page.session.store.get("user")
        self.user_role = current_user.get("role") if current_user else "customer"
        
        # Thiết lập tab mặc định dựa trên vai trò
        # Admin -> Thống kê, Moderator -> Bài viết
        self.current_tab = "thong_ke" if self.user_role == "admin" else "bai_viet"
        
        # Cấu hình phân trang
        self.page_size = 30
        self.current_page_thanh_vien = 1
        self.current_page_bai_viet = 1
        self.current_page_bao_cao = 1
        self.current_page_khieu_nai = 1
        self.current_page_duyet_bai = 1

        # Vùng hiển thị nội dung chính bên phải
        self.content_area = ft.Container(expand=True, padding=30)
        
        # Cột chứa các mục trình đơn bên trái (Sidebar)
        self.sidebar_content = ft.Column(spacing=5)
        
        # Khởi tạo giao diện
        self.init_ui()

    def init_ui(self):
        """Khởi tạo cấu trúc giao diện chính của trang Admin."""
        # Header dùng chung của ứng dụng
        header = tao_header(self.my_page)
        
        # Cập nhật danh sách mục trong Sidebar
        self.update_sidebar()

        # Lắp rắp các thành phần vào View
        self.controls = [
            header,
            ft.Row([
                # Sidebar bên trái
                ft.Container(
                    width=250,
                    bgcolor=ft.Colors.WHITE,
                    padding=15,
                    border=ft.border.only(right=ft.border.BorderSide(1, ft.Colors.GREY_200)),
                    content=self.sidebar_content
                ),
                # Nội dung thay đổi theo tab bên phải
                self.content_area
            ], expand=True, spacing=0)
        ]
        
        # Hiển thị nội dung của tab mặc định ngay khi vào trang
        self.switch_tab_logic(self.current_tab)

    def update_sidebar(self):
        """Cập nhật trạng thái hiển thị của các nút trên thanh Sidebar."""
        def create_item(label, icon, tab_id):
            """Tạo một mục trình đơn trên Sidebar."""
            active = self.current_tab == tab_id
            return ft.Container(
                content=ft.Row([
                    ft.Icon(icon, color=ft.Colors.ORANGE_700 if active else ft.Colors.BLUE_GREY_400),
                    ft.Text(label, color=ft.Colors.ORANGE_700 if active else ft.Colors.BLUE_GREY_700, 
                            weight="bold" if active else "normal", size=16)
                ], spacing=15),
                padding=ft.padding.symmetric(vertical=12, horizontal=15),
                border_radius=10,
                bgcolor=ft.Colors.ORANGE_50 if active else ft.Colors.TRANSPARENT,
                on_click=lambda _: self.handle_tab_click(tab_id),
            )

        # Danh sách các mục quản lý
        self.sidebar_content.controls = [
            ft.Text("HỆ THỐNG QUẢN TRỊ", size=12, weight="bold", color=ft.Colors.GREY_400, 
                    margin=ft.padding.only(bottom=10, left=10)),
            create_item("Thống kê", ft.Icons.ANALYTICS, "thong_ke"),
            create_item("Thành viên", ft.Icons.PEOPLE, "thanh_vien"),
            create_item("Bài viết", ft.Icons.ARTICLE, "bai_viet"),
            create_item("Duyệt bài", ft.Icons.FACT_CHECK, "duyet_bai"),
            create_item("Báo cáo", ft.Icons.REPORT_PROBLEM, "bao_cao"),
            create_item("Khiếu nại", ft.Icons.MARK_AS_UNREAD, "khieu_nai"),
        ]

    def handle_tab_click(self, tab_id):
        """Xử lý sự kiện khi người dùng nhấn vào một tab trên Sidebar."""
        self.switch_tab_logic(tab_id)
        self.update_sidebar()
        self.my_page.update()

    def switch_tab_logic(self, tab_id):
        """Logic chuyển đổi nội dung hiển thị dựa trên ID của tab được chọn."""
        self.current_tab = tab_id
        
        if tab_id == "thong_ke":
            self.content_area.content = self.view_thong_ke()
        elif tab_id == "thanh_vien":
            self.current_page_thanh_vien = 1 # Reset về trang 1 khi chuyển tab
            self.content_area.content = self.view_thanh_vien()
        elif tab_id == "bai_viet":
            self.current_page_bai_viet = 1
            self.content_area.content = self.view_bai_viet()
        elif tab_id == "bao_cao":
            self.current_page_bao_cao = 1
            self.content_area.content = self.view_bao_cao()
        elif tab_id == "khieu_nai":
            self.current_page_khieu_nai = 1
            self.content_area.content = self.view_khieu_nai()
        elif tab_id == "duyet_bai":
            self.current_page_duyet_bai = 1
            self.content_area.content = self.view_duyet_bai()

    def create_pagination_control(self, current_page, total_pages, on_prev, on_next):
        """Tạo thanh điều khiển phân trang dùng chung."""
        return ft.Container(
            content=ft.Row([
                # Nút về trang trước
                ft.ElevatedButton(
                    "Trang trước",
                    icon=ft.Icons.ARROW_BACK_IOS_NEW,
                    on_click=on_prev,
                    disabled=current_page <= 1,
                    style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=10))
                ),
                # Hiển thị số trang hiện tại
                ft.Container(
                    content=ft.Text(f"Trang {current_page} / {max(1, total_pages)}", weight="bold", size=16),
                    padding=ft.padding.symmetric(horizontal=20)
                ),
                # Nút sang trang sau
                ft.ElevatedButton(
                    "Trang sau",
                    icon=ft.Icons.ARROW_FORWARD_IOS,
                    on_click=on_next,
                    disabled=current_page >= total_pages,
                    style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=10))
                ),
            ], alignment=ft.MainAxisAlignment.CENTER, spacing=10),
            padding=ft.padding.only(top=20, bottom=10)
        )

    # ========================================================
    # 1. VIEW THỐNG KÊ
    # ========================================================
    def view_thong_ke(self):
        """Hiển thị các con số thống kê tổng quan của hệ thống và biểu đồ xu hướng."""
        stats = lay_thong_ke()
        
        def create_card(title, value, icon, color):
            """Tạo thẻ hiển thị một chỉ số thống kê."""
            return ft.Container(
                content=ft.Column([
                    ft.Icon(icon, size=40, color=color),
                    ft.Text(value, size=35, weight="bold"),
                    ft.Text(title, size=16, color=ft.Colors.GREY_600),
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=5),
                bgcolor=ft.Colors.WHITE, padding=25, border_radius=20, width=220,
                shadow=ft.BoxShadow(blur_radius=15, color=ft.Colors.BLACK12)
            )
            
        chart_container = ft.Column(spacing=15)
        period_row = ft.Row(spacing=10)
        
        def update_chart(period):
            for btn in period_row.controls:
                is_selected = btn.data == period
                btn.bgcolor = ft.Colors.ORANGE_700 if is_selected else ft.Colors.GREY_200
                btn.color = ft.Colors.WHITE if is_selected else ft.Colors.BLUE_GREY_700
            
            danh_sach = lay_xu_huong_thong_ke(period, limit=5)
            max_views = max([item.get("period_views", 0) for item in danh_sach] + [1])
            
            bars = []
            for idx, item in enumerate(danh_sach):
                views = item.get("period_views", 0)
                likes = item.get("likes", 0)
                pct = views / max_views
                bar_width = max(10, int(pct * 500))
                
                bars.append(
                    ft.Container(
                        content=ft.Column([
                            ft.Row([
                                ft.Row([
                                    ft.Container(
                                        content=ft.Text(f"{idx+1}", color=ft.Colors.WHITE, weight="bold", size=12),
                                        bgcolor=ft.Colors.ORANGE_700 if idx == 0 else (ft.Colors.ORANGE_400 if idx < 3 else ft.Colors.GREY_500),
                                        width=24,
                                        height=24,
                                        border_radius=12,
                                        alignment=ft.Alignment(0, 0)
                                    ),
                                    ft.Text(item['ten'], weight="bold", size=14, color=ft.Colors.BLUE_GREY_800),
                                ], spacing=10),
                                ft.Text(f"🔥 {views} xem mới  |  ❤️ {likes} thích  |  👁️ {item['total_views']} tổng xem", size=12, color=ft.Colors.GREY_600, weight="bold")
                            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                            ft.Row([
                                ft.Container(
                                    width=bar_width,
                                    height=16,
                                    bgcolor=ft.Colors.ORANGE_500 if idx == 0 else (ft.Colors.ORANGE_400 if idx < 3 else ft.Colors.GREY_400),
                                    border_radius=8,
                                    animate=ft.Animation(500, "decelerate")
                                ),
                                ft.Text(f"{views}", size=12, weight="bold", color=ft.Colors.GREY_700)
                            ], spacing=10)
                        ], spacing=5),
                        padding=15,
                        bgcolor=ft.Colors.GREY_50,
                        border_radius=12,
                        border=ft.border.all(1, ft.Colors.GREY_200)
                    )
                )
            
            chart_container.controls = bars
            self.my_page.update()
            
        periods = [
            ("Hôm nay", "ngay"),
            ("Tuần này", "tuan"),
            ("Tháng này", "thang"),
            ("Năm nay", "nam")
        ]
        
        period_row.controls = [
            ft.ElevatedButton(
                label,
                data=val,
                bgcolor=ft.Colors.ORANGE_700 if val == "ngay" else ft.Colors.GREY_200,
                color=ft.Colors.WHITE if val == "ngay" else ft.Colors.BLUE_GREY_700,
                on_click=lambda e, v=val: update_chart(v),
                style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8))
            ) for label, val in periods
        ]
        
        update_chart("ngay")
        
        return ft.Column([
            ft.Text("Tổng quan hệ thống", size=28, weight="bold"),
            ft.Divider(height=10, color=ft.Colors.TRANSPARENT),
            ft.Row([
                create_card("Thành viên", str(stats['total_users']), ft.Icons.PEOPLE, ft.Colors.BLUE),
                create_card("Địa điểm", str(stats['total_places']), ft.Icons.PLACE, ft.Colors.GREEN),
                create_card("Tổng lượt thích", str(stats['total_likes']), ft.Icons.FAVORITE, ft.Colors.RED),
                create_card("Báo cáo chờ", str(stats['pending_reports']), ft.Icons.WARNING, ft.Colors.ORANGE),
            ], spacing=25, wrap=True),
            ft.Divider(height=20, color=ft.Colors.TRANSPARENT),
            ft.Container(
                content=ft.Column([
                    ft.Row([
                        ft.Row([
                            ft.Icon(ft.Icons.TRENDING_UP, color=ft.Colors.ORANGE_700, size=28),
                            ft.Text("Xu hướng xem địa điểm", size=22, weight="bold", color=ft.Colors.BLUE_GREY_800),
                        ], spacing=10),
                        period_row
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    ft.Text("Biểu đồ so sánh số lượt xem mới trong khoảng thời gian được chọn", size=14, color=ft.Colors.GREY_600),
                    ft.Divider(height=15, color=ft.Colors.TRANSPARENT),
                    chart_container
                ], spacing=10),
                bgcolor=ft.Colors.WHITE,
                padding=25,
                border_radius=20,
                shadow=ft.BoxShadow(blur_radius=15, color=ft.Colors.BLACK12),
            )
        ], spacing=10, scroll=ft.ScrollMode.AUTO, expand=True)

    # ========================================================
    # 2. VIEW THÀNH VIÊN
    # ========================================================
    def view_thanh_vien(self, show_deleted=False):
        """Hiển thị danh sách và quản lý thông tin thành viên."""
        users = lay_tat_ca_nguoi_dung(include_deleted=show_deleted)
        if show_deleted:
            users = [u for u in users if u['status'] == 'deleted']
            
        title_text = "Quản lý thành viên" if not show_deleted else "Thành viên đã khóa"
        user_list_col = ft.Column(spacing=10, scroll=ft.ScrollMode.AUTO, expand=True)
        pagination_row = ft.Container()

        def populate_users(query=""):
            """Lọc và hiển thị danh sách người dùng theo trang."""
            # 1. Lọc theo từ khóa tìm kiếm
            filtered_users = [u for u in users if query.lower() in u['username'].lower()]
            
            # 2. Tính toán phân trang
            total_items = len(filtered_users)
            total_pages = (total_items + self.page_size - 1) // self.page_size if total_items > 0 else 1
            
            if self.current_page_thanh_vien > total_pages:
                self.current_page_thanh_vien = 1
                
            start_idx = (self.current_page_thanh_vien - 1) * self.page_size
            end_idx = start_idx + self.page_size
            page_items = filtered_users[start_idx:end_idx]

            user_list_col.controls.clear()
            for u in page_items:
                actions_row = ft.Row(tight=True)
                
                if u['status'] == 'active':
                    # Nút cấp quyền (Admin/Mod đều có quyền này theo yêu cầu mới)
                    can_grant = (self.user_role == "admin") or (self.user_role == "moderator")
                    if can_grant:
                        actions_row.controls.append(
                            ft.TextButton("Cấp quyền", icon=ft.Icons.SECURITY, 
                                         on_click=lambda _, n=u['username'], r=u['role']: self.grant_permission_click(n, r))
                        )
                    
                    # Nút khóa tài khoản
                    is_target_admin = u['role'] == "admin"
                    can_delete = (self.user_role == "admin") or (self.user_role == "moderator" and not is_target_admin)
                    if can_delete:
                        actions_row.controls.append(
                            ft.IconButton(ft.Icons.DELETE_OUTLINE, icon_color=ft.Colors.RED_400, 
                                          tooltip="Khóa tài khoản",
                                          on_click=lambda _, n=u['username']: self.delete_user_click(n))
                        )
                    elif self.user_role == "moderator" and is_target_admin:
                        actions_row.controls.append(
                            ft.Container(
                                content=ft.Text("ADMIN", size=11, color=ft.Colors.ORANGE_700, weight="bold"),
                                bgcolor=ft.Colors.ORANGE_50, padding=5, border_radius=5
                            )
                        )
                else:
                    # Nút khôi phục và xóa vĩnh viễn (chỉ Admin mới được xóa vĩnh viễn)
                    actions_row.controls = [
                        ft.IconButton(
                            ft.Icons.RESTORE, 
                            icon_color=ft.Colors.GREEN,
                            tooltip="Khôi phục tài khoản",
                            on_click=lambda _, n=u['username']: self.handle_restore_user(n)
                        ),
                        ft.IconButton(
                            ft.Icons.DELETE_FOREVER, 
                            icon_color=ft.Colors.RED_900,
                            tooltip="Xóa vĩnh viễn",
                            on_click=lambda _, n=u['username']: self.handle_permanent_delete_user(n)
                        ) if self.user_role == "admin" else ft.Container()
                    ]

                user_list_col.controls.append(ft.Container(
                    content=ft.Row([
                        ft.CircleAvatar(content=ft.Text(u['username'][0].upper()), bgcolor=ft.Colors.ORANGE_100, color=ft.Colors.ORANGE_700),
                        ft.Column([
                            ft.Text(u['username'], weight="bold", size=16),
                            ft.Text(f"Quyền: {u['role']} | Trạng thái: {u['status']}", size=13, color=ft.Colors.GREY_600)
                        ], expand=True),
                        actions_row
                    ], spacing=15),
                    padding=15, bgcolor=ft.Colors.WHITE, border_radius=12, shadow=ft.BoxShadow(blur_radius=5, color=ft.Colors.BLACK12)
                ))
            
            # Cập nhật thanh phân trang
            pagination_row.content = self.create_pagination_control(
                self.current_page_thanh_vien,
                total_pages,
                on_prev=lambda _: move_page(-1),
                on_next=lambda _: move_page(1)
            )

        def move_page(delta):
            """Chuyển sang trang khác."""
            self.current_page_thanh_vien += delta
            populate_users(search.value)
            self.my_page.update()

        # Thanh tìm kiếm thành viên
        search = ft.TextField(
            hint_text="Tìm kiếm người dùng...", 
            prefix_icon=ft.Icons.SEARCH, 
            width=400, 
            on_change=lambda e: (setattr(self, 'current_page_thanh_vien', 1), populate_users(e.control.value), self.my_page.update())
        )
        
        populate_users()
        return ft.Column([
            ft.Row([
                ft.Text(title_text, size=24, weight="bold"), 
                ft.Row([
                    ft.TextButton(
                        "Thành viên đã khóa" if not show_deleted else "Quay lại",
                        icon=ft.Icons.PERSON_OFF if not show_deleted else ft.Icons.ARROW_BACK,
                        on_click=lambda _: self.toggle_deleted_users(not show_deleted)
                    ),
                    search
                ], spacing=10)
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Divider(height=20),
            user_list_col,
            pagination_row
        ], expand=True)

    def toggle_deleted_users(self, show):
        """Chuyển đổi giữa danh sách thành viên hoạt động và thành viên bị khóa."""
        self.content_area.content = self.view_thanh_vien(show_deleted=show)
        self.my_page.update()

    def handle_restore_user(self, username):
        """Khôi phục một tài khoản đang bị khóa."""
        if khoi_phuc_tai_khoan(username):
            if hasattr(self.my_page, "snack_bar") and self.my_page.snack_bar:
                self.my_page.snack_bar.open = False
            try:
                self.my_page.open(ft.SnackBar(ft.Text(f"Đã khôi phục tài khoản: {username}")))
            except:
                self.my_page.snack_bar = ft.SnackBar(ft.Text(f"Đã khôi phục tài khoản: {username}"))
                self.my_page.snack_bar.open = True
            self.handle_tab_click("thanh_vien")

    def handle_permanent_delete_user(self, username):
        """Xử lý xóa vĩnh viễn tài khoản khỏi hệ thống."""
        def confirm_delete(e):
            res = xoa_vinh_vien_tai_khoan(username, permanent=True)
            msg = ""
            if res == True:
                msg = f"Đã xóa vĩnh viễn tài khoản: {username}"
                dlg.open = False
                self.toggle_deleted_users(True)
            else:
                msg = "Không thể xóa tài khoản Admin cuối cùng!"
            
            if hasattr(self.my_page, "snack_bar") and self.my_page.snack_bar:
                self.my_page.snack_bar.open = False
            try:
                self.my_page.open(ft.SnackBar(ft.Text(msg)))
            except:
                self.my_page.snack_bar = ft.SnackBar(ft.Text(msg))
                self.my_page.snack_bar.open = True
            self.my_page.update()

        dlg = ft.AlertDialog(
            title=ft.Text("Xác nhận xóa vĩnh viễn"),
            content=ft.Text(f"Tài khoản '{username}' và mọi dữ liệu liên quan sẽ bị xóa sạch. Bạn có chắc chắn?"),
            actions=[
                ft.TextButton("Hủy", on_click=lambda _: setattr(dlg, 'open', False) or self.my_page.update()),
                ft.ElevatedButton("Xóa vĩnh viễn", on_click=confirm_delete, bgcolor=ft.Colors.RED, color=ft.Colors.WHITE)
            ]
        )
        self.my_page.overlay.append(dlg)
        dlg.open = True
        self.my_page.update()

    def grant_permission_click(self, username, current_role):
        """Mở hộp thoại cấp quyền/thay đổi vai trò cho thành viên."""
        # Kiểm tra lại quyền Admin hiện tại trước khi thực hiện
        from database import lay_thong_tin_nguoi_dung
        current_session_user = self.my_page.session.store.get("user")
        if not current_session_user: return
            
        real_admin_info = lay_thong_tin_nguoi_dung(current_session_user["username"])
        if not real_admin_info or real_admin_info["role"] != "admin":
            # Từ chối nếu session không thực sự là admin
            if hasattr(self.my_page, "snack_bar") and self.my_page.snack_bar:
                self.my_page.snack_bar.open = False
            try:
                self.my_page.open(ft.SnackBar(ft.Text("⚠️ Thao tác bị từ chối: Bạn không có quyền này!")))
            except:
                self.my_page.snack_bar = ft.SnackBar(ft.Text("⚠️ Thao tác bị từ chối: Bạn không có quyền này!"))
                self.my_page.snack_bar.open = True
            return

        role_options = {
            "admin": "Quản trị viên (Toàn quyền)",
            "moderator": "Kiểm duyệt viên (Duyệt/Xóa bài)",
            "customer": "Khách hàng (Người dùng thường)"
        }
        
        safe_role = current_role.lower() if current_role and current_role.lower() in role_options else "customer"
        
        dropdown_role = ft.Dropdown(
            label="Chọn vai trò mới",
            value=safe_role,
            options=[ft.dropdown.Option(k, v) for k, v in role_options.items()],
            width=400,
            bgcolor=ft.Colors.WHITE,
        )

        grant_dialog = ft.AlertDialog(
            title=ft.Row([ft.Icon(ft.Icons.SECURITY), ft.Text("Cấp quyền thành viên")], spacing=10),
            content=ft.Column([
                ft.Text(f"Tài khoản: {username}", weight="bold", size=18),
                ft.Text(f"Vui lòng chọn vai trò mới cho người dùng này:"),
                ft.Divider(height=10, color=ft.Colors.TRANSPARENT),
                dropdown_role,
            ], tight=True, width=400),
            actions_alignment=ft.MainAxisAlignment.END,
        )

        def confirm(e):
            new_role = dropdown_role.value
            if cap_nhat_quyen_han(username, new_role):
                gui_thong_bao(username, f"Vai trò của bạn đã được Admin cập nhật thành: {role_options[new_role]}")
                
                # Cập nhật UI và session nếu tự hạ quyền mình
                if username == current_session_user["username"]:
                    current_session_user["role"] = new_role
                    self.my_page.session.store.set("user", current_session_user)
                    self.user_role = new_role
                    self.update_sidebar()
                    if new_role != "admin": self.handle_tab_click("bai_viet")
                else:
                    self.handle_tab_click("thanh_vien")
                
                msg = f"Đã cập nhật vai trò cho {username}."
            else:
                msg = "Lỗi khi cập nhật quyền hạn!"
            
            # Thông báo kết quả
            if hasattr(self.my_page, "snack_bar") and self.my_page.snack_bar:
                self.my_page.snack_bar.open = False
            try:
                self.my_page.open(ft.SnackBar(ft.Text(msg)))
            except:
                self.my_page.snack_bar = ft.SnackBar(ft.Text(msg))
                self.my_page.snack_bar.open = True
            
            grant_dialog.open = False
            self.my_page.update()

        grant_dialog.actions = [
            ft.TextButton("Hủy", on_click=lambda _: setattr(grant_dialog, 'open', False) or self.my_page.update()),
            ft.ElevatedButton("Xác nhận", on_click=confirm, bgcolor=ft.Colors.ORANGE_700, color=ft.Colors.WHITE),
        ]

        self.my_page.overlay.append(grant_dialog)
        grant_dialog.open = True
        self.my_page.update()

    def delete_user_click(self, username):
        """Khóa tài khoản thành viên với lý do cụ thể."""
        reason_options = ["Vi phạm tiêu chuẩn cộng đồng", "Spam nội dung", "Tài khoản giả", "Ngôn từ không phù hợp", "Khác..."]
        dropdown_reason = ft.Dropdown(label="Lý do khóa", options=[ft.dropdown.Option(opt) for opt in reason_options], value=reason_options[0], width=400)

        delete_user_dlg = ft.AlertDialog(
            title=ft.Row([ft.Icon(ft.Icons.PERSON_REMOVE, color=ft.Colors.RED), ft.Text("Khóa thành viên")], spacing=10),
            content=ft.Column([
                ft.Text(f"Bạn có chắc chắn muốn khóa tài khoản '{username}'?"),
                ft.Divider(height=10, color=ft.Colors.TRANSPARENT),
                dropdown_reason
            ], tight=True, width=450),
        )

        def confirm(e):
            if xoa_vinh_vien_tai_khoan(username, permanent=False) == True:
                gui_thong_bao(username, f"Tài khoản của bạn đã bị khóa. Lý do: {dropdown_reason.value}")
                delete_user_dlg.open = False
                self.handle_tab_click("thanh_vien")
                msg = f"Đã khóa tài khoản {username}"
            else:
                msg = "Không thể khóa Admin cuối cùng!"
                delete_user_dlg.open = False
            
            if hasattr(self.my_page, "snack_bar") and self.my_page.snack_bar:
                self.my_page.snack_bar.open = False
            try:
                self.my_page.open(ft.SnackBar(ft.Text(msg)))
            except:
                self.my_page.snack_bar = ft.SnackBar(ft.Text(msg))
                self.my_page.snack_bar.open = True
            self.my_page.update()

        delete_user_dlg.actions = [
            ft.TextButton("Hủy", on_click=lambda _: setattr(delete_user_dlg, 'open', False) or self.my_page.update()),
            ft.ElevatedButton("Khóa", on_click=confirm, bgcolor=ft.Colors.RED, color=ft.Colors.WHITE),
        ]

        self.my_page.overlay.append(delete_user_dlg)
        delete_user_dlg.open = True
        self.my_page.update()

    # ========================================================
    # 3. VIEW BÀI VIẾT
    # ========================================================
    def view_bai_viet(self, show_deleted=False):
        """Quản lý danh sách các địa điểm/bài viết đã được đăng."""
        all_places = lay_danh_sach_dia_diem(include_deleted=show_deleted)
        if show_deleted:
            all_places = [p for p in all_places if p['status'] == 'deleted']
            
        title_text = "Quản lý bài viết" if not show_deleted else "Bài viết đã ẩn"
        place_list_view = ft.ListView(expand=True, spacing=10)
        results_count_text = ft.Text(f"Tổng số: {len(all_places)} bài viết", size=14, color=ft.Colors.GREY_600)
        pagination_row = ft.Container()

        search_field = ft.TextField(hint_text="Tìm theo tên bài viết...", prefix_icon=ft.Icons.SEARCH, expand=True, bgcolor=ft.Colors.WHITE)
        filter_dropdown = ft.Dropdown(label="Lọc theo loại", options=[ft.dropdown.Option("Tất cả"), ft.dropdown.Option("Đi Ăn")], value="Tất cả", width=200, bgcolor=ft.Colors.WHITE)

        def run_filter(e=None):
            """Lọc và phân trang bài viết."""
            query = search_field.value.lower().strip() if search_field.value else ""
            category = filter_dropdown.value.lower().strip() if filter_dropdown.value else "tất cả"
            
            filtered_places = [p for p in all_places if (query in p['ten'].lower()) and (category == "tất cả" or category == p['loai'].lower())]
            
            total_items = len(filtered_places)
            total_pages = (total_items + self.page_size - 1) // self.page_size if total_items > 0 else 1
            if self.current_page_bai_viet > total_pages: self.current_page_bai_viet = 1
                
            start_idx = (self.current_page_bai_viet - 1) * self.page_size
            page_items = filtered_places[start_idx : start_idx + self.page_size]

            place_list_view.controls.clear()
            for p in page_items:
                if p['status'] == 'active':
                    action_btn = ft.IconButton(ft.Icons.DELETE_OUTLINE, icon_color=ft.Colors.RED_400, tooltip="Ẩn bài", on_click=lambda _, pid=p['id'], n=p['ten'], u=p['nguoi_tao']: self.delete_place_click(pid, n, u))
                else:
                    action_btn = ft.Row([
                        ft.IconButton(ft.Icons.RESTORE, icon_color=ft.Colors.GREEN, on_click=lambda _, pid=p['id']: self.handle_restore_place(pid)),
                        ft.IconButton(ft.Icons.DELETE_FOREVER, icon_color=ft.Colors.RED_900, on_click=lambda _, pid=p['id']: self.handle_permanent_delete_place(pid)) if self.user_role == "admin" else ft.Container()
                    ], tight=True)

                place_list_view.controls.append(ft.Container(
                    content=ft.Row([
                        ft.Image(src=p['anh'], width=80, height=80, fit="cover", border_radius=8),
                        ft.Column([
                            ft.Text(p['ten'], weight="bold", size=16),
                            ft.Text(f"Loại: {p['loai']} | Người đăng: {p['nguoi_tao']}", size=12, color=ft.Colors.GREY_600),
                        ], expand=True, spacing=2),
                        action_btn
                    ], spacing=15),
                    padding=12, bgcolor=ft.Colors.WHITE, border_radius=12, shadow=ft.BoxShadow(blur_radius=5, color=ft.Colors.BLACK12)
                ))
            
            results_count_text.value = f"Tìm thấy {total_items} bài viết"
            pagination_row.content = self.create_pagination_control(self.current_page_bai_viet, total_pages, on_prev=lambda _: move_page(-1), on_next=lambda _: move_page(1))
            self.my_page.update()

        def move_page(delta):
            self.current_page_bai_viet += delta
            run_filter()

        search_field.on_change = lambda e: run_filter()
        filter_dropdown.on_change = lambda e: run_filter()
        run_filter()

        return ft.Column([
            ft.Row([ft.Text(title_text, size=28, weight="bold"), ft.TextButton("Đã ẩn" if not show_deleted else "Quay lại", icon=ft.Icons.AUTO_DELETE, on_click=lambda _: self.toggle_deleted_places(not show_deleted))], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Row([search_field, filter_dropdown, ft.ElevatedButton("Lọc", icon=ft.Icons.FILTER_ALT, on_click=lambda _: run_filter())], spacing=15),
            ft.Divider(height=10),
            place_list_view,
            pagination_row
        ], expand=True)

    def toggle_deleted_places(self, show):
        self.content_area.content = self.view_bai_viet(show_deleted=show)
        self.my_page.update()

    def handle_restore_place(self, pid):
        """Khôi phục một bài viết đã bị ẩn."""
        if khoi_phuc_dia_diem(pid):
            self.handle_tab_click("bai_viet")

    def handle_permanent_delete_place(self, pid):
        """Xóa vĩnh viễn bài viết khỏi CSDL (Chỉ Admin)."""
        def confirm_delete(e):
            if xoa_dia_diem(pid, permanent=True):
                dlg.open = False
                self.toggle_deleted_places(True)

        dlg = ft.AlertDialog(
            title=ft.Text("Xác nhận xóa vĩnh viễn"),
            content=ft.Text("Hành động này không thể hoàn tác. Tiếp tục?"),
            actions=[
                ft.TextButton("Hủy", on_click=lambda _: setattr(dlg, 'open', False) or self.my_page.update()),
                ft.ElevatedButton("Xóa", on_click=confirm_delete, bgcolor=ft.Colors.RED, color=ft.Colors.WHITE)
            ]
        )
        self.my_page.overlay.append(dlg)
        dlg.open = True
        self.my_page.update()

    def delete_place_click(self, pid, name, creator):
        """Ẩn bài viết với lý do cụ thể và thông báo cho người đăng."""
        reason_options = ["Hình ảnh không phù hợp", "Nội dung sai sự thật", "Spam", "Khác..."]
        dropdown_reason = ft.Dropdown(label="Lý do xóa", options=[ft.dropdown.Option(opt) for opt in reason_options], value=reason_options[0], width=400)

        delete_dialog = ft.AlertDialog(
            title=ft.Text("Xác nhận xóa bài viết"),
            content=ft.Column([ft.Text(f"Xóa bài '{name}'?"), dropdown_reason], tight=True, width=450),
        )

        def confirm(e):
            if xoa_dia_diem(pid):
                gui_thong_bao(creator, f"Bài viết '{name}' đã bị ẩn bởi Admin. Lý do: {dropdown_reason.value}")
                delete_dialog.open = False
                self.handle_tab_click("bai_viet")
            self.my_page.update()

        delete_dialog.actions = [
            ft.TextButton("Hủy", on_click=lambda _: setattr(delete_dialog, 'open', False) or self.my_page.update()),
            ft.ElevatedButton("Xóa bài", on_click=confirm, bgcolor=ft.Colors.RED, color=ft.Colors.WHITE),
        ]
        self.my_page.overlay.append(delete_dialog)
        delete_dialog.open = True
        self.my_page.update()

    # ========================================================
    # 4. VIEW BÁO CÁO
    # ========================================================
    def view_bao_cao(self):
        """Xem danh sách các báo cáo từ người dùng về các bài viết."""
        reports = lay_danh_sach_bao_cao()
        if not reports: return ft.Container(content=ft.Text("Chưa có báo cáo nào."), padding=100, alignment=ft.Alignment(0, 0))
        
        report_list_col = ft.Column(spacing=15, scroll=ft.ScrollMode.AUTO, expand=True)
        total_items = len(reports)
        total_pages = (total_items + self.page_size - 1) // self.page_size if total_items > 0 else 1
        start_idx = (self.current_page_bao_cao - 1) * self.page_size
        page_items = reports[start_idx : start_idx + self.page_size]

        for r in page_items:
            is_pending = r['status'] == 'pending'
            report_list_col.controls.append(ft.Container(
                content=ft.Column([
                    ft.Row([ft.Text(f"Báo cáo #{r['id']}", weight="bold"), ft.Container(content=ft.Text("CHỜ XỬ LÝ" if is_pending else "ĐÃ XỬ LÝ", size=10, color=ft.Colors.WHITE), bgcolor=ft.Colors.ORANGE_600 if is_pending else ft.Colors.GREEN, padding=5, border_radius=5)], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    ft.Text(f"Lý do: {r['reason']}"),
                    ft.Text(f"Địa điểm: {r['place_name']}", size=13, italic=True),
                    ft.Row([ft.Text(f"Từ: {r['reporter_id']}", size=12), ft.ElevatedButton("Đã xử lý", icon=ft.Icons.CHECK, bgcolor=ft.Colors.GREEN, color=ft.Colors.WHITE, on_click=lambda _, rid=r['id']: self.handle_solve_report(rid), visible=is_pending)], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
                ]),
                padding=20, bgcolor=ft.Colors.WHITE, border_radius=15, shadow=ft.BoxShadow(blur_radius=5, color=ft.Colors.BLACK12)
            ))

        pagination_row = self.create_pagination_control(self.current_page_bao_cao, total_pages, on_prev=lambda _: (setattr(self, 'current_page_bao_cao', self.current_page_bao_cao-1), self.handle_tab_click("bao_cao")), on_next=lambda _: (setattr(self, 'current_page_bao_cao', self.current_page_bao_cao+1), self.handle_tab_click("bao_cao")))
        return ft.Column([ft.Text("Báo cáo người dùng", size=24, weight="bold"), report_list_col, pagination_row], expand=True)

    def handle_solve_report(self, rid):
        """Đánh dấu một báo cáo đã được xem xét và xử lý."""
        if giai_quyet_bao_cao(rid): self.handle_tab_click("bao_cao")

    # ========================================================
    # 5. VIEW KHIẾU NẠI
    # ========================================================
    def view_khieu_nai(self):
        """Xem danh sách các yêu cầu khôi phục tài khoản từ người dùng bị khóa."""
        appeals = lay_danh_sach_khieu_nai()
        if not appeals: return ft.Container(content=ft.Text("Chưa có khiếu nại nào."), padding=100, alignment=ft.Alignment(0, 0))
        
        appeal_list_col = ft.Column(spacing=15, scroll=ft.ScrollMode.AUTO, expand=True)
        for a in appeals:
            appeal_list_col.controls.append(ft.Container(
                content=ft.Column([
                    ft.Row([ft.Text(f"Khiếu nại #{a['id']}", weight="bold"), ft.Container(content=ft.Text("CHỜ XỬ LÝ", size=10, color=ft.Colors.WHITE), bgcolor=ft.Colors.ORANGE_600, padding=5, border_radius=5)], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    ft.Text(f"Người dùng: {a['username']}", weight="bold"),
                    ft.Text(f"Nội dung: {a['content']}"),
                    ft.Row([ft.Text(f"Ngày: {a['created_at']}", size=12), ft.Row([ft.ElevatedButton("Khôi phục", icon=ft.Icons.RESTORE, bgcolor=ft.Colors.GREEN, color=ft.Colors.WHITE, on_click=lambda _, u=a['username'], aid=a['id']: self.handle_restore_from_appeal(u, aid)), ft.ElevatedButton("Từ chối", icon=ft.Icons.CLOSE, bgcolor=ft.Colors.RED, color=ft.Colors.WHITE, on_click=lambda _, aid=a['id']: self.handle_reject_appeal(aid))], spacing=10)], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
                ]),
                padding=20, bgcolor=ft.Colors.WHITE, border_radius=15, shadow=ft.BoxShadow(blur_radius=5, color=ft.Colors.BLACK12)
            ))
        return ft.Column([ft.Text("Quản lý khiếu nại", size=24, weight="bold"), appeal_list_col], expand=True)

    def handle_restore_from_appeal(self, username, appeal_id):
        """Chấp nhận khiếu nại và khôi phục tài khoản cho người dùng."""
        if khoi_phuc_tai_khoan(username):
            giai_quyet_khieu_nai(appeal_id)
            gui_thong_bao(username, "Tài khoản của bạn đã được khôi phục sau khiếu nại.")
            self.handle_tab_click("khieu_nai")

    def handle_reject_appeal(self, appeal_id):
        """Từ chối yêu cầu khôi phục tài khoản."""
        if giai_quyet_khieu_nai(appeal_id): self.handle_tab_click("khieu_nai")

    # ========================================================
    # 6. VIEW DUYỆT BÀI
    # ========================================================
    def view_duyet_bai(self):
        """Phê duyệt hoặc từ chối các bài viết mới được đăng."""
        pending_places = lay_danh_sach_cho_duyet()
        if not pending_places: return ft.Container(content=ft.Column([ft.Icon(ft.Icons.CHECK_CIRCLE_OUTLINE, size=80, color=ft.Colors.GREY_300), ft.Text("Hiện không có bài viết chờ duyệt.", size=18, color=ft.Colors.GREY_500)], horizontal_alignment=ft.CrossAxisAlignment.CENTER), padding=100, alignment=ft.Alignment(0, 0))
        
        duyet_list_col = ft.Column(spacing=15, scroll=ft.ScrollMode.AUTO, expand=True)
        for p in pending_places:
            duyet_list_col.controls.append(ft.Container(
                content=ft.Column([
                    ft.Row([
                        ft.Row([ft.Image(src=p['anh'], width=100, height=70, fit="cover", border_radius=8), ft.Column([ft.Text(p['ten'], weight="bold", size=18), ft.Text(f"Loại: {p['loai']} | Người đăng: {p['nguoi_tao']}", size=13)], spacing=2)], spacing=15),
                        ft.Row([ft.ElevatedButton("Duyệt", icon=ft.Icons.CHECK, bgcolor=ft.Colors.GREEN_700, color=ft.Colors.WHITE, on_click=lambda _, pid=p['id'], n=p['ten'], u=p['nguoi_tao']: self.handle_approve_place(pid, n, u)), ft.ElevatedButton("Từ chối", icon=ft.Icons.CLOSE, bgcolor=ft.Colors.RED_700, color=ft.Colors.WHITE, on_click=lambda _, pid=p['id'], n=p['ten'], u=p['nguoi_tao']: self.handle_reject_place(pid, n, u))], spacing=10)
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    ft.Text(f"📍 Địa chỉ: {p['dia_chi']}", size=13, italic=True),
                    ft.Text(p['mota'], size=14, color=ft.Colors.GREY_800, max_lines=2),
                ]),
                padding=20, bgcolor=ft.Colors.WHITE, border_radius=15, shadow=ft.BoxShadow(blur_radius=5, color=ft.Colors.BLACK12)
            ))
        return ft.Column([ft.Text("Duyệt bài viết mới", size=24, weight="bold"), duyet_list_col], expand=True)

    def handle_approve_place(self, pid, name, creator):
        """Phê duyệt và công khai bài viết."""
        if duyet_bai_viet(pid, 'active'):
            gui_thong_bao(creator, f"Bài viết '{name}' của bạn đã được phê duyệt!")
            self.handle_tab_click("duyet_bai")

    def handle_reject_place(self, pid, name, creator):
        """Từ chối phê duyệt bài viết."""
        def confirm_reject(e):
            if duyet_bai_viet(pid, 'deleted'):
                gui_thong_bao(creator, f"Bài viết '{name}' không được phê duyệt. Lý do: {dropdown_reason.value}")
                dlg.open = False
                self.handle_tab_click("duyet_bai")

        reason_options = ["Hình ảnh không rõ", "Nội dung vi phạm", "Thông tin sai", "Khác..."]
        dropdown_reason = ft.Dropdown(label="Lý do từ chối", options=[ft.dropdown.Option(o) for o in reason_options], value=reason_options[0], width=400)
        
        dlg = ft.AlertDialog(
            title=ft.Text("Từ chối bài viết"),
            content=ft.Column([ft.Text(f"Lý do từ chối bài '{name}':"), dropdown_reason], tight=True),
            actions=[
                ft.TextButton("Hủy", on_click=lambda _: setattr(dlg, 'open', False) or self.my_page.update()),
                ft.ElevatedButton("Xác nhận", on_click=confirm_reject, bgcolor=ft.Colors.RED, color=ft.Colors.WHITE)
            ]
        )
        self.my_page.overlay.append(dlg)
        dlg.open = True
        self.my_page.update()
