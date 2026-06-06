import flet as ft
from database import lay_danh_sach_dia_diem, lay_tat_ca_id_da_thich, lay_tat_ca_id_yeu_thich
from components.post_card import tao_bai_dang_fb
from components.header import tao_header
import urllib.parse


# Hàm HomeView: Hiển thị trang chủ với bảng tin các địa điểm, hỗ trợ tìm kiếm và lọc theo danh mục
def HomeView(page: ft.Page, tu_khoa="", loai=""):
    # Giải mã URL để lấy từ khóa và loại danh mục chính xác (xử lý tiếng Việt có dấu)
    tu_khoa = urllib.parse.unquote(tu_khoa).lower()
    loai = urllib.parse.unquote(loai)

    # Lấy thông tin người dùng hiện tại từ session store
    current_user = page.session.store.get("user") or {"username": "Guest"}
    user_id = current_user["username"]

    # Tối ưu hóa hiệu suất: Lấy danh sách ID các bài đã thích và yêu thích một lần duy nhất
    danh_sach_da_thich = lay_tat_ca_id_da_thich(user_id)
    danh_sach_yeu_thich = lay_tat_ca_id_yeu_thich(user_id)

    # Lấy toàn bộ danh sách địa điểm đang hoạt động từ cơ sở dữ liệu
    danh_sach_dia_diem = lay_danh_sach_dia_diem()
    
    # Khởi tạo ListView để chứa bảng tin, cho phép cuộn nội dung
    bang_tin = ft.ListView(
        expand=True, 
        width=680, 
        spacing=0, 
        padding=ft.padding.only(top=20, bottom=50)
    )

    danh_sach_ket_qua = []

    # Logic tìm kiếm và lọc danh mục
    for item in danh_sach_dia_diem:
        # Lọc theo loại (danh mục) nếu người dùng có chọn
        if loai == "" or item.get("loai") == loai:
            if tu_khoa == "":
                # Nếu không tìm kiếm, thêm tất cả vào danh sách kết quả với điểm mặc định
                danh_sach_ket_qua.append({"du_lieu": item, "diem": 1})
            else:
                # Tính điểm số để sắp xếp kết quả tìm kiếm (ưu tiên trùng tên hơn trùng địa chỉ)
                diem_so = 0
                if tu_khoa in item["ten"].lower(): 
                    diem_so += 5
                if tu_khoa in item["dia_chi"].lower(): 
                    diem_so += 2
                    
                # Chỉ thêm nếu có sự trùng khớp
                if diem_so > 0:
                    danh_sach_ket_qua.append({"du_lieu": item, "diem": diem_so})

    # Sắp xếp kết quả theo điểm số giảm dần (kết quả khớp nhất hiện lên đầu)
    danh_sach_ket_qua.sort(key=lambda x: x["diem"], reverse=True)

    print(f"[DEBUG] Khởi tạo controls cho {len(danh_sach_ket_qua)} kết quả")
    
    # Tối ưu: Tạo danh sách các control trước rồi gán một lần vào ListView để tránh giật lag UI
    list_controls = []
    
    # Giới hạn số lượng bài viết hiển thị đồng thời để đảm bảo hiệu suất mượt mà
    hien_thi_toi_da = 20
    for i, item in enumerate(danh_sach_ket_qua):
        if i >= hien_thi_toi_da:
            break
            
        du_lieu = item["du_lieu"]
        # Đánh dấu trạng thái Like và Favorite của địa điểm đối với người dùng hiện tại
        du_lieu["is_liked"] = du_lieu["id"] in danh_sach_da_thich
        du_lieu["is_fav"] = du_lieu["id"] in danh_sach_yeu_thich
        
        print(f"[DEBUG] Đang tạo post card cho địa điểm ID: {du_lieu['id']}")
        # Gọi component tao_bai_dang_fb để tạo giao diện thẻ bài viết
        list_controls.append(tao_bai_dang_fb(du_lieu, page))

    # Gán danh sách controls vào bảng tin
    bang_tin.controls = list_controls
    print("[DEBUG] Đã nạp xong bài viết vào ListView")

    # Hiển thị thông báo nếu không tìm thấy kết quả nào
    if not danh_sach_ket_qua:
        bang_tin.controls.append(ft.Container(
            padding=40, 
            alignment=ft.Alignment(0, 0),
            content=ft.Text(f"Không tìm thấy kết quả nào khớp với yêu cầu", color=ft.Colors.GREY_600)
        ))

    # Lấy danh sách xu hướng trong ngày
    from database import lay_xu_huong_trong_ngay
    danh_sach_xu_huong = lay_xu_huong_trong_ngay(5)

    xu_huong_controls = [
        ft.Row([
            ft.Icon(ft.Icons.WHATSHOT, color=ft.Colors.RED_ACCENT, size=24),
            ft.Text("XU HƯỚNG TRONG NGÀY", size=16, weight="bold", color=ft.Colors.BLUE_GREY_800),
        ], alignment=ft.MainAxisAlignment.START, spacing=8),
        ft.Divider(height=10, thickness=1, color=ft.Colors.GREY_300),
    ]

    for idx, item in enumerate(danh_sach_xu_huong):
        def make_go_to_detail(place_id):
            return lambda e: page.go(f"/detail/{place_id}")
            
        view_str = f"🔥 {item.get('today_views', 0)} lượt xem hôm nay" if item.get('today_views', 0) > 0 else f"👁️ {item.get('views', 0)} lượt xem"
        
        xu_huong_controls.append(
            ft.Container(
                content=ft.Row([
                    ft.Container(
                        content=ft.Text(str(idx + 1), size=20, weight="bold", color=ft.Colors.ORANGE_800 if idx < 3 else ft.Colors.GREY_500),
                        width=30,
                        alignment=ft.Alignment(0, 0)
                    ),
                    ft.Column([
                        ft.Text(
                            item["ten"], 
                            size=14, 
                            weight="bold", 
                            color=ft.Colors.BLUE_900,
                            overflow=ft.TextOverflow.ELLIPSIS,
                            max_lines=1
                        ),
                        ft.Text(view_str, size=11, color=ft.Colors.GREY_600),
                    ], spacing=2, expand=True)
                ], alignment=ft.MainAxisAlignment.START, spacing=10),
                padding=10,
                border_radius=8,
                on_hover=lambda e: setattr(e.control, "bgcolor", ft.Colors.GREY_100 if e.data == "true" else None) or e.control.update(),
                on_click=make_go_to_detail(item["id"])
            )
        )

    o_xu_huong = ft.Container(
        width=300,
        bgcolor=ft.Colors.WHITE,
        border_radius=15,
        padding=15,
        shadow=ft.BoxShadow(blur_radius=15, color=ft.Colors.BLACK12),
        margin=ft.margin.only(top=20, left=20),
        content=ft.Column(
            controls=xu_huong_controls,
            spacing=10,
            tight=True
        )
    )

    # Căn giữa bảng tin bằng cách dùng một Container bao ngoài chiếm hết chiều rộng của trang
    bo_cuc_giua = ft.Container(
        content=ft.Row([
            ft.Container(
                content=bang_tin,
                width=680
            ),
            o_xu_huong
        ], alignment=ft.MainAxisAlignment.CENTER, vertical_alignment=ft.CrossAxisAlignment.START),
        alignment=ft.Alignment(0, -1), # Căn giữa theo phương ngang, sát trên cùng theo phương dọc
        expand=True # Chiếm toàn bộ không gian còn lại bên dưới Header
    )

    # Trả về đối tượng ft.View hoàn chỉnh
    return ft.View(
        route=page.route,
        bgcolor=ft.Colors.GREY_100,
        controls=[
            tao_header(page), # Thanh tiêu đề ứng dụng
            bo_cuc_giua      # Vùng chứa nội dung chính
        ],
        padding=0,
    )
