import re

main_path = r'D:\HK2_25_26\nhap mon tri tue nhan tao\py_he_chuyen_gia\Bao_cao\main.tex'

with open(main_path, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Extract Preamble and Title Page (everything before Chapter 1)
preamble_end = content.find('\\chapter{TỔNG QUAN}')
preamble = content[:preamble_end]

# 2. Extract Chapter 1
ch2_start = content.find('\\chapter{XÂY DỰNG HỆ CHUYÊN GIA}')
ch1_content = content[preamble_end:ch2_start]

# 3. Extract Chapter 2 parts
# 3.1 Giới thiệu tổng quan (from ch2_start to Thu thập tri thức)
sec_thu_thap_start = content.find('\\section{Thu thập tri thức chuyên gia}')
ch2_sec1 = content[ch2_start:sec_thu_thap_start]

# 3.2 Thu thập tri thức chuyên gia (200 locations)
ch3_start = content.find('\\chapter{XÂY DỰNG TẬP LUẬT VÀ SỰ KIỆN}')
ch2_sec2 = content[sec_thu_thap_start:ch3_start]
# Convert ch2_sec2 into a section if it was a chapter? No, it's already a section.

# 3.3 Xây dựng tập luật và sự kiện (from ch3_start to Chapter 4 or 5)
ch4_start = content.find('\\chapter{CÀI ĐẶT CHƯƠNG TRÌNH}')
ch3_content = content[ch3_start:ch4_start]
# We need to change \chapter{XÂY DỰNG TẬP LUẬT VÀ SỰ KIỆN} to \section{Xây dựng tập luật và sự kiện}
ch3_content = ch3_content.replace('\\chapter{XÂY DỰNG TẬP LUẬT VÀ SỰ KIỆN}', '\\section{Xây dựng tập luật và sự kiện}')

# 4. Extract Chapter 3 (Xây dựng ứng dụng)
ch5_start = content.find('\\chapter{XÂY DỰNG ỨNG DỤNG}')
# The old Chapter 5 becomes Chapter 3
ch5_content = content[ch5_start:]
# Remove Conclusion from ch5_content to handle it separately
conclusion_start = ch5_content.find('\\chapter{KẾT LUẬN}')
ch_ung_dung = ch5_content[:conclusion_start]
ch_ung_dung = ch_ung_dung.replace('\\chapter{XÂY DỰNG ỨNG DỤNG}', '\\chapter{CHƯƠNG 3: XÂY DỰNG ỨNG DỤNG}')

# 5. Extract Conclusion and organize into sections
old_conclusion = ch5_content[conclusion_start:]
# Clean up end document
end_doc_pos = old_conclusion.find('\\end{document}')
conclusion_text = old_conclusion[:end_doc_pos]

new_conclusion = "\\chapter*{KẾT LUẬN}\n\\addcontentsline{toc}{chapter}{KẾT LUẬN}\n"
new_conclusion += "\\section{Kết quả đạt được}\nHệ thống đã hoàn thành việc xây dựng cơ sở tri thức với 200 địa điểm ăn uống tại Đồng Tháp và bộ máy suy diễn logic mạnh mẽ. Ứng dụng cung cấp giao diện trực quan, giúp người dùng dễ dàng tìm kiếm địa điểm theo nhu cầu cá nhân.\n\n"
new_conclusion += "\\section{Hạn chế}\nSố lượng hình ảnh minh họa cho các địa điểm chưa được cập nhật đầy đủ. Cơ chế suy diễn hiện tại chỉ dựa trên logic mệnh đề cứng, chưa áp dụng logic mờ để xử lý các yêu cầu mang tính định tính cao của người dùng.\n\n"
new_conclusion += "\\section{Hướng phát triển}\nTrong tương lai, nhóm dự định tích hợp bản đồ Google Maps trực tuyến, bổ sung tính năng bình luận và đánh giá từ cộng đồng, đồng thời phát triển thuật toán suy diễn mờ để đưa ra gợi ý thông minh hơn.\n\n"

# 6. References
references = "\\chapter*{TÀI LIỆU THAM KHẢO}\n\\addcontentsline{toc}{chapter}{TÀI LIỆU THAM KHẢO}\n"
references += "\\begin{enumerate}[label=[\\arabic*]]\n"
references += "    \\item GS.TS. Nguyễn Thanh Thủy, \\textit{Nhập môn Trí tuệ nhân tạo}, Nhà xuất bản Giáo dục.\n"
references += "    \\item Flet Documentation, \\textit{https://flet.dev/docs/}.\n"
references += "    \\item Python Software Foundation, \\textit{https://www.python.org/}.\n"
references += "\\end{enumerate}\n\n"

# 7. Assemble
new_main = preamble + ch1_content + ch2_sec1 + ch2_sec2 + ch3_content + ch_ung_dung + new_conclusion + references + "\\end{document}"

with open(main_path, 'w', encoding='utf-8') as f:
    f.write(new_main)
print("Successfully reorganized structure.")
