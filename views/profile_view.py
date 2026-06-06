import flet as ft
import datetime
import os
import shutil
from database import (
    lay_danh_sach_dia_diem, 
    lay_thong_tin_nguoi_dung, 
    cap_nhat_thong_tin_ca_nhan,
    cap_nhat_anh_nguoi_dung
)
from components.post_card import tao_bai_dang_fb
from components.header import tao_header


# Hàm ProfileView: Hiển thị trang cá nhân của người dùng
def ProfileView(page: ft.Page, ten_tai_khoan: str):
    # Lớp giả lập sự kiện để hỗ trợ điều hướng nội bộ
    class DummyEvent:
        def __init__(self, page):
            self.page = page

    # Hàm điều hướng nội bộ trong view
    def go(route):
        page.route = route
        page.on_route_change(DummyEvent(page))

    # Lấy dữ liệu người dùng và danh sách địa điểm từ cơ sở dữ liệu
    user_db = lay_thong_tin_nguoi_dung(ten_tai_khoan) or {}
    danh_sach_dia_diem = lay_danh_sach_dia_diem()

    # Thiết lập ảnh đại diện và ảnh bìa (sử dụng ảnh mặc định nếu chưa có)
    current_avatar = user_db.get("avatar") if user_db.get("avatar") else "assets/avatar/default.jpg"
    current_cover = user_db.get("cover") if user_db.get("cover") else "assets/avatar/defalt1.jpg"

    # Thành phần hiển thị ảnh bìa
    anh_bia = ft.Image(
        src=current_cover, 
        width=680, 
        height=250, 
        fit="cover"
    )
    
    # Thành phần hiển thị ảnh đại diện dạng tròn có viền trắng
    anh_dai_dien = ft.Container(
        content=ft.CircleAvatar(foreground_image_src=current_avatar, radius=70),
        shape=ft.BoxShape.CIRCLE, 
        border=ft.border.all(4, ft.Colors.WHITE),
    )

    # Header của trang cá nhân gồm ảnh bìa và ảnh đại diện xếp chồng lên nhau
    header_profile = ft.Stack(
        width=680, 
        height=320, 
        controls=[
            ft.Container(content=anh_bia, top=0, left=0, right=0),
            ft.Container(content=anh_dai_dien, top=180, left=270),
        ]
    )

    # --- XỬ LÝ CHỈNH SỬA THÔNG TIN ---
    # Hàm hiển thị hộp thoại chỉnh sửa thông tin cá nhân
    def show_edit_dialog(e):
        # Nạp lại thông tin mới nhất từ DB
        data = lay_thong_tin_nguoi_dung(ten_tai_khoan) or {}
        
        # Các trường nhập liệu trong hộp thoại
        phone_input = ft.TextField(
            label="Số điện thoại", 
            value=data.get("phone_number", ""), 
            width=350,
            prefix_icon=ft.Icons.PHONE
        )
        bio_input = ft.TextField(
            label="Tiểu sử", 
            value=data.get("bio", ""), 
            width=350, 
            multiline=True, 
            max_lines=3,
            hint_text="Giới thiệu ngắn về bản thân..."
        )
        
        # Hiển thị đường dẫn ảnh đã chọn (chế độ chỉ đọc)
        avatar_path_text = ft.TextField(label="Đường dẫn Avatar", value=data.get("avatar", ""), width=280, read_only=True)
        cover_path_text = ft.TextField(label="Đường dẫn Ảnh bìa", value=data.get("cover", ""), width=280, read_only=True)

        # Hàm xử lý chọn ảnh đại diện mới
        async def pick_avatar(e):
            files = await ft.FilePicker().pick_files(allow_multiple=False, file_type=ft.FilePickerFileType.IMAGE)
            if files and files[0].path:
                thu_muc_luu = os.path.join(os.getcwd(), "assets", "uploads")
                os.makedirs(thu_muc_luu, exist_ok=True)
                # Sao chép file vào thư mục assets/uploads của dự án
                duong_dan_moi = os.path.join(thu_muc_luu, f"avatar_{ten_tai_khoan}_{files[0].name}")
                shutil.copy(files[0].path, duong_dan_moi)
                # Lưu đường dẫn tương đối để lưu vào DB
                avatar_path_text.value = f"uploads/avatar_{ten_tai_khoan}_{files[0].name}"
                avatar_path_text.update()

        # Hàm xử lý chọn ảnh bìa mới
        async def pick_cover(e):
            files = await ft.FilePicker().pick_files(allow_multiple=False, file_type=ft.FilePickerFileType.IMAGE)
            if files and files[0].path:
                thu_muc_luu = os.path.join(os.getcwd(), "assets", "uploads")
                os.makedirs(thu_muc_luu, exist_ok=True)
                duong_dan_moi = os.path.join(thu_muc_luu, f"cover_{ten_tai_khoan}_{files[0].name}")
                shutil.copy(files[0].path, duong_dan_moi)
                cover_path_text.value = f"uploads/cover_{ten_tai_khoan}_{files[0].name}"
                cover_path_text.update()

        # Xử lý hiển thị và chọn ngày sinh
        current_birthday = data.get("birthday", "01/01/2000")
        try:
            initial_date = datetime.datetime.strptime(current_birthday, "%d/%m/%Y")
        except:
            initial_date = datetime.datetime(2000, 1, 1)

        birth_date_val = current_birthday
        selected_date_text = ft.Text(f"Ngày sinh: {birth_date_val}", size=16)
        
        def on_change_birth(e):
            nonlocal birth_date_val
            if e.control.value:
                birth_date_val = e.control.value.strftime("%d/%m/%Y")
                selected_date_text.value = f"Ngày sinh: {birth_date_val}"
                selected_date_text.update()

        edit_picker = ft.DatePicker(
            on_change=on_change_birth,
            first_date=datetime.datetime(1900, 1, 1),
            last_date=datetime.datetime.now(),
            value=initial_date
        )
        page.overlay.append(edit_picker)

        error_msg = ft.Text(color=ft.Colors.RED, size=12, weight="bold")

        # Hàm lưu thông tin sau khi chỉnh sửa
        def save_info(e):
            error_msg.value = ""
            error_msg.update()

            phone = (phone_input.value or "").strip()
            bio = (bio_input.value or "").strip()
            
            # Kiểm tra tính hợp lệ của số điện thoại
            if not phone:
                error_msg.value = "Vui lòng nhập số điện thoại!"
                error_msg.update()
                return

            if not (phone.isdigit() and len(phone) == 10 and phone.startswith("0")):
                error_msg.value = "Số điện thoại phải là 10 chữ số và bắt đầu bằng 0!"
                error_msg.update()
                return

            # Kiểm tra độ tuổi tối thiểu (ví dụ: 8 tuổi)
            try:
                ngay_chon = edit_picker.value or initial_date
                today = datetime.datetime.now()
                tuoi = today.year - ngay_chon.year - ((today.month, today.day) < (ngay_chon.month, ngay_chon.day))
                if tuoi < 8:
                    error_msg.value = "Bạn phải đủ 8 tuổi mới được cập nhật thông tin!"
                    error_msg.update()
                    return
            except: 
                pass

            # Thực hiện cập nhật vào cơ sở dữ liệu
            cap_nhat_thong_tin_ca_nhan(ten_tai_khoan, phone, birth_date_val, bio)
            
            # Cập nhật ảnh nếu có thay đổi đường dẫn
            if avatar_path_text.value:
                cap_nhat_anh_nguoi_dung(ten_tai_khoan, "avatar", avatar_path_text.value)
            if cover_path_text.value:
                cap_nhat_anh_nguoi_dung(ten_tai_khoan, "cover", cover_path_text.value)
            
            # Đóng hộp thoại và hiển thị thông báo thành công
            edit_dlg.open = False
            page.snack_bar = ft.SnackBar(ft.Text("Đã cập nhật hồ sơ thành công!"))
            page.snack_bar.open = True
            page.update()
            
            # Tải lại trang để cập nhật thông tin mới nhất
            go("/profile")

        # Khởi tạo AlertDialog cho việc chỉnh sửa
        edit_dlg = ft.AlertDialog(
            title=ft.Text("Chỉnh sửa trang cá nhân"),
            content=ft.Column([
                ft.Text("Thông tin cá nhân", weight="bold"),
                phone_input,
                bio_input,
                ft.Row([
                    selected_date_text,
                    ft.IconButton(ft.Icons.CALENDAR_MONTH, on_click=lambda _: setattr(edit_picker, "open", True) or page.update())
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                ft.Divider(),
                ft.Text("Hình ảnh hồ sơ", weight="bold"),
                ft.Row([
                    avatar_path_text,
                    ft.IconButton(icon=ft.Icons.UPLOAD, tooltip="Chọn Avatar", on_click=pick_avatar)
                ]),
                ft.Row([
                    cover_path_text,
                    ft.IconButton(icon=ft.Icons.UPLOAD, tooltip="Chọn Ảnh bìa", on_click=pick_cover)
                ]),
                error_msg
            ], tight=True, spacing=10, width=400, scroll=ft.ScrollMode.AUTO),
            actions=[
                ft.TextButton("Hủy", on_click=lambda _: setattr(edit_dlg, "open", False) or page.update()),
                ft.ElevatedButton("Lưu thay đổi", bgcolor=ft.Colors.ORANGE_600, color=ft.Colors.WHITE, on_click=save_info),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        page.overlay.append(edit_dlg)
        edit_dlg.open = True
        page.update()

    # Xử lý hiển thị phần tiểu sử (Bio)
    hien_thi_bio = user_db.get("bio") if user_db and user_db.get("bio") else "Chưa có tiểu sử. Hãy giới thiệu về bản thân bạn! ✨"

    # Container chứa thông tin chữ của hồ sơ (Tên, Bio, Nút bấm)
    info_profile = ft.Container(
        padding=ft.padding.only(bottom=20),
        content=ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER, 
            spacing=10,
            controls=[
                ft.Text(ten_tai_khoan, size=28, weight="bold", color=ft.Colors.BLACK87),
                ft.Container(
                    content=ft.Text(hien_thi_bio, size=15, color=ft.Colors.GREY_700, text_align=ft.TextAlign.CENTER),
                    width=500
                ),
                ft.Row(alignment=ft.MainAxisAlignment.CENTER, controls=[
                    ft.ElevatedButton("Thêm địa điểm", icon=ft.Icons.ADD, bgcolor=ft.Colors.ORANGE_600,
                                      color=ft.Colors.WHITE, on_click=lambda e: go("/add")),
                    ft.ElevatedButton("Chỉnh sửa hồ sơ", icon=ft.Icons.EDIT, bgcolor=ft.Colors.GREY_200,
                                      color=ft.Colors.BLACK87, on_click=show_edit_dialog),
                ]),
                ft.Divider(height=30, color=ft.Colors.GREY_300)
            ]
        )
    )

    # Thư viện ảnh: Lấy tất cả ảnh từ các địa điểm mà người dùng này đã đăng
    danh_sach_anh = [item["anh"] for item in danh_sach_dia_diem if item["nguoi_tao"] == ten_tai_khoan]
    
    # Thành phần hiển thị lưới ảnh thu nhỏ
    thu_vien_anh = ft.Container(
        padding=ft.padding.all(15),
        bgcolor=ft.Colors.WHITE,
        border_radius=10,
        margin=ft.padding.only(bottom=20),
        content=ft.Column([
            ft.Row([
                ft.Text("🖼️ Ảnh của bạn", size=18, weight="bold"),
                ft.TextButton("Xem tất cả", on_click=lambda e: go(f"/profile/photos/{ten_tai_khoan}"))
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.GridView(
                expand=False,
                runs_count=3,
                max_extent=110,
                child_aspect_ratio=1.0,
                spacing=5,
                run_spacing=5,
                controls=[
                    ft.Container(
                        content=ft.Image(src=url, fit="cover", border_radius=4),
                    ) for url in danh_sach_anh[:9] # Chỉ hiển thị tối đa 9 ảnh xem trước
                ]
            ) if danh_sach_anh else ft.Text("Bạn chưa đăng ảnh nào.", color=ft.Colors.GREY_500)
        ])
    )

    # Kết hợp các phần Header và Info vào một thẻ Card lớn
    the_tong_quan = ft.Card(
        elevation=1, 
        margin=ft.padding.only(bottom=20), 
        bgcolor=ft.Colors.WHITE,
        content=ft.Column([header_profile, info_profile], spacing=0)
    )
    
    # Khởi tạo ListView cho "tường nhà" để chứa các bài viết của người dùng
    tuong_nha = ft.ListView(expand=True, width=680, spacing=0, padding=ft.padding.only(top=20, bottom=50))
    tuong_nha.controls.append(the_tong_quan)
    tuong_nha.controls.append(thu_vien_anh)

    # Duyệt danh sách địa điểm để tìm các bài đăng của chính người dùng này
    so_bai_viet = 0
    for item in danh_sach_dia_diem:
        if item["nguoi_tao"] == ten_tai_khoan:
            tuong_nha.controls.append(tao_bai_dang_fb(item, page))
            so_bai_viet += 1

    # Hiển thị thông báo nếu người dùng chưa đăng bài nào
    if so_bai_viet == 0:
        tuong_nha.controls.append(ft.Container(
            padding=40, 
            alignment=ft.Alignment(0, 0),
            content=ft.Text("Bạn chưa có bài đăng nào.", color=ft.Colors.GREY_500)
        ))

    # Căn giữa bố cục chính của trang cá nhân
    bo_cuc_giua = ft.Container(
        content=ft.Container(content=tuong_nha, width=680),
        alignment=ft.Alignment(0, -1),
        expand=True
    )
    
    # Trả về đối tượng ft.View hoàn chỉnh của trang cá nhân
    return ft.View(
        route="/profile", 
        bgcolor=ft.Colors.GREY_100, 
        controls=[tao_header(page), bo_cuc_giua],
        padding=0
    )
