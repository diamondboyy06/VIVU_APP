import flet as ft
from components.header import tao_header
from expert_system import ExpertSystem
from components.post_card import tao_bai_dang_fb

def RecommendView(page: ft.Page):
    """
    View cung cấp tính năng gợi ý địa điểm dựa trên Hệ chuyên gia.
    Người dùng chọn các tiêu chí (Khu vực, Món ăn, Giá...) để nhận gợi ý phù hợp.
    """
    es = ExpertSystem()
    
    # Từ điển lưu trữ các dropdown để truy xuất giá trị khi nhấn tìm kiếm
    dropdowns = {}
    
    # Container chứa danh sách kết quả sau khi suy diễn
    results_container = ft.Column(spacing=20, expand=True)
    
    # Danh sách cuộn độc lập cho vùng hiển thị kết quả
    scrollable_results = ft.ListView(
        expand=True, 
        spacing=20, 
        padding=20,
        controls=[
            ft.Row([
                ft.Text("🌟 Kết quả gợi ý sẽ hiển thị tại đây", size=18, color=ft.Colors.GREY_400, weight="bold")
            ], alignment=ft.MainAxisAlignment.CENTER),
            results_container
        ]
    )
    
    def update_results(e=None):
        """Xử lý logic khi người dùng nhấn nút Tìm kiếm gợi ý."""
        # 1. Thu thập các tiêu chí đã chọn (loại bỏ tiêu chí trống)
        valid_choices = {}
        for category, dd in dropdowns.items():
            if dd.value:
                valid_choices[category] = dd.value
        
        # Xóa kết quả cũ
        results_container.controls.clear()
        
        # Yêu cầu người dùng chọn ít nhất một mục
        if not valid_choices:
            results_container.controls.append(
                ft.Row([
                    ft.Container(
                        content=ft.Text("⚠️ Vui lòng chọn ít nhất một tiêu chí để nhận gợi ý.", 
                                       color=ft.Colors.ORANGE_800, weight="bold"),
                        padding=20, bgcolor=ft.Colors.ORANGE_50, border_radius=10,
                    )
                ], alignment=ft.MainAxisAlignment.CENTER)
            )
            page.update()
            return
        
        # 2. Hiển thị trạng thái đang xử lý (Loading)
        results_container.controls.append(
            ft.Row([
                ft.ProgressRing(color=ft.Colors.ORANGE_800), 
                ft.Text(" Đang tìm kiếm địa điểm phù hợp...")
            ], alignment=ft.MainAxisAlignment.CENTER)
        )
        page.update()

        # 3. Gọi Hệ chuyên gia để thực hiện suy diễn (Inference)
        recommended_places = es.recommend(valid_choices)
        
        # Làm mới lại vùng kết quả
        results_container.controls.clear()
        
        # Trường hợp không tìm thấy kết quả nào khớp với tập luật
        if not recommended_places:
            results_container.controls.append(
                ft.Row([
                    ft.Container(
                        content=ft.Column([
                            ft.Icon(ft.Icons.SEARCH_OFF, size=50, color=ft.Colors.GREY_400),
                            ft.Text("Rất tiếc! Không tìm thấy địa điểm nào phù hợp hoàn toàn.", 
                                    color=ft.Colors.GREY_600, size=16)
                        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                        padding=40
                    )
                ], alignment=ft.MainAxisAlignment.CENTER)
            )
        else:
            # Thông báo số lượng kết quả tìm thấy
            results_container.controls.append(
                ft.Row([
                    ft.Text(f"🎯 Tìm thấy {len(recommended_places)} địa điểm khớp 100% với yêu cầu:", 
                            size=18, weight="bold", color=ft.Colors.GREEN_800)
                ], alignment=ft.MainAxisAlignment.CENTER)
            )
            
            # Hiển thị từng địa điểm kèm giải thích từ Hệ chuyên gia
            for p in recommended_places:
                # Thông tin suy diễn từ tập luật logic
                logic_rule_content = p.get("logic_rule", "Chưa có dữ liệu logic.")
                natural_rule_content = p.get("natural_rule", "Chưa có diễn giải.")
                
                # Khung hiển thị giải thích (Explainability)
                logic_box = ft.Container(
                    content=ft.Column([
                        # Phần logic thô
                        ft.Row([
                            ft.Icon(ft.Icons.AUTO_AWESOME, size=18, color=ft.Colors.BLUE_800),
                            ft.Text("HỆ CHUYÊN GIA SUY DIỄN:", weight="bold", size=13, color=ft.Colors.BLUE_900)
                        ], spacing=10),
                        ft.Container(
                            content=ft.Text(logic_rule_content, size=14, color=ft.Colors.BLUE_GREY_900, weight="bold"),
                            padding=ft.padding.only(left=28)
                        ),
                        
                        ft.Divider(height=1, color=ft.Colors.BLUE_100),
                        
                        # Phần diễn giải ngôn ngữ tự nhiên
                        ft.Row([
                            ft.Icon(ft.Icons.CHAT_BUBBLE_OUTLINE, size=18, color=ft.Colors.GREEN_800),
                            ft.Text("DIỄN GIẢI:", weight="bold", size=13, color=ft.Colors.GREEN_900)
                        ], spacing=10),
                        ft.Container(
                            content=ft.Text(natural_rule_content, size=14, color=ft.Colors.BLACK87, italic=True),
                            padding=ft.padding.only(left=28)
                        )
                    ], spacing=10),
                    padding=20,
                    bgcolor=ft.Colors.BLUE_50,
                    border_radius=15,
                    border=ft.border.all(1, ft.Colors.BLUE_200),
                    width=680,
                    margin=ft.margin.only(bottom=10)
                )
                
                # Hiển thị giải thích kèm với bài đăng tương ứng
                results_container.controls.append(
                    ft.Column([
                        ft.Row([logic_box], alignment=ft.MainAxisAlignment.CENTER),
                        ft.Row([tao_bai_dang_fb(p, page)], alignment=ft.MainAxisAlignment.CENTER)
                    ], spacing=0)
                )
        
        # Cuộn lên đầu trang kết quả sau khi tìm kiếm
        scrollable_results.scroll_to(offset=0, duration=500)
        page.update()

    def clear_filters(e):
        """Đặt lại toàn bộ các ô chọn về mặc định và xóa kết quả cũ."""
        for dd in dropdowns.values():
            dd.value = ""
        results_container.controls.clear()
        results_container.controls.append(
            ft.Row([
                ft.Text("🌟 Kết quả gợi ý sẽ hiển thị tại đây", size=18, color=ft.Colors.GREY_400, weight="bold")
            ], alignment=ft.MainAxisAlignment.CENTER)
        )
        page.update()

    def create_dropdown(label, category, icon_name):
        """Hàm trợ giúp tạo ô chọn lọc thông tin (Dropdown) cho Sidebar."""
        options = es.get_options(category)
        
        # Thêm tùy chọn mặc định là "Tất cả"
        dropdown_options = [ft.dropdown.Option("", f"-- Tất cả {label} --")]
        
        for opt in options:
            display_text = opt['name']
            # Hiển thị thêm mô tả nếu cần (ví dụ cho Khoảng giá)
            if opt.get('desc') and category in ['X', 'T']:
                display_text = f"{opt['name']} ({opt['desc']})"
            
            dropdown_options.append(ft.dropdown.Option(opt['id'], display_text))

        dd = ft.Dropdown(
            label=label,
            width=220,
            options=dropdown_options,
            bgcolor=ft.Colors.WHITE,
            text_size=14,
        )
        dropdowns[category] = dd
        
        return ft.Row([
            ft.Icon(icon_name, color=ft.Colors.ORANGE_700, size=20),
            dd
        ], spacing=10)

    # ========================================================
    # GIAO DIỆN CHÍNH (SIDEBAR + NỘI DUNG KẾT QUẢ)
    # ========================================================
    sidebar = ft.Container(
        width=300,
        bgcolor=ft.Colors.WHITE,
        padding=25,
        border_radius=ft.border_radius.only(top_right=20, bottom_right=20),
        shadow=ft.BoxShadow(blur_radius=15, color=ft.Colors.BLACK12),
        content=ft.Column([
            ft.Text("BỘ LỌC GỢI Ý", size=22, weight="bold", color=ft.Colors.ORANGE_900),
            ft.Text("Chọn tiêu chí bạn mong muốn", size=12, color=ft.Colors.GREY_600),
            ft.Divider(height=20),
            
            # Danh sách các tiêu chí hệ chuyên gia
            create_dropdown("Khu vực", "P", ft.Icons.LOCATION_ON),
            create_dropdown("Loại món", "M", ft.Icons.RESTAURANT),
            create_dropdown("Mức giá", "X", ft.Icons.MONEY),
            create_dropdown("Đối tượng", "G", ft.Icons.PEOPLE),
            create_dropdown("Thời gian", "T", ft.Icons.ACCESS_TIME),
            create_dropdown("Không gian", "K", ft.Icons.BEDROOM_PARENT),
            create_dropdown("Vị trí", "V", ft.Icons.STREETVIEW),
            
            ft.Container(height=10),
            
            # Nút kích hoạt quá trình tìm kiếm
            ft.ElevatedButton(
                content=ft.Row([
                    ft.Icon(ft.Icons.SEARCH, color=ft.Colors.WHITE),
                    ft.Text("TÌM KIẾM NGAY", weight="bold", color=ft.Colors.WHITE),
                ], alignment=ft.MainAxisAlignment.CENTER),
                on_click=update_results,
                bgcolor=ft.Colors.ORANGE_800,
                height=50,
                style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=10))
            ),
            
            # Nút xóa bộ lọc
            ft.TextButton(
                content=ft.Row([
                    ft.Icon(ft.Icons.RESTART_ALT, color=ft.Colors.GREY_700),
                    ft.Text("XÓA BỘ LỌC", weight="bold", color=ft.Colors.GREY_700),
                ], alignment=ft.MainAxisAlignment.CENTER),
                on_click=clear_filters,
            ),
        ], spacing=15, scroll=ft.ScrollMode.AUTO)
    )

    # Bố cục theo hàng: Sidebar bên trái, Kết quả bên phải
    main_layout = ft.Column([
        tao_header(page),
        ft.Row([
            sidebar,
            ft.VerticalDivider(width=1, color=ft.Colors.TRANSPARENT),
            ft.Container(content=scrollable_results, expand=True)
        ], expand=True, spacing=0)
    ], expand=True, spacing=0)

    return ft.View(
        route="/recommend",
        bgcolor=ft.Colors.GREY_100,
        controls=[main_layout],
        padding=0
    )
