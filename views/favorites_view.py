import flet as ft
import random
from database import lay_danh_sach_yeu_thich, bo_yeu_thich
from components.header import tao_header

def FavoritesView(page: ft.Page):
    """
    View hiển thị danh sách các địa điểm mà người dùng đã nhấn 'Yêu thích'.
    Cho phép người dùng quản lý và xem nhanh các địa điểm đã lưu.
    """
    class DummyEvent:
        """Lớp giả lập sự kiện cho điều hướng và tải lại dữ liệu."""
        def __init__(self, page):
            self.page = page

    def go(route):
        """Hàm điều hướng nội bộ."""
        page.route = route
        page.on_route_change(DummyEvent(page))

    # Lấy thông tin người dùng hiện tại từ session
    current_user = page.session.store.get("user") or {"username": "Guest", "role": "guest"}
    user_id = current_user["username"]

    def random_choose_place(e, exclude_id=None):
        danh_sach = lay_danh_sach_yeu_thich(user_id)
        if not danh_sach:
            page.snack_bar = ft.SnackBar(
                content=ft.Text("Bạn chưa lưu địa điểm yêu thích nào để chọn ngẫu nhiên!", color=ft.Colors.WHITE),
                bgcolor=ft.Colors.RED_700
            )
            page.snack_bar.open = True
            page.update()
            return
        
        # Nếu danh sách có nhiều hơn 1 địa điểm, loại bỏ địa điểm hiện tại khỏi kết quả ngẫu nhiên tiếp theo
        if exclude_id is not None and len(danh_sach) > 1:
            filtered_danh_sach = [item for item in danh_sach if item["id"] != exclude_id]
        else:
            filtered_danh_sach = danh_sach
            
        place = random.choice(filtered_danh_sach)
        show_random_dialog(place)

    def show_random_dialog(place):
        def close_dialog(e):
            dialog.open = False
            page.update()

        def go_to_detail(e, pid):
            dialog.open = False
            page.update()
            go(f"/detail/{pid}")

        def reroll(e):
            dialog.open = False
            page.update()
            random_choose_place(None, exclude_id=place["id"])

        dialog = ft.AlertDialog(
            title=ft.Row(
                alignment=ft.MainAxisAlignment.CENTER,
                controls=[
                    ft.Text("🎲 GỢI Ý NGẪU NHIÊN 🎲", size=18, weight="bold", color=ft.Colors.BLUE_900)
                ]
            ),
            content=ft.Container(
                width=400,
                padding=10,
                content=ft.Column(
                    tight=True,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=15,
                    controls=[
                        ft.Container(
                            border_radius=10,
                            clip_behavior="antiAlias",
                            shadow=ft.BoxShadow(blur_radius=8, color=ft.Colors.BLACK26),
                            content=ft.Image(
                                src=place["anh"],
                                width=350,
                                height=180,
                                fit="cover"
                            )
                        ),
                        ft.Text(
                            place["ten"],
                            size=18,
                            weight=ft.FontWeight.BOLD,
                            text_align=ft.TextAlign.CENTER,
                            color=ft.Colors.BLUE_800
                        ),
                        ft.Container(
                            bgcolor=ft.Colors.AMBER_100 if place["loai"] == "Đi Ăn" else ft.Colors.GREEN_100,
                            padding=ft.padding.symmetric(horizontal=10, vertical=5),
                            border_radius=5,
                            content=ft.Text(
                                place["loai"],
                                size=11,
                                weight=ft.FontWeight.BOLD,
                                color=ft.Colors.AMBER_800 if place["loai"] == "Đi Ăn" else ft.Colors.GREEN_800
                            )
                        ),
                        ft.Row(
                            alignment=ft.MainAxisAlignment.CENTER,
                            controls=[
                                ft.Icon(ft.Icons.LOCATION_ON, color=ft.Colors.RED_400, size=16),
                                ft.Text(place["dia_chi"], size=12, color=ft.Colors.GREY_600, overflow=ft.TextOverflow.ELLIPSIS, max_lines=2)
                            ]
                        ),
                        ft.Text(
                            place["mota"],
                            size=12,
                            color=ft.Colors.GREY_700,
                            max_lines=3,
                            overflow=ft.TextOverflow.ELLIPSIS,
                            text_align=ft.TextAlign.CENTER
                        )
                    ]
                )
            ),
            actions=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=10,
                    controls=[
                        ft.TextButton(
                            "Chọn lại 🔄", 
                            on_click=reroll,
                            style=ft.ButtonStyle(color=ft.Colors.BLUE_700)
                        ),
                        ft.ElevatedButton(
                            "Xem chi tiết ➔",
                            bgcolor=ft.Colors.BLUE_600,
                            color=ft.Colors.WHITE,
                            on_click=lambda e: go_to_detail(e, place["id"])
                        ),
                        ft.TextButton(
                            "Đóng", 
                            on_click=close_dialog,
                            style=ft.ButtonStyle(color=ft.Colors.GREY_600)
                        ),
                    ]
                )
            ],
            actions_alignment=ft.MainAxisAlignment.CENTER
        )
        page.overlay.append(dialog)
        dialog.open = True
        page.update()

    def xoa_khoi_danh_sach(e, place_id):
        """Xử lý sự kiện bỏ yêu thích một địa điểm."""
        if bo_yeu_thich(user_id, place_id):
            # Tải lại trang hiện tại để cập nhật danh sách hiển thị
            page.on_route_change(DummyEvent(page))

    def tai_danh_sach():
        """Truy vấn dữ liệu và tạo các controls hiển thị danh sách yêu thích."""
        danh_sach = lay_danh_sach_yeu_thich(user_id)
        controls = []
        
        # Trường hợp danh sách trống
        if not danh_sach:
            return [ft.Container(
                padding=100, 
                alignment=ft.Alignment(0, 0),
                content=ft.Column(
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Icon(ft.Icons.FAVORITE_BORDER, size=80, color=ft.Colors.GREY_300),
                        ft.Text("Chưa có địa điểm yêu thích nào", size=18, color=ft.Colors.GREY_500),
                    ]
                )
            )]

        # Tạo từng dòng thông tin cho mỗi địa điểm yêu thích
        for item in danh_sach:
            controls.append(
                ft.Container(
                    bgcolor=ft.Colors.WHITE,
                    padding=10,
                    border_radius=10,
                    margin=ft.padding.only(bottom=10),
                    shadow=ft.BoxShadow(blur_radius=5, color=ft.Colors.BLACK12),
                    content=ft.ListTile(
                        leading=ft.Image(src=item["anh"], width=60, height=60, fit="cover", border_radius=5),
                        title=ft.Text(item["ten"], weight="bold"),
                        subtitle=ft.Text(item["dia_chi"], size=12, color=ft.Colors.GREY_600),
                        trailing=ft.Row(
                            tight=True,
                            controls=[
                                # Nút Xóa khỏi danh sách yêu thích
                                ft.IconButton(
                                    icon=ft.Icons.DELETE_OUTLINE, 
                                    icon_color=ft.Colors.RED_400,
                                    tooltip="Xóa khỏi yêu thích",
                                    on_click=lambda e, pid=item["id"]: xoa_khoi_danh_sach(e, pid)
                                ),
                                # Nút Xem chi tiết địa điểm
                                ft.IconButton(
                                    icon=ft.Icons.ARROW_FORWARD_IOS,
                                    tooltip="Xem chi tiết",
                                    on_click=lambda e, pid=item["id"]: go(f"/detail/{pid}")
                                )
                            ]
                        )
                    )
                )
            )
        return controls

    # Danh sách có khả năng cuộn (Scrollable)
    danh_sach_ui = ft.ListView(
        width=700,
        expand=True,
        spacing=0,
        padding=ft.padding.only(bottom=50),
        controls=tai_danh_sach()
    )

    # Trả về View hoàn chỉnh
    return ft.View(
        route="/favorites",
        bgcolor=ft.Colors.GREY_100,
        padding=0,
        controls=[
            tao_header(page),
            ft.Container(
                expand=True,
                padding=ft.padding.only(top=20, left=20, right=20),
                content=ft.Row(
                    alignment=ft.MainAxisAlignment.CENTER,
                    controls=[
                        ft.Column([
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                controls=[
                                    ft.Text("📍 ĐỊA ĐIỂM ĐÃ LƯU", size=20, weight="bold", color=ft.Colors.BLUE_900),
                                    ft.ElevatedButton(
                                        "Chọn ngẫu nhiên 🎲",
                                        icon=ft.Icons.SHUFFLE,
                                        bgcolor=ft.Colors.BLUE_600,
                                        color=ft.Colors.WHITE,
                                        on_click=random_choose_place,
                                        style=ft.ButtonStyle(
                                            padding=ft.padding.all(12),
                                            shape=ft.RoundedRectangleBorder(radius=8)
                                        )
                                    )
                                ],
                                width=700
                            ),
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
