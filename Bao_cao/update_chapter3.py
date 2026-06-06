import re

main_path = r'D:\HK2_25_26\nhap mon tri tue nhan tao\py_he_chuyen_gia\Bao_cao\main.tex'

with open(main_path, 'r', encoding='utf-8') as f:
    content = f.read()

app_chapter_start = content.find('\\chapter{XÂY DỰNG ỨNG DỤNG}')
conclusion_start = content.find('\\chapter*{KẾT LUẬN}')

new_app_content = r"""\chapter{XÂY DỰNG ỨNG DỤNG}

\section{Giới thiệu về môi trường, ngôn ngữ cài đặt}
Hệ chuyên gia tư vấn địa điểm ăn uống tại Đồng Tháp được phát triển nhằm hỗ trợ người dùng trong việc tìm kiếm và lựa chọn các địa điểm ẩm thực nổi bật tại địa phương. Dựa trên sở thích cá nhân, thời gian, mức giá và nhiều yếu tố khác, hệ thống sẽ đưa ra các gợi ý phù hợp, giúp người dùng tiết kiệm thời gian tìm kiếm thông tin.

Hệ chuyên gia được lập trình bằng ngôn ngữ Python, sử dụng môi trường phát triển PyCharm và Visual Studio Code – các công cụ hỗ trợ mạnh mẽ cho việc lập trình Python với khả năng biên dịch, chạy thử và gỡ lỗi hiệu quả. Việc triển khai trên hệ điều hành Windows tạo điều kiện thuận lợi cho việc sử dụng phổ biến trong môi trường cá nhân.

Việc lựa chọn Python cho phép hệ thống thừa hưởng đầy đủ các đặc điểm ưu việt như cú pháp đơn giản, dễ đọc, dễ bảo trì và hệ sinh thái thư viện trí tuệ nhân tạo phong phú. Điều này giúp hệ thống có thể triển khai linh hoạt logic mệnh đề phức tạp của cơ sở tri thức một cách nhanh chóng và chính xác.

Đồng thời, giao diện hệ chuyên gia được xây dựng bằng framework Flet, mang lại một giao diện thân thiện, dễ sử dụng. Khả năng tích hợp thông tin đa dạng từ các nguồn đáng tin cậy giúp hệ thống góp phần quảng bá hình ảnh du lịch ẩm thực Đồng Tháp, thu hút du khách và nâng cao chất lượng trải nghiệm của người dùng.

Đặc điểm của ngôn ngữ lập trình Python và Flet:
+ Đơn giản, dễ học.
+ Hướng đối tượng.
+ Mã nguồn mở, cộng đồng hỗ trợ lớn.
+ Xây dựng giao diện đa nền tảng nhanh chóng.
+ Hiệu suất ổn định, linh động.

\section{Giao diện Chương trình hệ chuyên gia tư vấn địa điểm ăn uống ở tỉnh Đồng Tháp}

\subsection{Giao diện chính}
Hệ chuyên gia tư vấn địa điểm ăn uống ở tỉnh Đồng Tháp có giao diện màn hình bắt đầu như sau:
\begin{figure}[H]
    \centering
    \includegraphics[width=0.8\textwidth]{giao_dien_chinh}
    \caption{Giao diện chính}
\end{figure}
\textbf{Nút bắt đầu:} Người dùng chọn nút bắt đầu để đi đến giao diện chính của hệ chuyên gia.

\textbf{Nút thoát:} Người dùng chọn nút thoát và xác nhận thoát khỏi chương trình để đóng ứng dụng.

\subsection{Giao diện hệ chuyên gia}
Sau khi người dùng chọn nút bắt đầu, màn hình sẽ hiển thị giao diện chính của hệ chuyên gia như sau:
\begin{figure}[H]
    \centering
    \includegraphics[width=0.8\textwidth]{giao_dien_tu_van}
    \caption{Giao diện hệ chuyên gia}
\end{figure}
\textbf{Nút Tìm kiếm:} Gợi ý địa điểm phù hợp.

\textbf{Nút Quay lại:} Trở về màn hình chính.

\textbf{Nút Xóa:} Xóa toàn bộ lựa chọn hiện tại.

\textbf{Nút Thoát:} Thoát khỏi hệ thống.

\textbf{Tại Chọn thông tin:} Người dùng cần cung cấp đầy đủ thông tin để hệ chuyên gia tiến hành tư vấn. Các thông tin bao gồm khu vực, loại món, mức giá, đối tượng, thời gian, không gian, vị trí.

Sau khi người dùng đã cung cấp đầy đủ thông tin và chọn nút tìm kiếm, tại mục hình ảnh minh họa sẽ hiển thị ảnh và thông tin về địa điểm theo tiêu chí lựa chọn của người dùng.
\begin{figure}[H]
    \centering
    \includegraphics[width=0.8\textwidth]{giao_dien_ket_qua}
    \caption{Giao diện hiển thị kết quả}
\end{figure}

\subsection{Trường hợp bấm tìm kiếm khi chưa nhấn chọn các mục trong Chọn Thông Tin}
\begin{figure}[H]
    \centering
    \includegraphics[width=0.8\textwidth]{giao_dien_loi_thieu_tt}
    \caption{Trường hợp thiếu thông tin tìm kiếm}
\end{figure}

\subsection{Trường hợp không có kết quả phù hợp}
\begin{figure}[H]
    \centering
    \includegraphics[width=0.8\textwidth]{giao_dien_khong_ket_qua}
    \caption{Trường hợp không có kết quả phù hợp}
\end{figure}

\subsection{Giao diện hướng dẫn sử dụng}
Khi chọn Hướng dẫn sử dụng, một form mới sẽ hiện ra hiển thị các điều khoản chi tiết, giúp người dùng dễ dàng tham khảo mà không làm gián đoạn quá trình sử dụng hệ chuyên gia, tạo trải nghiệm thuận tiện và liền mạch hơn.
\begin{figure}[H]
    \centering
    \includegraphics[width=0.8\textwidth]{giao_dien_huong_dan}
    \caption{Giao diện hướng dẫn sử dụng}
\end{figure}

\subsection{Giao diện liên hệ}
Khi chọn Liên hệ, một form mới sẽ hiển thị thông tin liên lạc, giúp người dùng dễ dàng tra cứu mà không ảnh hưởng đến quá trình sử dụng hệ chuyên gia, đảm bảo giao diện thân thiện và tiện lợi hơn.
\begin{figure}[H]
    \centering
    \includegraphics[width=0.8\textwidth]{giao_dien_lien_he}
    \caption{Giao diện liên hệ}
\end{figure}

\subsection{Giao diện Điều khoản sử dụng}
Khi chọn Điều khoản sử dụng, một form mới sẽ hiện lên giúp người dùng xem thông tin về chính sách sử dụng, đảm bảo giao diện thân thiện và tránh làm gián đoạn quá trình sử dụng hệ chuyên gia, giúp người dùng không phải thao tác lại từ đầu.
\begin{figure}[H]
    \centering
    \includegraphics[width=0.8\textwidth]{giao_dien_dieu_khoan}
    \caption{Giao diện Điều khoản sử dụng}
\end{figure}

"""

new_content = content[:app_chapter_start] + new_app_content + content[conclusion_start:]

with open(main_path, 'w', encoding='utf-8') as f:
    f.write(new_content)

print("Successfully replaced Chapter 3 content according to mau2.pdf style.")
