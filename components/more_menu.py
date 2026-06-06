import flet as ft
from database import gui_bao_cao_bai_viet

def MoreMenu(page: ft.Page, place_id, place_name, creator, on_edit=None, on_delete=None):
    """
    Tạo menu mở rộng (3 dấu chấm) cho mỗi bài đăng.
    Tự động hiển thị các tùy chọn Sửa, Xóa hoặc Báo cáo dựa trên quyền hạn người dùng.
    """
    # Lấy thông tin người dùng hiện tại từ session
    current_user = page.session.store.get("user")
    username = current_user["username"] if current_user else "guest"
    role = current_user["role"] if current_user else "guest"

    # Quyền: Chủ bài đăng, Admin hoặc Moderator đều có quyền Sửa/Xóa
    is_owner = (username == creator)
    is_mod_or_admin = role in ["admin", "moderator"]
    co_quyen = is_owner or is_mod_or_admin

    def handle_report(e):
        """Mở hộp thoại báo cáo bài viết vi phạm."""
        # Danh sách các lý do báo cáo phổ biến
        reasons = [
            "Nội dung không phù hợp", 
            "Thông tin sai sự thật", 
            "Hình ảnh mờ/xấu", 
            "Địa điểm đã đóng cửa", 
            "Spam nội dung"
        ]
        
        def send_report(reason):
            """Gửi báo cáo vào CSDL và thông báo cho người dùng."""
            if gui_bao_cao_bai_viet(username, place_id, reason):
                page.open(ft.SnackBar(
                    ft.Text(f"✅ Đã gửi báo cáo về bài viết '{place_name}'"),
                    bgcolor=ft.Colors.GREEN_700
                ))
            
            dlg.open = False
            page.update()

        # Dialog hiển thị danh sách lý do báo cáo
        dlg = ft.AlertDialog(
            title=ft.Text("Báo cáo bài viết"),
            content=ft.Column([
                ft.Text("Vui lòng chọn lý do báo cáo:"),
                *[ft.ListTile(title=ft.Text(r), on_click=lambda _, r=r: send_report(r)) for r in reasons]
            ], tight=True),
        )
        
        page.overlay.append(dlg)
        dlg.open = True
        page.update()

    # Danh sách các mục trong menu thả xuống
    menu_items = []

    # 1. Nút báo cáo: Hiển thị cho tất cả người dùng (trừ chủ bài viết)
    if username != creator:
        menu_items.append(
            ft.PopupMenuItem(
                content=ft.Row([ft.Icon(ft.Icons.REPORT_OUTLINED, size=20), ft.Text("Báo cáo")]),
                on_click=handle_report
            )
        )

    # 2. Nút Sửa và Xóa: Chỉ hiển thị nếu người dùng có quyền
    if co_quyen:
        menu_items.extend([
            ft.PopupMenuItem(
                content=ft.Row([ft.Icon(ft.Icons.EDIT_OUTLINED, size=20), ft.Text("Chỉnh sửa")]),
                on_click=on_edit
            ),
            ft.PopupMenuItem(
                content=ft.Row([
                    ft.Icon(ft.Icons.DELETE_OUTLINE, color=ft.Colors.RED, size=20), 
                    ft.Text("Xóa bài viết", color=ft.Colors.RED)
                ]),
                on_click=on_delete
            ),
        ])

    # Nếu không có mục nào phù hợp thì không hiển thị menu
    if not menu_items:
        return ft.Container()

    # Trả về nút bấm PopupMenu
    return ft.PopupMenuButton(
        icon=ft.Icons.MORE_HORIZ,
        tooltip="Thêm",
        items=menu_items
    )
