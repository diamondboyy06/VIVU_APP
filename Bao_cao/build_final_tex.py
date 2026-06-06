import csv
import re

# Paths
csv_path = r'D:\HK2_25_26\nhap mon tri tue nhan tao\py_he_chuyen_gia\locations.csv'
tapluat_path = r'D:\HK2_25_26\nhap mon tri tue nhan tao\py_he_chuyen_gia\tapLuat.txt'
main_path = r'D:\HK2_25_26\nhap mon tri tue nhan tao\py_he_chuyen_gia\Bao_cao\main.tex'

# 1. Load Locations (Tri thuc)
locations_list = []
with open(csv_path, 'r', encoding='utf-8') as f:
    reader = csv.reader(f, delimiter=';')
    for row in reader:
        if len(row) >= 12:
            locations_list.append({
                'qid': row[0].strip(),
                'name': row[1].strip(),
                'address': row[2].strip(),
                'desc': row[11].strip()
            })

# 2. Load Rules
with open(tapluat_path, 'r', encoding='utf-8') as f:
    raw_rules = f.read().strip().split('\n')

formatted_rules = ""
for line in raw_rules:
    line = line.strip()
    if not line: continue
    if re.match(r'^\d+\.', line):
        num = line[:line.find('.')+1]
        text = line[line.find('.')+1:].strip()
        formatted_rules += f"\\textbf{{{num}}} {text}\n\n"
    elif '→' in line or '∧' in line:
        logic = line.replace('∧', '\\wedge').replace('→', '\\to')
        formatted_rules += f"${logic}$\n\n"

