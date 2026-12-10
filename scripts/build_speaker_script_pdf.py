"""Generate a 12-page (1 page per slide) Speaker Script Handout PDF for IE105 Group 10 (Thịnh & Tân)."""

from __future__ import annotations

from pathlib import Path
import docx
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Inches, Pt, RGBColor

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_PDF = PROJECT_ROOT / "Kich_Ban_Thuyet_Trinh_Nhom10_IE105.pdf"

FONT_UI = "Segoe UI"
NAVY = RGBColor(0x0F, 0x17, 0x2A)
SLATE = RGBColor(0x33, 0x41, 0x55)
MUTED = RGBColor(0x64, 0x74, 0x8B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
TEAL_TXT = RGBColor(0x0F, 0x76, 0x6E)
BLUE_TXT = RGBColor(0x1E, 0x40, 0xAF)
AMBER_TXT = RGBColor(0x92, 0x40, 0x0E)


def set_cell_shading(cell, fill_hex: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=80, bottom=80, left=130, right=130) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, color="CBD5E1", sz="6") -> None:
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f"</w:tblBorders>"
    )
    tblPr.append(borders)


def add_rich_runs(p, segments: list[tuple[str, bool]], font_pt: float = 11.2, color=NAVY) -> None:
    for text, is_bold in segments:
        r = p.add_run(text)
        r.font.name = FONT_UI
        r.font.size = Pt(font_pt)
        r.bold = is_bold
        r.font.color.rgb = color


