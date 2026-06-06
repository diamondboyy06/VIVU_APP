import flet as ft
import os
import shutil
from database import cap_nhat_dia_diem, lay_thong_tin_dia_diem
from components.header import tao_header
from expert_system import ExpertSystem

def EditView(page: ft.Page, place_id: int):
    """
    View cho phép chỉnh sửa thông tin của một địa điểm hiện có.
    Hỗ trợ cập nhật thông tin cơ bản, hình ảnh và phân loại chuyên gia.
    """
    es = ExpertSystem()

    def go(route):
        """Hàm điều hướng nội bộ."""
        page.go(route)

    # 1. Lấy dữ liệu hiện tại của địa điểm từ database
    dia_diem = lay_thong_tin_dia_diem(place_id)
    if not dia_diem:
        return ft.View(route="/edit", controls=[ft.Text("⚠️ Không tìm thấy địa điểm!")])

    # ========================================================
    # 2. KIỂM TRA QUYỀN TRUY CẬP
    # ========================================================
    current_user = page.session.store.get("user")
    user_role = current_user.get("role") if current_user else "guest"
    username = current_user.get("username") if current_user else "guest"
    
    is_owner = (username == dia_diem["nguoi_tao"])
    is_privileged = user_role in ["admin", "moderator"]
    
    # Nếu không phải chủ bài đăng hoặc admin/mod thì đẩy về trang chủ
    if not (is_owner or is_privileged):
        print(f"[EDIT VIEW] Từ chối truy cập cho {username} (Vai trò: {user_role})")
        page.route = "/"
        return ft.View(route="/", controls=[ft.Text("Đang chuyển hướng...")])

    # ========================================================
    # 3. KHỞI TẠO CÁC Ô NHẬP LIỆU (VỚI GIÁ TRỊ CŨ)
    # ========================================================
    txt_ten = ft.TextField(
        label="Tên địa điểm (* bắt buộc)", 
        width=700, 
        border_radius=10, 
        value=dia_diem["ten"]
    )
    
    txt_diachi = ft.TextField(
        label="Địa chỉ cụ thể", 
        width=700, 
        border_radius=10, 
        value=dia_diem["dia_chi"]
    )
    
    txt_gmaps = ft.TextField(
        label="Link Google Maps (không bắt buộc)", 
        width=700, 
        border_radius=10, 
        value=dia_diem.get("gmaps_link", ""),
        hint_text="Ví dụ: https://maps.app.goo.gl/..."
    )
    
    drop_loai = ft.Dropdown(
        label="Thể loại (* bắt buộc)", 
        width=700, 
        border_radius=10,
        value=dia_diem["loai"],
        options=[ft.dropdown.Option("Đi Ăn"), ft.dropdown.Option("Đi Chơi")]
    )
    
    txt_mota = ft.TextField(
        label="Mô tả trải nghiệm của bạn", 
        width=700, 
        multiline=True, 
        min_lines=5, 
        border_radius=10, 
        value=dia_diem["mota"]
    )
    
    txt_anh = ft.TextField(
        label="Link ảnh (URL)", 
        width=600, 
        border_radius=10,
        value=dia_diem["anh"],
        hint_text="Ví dụ: https://picsum.photos/800/600"
    )
    
    loi_text = ft.Text("", color=ft.Colors.RED)

    # ========================================================
    # 4. KHỞI TẠO CÁC Ô CHỌN LUẬT (HỆ CHUYÊN GIA)
    # ========================================================
    dropdowns = {}
    
    def create_rule_dropdown(label, category):
        """Tạo Dropdown cho tiêu chí chuyên gia, gán giá trị hiện tại."""
        options = es.get_options(category)
        dd_options = []
        
        for opt in options:
            display_text = opt['name']
            if opt.get('desc') and category in ['X', 'T']:
                display_text = f"{opt['name']} ({opt['desc']})"
            dd_options.append(ft.dropdown.Option(opt['id'], display_text))
            
        dd = ft.Dropdown(
            label=label,
            width=340,
            options=dd_options,
            border_radius=10,
            value=dia_diem.get(category) # Lấy giá trị cũ từ DB
        )
        dropdowns[category] = dd
        return dd

    # Lưới các tiêu chí phân loại
    grid_rules = ft.Column([
        ft.Text("PHÂN LOẠI CHUYÊN GIA (Để hiển thị trong mục Gợi ý)", weight="bold", color=ft.Colors.BLUE_GREY_700),
        
        ft.Row([
            create_rule_dropdown("Khu vực (P)", "P"),
            create_rule_dropdown("Loại món (M)", "M"),
        ], alignment=ft.MainAxisAlignment.CENTER),
        
        ft.Row([
            create_rule_dropdown("Mức giá (X)", "X"),
            create_rule_dropdown("Đối tượng (G)", "G"),
        ], alignment=ft.MainAxisAlignment.CENTER),
        
        ft.Row([
            create_rule_dropdown("Thời gian (T)", "T"),
            create_rule_dropdown("Không gian (K)", "K"),
        ], alignment=ft.MainAxisAlignment.CENTER),
        
        ft.Row([
            create_rule_dropdown("Vị trí (V)", "V"),
            ft.Container(width=340) # Giữ bố cục Row cân đối
        ], alignment=ft.MainAxisAlignment.CENTER),
        
    ], spacing=10, horizontal_alignment=ft.CrossAxisAlignment.CENTER)

    # ========================================================
    # 5. XỬ LÝ ẢNH (UPLOAD)
    # ========================================================
    async def handle_pick_files(e: ft.Event[ft.Button]):
        """Xử lý khi người dùng chọn file ảnh mới từ máy tính."""
        files = await ft.FilePicker().pick_files(allow_multiple=False, file_type=ft.FilePickerFileType.IMAGE)
        
        if files:
            f = files[0]
            if f.path:
                thu_muc_luu = os.path.join(os.getcwd(), "assets", "uploads")
                os.makedirs(thu_muc_luu, exist_ok=True)
                duong_dan_moi = os.path.join(thu_muc_luu, f.name)
                
                shutil.copy(f.path, duong_dan_moi)
                txt_anh.value = f"uploads/{f.name}"
            else:
                txt_anh.value = f.name
                
            loi_text.value = "Lấy ảnh mới thành công!"
            loi_text.color = ft.Colors.GREEN
            
        page.update()

    btn_upload = ft.Button(
        content="Chọn file",
        icon=ft.Icons.UPLOAD_FILE,
        on_click=handle_pick_files,
    )

    row_anh = ft.Row(
        width=700, alignment=ft.MainAxisAlignment.CENTER, spacing=0,
        controls=[txt_anh, btn_upload]
    )

    # ========================================================
    # 6. XỬ LÝ CẬP NHẬT DATABASE
    # ========================================================
    def kiem_tra_va_luu(e):
        """Xác thực dữ liệu và gọi hàm cập nhật database."""
        if not txt_ten.value or drop_loai.value is None:
            loi_text.value = "⚠️ Vui lòng không để trống Tên và Thể loại!"
            loi_text.color = ft.Colors.RED
            page.update()
            return

        # Thu thập các tiêu chí chuyên gia đã chọn
        selected_rules = {}
        for cat, dd in dropdowns.items():
            selected_rules[cat] = dd.value

        # Tái tạo chuỗi logic quy tắc (Logic rules)
        if all(selected_rules.values()):
            logic_str = f"({' ∧ '.join([selected_rules[k] for k in ['P','M','X','G','T','K','V']])}) → Q{place_id}"
            selected_rules['logic'] = logic_str
        else:
            # Giữ lại logic cũ nếu người dùng không chọn đủ
            selected_rules['logic'] = dia_diem.get("logic_rule", "")

        # Thực hiện cập nhật vào SQLite
        if cap_nhat_dia_diem(place_id, txt_ten.value, txt_diachi.value, txt_anh.value, txt_mota.value, drop_loai.value, selected_rules, txt_gmaps.value):
            # Thông báo thành công
            if page.snack_bar:
                page.snack_bar.open = False
            try:
                page.open(ft.SnackBar(ft.Text("✅ Đã lưu thay đổi bài viết!"), bgcolor=ft.Colors.GREEN_700))
            except:
                page.snack_bar = ft.SnackBar(ft.Text("✅ Đã lưu thay đổi bài viết!"), bgcolor=ft.Colors.GREEN_700)
                page.snack_bar.open = True
            
            page.update()
            go("/") # Quay về trang chủ
        else:
            loi_text.value = "⚠️ Lỗi CSDL khi cập nhật!"
            loi_text.color = ft.Colors.RED
            page.update()

    # Layout Form chỉnh sửa
    form_ui = ft.Container(
        bgcolor=ft.Colors.WHITE, padding=40, border_radius=15,
        shadow=ft.BoxShadow(blur_radius=15, color=ft.Colors.BLACK12),
        margin=ft.padding.only(top=40, bottom=50),
        content=ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=15,
            controls=[
                ft.Text("CHỈNH SỬA ĐỊA ĐIỂM", size=24, weight="bold", color=ft.Colors.BLUE_800),
                txt_ten,
                drop_loai,
                txt_diachi,
                txt_gmaps,
                row_anh,
                txt_mota,
                ft.Divider(height=20, color=ft.Colors.TRANSPARENT),
                grid_rules,
                loi_text,
                ft.Row(alignment=ft.MainAxisAlignment.CENTER, controls=[
                    ft.TextButton("Hủy bỏ", on_click=lambda e: go("/")),
                    ft.FilledButton(
                        "Lưu thay đổi", 
                        on_click=kiem_tra_va_luu, 
                        bgcolor=ft.Colors.BLUE_600,
                        color=ft.Colors.WHITE, 
                        icon=ft.Icons.SAVE
                    ),
                ])
            ]
        )
    )

    # Vùng chứa có hỗ trợ cuộn
    bo_cuc_giua = ft.Container(
        expand=True,
        content=ft.ListView(expand=True, controls=[
            ft.Row(alignment=ft.MainAxisAlignment.CENTER, controls=[form_ui])
        ])
    )

    return ft.View(
        route=f"/edit/{place_id}",
        bgcolor=ft.Colors.GREY_100,
        padding=0,
        controls=[tao_header(page), bo_cuc_giua]
    )