# 3. Build LaTeX Content
latex_content = r"""\documentclass[12pt,a4paper]{report}
\usepackage[utf8]{vietnam}
\usepackage[top=2cm, bottom=2cm, left=3cm, right=2cm]{geometry}
\usepackage{graphicx}
\graphicspath{{image/}}
\usepackage{indentfirst}
\usepackage{titlesec}
\usepackage{listings}
\usepackage{color}
\usepackage{hyperref}
\usepackage{tikz} 
\usepackage{float} 
\usepackage{setspace}
\usepackage{amsmath}
\usepackage{amsfonts}
\usepackage{amssymb}
\usepackage{enumitem}
\usetikzlibrary{calc}

% Cấu hình hiển thị code
\definecolor{dkgreen}{rgb}{0,0.6,0}
\definecolor{gray}{rgb}{0.5,0.5,0.5}
\definecolor{mauve}{rgb}{0.58,0,0.82}
\lstset{frame=tb,
  language=Python,
  aboveskip=3mm,
  belowskip=3mm,
  showstringspaces=false,
  columns=flexible,
  basicstyle={\small\ttfamily},
  numbers=left,
  numberstyle=\tiny\color{gray},
  keywordstyle=\color{blue},
  commentstyle=\color{dkgreen},
  stringstyle=\color{mauve},
  breaklines=true,
  breakatwhitespace=true,
  tabsize=3
}

\titleformat{\chapter}[display]
  {\normalfont\bfseries\centering}{CHƯƠNG \thechapter}{10pt}{\Large\MakeUppercase}
\titlespacing*{\chapter}{0pt}{-20pt}{20pt}

\onehalfspacing

\begin{document}

% --- TRANG BÌA ---
\begin{titlepage}
\begin{tikzpicture}[remember picture, overlay]
    \draw[line width = 2pt, color=blue] ($(current page.north west) + (2.0cm,-2.0cm)$) rectangle ($(current page.south east) + (-1.0cm,2.0cm)$);
    \draw[line width = 1pt, color=blue] ($(current page.north west) + (2.15cm,-2.15cm)$) rectangle ($(current page.south east) + (-1.15cm,2.15cm)$);
\end{tikzpicture}
\begin{center}
    {\large TRƯỜNG ĐẠI HỌC ĐỒNG THÁP} \\
    \vspace{0.2cm}
    {\large \textbf{KHOA CÔNG NGHỆ - KỸ THUẬT}} \\
    \vspace{1.5cm}
    \includegraphics[width=4cm]{logo} 
    \vspace{1.0cm}
    {\Large BÁO CÁO BÀI TẬP LỚN MÔN HỌC} \\
    \vspace{0.3cm}
    {\Large \textbf{NHẬP MÔN TRÍ TUỆ NHÂN TẠO}} \\
    \vspace{1.5cm}
    {\large Đề tài} \\
    \vspace{0.5cm}
    {\huge \textbf{XÂY DỰNG HỆ CHUYÊN GIA TƯ VẤN ĐỊA ĐIỂM ĂN UỐNG TẠI ĐỒNG THÁP}} \\
    \vspace{3.5cm}
    \begin{table}[H]
        \centering
        \begin{tabular}{l}
            \large \textbf{Họ Tên: Lê Tuấn Kiệt} \\
            \large \textbf{MSSV: 0024417193} \\
            \large \textbf{Lớp: ĐHCNTT24B-IT} \\
        \end{tabular}
    \end{table}
    \vfill
    {\large \textbf{GVHD: ThS. Lê Minh Thư}} \\
    \vspace{1.5cm}
    {\large Đồng Tháp, năm 2026}
\end{center}
\end{titlepage}

\clearpage
\pagenumbering{roman}
\tableofcontents
\newpage
\listoffigures
\newpage
\pagenumbering{arabic}

\chapter{TỔNG QUAN}
\section{Giới thiệu về đề tài}
Tiền Giang và Đồng Tháp, hai mảnh đất trù phú của vùng đồng bằng sông Cửu Long, từ lâu đã nổi tiếng với bề dày văn hóa và bản đồ ẩm thực vô cùng phong phú. Việc sáp nhập hai tỉnh này để tạo thành một tỉnh "Đồng Tháp mới" không chỉ mở ra không gian phát triển rộng lớn về mặt kinh tế - xã hội mà còn tạo nên sự giao thoa ẩm thực đặc sắc. Giờ đây, trên cùng một địa bàn hành chính, thực khách có thể thưởng thức sự kết hợp hài hòa giữa đặc sản miệt vườn Tiền Giang như Hủ tiếu Mỹ Tho, hải sản Gò Công với những hương vị đậm đà xứ sen hồng Đồng Tháp như Lẩu mắm Cao Lãnh, hủ tiếu Sa Đéc hay nem Lai Vung.

Tuy nhiên, chính sự đa dạng và phong phú này lại đặt ra một thách thức không nhỏ. Số lượng quán ăn, nhà hàng và các món đặc sản trải dài trên một diện tích rộng lớn khiến không gian trạng thái tìm kiếm trở nên khổng lồ. Người dân địa phương và đặc biệt là khách du lịch thường xuyên gặp khó khăn trong việc lựa chọn địa điểm ăn uống phù hợp với nhu cầu cá nhân. Các yếu tố như vị trí địa lý, khẩu vị, túi tiền, không gian hay thời gian trong ngày tạo thành một bài toán tổ hợp phức tạp mà việc tìm kiếm thủ công hay qua các công cụ truyền thống chưa thể giải quyết triệt để và mang tính cá nhân hóa cao.

Nhằm giải quyết vấn đề trên, nhóm chúng em quyết định chọn đề tài "Xây dựng hệ chuyên gia tư vấn địa điểm đi ăn ở Đồng Tháp mới". Bằng cách ứng dụng lý thuyết nền tảng của Trí tuệ nhân tạo, cụ thể là các kỹ thuật thu nhận tri thức chuyên gia và cơ chế suy diễn logic, hệ thống được thiết kế để hoạt động như một "chuyên gia ẩm thực" ảo. Thông qua việc tiếp nhận các yêu cầu đầu vào, máy suy diễn sẽ xử lý và đối khớp với các tập luật trong cơ sở tri thức để đưa ra những gợi ý địa điểm ăn uống chính xác, phù hợp và nhanh chóng nhất. Đề tài không chỉ mang ý nghĩa thực tiễn trong việc áp dụng hiệu quả lý thuyết môn học Nhập môn Trí tuệ nhân tạo, mà còn góp phần quảng bá, thúc đẩy sự phát triển mạnh mẽ của ngành du lịch ẩm thực tại địa phương trong bối cảnh mới.

\section{Nội dung thực hiện}
Nhóm sẽ tiến hành xây dựng hệ chuyên gia tư vấn các địa điểm đi ăn được lập trình bằng ngôn ngữ Python trên công cụ Pycharm. Gồm các nội dung như sau:
\begin{itemize}
    \item Tìm kiếm thông tin về những địa điểm đi ăn tại tỉnh Đồng Tháp.
    \item Xây dựng tập luật và sự kiện.
    \item Lập trình giao diện và bộ máy suy diễn.
\end{itemize}

\section{Dự kiến kết quả đạt được}
Một phần mềm hoàn chỉnh có khả năng hoạt động như nhân viên tư vấn - đưa ra lời khuyên chính xác dựa trên các truy vấn đầu vào.

\chapter{XÂY DỰNG HỆ CHUYÊN GIA}
\section{Giới thiệu tổng quan về hệ chuyên gia}
Một hệ chuyên gia kiểu mẫu gồm bảy thành phần cơ bản như sau:
\begin{figure}[H]
    \centering
    \includegraphics[width=0.8\textwidth]{hinh21} 
    \caption{Sơ đồ cấu trúc hệ chuyên gia}
\end{figure}
\begin{itemize}
    \item \textbf{Cơ sở tri thức:} Gồm các phần tử (hay đơn vị) tri thức, thông thường được gọi là luật (rule), được tổ chức như một cơ sở dữ liệu.
    \item \textbf{Máy suy diễn:} Công cụ (chương trình, hay bộ xử lý) tạo ra sự suy luận bằng cách quyết định xem những luật nào sẽ làm thỏa mãn các sự kiện, các đối tượng,... chọn ưu tiên các luật thỏa mãn, thực hiện các luật có tính ưu tiên cao nhất.
    \item \textbf{Lịch công việc:} Danh sách các luật ưu tiên do máy suy diễn tạo ra thỏa mãn các sự kiện, các đối tượng có mặt trong bộ nhớ làm việc.
    \item \textbf{Bộ nhớ làm việc:} Cơ sở dữ liệu toàn cục chứa các sự kiện phục vụ cho các luật.
    \item \textbf{Khả năng giải thích:} Giải nghĩa cách lập luận của hệ thống cho người sử dụng.
    \item \textbf{Khả năng thu nhận tri thức:} Cho phép người sử dụng bổ sung các tri thức vào hệ thống một cách tự động thay vì tiếp nhận tri thức bằng cách mã hoá tri thức một cách tường minh. Khả năng thu nhận tri thức là yếu tố mặc nhiên của nhiều hệ chuyên gia.
    \item \textbf{Giao diện người sử dụng:} Là nơi người sử dụng và hệ chuyên gia trao đổi với nhau.
\end{itemize}
Cơ sở tri thức còn được gọi là bộ nhớ sản xuất trong hệ chuyên gia. Trong một cơ sở tri thức, người ta thường phân biệt hai loại tri thức là tri thức phán đoán và tri thức thực hành.
\begin{figure}[H]
    \centering
    \includegraphics[width=0.8\textwidth]{hinh22} 
    \caption{Sơ đồ cấu trúc cơ bản của một Hệ chuyên gia}
\end{figure}
\begin{itemize}
    \item \textbf{Tri thức phán đoán:} Mô tả các tình huống đã được thiết lập hoặc sẽ được thiết lập.
    \item \textbf{Tri thức thực hành:} Thể hiện những hậu quả rút ra hay những thao tác cần phải hoàn thiện khi một tình huống đã được thiết lập hoặc sẽ được thiết lập trong lĩnh vực đang xét. Các tri thức thực hành thường được thể hiện bởi các biểu thức dễ hiểu và dễ triển khai thao tác đối với người sử dụng.
\end{itemize}
$\rightarrow$ Từ việc phân biệt hai loại tri thức, người ta nói máy suy diễn là công cụ triển khai các cơ chế (hay kỹ thuật) tổng quát để tổ hợp các tri thức phán đoán và các tri thức thực hành.

\section{Thu thập tri thức chuyên gia}
Tri thức chuyên gia của hệ thống được thu thập bằng cách tổng hợp danh sách địa điểm ăn uống và chuẩn hóa theo các thuộc tính: khu vực, loại món, mức giá, đối tượng phù hợp, thời gian phục vụ, không gian và vị trí. Dữ liệu được mã hóa thành các ký hiệu (P, M, X, G, T, K, V) và liên kết với mã địa điểm Q để hình thành tập luật suy diễn. Dưới đây là danh sách 200 địa điểm tiêu biểu:

\begin{itemize}
"""

