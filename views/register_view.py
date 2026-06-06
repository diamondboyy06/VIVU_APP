import flet as ft
from database import dang_ky_tai_khoan
import datetime

class RegisterView(ft.View):
    """
    View dành cho việc đăng ký tài khoản mới.
    Bao gồm kiểm tra tính hợp lệ của tên đăng nhập, mật khẩu, số điện thoại và độ tuổi.
    """
    def __init__(self, page: ft.Page):
        super().__init__(
            route="/register",
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            vertical_alignment=ft.MainAxisAlignment.CENTER,
            padding=20,
        )
        self.my_page = page
        
        # --- CÁC TRƯỜNG NHẬP LIỆU ---
        self.username_field = ft.TextField(
            label="Tên đăng nhập",
            width=300,
            prefix_icon=ft.Icons.PERSON
        )
        
        self.password_field = ft.TextField(
            label="Mật khẩu",
            width=300,
            password=True,
            can_reveal_password=True,
            prefix_icon=ft.Icons.LOCK
        )
        
        self.phone_field = ft.TextField(
            label="Số điện thoại",
            width=300,
            prefix_icon=ft.Icons.PHONE
        )
        
        # --- BỘ CHỌN NGÀY SINH (DATE PICKER) ---
        self.selected_birthday = None
        
        def on_date_change(e):
            """Xử lý khi người dùng chọn một ngày trên lịch."""
            self.selected_birthday = e.control.value.strftime("%d/%m/%Y")
            self.birthday_button.text = f"Ngày sinh: {self.selected_birthday}"
            self.birthday_button.update()

        self.date_picker = ft.DatePicker(
            on_change=on_date_change,
            first_date=datetime.datetime(1900, 1, 1),
            last_date=datetime.datetime.now(),
        )
        
        # Đưa picker vào overlay của trang để hiển thị nổi
        self.my_page.overlay.append(self.date_picker)
        
        def mo_lich(e):
            """Mở hộp thoại lịch."""
            self.date_picker.open = True
            self.my_page.update()

        # Nút bấm để kích hoạt bộ chọn ngày
        self.birthday_button = ft.OutlinedButton(
            "Chọn ngày sinh",
            icon=ft.Icons.CALENDAR_MONTH,
            width=300,
            height=50,
            style=ft.ButtonStyle(
                shape=ft.RoundedRectangleBorder(radius=10),
                color=ft.Colors.BLUE_GREY_700,
            ),
            on_click=mo_lich
        )
        
        # Văn bản hiển thị lỗi
        self.error_text = ft.Text(color=ft.Colors.RED, size=14)

        # Lắp ráp giao diện Form đăng ký
        self.controls = [
            ft.Container(
                content=ft.Column(
                    [
                        ft.Icon(ft.Icons.PERSON_ADD_ROUNDED, size=80, color=ft.Colors.GREEN),
                        ft.Text("Đăng ký tài khoản", size=30, weight=ft.FontWeight.BOLD),
                        
                        self.username_field,
                        self.password_field,
                        self.phone_field,
                        self.birthday_button,
                        
                        self.error_text,
                        
                        # Nút bấm thực hiện đăng ký
                        ft.ElevatedButton(
                            "Đăng ký",
                            width=300,
                            style=ft.ButtonStyle(
                                shape=ft.RoundedRectangleBorder(radius=10),
                                bgcolor=ft.Colors.GREEN,
                                color=ft.Colors.WHITE
                            ),
                            on_click=self.register_click
                        ),
                        
                        # Link chuyển hướng sang đăng nhập
                        ft.Row(
                            [
                                ft.Text("Đã có tài khoản?"),
                                ft.TextButton(
                                    "Đăng nhập ngay", 
                                    on_click=lambda _: self.my_page.go("/login")
                                )
                            ],
                            alignment=ft.MainAxisAlignment.CENTER
                        )
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=15,
                ),
                padding=40,
                border_radius=20,
                bgcolor=ft.Colors.BLUE_GREY_50,
            )
        ]

    def register_click(self, e):
        """Xử lý sự kiện khi người dùng nhấn nút Đăng ký."""
        username = self.username_field.value
        password = self.password_field.value
        phone = self.phone_field.value
        birthday = self.selected_birthday

        # 1. Kiểm tra để trống
        if not all([username, password, phone, birthday]):
            self.error_text.value = "⚠️ Vui lòng nhập đầy đủ thông tin!"
            self.my_page.update()
            return

        # 2. Kiểm tra định dạng số điện thoại (10 số, bắt đầu bằng 0)
        if not (phone.isdigit() and len(phone) == 10 and phone.startswith("0")):
            self.error_text.value = "⚠️ Số điện thoại không hợp lệ (phải 10 số, bắt đầu từ 0)!"
            self.my_page.update()
            return

        # 3. Kiểm tra điều kiện đủ 8 tuổi
        ngay_sinh_dt = self.date_picker.value
        today = datetime.datetime.now()
        tuoi = today.year - ngay_sinh_dt.year - ((today.month, today.day) < (ngay_sinh_dt.month, ngay_sinh_dt.day))
        
        if tuoi < 8:
            self.error_text.value = "⚠️ Bạn phải đủ 8 tuổi mới có thể tham gia cộng đồng!"
            self.my_page.update()
            return

        # 4. Gọi hàm đăng ký từ Database
        result = dang_ky_tai_khoan(username, password, phone, birthday)
        
        if result == True:
            self.error_text.color = ft.Colors.GREEN
            self.error_text.value = "✅ Đăng ký thành công! Đang chuyển hướng..."
            self.my_page.update()
            import time
            time.sleep(1.5)
            self.my_page.go("/login")
        elif result == "exists":
            self.error_text.color = ft.Colors.RED
            self.error_text.value = "⚠️ Tên tài khoản đã tồn tại!"
            self.my_page.update()
        elif result == "phone_exists":
            self.error_text.color = ft.Colors.RED
            self.error_text.value = "⚠️ Số điện thoại này đã được sử dụng!"
            self.my_page.update()
        else:
            self.error_text.color = ft.Colors.RED
            self.error_text.value = "⚠️ Lỗi hệ thống. Vui lòng thử lại sau!"
            self.my_page.update()
