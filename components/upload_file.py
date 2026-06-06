import flet as ft

def main(page: ft.Page):
    """
    Hàm demo/kiểm tra chức năng chọn file (FilePicker) trong Flet.
    Cung cấp các ví dụ về chọn file, lưu file và chọn thư mục.
    """
    
    # 1. Xử lý chọn một hoặc nhiều file
    async def handle_pick_files(e: ft.Event[ft.Button]):
        # Mở hộp thoại chọn file
        files = await ft.FilePicker().pick_files(allow_multiple=True)
        # Hiển thị tên các file đã chọn hoặc thông báo nếu hủy
        selected_files.value = (
            ", ".join(map(lambda f: f.name, files)) if files else "Đã hủy chọn!"
        )
        selected_files.update()

    # 2. Xử lý lưu một file mới
    async def handle_save_file(e: ft.Event[ft.Button]):
        # Mở hộp thoại lưu file (Không hỗ trợ trên nền tảng Web)
        save_file_path.value = await ft.FilePicker().save_file()
        save_file_path.update()

    # 3. Xử lý lấy đường dẫn của một thư mục
    async def handle_get_directory_path(e: ft.Event[ft.Button]):
        # Mở hộp thoại chọn thư mục (Không hỗ trợ trên nền tảng Web)
        directory_path.value = await ft.FilePicker().get_directory_path()
        directory_path.update()

    # Thêm các thành phần điều khiển vào trang
    page.add(
        # Nhóm chức năng Chọn file
        ft.Row(
            controls=[
                ft.Button(
                    content="Chọn file (Pick files)",
                    icon=ft.Icons.UPLOAD_FILE,
                    on_click=handle_pick_files,
                ),
                selected_files := ft.Text("Chưa chọn file nào"),
            ]
        ),
        
        # Nhóm chức năng Lưu file
        ft.Row(
            controls=[
                ft.Button(
                    content="Lưu file (Save file)",
                    icon=ft.Icons.SAVE,
                    on_click=handle_save_file,
                    disabled=page.web, # Vô hiệu hóa nếu chạy trên trình duyệt
                ),
                save_file_path := ft.Text("Chưa có đường dẫn lưu"),
            ]
        ),
        
        # Nhóm chức năng Chọn thư mục
        ft.Row(
            controls=[
                ft.Button(
                    content="Mở thư mục (Open directory)",
                    icon=ft.Icons.FOLDER_OPEN,
                    on_click=handle_get_directory_path,
                    disabled=page.web, # Vô hiệu hóa nếu chạy trên trình duyệt
                ),
                directory_path := ft.Text("Chưa chọn thư mục nào"),
            ]
        ),
    )