for loc in locations_list:
    latex_content += f"    \\item \\textbf{{{loc['name']}:}}\n"
    latex_content += f"    \\begin{{figure}}[H]\n"
    latex_content += f"        \\centering\n"
    latex_content += f"        \\includegraphics[width=0.8\\textwidth]{{{loc['qid']}}}\n"
    latex_content += f"        \\caption{{{loc['name']}}}\n"
    latex_content += f"    \\end{{figure}}\n"
    latex_content += f"    {loc['desc']} Địa chỉ: {loc['address']}.\n\n"

latex_content += r"""\end{itemize}

\section{Xây dựng tập luật và sự kiện}

\subsection{Hệ thống ký hiệu}
\begin{itemize}[label=-]
    \item \textbf{Khu vực (P):} Mỹ Tho (P1), Gò Công (P2), Cai Lậy – Cái Bè (P3), Châu Thành – Chợ Gạo – Tân Phước (P4), Cao Lãnh (P5), Sa Đéc (P6), Lai Vung – Lấp Vò (P7), Tháp Mười – Tam Nông (P8), Hồng Ngự (P9).
    \item \textbf{Loại món (M):} Đặc sản địa phương (M1), Hải sản (M2), Lẩu - Nướng (M3), Ăn vặt - Giải khát (M4), Cơm - Phở - Bún (M5), Món chay (M6).
    \item \textbf{Mức giá (X):} Rẻ (X1), Vừa phải (X2), Đắt (X3), Rất đắt (X4).
    \item \textbf{Đối tượng (G):} Đi 1-2 người (G1), Gia đình có trẻ em (G2), Nhóm bạn (G3), Tiếp khách (G4).
    \item \textbf{Thời gian (T):} Sáng (T1), Trưa (T2), Chiều (T3), Tối (T4), Khuya (T5), Cả ngày (T6).
    \item \textbf{Không gian (K):} Bình dân (K1), Gia đình (K2), Quán nhậu (K3), Cao cấp (K4), Sân vườn (K5), Đường phố (K6).
    \item \textbf{Vị trí (V):} Lề đường (V1), Trong hẻm (V2), Bờ sông (V3), Bờ hồ (V4), Sân thượng (V5), Trong tòa nhà (V6), Sân vườn (V7), Chợ (V8), Ven đồng (V9), Khu du lịch (V10).
\end{itemize}

\subsection{Danh sách 200 tập luật}
Cấu trúc luật được xây dựng dựa trên logic mệnh đề kết hợp phép hội ($\wedge$) và phép kéo theo ($\to$):

"""

