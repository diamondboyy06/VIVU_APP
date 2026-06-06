import flet as ft
from database import kiem_tra_dang_nhap, gui_khieu_nai
import time

# Lớp LoginView: Giao diện đăng nhập của ứng dụng ViVu
class LoginView(ft.View):
    # Hàm khởi tạo: Thiết lập bố cục và các thành phần giao diện
    def __init__(self, page: ft.Page):
        super().__init__(
            route="/login",
            padding=0,
        )
        self.my_page = page
        
        # --- PHẦN BÊN TRÁI: LOGO & SLOGAN ---
        left_side = ft.Column(
            [
                # Tên ứng dụng lớn, in đậm và in nghiêng
                ft.Text("VIVU", weight="bold", size=70, color=ft.Colors.ORANGE_600, italic=True),
                # Slogan thu hút người dùng
                ft.Text(
                    "chẳng biết đi đâu,\ntải app vivu", 
                    size=24, 
                    weight=ft.FontWeight.W_400,
                    color=ft.Colors.BLUE_GREY_800
                ),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=0,
        )

        # --- PHẦN BÊN PHẢI: FORM ĐĂNG NHẬP ---
        # Trường nhập tên đăng nhập (Email/SĐT)
        self.username_field = ft.TextField(
            label="Email hoặc số điện thoại",
            width=350,
            height=50,
            border_radius=10,
            bgcolor=ft.Colors.WHITE,
            focused_border_color=ft.Colors.ORANGE_600,
            on_submit=self.login_click
        )
        
        # Trường nhập mật khẩu (có chức năng ẩn/hiện)
        self.password_field = ft.TextField(
            label="Mật khẩu",
            width=350,
            height=50,
            border_radius=10,
            password=True,
            can_reveal_password=True,
            bgcolor=ft.Colors.WHITE,
            focused_border_color=ft.Colors.ORANGE_600,
            on_submit=self.login_click
        )
        
        # Lựa chọn ghi nhớ đăng nhập
        self.remember_me = ft.Checkbox(
            label="Ghi nhớ đăng nhập", 
            value=False, 
            check_color=ft.Colors.WHITE, 
            active_color=ft.Colors.ORANGE_600
        )
        
        # Văn bản hiển thị lỗi khi đăng nhập thất bại
        self.error_text = ft.Text(color=ft.Colors.RED, size=12, weight=ft.FontWeight.W_500)

        # Hiệu ứng vòng xoay khi đang xử lý đăng nhập
        self.loading_indicator = ft.ProgressRing(
            width=20, 
            height=20, 
            stroke_width=2, 
            color=ft.Colors.ORANGE_600, 
            visible=False
        )
        
        self.loading_container = ft.Container(
            content=self.loading_indicator,
            alignment=ft.Alignment.CENTER,
            width=350,
            height=48,
            visible=False
        )
        
        # Nút bấm thực hiện đăng nhập
        self.login_button = ft.ElevatedButton(
            "Đăng nhập",
            width=350,
            height=48,
            style=ft.ButtonStyle(
                shape=ft.RoundedRectangleBorder(radius=10),
                bgcolor=ft.Colors.ORANGE_600,
                color=ft.Colors.WHITE,
            ),
            on_click=self.login_click
        )

        # Thẻ (Card) chứa toàn bộ form đăng nhập
        login_card = ft.Container(
            content=ft.Column(
                [
                    self.username_field,
                    self.password_field,
                    ft.Row([self.remember_me], alignment=ft.MainAxisAlignment.START, width=350),
                    self.error_text,
                    ft.Stack([
                        self.login_button,
                        self.loading_container
                    ]),
                    ft.TextButton("Quên mật khẩu?", style=ft.ButtonStyle(color=ft.Colors.BLUE_600)),
                    ft.Divider(height=30, thickness=1, color=ft.Colors.BLACK12),
                    # Nút chuyển sang trang đăng ký
                    ft.ElevatedButton(
                        "Tạo tài khoản mới",
                        width=220,
                        height=48,
                        style=ft.ButtonStyle(
                            shape=ft.RoundedRectangleBorder(radius=10),
                            bgcolor=ft.Colors.GREEN_600,
                            color=ft.Colors.WHITE,
                        ),
                        on_click=lambda _: self.my_page.go("/register")
                    ),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=12,
            ),
            padding=30,
            width=400,
            bgcolor=ft.Colors.WHITE,
            border_radius=15,
            shadow=ft.BoxShadow(
                blur_radius=20,
                color=ft.Colors.BLACK12,
                offset=ft.Offset(0, 10)
            )
        )

        # --- BỐ CỤC TỔNG THỂ VỚI BACKGROUND GRADIENT ---
        self.controls = [
            ft.Container(
                expand=True,
                gradient=ft.LinearGradient(
                    begin=ft.Alignment(-1, -1), # Góc trên bên trái
                    end=ft.Alignment(1, 1),    # Góc dưới bên phải
                    colors=[ft.Colors.WHITE, ft.Colors.ORANGE_50, ft.Colors.BLUE_50]
                ),
                content=ft.Row(
                    [
                        # Khoảng đệm bên trái
                        ft.Container(width=100), 
                        
                        # Logo & Slogan (Căn lề trái trong vùng mở rộng)
                        ft.Container(content=left_side, expand=True, alignment=ft.Alignment(-1, 0)),
                        
                        # Form đăng nhập (Căn giữa theo phương dọc)
                        ft.Column(
                            [
                                ft.Container(height=40),
                                login_card
                            ],
                            alignment=ft.MainAxisAlignment.CENTER
                        ),
                        
                        # Khoảng đệm bên phải
                        ft.Container(width=150),
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                )
            )
        ]


    # Hàm login_click: Xử lý sự kiện khi người dùng nhấn nút Đăng nhập
    def login_click(self, e):
        # Chống spam click: Nếu nút đang bị vô hiệu hóa thì không làm gì
        if self.login_button.disabled:
            return

        print(f"[DEBUG] Đã nhấn nút đăng nhập cho tài khoản: {self.username_field.value}")
        username = self.username_field.value
        password = self.password_field.value

        # Kiểm tra tính hợp lệ của dữ liệu đầu vào
        if not username or not password:
            self.error_text.value = "Tên đăng nhập và mật khẩu không được để trống!"
            self.my_page.update()
            return

        # Chuyển giao diện sang trạng thái đang xử lý (Loading)
        self.login_button.disabled = True
        self.login_button.text = "" 
        self.loading_indicator.visible = True
        self.loading_container.visible = True
        self.username_field.disabled = True
        self.password_field.disabled = True
        self.error_text.value = ""
        self.my_page.update()

        # Gọi hàm kiểm tra thông tin từ cơ sở dữ liệu
        user = kiem_tra_dang_nhap(username, password)

        # Xử lý kết quả trả về từ DB
        if user:
            # Trường hợp tài khoản đã bị đánh dấu xóa (khóa)
            if user.get("status") == "deleted":
                self.login_button.disabled = False
                self.login_button.text = "Đăng nhập"
                self.loading_indicator.visible = False
                self.loading_container.visible = False
                self.username_field.disabled = False
                self.password_field.disabled = False
                self.error_text.value = "⚠️ Tài khoản của bạn đã bị khóa do vi phạm tiêu chuẩn cộng đồng."

                # Thêm liên kết cho phép người dùng gửi khiếu nại
                self.error_text.spans = [
                    ft.TextSpan(
                        " Khiếu nại tại đây",
                        style=ft.TextStyle(color=ft.Colors.BLUE, decoration=ft.TextDecoration.UNDERLINE),
                        on_click=lambda _: self.show_appeal_dialog(username)
                    )
                ]
                self.my_page.update()
                return

            # Đăng nhập thành công: Lưu thông tin vào session
            print(f"[DEBUG] Đăng nhập thành công: {username}")
            self.my_page.session.store.set("user", user)
            
            # Nếu người dùng chọn "Ghi nhớ", lưu vào file JSON cục bộ
            if self.remember_me.value:
                print(f"[DEBUG] Đã lưu thông tin ghi nhớ đăng nhập cho {user['username']}")
                import json
                with open("session.json", "w", encoding="utf-8") as f:
                    json.dump(user, f, ensure_ascii=False)
            
            # Hiển thị thông báo chào mừng
            self.my_page.snack_bar = ft.SnackBar(ft.Text(f"Chào mừng {user['username']} quay trở lại!"))
            self.my_page.snack_bar.open = True
            
            # Điều hướng về trang chủ một cách an toàn
            print("[DEBUG] Đang chuyển hướng về trang chủ...")
            self.my_page.route = "/"
            
            # Kích hoạt bộ định tuyến để cập nhật View mới
            class DummyEvent:
                def __init__(self, page):
                    self.page = page
                    self.route = "/"
            
            self.my_page.on_route_change(DummyEvent(self.my_page))
        else:
            # Đăng nhập thất bại: Khôi phục lại trạng thái form để người dùng thử lại
            print("[DEBUG] Đăng nhập thất bại: Sai thông tin")
            self.login_button.disabled = False
            self.login_button.text = "Đăng nhập"
            self.loading_indicator.visible = False
            self.loading_container.visible = False
            self.username_field.disabled = False
            self.password_field.disabled = False
            self.error_text.value = "Thông tin đăng nhập không chính xác hoặc tài khoản không tồn tại."
            self.my_page.update()


    # Hàm show_appeal_dialog: Hiển thị hộp thoại gửi khiếu nại khi tài khoản bị khóa
    def show_appeal_dialog(self, username):
        # Trường nhập nội dung khiếu nại (nhiều dòng)
        appeal_content = ft.TextField(
            label="Nội dung khiếu nại",
            multiline=True,
            min_lines=3,
            max_lines=5,
            hint_text="Mô tả lý do bạn cho rằng tài khoản bị khóa nhầm hoặc xin được mở lại..."
        )

        # Xử lý khi người dùng nhấn nút Gửi trong hộp thoại
        def send_click(e):
            if not appeal_content.value:
                appeal_content.error_text = "Vui lòng nhập nội dung khiếu nại!"
                self.my_page.update()
                return
            
            # Lưu khiếu nại vào cơ sở dữ liệu
            if gui_khieu_nai(username, appeal_content.value):
                dialog.open = False
                self.my_page.snack_bar = ft.SnackBar(ft.Text("Khiếu nại của bạn đã được gửi thành công. Vui lòng chờ phản hồi qua email!"))
                self.my_page.snack_bar.open = True
                self.my_page.update()
            else:
                appeal_content.error_text = "Hệ thống bận, vui lòng thử lại sau."
                self.my_page.update()

        # Tạo và hiển thị AlertDialog
        dialog = ft.AlertDialog(
            title=ft.Text("Gửi khiếu nại khôi phục tài khoản"),
            content=ft.Column([appeal_content], tight=True),
            actions=[
                ft.TextButton("Hủy", on_click=lambda _: setattr(dialog, "open", False) or self.my_page.update()),
                ft.ElevatedButton("Gửi khiếu nại", on_click=send_click, bgcolor=ft.Colors.ORANGE_600, color=ft.Colors.WHITE),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )

        self.my_page.overlay.append(dialog)
        dialog.open = True
        self.my_page.update()
