import flet as ft
from database import lay_danh_sach_thong_bao, danh_dau_da_doc_het
from components.header import tao_header

def NotificationsView(page: ft.Page):
    """
    View hiển thị danh sách thông báo của người dùng.
    Tự động đánh dấu tất cả thông báo là đã đọc khi truy cập.
    """
    # Lấy thông tin người dùng hiện tại từ session
    current_user = page.session.store.get("user") or {"username": "Guest", "role": "guest"}
    user_id = current_user["username"]

    # Cập nhật trạng thái 'đã đọc' cho toàn bộ thông báo của người dùng này
    danh_dau_da_doc_het(user_id)

    def tai_danh_sach_thong_bao():
        """Truy vấn dữ liệu thông báo và tạo các thành phần giao diện tương ứng."""
        thong_bao = lay_danh_sach_thong_bao(user_id)
        controls = []
        
        # Trường hợp không có thông báo nào
        if not thong_bao:
            return [ft.Container(
                padding=100, alignment=ft.Alignment(0, 0),
                content=ft.Column(
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Icon(ft.Icons.NOTIFICATIONS_PAUSED, size=80, color=ft.Colors.GREY_300),
                        ft.Text("Bạn chưa có thông báo nào", size=18, color=ft.Colors.GREY_500),
                    ]
                )
            )]

        # Tạo từng thẻ thông báo
        for tb in thong_bao:
            controls.append(
                ft.Container(
                    # Thông báo chưa đọc sẽ có màu nền nhạt (Light Blue)
                    bgcolor=ft.Colors.WHITE if tb["is_read"] else ft.Colors.BLUE_50,
                    padding=15,
                    border_radius=10,
                    margin=ft.padding.only(bottom=10),
                    content=ft.Row([
                        ft.Icon(
                            ft.Icons.NOTIFICATIONS, 
                            color=ft.Colors.BLUE_400 if not tb["is_read"] else ft.Colors.GREY_400
                        ),
                        ft.Column([
                            # Nội dung thông báo
                            ft.Text(
                                tb["message"], 
                                weight="bold" if not tb["is_read"] else "normal", 
                                size=14
                            ),
                            # Thời gian nhận thông báo
                            ft.Text(tb["created_at"], size=12, color=ft.Colors.GREY_500),
                        ], expand=True)
                    ])
                )
            )
        return controls

    # Danh sách thông báo có khả năng cuộn
    danh_sach_ui = ft.ListView(
        width=700,
        expand=True,
        spacing=0,
        padding=ft.padding.only(bottom=50),
        controls=tai_danh_sach_thong_bao()
    )

    return ft.View(
        route="/notifications",
        bgcolor=ft.Colors.GREY_100,
        padding=0,
        controls=[
            tao_header(page), # Header ứng dụng
            ft.Container(
                expand=True,
                padding=ft.padding.only(top=20, left=20, right=20),
                content=ft.Row(
                    alignment=ft.MainAxisAlignment.CENTER,
                    controls=[
                        ft.Column([
                            ft.Text("🔔 THÔNG BÁO", size=20, weight="bold", color=ft.Colors.BLUE_900),
                            ft.Divider(height=10, color=ft.Colors.TRANSPARENT),
                            danh_sach_ui
                        ], 
                        expand=True,
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER)
                    ]
                )
            )
        ]
    )