latex_content += formatted_rules

latex_content += r"""
\chapter{XÂY DỰNG ỨNG DỤNG}

\section{Giới thiệu về môi trường, ngôn ngữ cài đặt}
Hệ chuyên gia tư vấn địa điểm ăn uống tại Đồng Tháp được phát triển dựa trên ngôn ngữ lập trình Python phiên bản 3.12. Python được lựa chọn nhờ cú pháp trong sáng, hiệu năng xử lý logic mạnh mẽ và hệ sinh thái thư viện phong phú phục vụ cho bài toán trí tuệ nhân tạo.

Về giao diện, nhóm sử dụng framework Flet để tạo ra trải nghiệm người dùng hiện đại và đa nền tảng. Flet giúp kết nối trực tiếp mã nguồn Python với các thành phần đồ họa của Flutter, mang lại khả năng tương tác thời gian thực cho ứng dụng. Hệ thống quản trị cơ sở dữ liệu SQLite được tích hợp để lưu trữ tập luật và thông tin địa điểm một cách gọn nhẹ và ổn định.

Môi trường phát triển bao gồm các công cụ chuyên dụng như PyCharm và Visual Studio Code, cùng với hệ thống quản lý thư viện pip và môi trường ảo (venv) để đảm bảo tính đóng gói cho phần mềm.

\section{Giao diện Chương trình hệ chuyên gia tư vấn địa điểm đi ăn ở Đồng Tháp}

\subsection{Giao diện chính}
Hệ thống bắt đầu bằng một màn hình chào thân thiện với nút chức năng bắt đầu tư vấn.
\begin{figure}[H]
    \centering
    \includegraphics[width=0.8\textwidth]{giao_dien_chinh}
    \caption{Màn hình khởi động ứng dụng}
\end{figure}

\subsection{Giao diện tư vấn}
Người dùng có thể chọn các tiêu chí từ các hộp thoại thả xuống để hệ thống bắt đầu suy diễn.
\begin{figure}[H]
    \centering
    \includegraphics[width=0.8\textwidth]{giao_dien_tu_van}
    \caption{Giao diện nhập tiêu chí tư vấn}
\end{figure}

\subsection{Giao diện kết quả}
Khi tìm thấy địa điểm phù hợp với tập luật, hệ thống sẽ hiển thị thông tin chi tiết kèm hình ảnh minh họa.
\begin{figure}[H]
    \centering
    \includegraphics[width=0.8\textwidth]{giao_dien_ket_qua}
    \caption{Giao diện hiển thị kết quả tư vấn}
\end{figure}

\subsection{Các chức năng bổ trợ}
Hệ thống cung cấp thêm các giao diện Hướng dẫn, Liên hệ và Điều khoản để đảm bảo quyền lợi và sự thuận tiện cho người dùng.
\begin{figure}[H]
    \centering
    \includegraphics[width=0.8\textwidth]{giao_dien_huong_dan}
    \caption{Giao diện hướng dẫn sử dụng}
\end{figure}

\chapter*{KẾT LUẬN}
\addcontentsline{toc}{chapter}{KẾT LUẬN}

\section{Kết quả đạt được}
Nhóm đã hoàn thành xuất sắc việc xây dựng hệ chuyên gia với 200 địa điểm ăn uống tại Đồng Tháp. Hệ thống hoạt động ổn định, đưa ra gợi ý chính xác dựa trên tập luật logic mệnh đề đã thiết lập. Giao diện ứng dụng hiện đại, dễ sử dụng và đáp ứng tốt nhu cầu tìm kiếm nhanh của người dùng địa phương cũng như khách du lịch. Việc kết hợp Python và Flet đã mang lại một sản phẩm có tính ứng dụng cao và hiệu quả xử lý vượt mong đợi.

\section{Hạn chế}
Báo cáo và ứng dụng vẫn còn một số điểm chưa hoàn thiện. Số lượng hình ảnh minh họa thực tế cho toàn bộ 200 địa điểm chưa đồng bộ tuyệt đối về chất lượng. Cơ chế suy diễn hiện tại chỉ dựa trên logic mệnh đề (đúng/sai tuyệt đối), chưa xử lý được các trường hợp mang tính định tính mập mờ. Ngoài ra, việc thiếu tính năng định vị GPS trực tiếp trên bản đồ cũng là một thiếu sót cần được cải thiện.

\section{Hướng phát triển}
Trong tương lai, nhóm dự kiến sẽ tích hợp công nghệ Logic mờ (Fuzzy Logic) để hệ thống có thể tư vấn thông minh hơn với các tiêu chí không rõ ràng. Đồng thời, việc tích hợp Google Maps API để dẫn đường trực tiếp và cho phép người dùng đóng góp địa điểm mới, đánh giá và bình luận sẽ là ưu tiên hàng đầu. Nhóm cũng hướng tới việc đóng gói ứng dụng thành phiên bản di động hoàn chỉnh trên Android và iOS.

\chapter*{TÀI LIỆU THAM KHẢO}
\addcontentsline{toc}{chapter}{TÀI LIỆU THAM KHẢO}
\begin{enumerate}[label={[\arabic*]}]
    \item ThS. Nguyễn Hữu Duyệt – ThS. Lê Minh Thư, \textit{Bài giảng Trí tuệ nhân tạo}.
    \item ThS. Lê Minh Thư – ThS. Nguyễn Thị Mỹ Dung, \textit{Bài giảng Ngôn ngữ lập trình Java}.
    \item GS.TS. Nguyễn Thanh Thủy, \textit{Nhập môn Trí tuệ nhân tạo}, Nhà xuất bản Giáo dục.
    \item Flet Documentation, \textit{https://flet.dev/docs/}.
\end{enumerate}

\end{document}
"""

with open(main_path, 'w', encoding='utf-8') as f:
    f.write(latex_content)
print("Successfully generated full main.tex from mau.pdf and source data.")
