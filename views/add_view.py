import flet as ft
import os
import shutil
from database import them_dia_diem_moi
from components.header import tao_header
from expert_system import ExpertSystem

def AddView(page: ft.Page, nguoi_tao: str):
    """
    View cho phép người dùng thêm địa điểm mới vào hệ thống.
    Bao gồm thông tin cơ bản và phân loại theo hệ chuyên gia.
    """
    es = ExpertSystem()

    def go(route):
        """Hàm điều hướng nội bộ."""
        page.go(route)

    # ========================================================
    # 1. KHỞI TẠO CÁC Ô NHẬP LIỆU CƠ BẢN
    # ========================================================
    txt_ten = ft.TextField(label="Tên địa điểm (* bắt buộc)", width=700, border_radius=10)
    txt_diachi = ft.TextField(label="Địa chỉ cụ thể", width=700, border_radius=10)
    txt_gmaps = ft.TextField(
        label="Link Google Maps (không bắt buộc)", 
        width=700, 
        border_radius=10,
        hint_text="Ví dụ: https://maps.app.goo.gl/..."
    )
    
    # Dropdown chọn loại hình địa điểm
    drop_loai = ft.Dropdown(
        label="Thể loại (* bắt buộc)", 
        width=700, 
        border_radius=10,
        options=[ft.dropdown.Option("Đi Ăn"), ft.dropdown.Option("Đi Chơi")], 
        value="Đi Ăn"
    )
    
    txt_mota = ft.TextField(
        label="Mô tả trải nghiệm của bạn", 
        width=700, 
        multiline=True, 
        min_lines=5, 
        border_radius=10
    )
    
    txt_anh = ft.TextField(
        label="Link ảnh (URL)", 
        width=640, 
        border_radius=10,
        hint_text="Ví dụ: https://picsum.photos/800/600"
    )
    
    loi_text = ft.Text("", color=ft.Colors.RED)

    # ========================================================
    # 2. KHỞI TẠO CÁC Ô CHỌN LUẬT (HỆ CHUYÊN GIA)
    # ========================================================
    dropdowns = {}
    
    def create_rule_dropdown(label, category):
        """
        Tạo một Dropdown cho một loại tiêu chí của hệ chuyên gia.
        label: Tiêu đề hiển thị.
        category: Mã loại tiêu chí (P, M, X, G, T, K, V).
        """
        options = es.get_options(category)
        dd_options = []
        
        # Duyệt qua các tùy chọn từ hệ chuyên gia để tạo danh sách hiển thị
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
        )
        dropdowns[category] = dd
        return dd

    # Sắp xếp các ô chọn luật theo dạng lưới 2 cột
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
            ft.Container(width=340) # Để cân bằng giao diện
        ], alignment=ft.MainAxisAlignment.CENTER),
        
    ], spacing=10, horizontal_alignment=ft.CrossAxisAlignment.CENTER)

    # ========================================================
    # 3. XỬ LÝ TẢI ẢNH LÊN
    # ========================================================
    async def handle_pick_files(e: ft.Event[ft.Button]):
        """Xử lý sự kiện khi người dùng nhấn nút chọn file ảnh từ máy tính."""
        files = await ft.FilePicker().pick_files(allow_multiple=False, file_type=ft.FilePickerFileType.IMAGE)

        if files:
            f = files[0]
            if f.path:
                # Lưu file vào thư mục assets/uploads của dự án
                thu_muc_luu = os.path.join(os.getcwd(), "assets", "uploads")
                os.makedirs(thu_muc_luu, exist_ok=True)
                duong_dan_moi = os.path.join(thu_muc_luu, f.name)
                
                shutil.copy(f.path, duong_dan_moi)
                txt_anh.value = f"uploads/{f.name}"
            else:
                txt_anh.value = f.name

            loi_text.value = "Lấy ảnh thành công!"
            loi_text.color = ft.Colors.GREEN
        else:
            loi_text.value = "Đã hủy chọn ảnh."
            loi_text.color = ft.Colors.ORANGE

        page.update()

    # Nút bấm để kích hoạt chọn file
    btn_upload = ft.Button(
        content="Chọn ảnh",
        icon=ft.Icons.UPLOAD_FILE,
        on_click=handle_pick_files,
    )

    # Dòng chứa ô nhập URL ảnh và nút tải ảnh
    row_anh = ft.Row(
        width=700, alignment=ft.MainAxisAlignment.CENTER, spacing=0,
        controls=[txt_anh, btn_upload]
    )

    # ========================================================
    # 4. XỬ LÝ LƯU DATABASE VÀ LẮP RÁP UI
    # ========================================================
    def kiem_tra_va_luu(e):
        """Kiểm tra tính hợp lệ của dữ liệu đầu vào và lưu vào cơ sở dữ liệu."""
        # Kiểm tra các trường bắt buộc
        if not txt_ten.value or drop_loai.value is None:
            loi_text.value = "⚠️ Vui lòng nhập Tên và Thể loại!"
            loi_text.color = ft.Colors.RED
            page.update()
            return

        # Kiểm tra xem đã chọn đủ các tiêu chí hệ chuyên gia chưa
        selected_rules = {}
        missing_rules = []
        for cat, dd in dropdowns.items():
            if not dd.value:
                missing_rules.append(dd.label)
            selected_rules[cat] = dd.value

        if missing_rules:
            loi_text.value = f"⚠️ Vui lòng chọn đầy đủ phân loại chuyên gia!"
            loi_text.color = ft.Colors.RED
            page.update()
            return

        # Tạo chuỗi logic đại diện cho luật (Logic rules)
        logic_str = f"({' ∧ '.join([selected_rules[k] for k in ['P','M','X','G','T','K','V']])}) → Q?"
        selected_rules['logic'] = logic_str

        # Nếu không có ảnh thì dùng ảnh mặc định
        final_img = txt_anh.value if txt_anh.value else "https://picsum.photos/800/600?99"

        # Gọi hàm từ database.py để lưu thông tin
        if them_dia_diem_moi(txt_ten.value, txt_diachi.value, nguoi_tao, final_img, txt_mota.value, drop_loai.value, selected_rules, txt_gmaps.value):
            # Hiển thị thông báo thành công
            if hasattr(page, "snack_bar") and page.snack_bar:
                page.snack_bar.open = False
            try:
                page.open(ft.SnackBar(ft.Text("✅ Bài viết đã được gửi và đang chờ kiểm duyệt!"), bgcolor=ft.Colors.BLUE_700))
            except:
                page.snack_bar = ft.SnackBar(ft.Text("✅ Bài viết đã được gửi và đang chờ kiểm duyệt!"), bgcolor=ft.Colors.BLUE_700)
                page.snack_bar.open = True
            
            page.update()
            go("/profile")
        else:
            loi_text.value = "⚠️ Lỗi CSDL!"
            loi_text.color = ft.Colors.RED
            page.update()

    # Giao diện Form nhập liệu
    form_ui = ft.Container(
        bgcolor=ft.Colors.WHITE, padding=40, border_radius=15,
        shadow=ft.BoxShadow(blur_radius=15, color=ft.Colors.BLACK12),
        margin=ft.padding.only(top=40, bottom=50),
        content=ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=15,
            controls=[
                ft.Text("THÊM ĐỊA ĐIỂM MỚI", size=24, weight="bold", color=ft.Colors.BLUE_800),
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
                    ft.TextButton("Hủy bỏ", on_click=lambda e: go("/profile")),
                    ft.FilledButton("Đăng Bài", on_click=kiem_tra_va_luu, bgcolor=ft.Colors.BLUE_600,
                                    color=ft.Colors.WHITE, icon=ft.Icons.POST_ADD),
                ])
            ]
        )
    )

    # Cuộn trang nếu nội dung quá dài
    bo_cuc_giua = ft.Container(
        expand=True,
        content=ft.ListView(expand=True, controls=[
            ft.Row(alignment=ft.MainAxisAlignment.CENTER, controls=[form_ui])
        ])
    )

    # Trả về đối tượng View hoàn chỉnh
    return ft.View(
        route="/add",
        bgcolor=ft.Colors.GREY_100,
        padding=0,
        controls=[tao_header(page), bo_cuc_giua]
    )