SLIDE_SCRIPTS = [
    {
        "num": 1,
        "title": "Trang bìa — Giới thiệu Đề tài & Nhóm 10",
        "speaker": "NGÔ GIA THỊNH (Trưởng nhóm — Phụ trách Slide 1–6)",
        "is_thinh": True,
        "duration": "~35 giây",
        "overview_note": "TỔNG THỜI LƯỢNG: ~9 phút 30 giây  |  Ngô Gia Thịnh: Slide 1–6 (~4p30s)  •  Võ Đình Tân: Slide 7–12 (~5p00s)",
        "paragraphs": [
            [
                ("“Kính chào ", False),
                ("thầy Nguyễn Tấn Cầm", True),
                (" và các bạn. Em là ", False),
                ("Ngô Gia Thịnh", True),
                (", Trưởng nhóm 10 (nhóm gồm 4 thành viên: Ngô Gia Thịnh, Võ Đình Tân, Châu Phước Thọ và Trần Minh Thuận).", False),
            ],
            [
                ("Hôm nay, em cùng bạn ", False),
                ("Võ Đình Tân", True),
                (" xin phép đại diện Nhóm 10 trình bày đồ án môn ", False),
                ("Nhập môn bảo đảm An Toàn Thông Tin (IE105)", True),
                (" với đề tài: ", False),
                ("‘Triển khai giao tiếp an toàn trong Flower (Federated Learning) bằng OpenSSL’", True),
                (".", False),
            ],
            [
                ("Mục tiêu xuyên suốt của nhóm là tự xây dựng một ", False),
                ("hạ tầng khóa công khai PKI chuẩn X.509v3 bằng OpenSSL 3.2.1", True),
                (", tích hợp giao thức ", False),
                ("TLS 1.3", True),
                (" vào kênh truyền gRPC của Flower, và kiểm chứng thực nghiệm trực tiếp bằng ", False),
                ("Wireshark 5.0.0", True),
                (".”", False),
            ],
        ],
        "cue": "Chuyển slide: Mở đầu tự tin, nhìn về phía thầy và lớp; đọc rõ tên đề tài rồi bấm sang Slide 2.",
        "qa": "Gợi ý: Nếu thầy hỏi phân công công việc của 4 thành viên, nêu rõ cả 4 bạn cùng tham gia làm code/PKI/kiểm thử/báo cáo, còn Thịnh & Tân đại diện thuyết trình.",
    },
    {
        "num": 2,
        "title": "Lộ trình — 5 Nội dung trình bày chính",
        "speaker": "NGÔ GIA THỊNH (Trưởng nhóm — Slide 2/6 của Thịnh)",
        "is_thinh": True,
        "duration": "~25 giây",
        "paragraphs": [
            [
                ("“Bài báo cáo của nhóm gồm ", False),
                ("5 phần chính", True),
                (":", False),
            ],
            [
                ("• ", False),
                ("Phần 1 & Phần 2", True),
                (": Đặt vấn đề, phân tích mô hình mối đe dọa trong Học liên kết và cơ sở lý thuyết về ", False),
                ("PKI, chứng chỉ X.509v3 và TLS 1.3", True),
                (".", False),
            ],
            [
                ("• ", False),
                ("Phần 3", True),
                (": Thiết kế kiến trúc hệ thống 2 tầng và quy trình bắt tay bảo mật.", False),
            ],
            [
                ("• ", False),
                ("Phần 4 & Phần 5", True),
                (": Bạn ", False),
                ("Võ Đình Tân", True),
                (" sẽ trình bày chi tiết mã nguồn triển khai, ", False),
                ("4 nhóm thực nghiệm kiểm thử (OpenSSL, 4 test âm tính, Wireshark 5.0.0, Benchmark)", True),
                (" và phần kết luận.”", False),
            ],
        ],
        "cue": "Chuyển slide: Không đọc nguyên văn chữ nhỏ dưới từng mục — chỉ điểm nhanh 5 đầu mục trong 25 giây rồi vào ngay Slide 3.",
        "qa": "Mẹo nhịp độ: Slide 2 đi gọn để dành thời gian cho phần phân tích kỹ thuật và thực nghiệm Wireshark phía sau.",
    },
    {
        "num": 3,
        "title": "Phần 1 — Đặt vấn đề & Mô hình mối đe dọa (Threat Model)",
        "speaker": "NGÔ GIA THỊNH (Trưởng nhóm — Slide 3/6 của Thịnh)",
        "is_thinh": True,
        "duration": "~60 giây",
        "paragraphs": [
            [
                ("“Đầu tiên, vì sao ", False),
                ("Học liên kết (Federated Learning)", True),
                (" vẫn cần bảo mật đường truyền? Đúng là trong FL, dữ liệu thô nằm lại tại máy khách; tuy nhiên ở mỗi vòng huấn luyện, các Client vẫn phải gửi ", False),
                ("trọng số mô hình (weights) và chỉ số đánh giá (metrics)", True),
                (" liên tục qua mạng về Server.", False),
            ],
            [
                ("Ở cấu hình phát triển mặc định của Flower, kênh truyền gRPC/HTTP2 chạy ở dạng ", False),
                ("văn bản rõ (Plaintext / No-TLS)", True),
                (". Điều này tạo ra 3 nguy cơ trực tiếp ở cột bên trái: kẻ tấn công cùng mạng có thể ", False),
                ("nghe lén bằng Wireshark", True),
                ("; ", False),
                ("chỉnh sửa gói tin (MITM)", True),
                (" để tiêm trọng số độc hại; hoặc dựng một ", False),
                ("Server giả mạo (Rogue Server)", True),
                (" để thu thập mô hình của Client.", False),
            ],
            [
                ("Do đó, ở cột bên phải, nhóm triển khai ", False),
                ("Server-side TLS 1.3", True),
                (" nhằm đảm bảo 3 mục tiêu cốt lõi: ", False),
                ("Tính bí mật (Confidentiality)", True),
                (" bằng mã hóa AEAD, ", False),
                ("Tính toàn vẹn (Integrity)", True),
                (" bằng thẻ xác thực Poly1305, và ", False),
                ("Xác thực máy chủ (Server Authentication)", True),
                (" thông qua chuỗi chứng chỉ X.509v3.”", False),
            ],
        ],
        "cue": "Chuyển slide: Chỉ nhanh hộp màu vàng cuối slide để khẳng định phạm vi đồ án rất rõ ràng (bảo vệ Data in Transit).",
        "qa": "Phản biện hay gặp: “TLS có chống được Client độc hại gửi trọng số bẩn (Model Poisoning) không?” -> Trả lời: Không, TLS bảo vệ dữ liệu trên đường truyền chống kẻ tấn công mạng; chống Client độc hại cần kết hợp mTLS + thuật toán tổng hợp bền vững / Differential Privacy.",
    },
    {
        "num": 4,
        "title": "Phần 2 — Cơ sở lý thuyết: PKI, X.509v3 & TLS 1.3",
        "speaker": "NGÔ GIA THỊNH (Trưởng nhóm — Slide 4/6 của Thịnh)",
        "is_thinh": True,
        "duration": "~60 giây",
        "paragraphs": [
            [
                ("“Để giải quyết bài toán trên, nhóm dựa trên ", False),
                ("3 trụ cột mật mã học", True),
                (" tương ứng với 3 thẻ trên slide:", False),
            ],
            [
                ("1. ", True),
                ("Hạ tầng PKI & Root CA", True),
                (": Nhóm dùng OpenSSL tạo một Root CA tự ký khóa ", False),
                ("RSA 4096-bit", True),
                (" với ràng buộc ", False),
                ("CA:TRUE, pathlen:0", True),
                (" — nghĩa là không cho phép tạo thêm CA trung gian trái phép. Khóa riêng ", False),
                ("ca.key", True),
                (" giữ bí mật tuyệt đối, chỉ phân phối tệp công khai ", False),
                ("ca.crt", True),
                (".", False),
            ],
            [
                ("2. ", True),
                ("Chứng chỉ Server X.509v3", True),
                (": Điểm kỹ thuật cực kỳ quan trọng là thư viện gRPC hiện đại ", False),
                ("không còn chỉ kiểm tra Common Name (CN)", True),
                (" nữa, mà bắt buộc đối chiếu trường ", False),
                ("SAN (Subject Alternative Name)", True),
                (" gồm cả ", False),
                ("DNS:localhost", True),
                (" và ", False),
                ("IP:127.0.0.1", True),
                (", kèm mục đích ", False),
                ("EKU = serverAuth", True),
                (".", False),
            ],
            [
                ("3. ", True),
                ("Giao thức TLS 1.3 (RFC 8446)", True),
                (": Rút gọn bắt tay xuống ", False),
                ("1-RTT", True),
                (", trao đổi khóa tạm ", False),
                ("X25519", True),
                (" đảm bảo ", False),
                ("Perfect Forward Secrecy (PFS)", True),
                (", mã hóa bằng ", False),
                ("ChaCha20-Poly1305", True),
                (" và mã hóa luôn chứng chỉ Server ngay sau bước ServerHello.”", False),
            ],
        ],
        "cue": "Chuyển slide: Nhấn mạnh cụm từ 'SAN bắt buộc trong gRPC' vì đây là tiền đề cho Test 2c ở phần sau.",
        "qa": "Phản biện hay gặp: “Perfect Forward Secrecy (PFS) có ý nghĩa gì?” -> Dù tương lai khóa dài hạn server.key bị lộ, kẻ nghe lén vẫn KHÔNG giải mã được các file pcap đã bắt trước đó vì khóa phiên sinh tạm thời bằng X25519 rồi hủy ngay.",
    },
    {
        "num": 5,
        "title": "Phần 3 — Kiến trúc tổng thể hệ thống (2 tầng)",
        "speaker": "NGÔ GIA THỊNH (Trưởng nhóm — Slide 5/6 của Thịnh)",
        "is_thinh": True,
        "duration": "~50 giây",
        "paragraphs": [
            [
                ("“Từ cơ sở lý thuyết đó, nhóm thiết kế kiến trúc hệ thống tách thành ", False),
                ("2 tầng rõ rệt", True),
                (":", False),
            ],
            [
                ("• ", False),
                ("Tầng trên là Tầng PKI Offline (OpenSSL 3.2.1)", True),
                (": Nơi khởi tạo Self-signed Root CA để ký cấp chứng chỉ hợp lệ ", False),
                ("server.crt", True),
                (" cho Flower Server. Đồng thời, nhóm chủ động sinh thêm bộ chứng chỉ kiểm thử âm tính gồm ", False),
                ("fake_ca.crt (CA giả)", True),
                (" và ", False),
                ("server_bad_san.crt (sai tên miền SAN)", True),
                (" để phục vụ kiểm thử tấn công.", False),
            ],
            [
                ("• ", False),
                ("Tầng dưới là Tầng Huấn luyện Học liên kết", True),
                (": Flower Server lắng nghe tại ", False),
                ("127.0.0.1:8080", True),
                (" điều phối thuật toán ", False),
                ("FedAvg", True),
                ("; 2 Flower Clients huấn luyện mô hình ", False),
                ("Logistic Regression", True),
                (" trên tập dữ liệu ", False),
                ("Iris", True),
                (" (chia phân tầng 60 mẫu mỗi Client, 30 mẫu Test). Ở giữa kênh truyền, nhóm đặt ", False),
                ("Wireshark 5.0.0", True),
                (" bắt gói trên Loopback để đối chứng trực tiếp giữa No-TLS và TLS 1.3.”", False),
            ],
        ],
        "cue": "Chuyển slide: Chỉ tay từ khung cam (Root CA) xuống Server và 2 Clients để thấy luồng phân phối chứng chỉ rất trực quan.",
        "qa": "Phản biện hay gặp: “Vì sao chọn tập Iris và LogisticRegression?” -> Huấn luyện hội tụ nhanh trong ~4 giây giúp cô lập chính xác overhead của TLS 1.3 và quan sát gói tin gRPC/TLS gọn, sạch trên Wireshark.",
    },
    {
        "num": 6,
        "title": "Phần 3 — Quy trình bắt tay TLS 1.3 (6 bước) & Chuyển giao cho Tân",
        "speaker": "NGÔ GIA THỊNH (Slide cuối của Thịnh -> Chuyển cho VÕ ĐÌNH TÂN)",
        "is_thinh": True,
        "duration": "~50 giây",
        "paragraphs": [
            [
                ("“Sơ đồ này mô tả chi tiết ", False),
                ("6 bước thiết lập kênh TLS 1.3", True),
                (" khi Flower Client kết nối vào Server:", False),
            ],
            [
                ("Sau bắt tay TCP (Bước 1), Client gửi ", False),
                ("ClientHello", True),
                (" kèm khóa tạm X25519 (Bước 2). Tại Bước 3, Server trả về ", False),
                ("ServerHello", True),
                (" — điểm đáng chú ý nhất của chuẩn RFC 8446 là ", False),
                ("ngay sau ServerHello, hai bên đã tính xong khóa tạm", True),
                (", nên gói ", False),
                ("Certificate và chữ ký RSA-PSS được mã hóa ngay lập tức", True),
                (" trong Application Data.", False),
            ],
            [
                ("Ở Bước 4, Client kiểm tra nghiêm ngặt: chứng chỉ có đúng do ", False),
                ("ca.crt", True),
                (" ký không, ", False),
                ("SAN có khớp 127.0.0.1/localhost", True),
                (" không, và ", False),
                ("EKU có phải serverAuth", True),
                (" không. Vượt qua bước này (Bước 5–6), toàn bộ trọng số FL mới được truyền trong vùng mã hóa AEAD.", False),
            ],
            [
                ("Sau đây, xin mời bạn ", False),
                ("Võ Đình Tân", True),
                (" tiếp tục trình bày phần triển khai mã nguồn và toàn bộ kết quả thực nghiệm của nhóm.”", False),
            ],
        ],
        "cue": "CHUYỂN NGƯỜI THUYẾT TRÌNH: Thịnh nói câu mời rõ ràng, nhường clicker/mic cho Võ Đình Tân bắt đầu Slide 7.",
        "qa": "Phản biện hay gặp: “Vì sao trên Wireshark ở TLS 1.3 không thấy gói tin tên là Certificate?” -> Vì TLS 1.3 mã hóa gói Certificate bên trong bản ghi Application Data ngay ở gói #35 sau ServerHello.",
    },
    {
        "num": 7,
        "title": "Phần 3 — Triển khai PKI OpenSSL & Tích hợp vào Flower",
        "speaker": "VÕ ĐÌNH TÂN (Thành viên — Phụ trách Slide 7–12)",
        "is_thinh": False,
        "duration": "~60 giây",
        "overview_note": "BẮT ĐẦU PHẦN CỦA VÕ ĐÌNH TÂN (Slide 7–12 — ~5 phút): Triển khai code + 4 Thực nghiệm + Kết luận",
        "paragraphs": [
            [
                ("“Cảm ơn bạn Thịnh. Em là ", False),
                ("Võ Đình Tân", True),
                (", em xin tiếp tục phần triển khai kỹ thuật và kết quả thực nghiệm kiểm chứng của Nhóm 10.", False),
            ],
            [
                ("• ", False),
                ("Ở khung bên trái", True),
                (" là script tự động sinh hạ tầng PKI bằng ", False),
                ("OpenSSL 3.2.1", True),
                (". Một kinh nghiệm thực tế nhóm xử lý là lệnh ", False),
                ("openssl req -x509", True),
                (" không nhận cờ ", False),
                ("-extfile", True),
                (", nên nhóm định nghĩa section ", False),
                ("[v3_ca]", True),
                (" trong ", False),
                ("certs/ca.cnf", True),
                (" để gắn chuẩn ", False),
                ("CA:TRUE, pathlen:0", True),
                (", sau đó ký chứng chỉ Server kèm ", False),
                ("server.ext", True),
                (" và kiểm chứng bằng ", False),
                ("openssl verify", True),
                (". Toàn bộ khóa bí mật ", False),
                ("*.key", True),
                (" đều được loại trừ khỏi gói mã nguồn qua ", False),
                (".gitignore", True),
                (".", False),
            ],
            [
                ("• ", False),
                ("Ở khung bên phải", True),
                (" là phần tích hợp vào ", False),
                ("server.py", True),
                (" và ", False),
                ("client.py", True),
                (": khi bật cờ ", False),
                ("--tls", True),
                (", Server nạp bộ 3 tệp PEM (", False),
                ("ca.crt, server.crt, server.key", True),
                ("), còn Client nạp ", False),
                ("ca.crt", True),
                (" vào ", False),
                ("root_certificates", True),
                (" và đặt ", False),
                ("insecure=False", True),
                (" để chống hạ cấp giao thức.”", False),
            ],
        ],
        "cue": "Chuyển slide: Nhắc nhẹ dòng chữ dưới khung phải: bộ chứng chỉ này tương thích luôn với kiến trúc Flower SuperLink/SuperNode mới.",
        "qa": "Phản biện hay gặp: “Trong gói zip nộp cho thầy có file .key không?” -> Tuyệt đối không! Gói zip chỉ chứa file cấu hình, chứng chỉ công khai .crt và script generate_certs.ps1 để sinh khóa mới an toàn.",
    },
    {
        "num": 8,
        "title": "Phần 4 — Thực nghiệm 1: Xác minh PKI & Bắt tay TLS 1.3 (s_client)",
        "speaker": "VÕ ĐÌNH TÂN (Thành viên — Slide 2/6 của Tân)",
        "is_thinh": False,
        "duration": "~50 giây",
        "paragraphs": [
            [
                ("“Bước sang phần kết quả thực nghiệm, ở ", False),
                ("Thực nghiệm 1", True),
                (", nhóm dùng chính công cụ ", False),
                ("OpenSSL 3.2.1", True),
                (" để kiểm tra độc lập trước khi cho Flower Client kết nối:", False),
            ],
            [
                ("• ", False),
                ("Ở nửa trên hình chụp log", True),
                (": Lệnh ", False),
                ("openssl verify", True),
                (" trả về ", False),
                ("server.crt: OK", True),
                (", mã băm SHA-256 khóa công khai của chứng chỉ và khóa riêng ", False),
                ("khớp nhau tuyệt đối", True),
                (", còn khi thử verify với ", False),
                ("fake_ca.crt", True),
                (" thì bị từ chối với ", False),
                ("error 20", True),
                (".", False),
            ],
            [
                ("• ", False),
                ("Ở nửa dưới", True),
                (": Khi Flower Server đang chạy ", False),
                ("--tls", True),
                (", nhóm bắn lệnh ", False),
                ("openssl s_client", True),
                (" thẳng vào cổng ", False),
                ("127.0.0.1:8080", True),
                (". Kết quả ghi nhận đàm phán thành công ", False),
                ("TLSv1.3", True),
                (", Cipher Suite ", False),
                ("TLS_CHACHA20_POLY1305_SHA256", True),
                (", khóa tạm ", False),
                ("X25519 (253 bits)", True),
                (", chữ ký ", False),
                ("RSA-PSS", True),
                (" và mã xác minh ", False),
                ("Verify return code: 0 (ok)", True),
                (".”", False),
            ],
        ],
        "cue": "Chuyển slide: Chỉ vào dòng cuối 'No client certificate CA names sent' để khẳng định đây đúng là cấu hình 1-way Server-side TLS.",
        "qa": "Phản biện hay gặp: “Verify return code: 0 nghĩa là gì?” -> Nghĩa là OpenSSL đã xác minh toàn bộ chuỗi chứng chỉ từ Root CA xuống Server hoàn toàn hợp lệ, không có lỗi nào.",
    },
    {
        "num": 9,
        "title": "Phần 4 — Thực nghiệm 2: 4 Kịch bản kiểm thử âm tính",
        "speaker": "VÕ ĐÌNH TÂN (Thành viên — Slide 3/6 của Tân)",
        "is_thinh": False,
        "duration": "~60 giây",
        "paragraphs": [
            [
                ("“Để chứng minh hệ thống thực sự kiểm tra an ninh chặt chẽ chứ không chỉ chạy qua hình thức, ở ", False),
                ("Thực nghiệm 2", True),
                (", nhóm tự động hóa ", False),
                ("4 kịch bản tấn công và sai cấu hình", True),
                (":", False),
            ],
            [
                ("• ", False),
                ("Test 2a (Sai CA / MITM)", True),
                (": Client nạp ", False),
                ("fake_ca.crt", True),
                (" -> bị chặn ngay với lỗi ", False),
                ("CERTIFICATE_VERIFY_FAILED", True),
                (".", False),
            ],
            [
                ("• ", False),
                ("Test 2b (Không truyền CA tự ký)", True),
                (": Client dùng kho chứng chỉ mặc định của Windows -> cũng bị từ chối, chứng minh không tự động tin bừa chứng chỉ tự ký.", False),
            ],
            [
                ("• ", False),
                ("Test 2c (Sai SAN — kịch bản thú vị nhất)", True),
                (": Server dùng chứng chỉ ", False),
                ("do chính Root CA thật ký", True),
                (", nhưng trường SAN ghi là ", False),
                ("wrong-domain.local", True),
                (" -> Client phát hiện ngay lỗi ", False),
                ("Hostname Verification Check failed", True),
                (".", False),
            ],
            [
                ("• ", False),
                ("Test 2d (Chống hạ cấp)", True),
                (": Client chạy Plaintext kết nối vào Server TLS -> Server ngắt ngay luồng TCP. Cả ", False),
                ("4/4 kịch bản đều bị chặn đứng với Exit Code = 1", True),
                (".”", False),
            ],
        ],
        "cue": "Chuyển slide: Nhấn mạnh Test 2c vì nó chứng minh gRPC kiểm tra cả danh tính tên miền/IP trong SAN chứ không chỉ kiểm tra chữ ký CA.",
        "qa": "Phản biện hay gặp: “Nếu trên Windows gõ localhost mà phân giải ra IPv6 ::1 thì sao?” -> Nếu server.ext chưa có IP:::1 thì sẽ lỗi SAN mismatch; nhóm đã chủ động dùng 127.0.0.1 và khai báo cả DNS:localhost lẫn IP:127.0.0.1.",
    },
    {
        "num": 10,
        "title": "Phần 4 — Thực nghiệm 3: Phân tích gói tin Wireshark 5.0.0",
        "speaker": "VÕ ĐÌNH TÂN (Thành viên — Slide 4/6 của Tân)",
        "is_thinh": False,
        "duration": "~60 giây",
        "paragraphs": [
            [
                ("“Bằng chứng trực quan nhất nằm ở ", False),
                ("Thực nghiệm 3", True),
                (" — bắt gói tin thật bằng ", False),
                ("Wireshark / TShark 5.0.0", True),
                (" trên giao diện ", False),
                ("Npcap Loopback cổng 8080", True),
                (":", False),
            ],
            [
                ("• ", False),
                ("Ở khung trên (Chế độ No-TLS)", True),
                (": Khi giải mã HTTP/2 và lọc chuỗi đánh dấu ", False),
                ("CLIENT_0_SECRET_METRICS_DEMO", True),
                (", Wireshark bắt được ", False),
                ("6 gói tin bị lộ", True),
                (". Nhìn vào bảng Hex/ASCII của ", False),
                ("gói số 81", True),
                (", kẻ nghe lén đọc rõ từng ký tự ", False),
                ("client_tag, CLIENT_0_SECRET_METRICS_DEMO, accuracy", True),
                (" và giá trị độ chính xác.", False),
            ],
            [
                ("• ", False),
                ("Ở khung dưới (Chế độ TLS 1.3)", True),
                (": Wireshark hiển thị đúng luồng bắt tay TLS 1.3 từ ", False),
                ("gói #33 Client Hello", True),
                (" và ", False),
                ("gói #35 Server Hello + Application Data", True),
                (". Toàn bộ dữ liệu huấn luyện FL sau đó đều là ", False),
                ("Application Data đã mã hóa", True),
                (". Chạy cùng bộ lọc tìm chuỗi nhạy cảm trả về đúng ", False),
                ("0 gói tin", True),
                (", và ở ", False),
                ("gói #98", True),
                (" chỉ thấy 5 byte header TLS (", False),
                ("17 03 03 00 92", True),
                (") kèm bản mã hoàn toàn ngẫu nhiên.”", False),
            ],
        ],
        "cue": "Chuyển slide: Nhắc thêm rằng cả 2 file capture gốc (.pcapng) đều đã được đính kèm trong gói nộp bài để thầy có thể mở trực tiếp trên Wireshark.",
        "qa": "Phản biện hay gặp: “Vì sao TLS 1.3 nhưng header bản ghi lại ghi 17 03 03 (tức TLS 1.2)?” -> Theo RFC 8446 của TLS 1.3, trường legacy_record_version giữ cố định 0x0303 để tương thích middlebox mạng, còn phiên bản thật TLS 1.3 nằm trong extension supported_versions.",
    },
    {
        "num": 11,
        "title": "Phần 4 — Thực nghiệm 4: Đánh giá Độ chính xác & Hiệu năng",
        "speaker": "VÕ ĐÌNH TÂN (Thành viên — Slide 5/6 của Tân)",
        "is_thinh": False,
        "duration": "~45 giây",
        "paragraphs": [
            [
                ("“Ở ", False),
                ("Thực nghiệm 4", True),
                (", nhóm trả lời câu hỏi thực tế: ", False),
                ("Bật TLS 1.3 có làm giảm độ chính xác mô hình hay làm chậm quá trình huấn luyện không?", True),
            ],
            [
                ("Nhóm đo lặp lại ", False),
                ("3 lần chạy độc lập × 5 vòng FedAvg", True),
                (" cho mỗi chế độ:", False),
            ],
            [
                ("• ", False),
                ("Biểu đồ bên phải", True),
                (" cho thấy độ chính xác hội tụ đồng nhất tuyệt đối ở mức ", False),
                ("93.33% (Log Loss = 0.2239)", True),
                (" ở cả 6 lượt chạy — khẳng định TLS hoạt động hoàn toàn trong suốt, không làm sai lệch bất kỳ bit trọng số nào.", False),
            ],
            [
                ("• ", False),
                ("Biểu đồ bên trái", True),
                (" cho thấy thời gian trung bình 5 vòng của No-TLS là ", False),
                ("4.047 giây", True),
                (" và TLS 1.3 là ", False),
                ("3.957 giây", True),
                (" (chênh lệch chỉ khoảng 90 ms, nằm trong mức nhiễu lập lịch tiến trình của hệ điều hành). Nhờ bắt tay 1-RTT và thuật toán ChaCha20-Poly1305 tốc độ cao, ", False),
                ("overhead của TLS 1.3 là không đáng kể", True),
                (".”", False),
            ],
        ],
        "cue": "Chuyển slide: Đi gọn 3 con số ở 3 thẻ bên dưới (93.33% — ~4.0s — Overhead cực nhỏ) rồi chuyển sang Slide 12 tổng kết.",
        "qa": "Phản biện hay gặp: “Vì sao trung bình TLS 1.3 (3.957s) lại thấp hơn nhẹ No-TLS (4.047s)?” -> Do cả hai đều chạy cục bộ rất nhanh (~4s), mức chênh 90ms nhỏ hơn dao động khởi tạo tiến trình Python của Windows, chứng tỏ chi phí mật mã gần như bằng 0.",
    },
    {
        "num": 12,
        "title": "Phần 5 — Kết luận, Hướng phát triển & Lời cảm ơn",
        "speaker": "VÕ ĐÌNH TÂN (Kết thúc bài nói -> Cùng NGÔ GIA THỊNH trả lời Q&A)",
        "is_thinh": False,
        "duration": "~50 giây",
        "paragraphs": [
            [
                ("“Tổng kết lại, Nhóm 10 đã hoàn thành trọn vẹn các mục tiêu của đồ án: xây dựng chuẩn chỉnh ", False),
                ("PKI tự ký bằng OpenSSL 3.2.1", True),
                (", tích hợp thành công ", False),
                ("TLS 1.3 vào Flower", True),
                (", và chứng minh thuyết phục qua ", False),
                ("4 nhóm thực nghiệm", True),
                (" (bắt tay s_client đạt chuẩn, chặn 4/4 test âm tính, 0 gói lộ trên Wireshark 5.0.0 và bảo toàn 93.33% độ chính xác).", False),
            ],
            [
                ("Về ", False),
                ("hạn chế và hướng phát triển", True),
                (", kiến trúc hiện tại dừng ở ", False),
                ("1-way Server-side TLS", True),
                (" (Client xác thực Server nhưng Server chưa xác thực chứng chỉ Client). Trong tương lai, nhóm định hướng mở rộng theo 3 hướng: nâng cấp lên ", False),
                ("Mutual TLS (mTLS) hoặc SuperNode Authentication (ECDSA)", True),
                ("; tích hợp thu hồi và xoay vòng chứng chỉ tự động (", False),
                ("CRL/OCSP, Vault", True),
                ("); và kết hợp thêm ", False),
                ("Differential Privacy cùng Secure Aggregation", True),
                (" để bảo vệ sâu ở tầng mô hình.", False),
            ],
            [
                ("Bài trình bày của Nhóm 10 đến đây là kết thúc. Em xin chân thành cảm ơn ", False),
                ("thầy Nguyễn Tấn Cầm", True),
                (" và các bạn đã lắng nghe. Em và bạn ", False),
                ("Ngô Gia Thịnh", True),
                (" rất mong nhận được câu hỏi và góp ý từ thầy và các bạn!”", False),
            ],
        ],
        "cue": "KẾT THÚC: Tân và Thịnh cùng đứng lên cúi chào thầy và lớp, sẵn sàng mở sẵn file Wireshark / video demo nếu thầy yêu cầu xem thêm.",
        "qa": "Phản biện nâng cao: “Làm sao lên mTLS trong Flower?” -> Có 2 cách: (1) Đặt Reverse Proxy Envoy/Nginx bật ssl_verify_client trước Flower gRPC, hoặc (2) Chuyển sang kiến trúc Flower SuperLink/SuperNode dùng cặp khóa xác thực SuperNode.",
    },
]


