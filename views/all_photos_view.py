import flet as ft
from database import lay_danh_sach_dia_diem
from components.header import tao_header

def AllPhotosView(page: ft.Page, ten_tai_khoan: str):
    """
    View hiển thị tất cả các ảnh mà một người dùng cụ thể đã đăng.
    """
    class DummyEvent:
        """Lớp giả lập sự kiện để gọi hàm on_route_change."""
        def __init__(self, page):
            self.page = page

    def go(route):
        """Hàm điều hướng và kích hoạt sự kiện thay đổi route."""
        page.route = route
        page.on_route_change(DummyEvent(page))

    # Lấy danh sách địa điểm và lọc ra các ảnh của người dùng này
    danh_sach_dia_diem = lay_danh_sach_dia_diem()
    danh_sach_anh = [item["anh"] for item in danh_sach_dia_diem if item["nguoi_tao"] == ten_tai_khoan]

    # Giao diện lưới hiển thị ảnh
    luoi_anh = ft.GridView(
        expand=True,
        runs_count=4,
        max_extent=200,
        child_aspect_ratio=1.0,
        spacing=10,
        run_spacing=10,
        controls=[
            ft.Container(
                content=ft.Image(src=url, fit="cover", border_radius=8),
                on_click=lambda e, u=url: print(f"Xem ảnh: {u}") # Có thể mở rộng để xem ảnh phóng to
            ) for url in danh_sach_anh
        ]
    )

    # Nội dung chính của View
    nội_dung = ft.Container(
        padding=30,
        content=ft.Column([
            # Thanh tiêu đề và nút quay lại
            ft.Row([
                ft.IconButton(ft.Icons.ARROW_BACK, on_click=lambda e: go("/profile")),
                ft.Text(f"Tất cả ảnh của {ten_tai_khoan}", size=24, weight="bold"),
            ]),
            
            ft.Divider(height=20),
            
            # Vùng hiển thị lưới ảnh
            ft.Container(content=luoi_anh, expand=True)
        ], expand=True)
    )

    # Căn giữa nội dung
    bo_cuc_giua = ft.Row(expand=True, alignment=ft.MainAxisAlignment.CENTER, controls=[
        ft.Container(width=1000, content=nội_dung, expand=True)
    ])

    # Trả về View hoàn chỉnh với Header
    return ft.View(
        route=f"/profile/photos/{ten_tai_khoan}",
        bgcolor=ft.Colors.WHITE,
        controls=[tao_header(page), bo_cuc_giua],
        padding=0
    )
