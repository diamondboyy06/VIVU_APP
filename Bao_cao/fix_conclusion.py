import re

main_path = r'D:\HK2_25_26\nhap mon tri tue nhan tao\py_he_chuyen_gia\Bao_cao\main.tex'

with open(main_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Search for the start of the conclusion section
conclusion_start = content.find('\\chapter*{KẾT LUẬN}')
if conclusion_start == -1:
    conclusion_start = content.find('\\chapter{KẾT LUẬN}')

if conclusion_start != -1:
    new_conclusion = r"""\chapter*{KẾT LUẬN}
\addcontentsline{toc}{chapter}{KẾT LUẬN}

\section{Kết quả đạt được}
Trải qua quá trình nghiên cứu và thực hiện đề tài, nhóm đã hoàn thành mục tiêu xây dựng hệ chuyên gia tư vấn địa điểm ăn uống tại khu vực Đồng Tháp mới. Hệ thống đã xây dựng được một cơ sở tri thức vững chắc bao gồm 200 địa điểm ẩm thực đặc sắc được phân loại khoa học theo các tiêu chí như khu vực địa lý, mức giá, loại món ăn, không gian và đối tượng khách hàng. Đồng thời, bộ máy suy diễn logic dựa trên các luật mệnh đề đã được lập trình hoàn chỉnh bằng ngôn ngữ Python, cho phép xử lý nhanh chóng các yêu cầu từ phía người dùng để đưa ra gợi ý chính xác. Giao diện ứng dụng được thiết kế trực quan bằng framework Flet, mang lại trải nghiệm tương tác hiện đại và thân thiện. Kết quả này không chỉ minh chứng cho việc áp dụng hiệu quả lý thuyết môn học Nhập môn Trí tuệ nhân tạo vào thực thi thực tế mà còn góp phần quảng bá các giá trị ẩm thực phong phú của địa phương đến với thực khách và du khách thập phương một cách chuyên nghiệp và hiệu quả.

\section{Hạn chế}
Mặc dù đã đạt được những kết quả khả quan ban đầu, hệ thống vẫn tồn tại một số hạn chế nhất định cần được khắc phục trong thời gian tới. Trước hết, do giới hạn về thời gian và nguồn lực, cơ sở dữ liệu hiện tại mới chỉ dừng lại ở 200 địa điểm tiêu biểu, chưa bao phủ toàn bộ bức tranh ẩm thực đa dạng của tỉnh Đồng Tháp. Thứ hai, cơ chế suy diễn của hệ thống hiện tại đang sử dụng logic mệnh đề cứng (crisp logic), dẫn đến việc đối khớp yêu cầu phải hoàn toàn chính xác theo các mã ký hiệu đã định nghĩa, chưa có khả năng xử lý các yêu cầu mang tính định tính, mập mờ hoặc mang tính cảm tính của người dùng như "không gian hơi lãng mạn" hay "giá cả tương đối rẻ". Ngoài ra, hệ thống vẫn còn thiếu hụt hình ảnh minh họa thực tế cho một số địa điểm, làm giảm đi tính sinh động và sức thuyết phục trong quá trình tư vấn. Cuối cùng, ứng dụng hiện chưa được tích hợp các tính năng nâng cao như định vị GPS hay bản đồ số trực tuyến để hướng dẫn đường đi trực tiếp cho người dùng.

\section{Hướng phát triển}
Trong giai đoạn tiếp theo, nhóm định hướng sẽ mở rộng và nâng cấp hệ chuyên gia theo nhiều hướng khác nhau để nâng cao chất lượng dịch vụ. Đầu tiên, nhóm sẽ tiến hành cập nhật liên tục và mở rộng quy mô cơ sở tri thức, không chỉ tăng số lượng địa điểm mà còn tích hợp thêm các tính năng đánh giá (rating) và bình luận (comment) từ phía cộng đồng người dùng để dữ liệu trở nên khách quan hơn. Một hướng phát triển trọng tâm khác là nghiên cứu và ứng dụng lý thuyết logic mờ (Fuzzy Logic) vào bộ máy suy diễn, giúp hệ thống có khả năng đưa ra những gợi ý linh hoạt và thông minh hơn đối với những yêu cầu không rõ ràng. Về mặt tính năng, việc tích hợp API bản đồ như Google Maps hoặc OpenStreetMap là ưu tiên hàng đầu để người dùng có thể xác định vị trí và tìm đường đi một cách thuận tiện nhất. Nhóm cũng dự kiến sẽ phát triển ứng dụng lên nền tảng di động và web để người dùng có thể truy cập mọi lúc mọi nơi. Việc tích hợp một trợ lý ảo thông minh sử dụng công nghệ xử lý ngôn ngữ tự nhiên sẽ là mục tiêu dài hạn để hệ thống thực sự trở thành một người bạn đồng hành tin cậy cho mọi thực khách.

\chapter*{TÀI LIỆU THAM KHẢO}
\addcontentsline{toc}{chapter}{TÀI LIỆU THAM KHẢO}
\begin{enumerate}[label=[\arabic*]]
    \item ThS. Nguyễn Hữu Duyệt – ThS. Lê Minh Thư, \textit{Bài giảng Trí tuệ nhân tạo}.
    \item ThS. Lê Minh Thư – ThS. Nguyễn Thị Mỹ Dung, \textit{Bài giảng Ngôn ngữ lập trình Java}.
    \item GS.TS. Nguyễn Thanh Thủy, \textit{Nhập môn Trí tuệ nhân tạo}, Nhà xuất bản Giáo dục.
    \item Flet Documentation, \textit{https://flet.dev/docs/}.
\end{enumerate}
"""
    # Replace from conclusion_start to the end, but make sure to keep \end{document}
    new_content = content[:conclusion_start] + new_conclusion + "\n\\end{document}"
    with open(main_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    print('Successfully updated Conclusion and References.')
else:
    print('Target not found.')