def build_docx(png_dir: Path, out_docx: Path) -> None:
    doc = docx.Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(0.95)
    sec.bottom_margin = Cm(0.95)
    sec.left_margin = Cm(1.35)
    sec.right_margin = Cm(1.35)

    for idx, item in enumerate(SLIDE_SCRIPTS):
        snum = item["num"]
        is_thinh = item["is_thinh"]
        badge_hex = "0D9488" if is_thinh else "1D4ED8"
        tint_hex = "F0FDFA" if is_thinh else "EFF6FF"
        border_hex = "99F6E4" if is_thinh else "BFDBFE"
        speaker_color = TEAL_TXT if is_thinh else BLUE_TXT

        # 1. Header Banner Table (1x3)
        hdr_tbl = doc.add_table(rows=1, cols=3)
        hdr_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_table_borders(hdr_tbl, color=border_hex, sz="8")
        if idx > 0:
            # Force clean 1-page-per-slide break right on the first paragraph of the new slide!
            pass

        c0, c1, c2 = hdr_tbl.rows[0].cells
        c0.width = Cm(3.05)
        c1.width = Cm(11.95)
        c2.width = Cm(3.3)

        for c in (c0, c1, c2):
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

        set_cell_shading(c0, badge_hex)
        set_cell_margins(c0, top=70, bottom=70, left=80, right=80)
        p0 = c0.paragraphs[0]
        p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p0.paragraph_format.space_before = Pt(0)
        p0.paragraph_format.space_after = Pt(0)
        if idx > 0:
            p0.paragraph_format.page_break_before = True
        r0 = p0.add_run(f"SLIDE {snum:02d}/12")
        r0.font.name = FONT_UI
        r0.font.size = Pt(11.0)
        r0.bold = True
        r0.font.color.rgb = WHITE

        set_cell_shading(c1, tint_hex)
        set_cell_margins(c1, top=55, bottom=55, left=110, right=90)
        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_before = Pt(0)
        p1.paragraph_format.space_after = Pt(0)
        p1.paragraph_format.line_spacing = 1.12
        rt = p1.add_run(f"{item['title']}\n")
        rt.font.name = FONT_UI
        rt.font.size = Pt(10.5)
        rt.bold = True
        rt.font.color.rgb = NAVY
        rs = p1.add_run(f"Người thuyết trình: {item['speaker']}")
        rs.font.name = FONT_UI
        rs.font.size = Pt(9.5)
        rs.bold = True
        rs.font.color.rgb = speaker_color

        set_cell_shading(c2, tint_hex)
        set_cell_margins(c2, top=55, bottom=55, left=70, right=90)
        p2 = c2.paragraphs[0]
        p2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p2.paragraph_format.space_before = Pt(0)
        p2.paragraph_format.space_after = Pt(0)
        p2.paragraph_format.line_spacing = 1.12
        rd1 = p2.add_run("Thời lượng\n")
        rd1.font.name = FONT_UI
        rd1.font.size = Pt(8.5)
        rd1.font.color.rgb = MUTED
        rd2 = p2.add_run(item["duration"])
        rd2.font.name = FONT_UI
        rd2.font.size = Pt(10.5)
        rd2.bold = True
        rd2.font.color.rgb = speaker_color

        # Optional overview banner on Slide 1 and Slide 7
        if "overview_note" in item:
            po = doc.add_paragraph()
            po.alignment = WD_ALIGN_PARAGRAPH.CENTER
            po.paragraph_format.space_before = Pt(3)
            po.paragraph_format.space_after = Pt(2)
            ro = po.add_run(item["overview_note"])
            ro.font.name = FONT_UI
            ro.font.size = Pt(8.8)
            ro.bold = True
            ro.font.color.rgb = speaker_color

        # 2. Slide Image Thumbnail (centered, crisp 13.4 cm wide -> ~7.54 cm tall)
        img_path = png_dir / f"slide_{snum:02d}.png"
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(4)
        p_img.paragraph_format.space_after = Pt(5)
        run_img = p_img.add_run()
        run_img.add_picture(str(img_path), width=Cm(13.4))

        # 3. Speaking Script Box
        scr_tbl = doc.add_table(rows=1, cols=1)
        scr_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_table_borders(scr_tbl, color="CBD5E1", sz="6")
        sc = scr_tbl.cell(0, 0)
        sc.width = Cm(18.3)
        set_cell_shading(sc, "FFFFFF")
        set_cell_margins(sc, top=90, bottom=90, left=140, right=140)

        ph = sc.paragraphs[0]
        ph.paragraph_format.space_before = Pt(0)
        ph.paragraph_format.space_after = Pt(4)
        rh = ph.add_run(f"KỊCH BẢN LỜI NÓI SLIDE {snum:02d} (Đọc tự nhiên — từ khóa in đậm để dễ bắt ý):")
        rh.font.name = FONT_UI
        rh.font.size = Pt(10.0)
        rh.bold = True
        rh.font.color.rgb = speaker_color

        for p_idx, segs in enumerate(item["paragraphs"]):
            pp = sc.add_paragraph()
            pp.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            pp.paragraph_format.space_before = Pt(0)
            pp.paragraph_format.space_after = Pt(4.5 if p_idx < len(item["paragraphs"]) - 1 else 0)
            pp.paragraph_format.line_spacing = 1.24
            add_rich_runs(pp, segs, font_pt=10.8, color=NAVY)

        sp = doc.add_paragraph()
        sp.paragraph_format.space_before = Pt(0)
        sp.paragraph_format.space_after = Pt(3)

        # 4. Delivery Cue & Q&A Tip Box
        tip_tbl = doc.add_table(rows=1, cols=1)
        tip_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_table_borders(tip_tbl, color="FCD34D", sz="6")
        tc = tip_tbl.cell(0, 0)
        tc.width = Cm(18.3)
        set_cell_shading(tc, "FFFBEB")
        set_cell_margins(tc, top=65, bottom=65, left=130, right=130)

        pt1 = tc.paragraphs[0]
        pt1.paragraph_format.space_before = Pt(0)
        pt1.paragraph_format.space_after = Pt(2.5)
        pt1.paragraph_format.line_spacing = 1.16
        add_rich_runs(pt1, [("▶ Nhịp trình bày & Chuyển ý: ", True), (item["cue"], False)], font_pt=9.6, color=AMBER_TXT)

        pt2 = tc.add_paragraph()
        pt2.paragraph_format.space_before = Pt(0)
        pt2.paragraph_format.space_after = Pt(0)
        pt2.paragraph_format.line_spacing = 1.16
        add_rich_runs(pt2, [("★ Dự phòng hỏi đáp (Q&A): ", True), (item["qa"], False)], font_pt=9.6, color=SLATE)

    doc.save(str(out_docx))
    print(f"Built intermediate speaker script DOCX: {out_docx}")


if __name__ == "__main__":
    import sys

    png_folder = Path(sys.argv[1])
    docx_out = Path(sys.argv[2])
    build_docx(png_folder, docx_out)
