"""Hồ sơ nhà thầu GIẢ LẬP: tham số mẫu và máy in PDF. Mọi tên người, công ty, ngân hàng đều bịa."""
import html, os, copy
from datetime import date, timedelta
import pymupdf
from .tien_ich import tien, so_ra_chu, ngay_vn

CTY = "CÔNG TY TNHH XÂY DỰNG MẪU SỐ MỘT"
NH = "NGÂN HÀNG GIẢ LẬP - CHI NHÁNH THỬ NGHIỆM"
GOI = {
 "IB2600638532": dict(ten="TH Văn Thành", tinh="Nghệ An", cdt="BAN QUẢN LÝ DỰ ÁN ĐẦU TƯ XÂY DỰNG XÃ YÊN THÀNH", dong="2026-12-31", bl=140_000_000, td=4_300_000_000, td_den="2027-12-31", gia=13_780_500_000, th=265),
 "IB2600638529": dict(ten="THCS Quang Hưng", tinh="Ninh Bình", cdt="Ủy ban nhân dân xã Quang Hưng", dong="2026-12-30", bl=113_000_000, td=3_500_000_000, td_den="2028-01-31", gia=11_120_300_000, th=295),
 "IB2600632364": dict(ten="THPT Hoài Ân", tinh="Gia Lai", cdt="Sở Giáo dục và Đào tạo tỉnh Gia Lai", dong="2026-12-27", bl=308_000_000, td=6_200_000_000, td_den="2027-12-31", gia=20_150_000_000, th=235)}
TEN = {"bl": "Thư bảo lãnh dự thầu", "td": "Cam kết tín dụng", "don": "Đơn dự thầu", "cht": "Hồ sơ chỉ huy trưởng", "pccc": "Hồ sơ cán bộ PCCC", "tc": "Báo cáo tài chính", "hd": "Hợp đồng tương tự", "tb": "Danh mục thiết bị"}
CHUNG = ("cht", "pccc", "tc", "hd", "tb")

def cong(iso, n): return (date.fromisoformat(iso) + timedelta(days=n)).isoformat()

def mau():
    g = {}
    for m, x in GOI.items():
        g["bl:" + m] = dict(goi=m, ten_nt=CTY, cdt=x["cdt"], tien=x["bl"], chu=None, tu=x["dong"], ngay=120, den=cong(x["dong"], 119), ky="2026-12-23", dk="Ngân hàng thanh toán vô điều kiện, không hủy ngang ngay khi nhận được văn bản yêu cầu đầu tiên của Chủ đầu tư.")
        g["td:" + m] = dict(goi=m, tien=x["td"], den=x["td_den"], ky="2026-12-23")
        g["don:" + m] = dict(goi=m, ten_nt=CTY, gia=x["gia"], chu=None, hl=90, th=x["th"], ky="2026-12-24")
    g["cht"] = dict(ten="Trần Văn Mẫu", tt="đang làm việc", nam=9, hd=3)
    g["pccc"] = dict(ten="Phạm Văn Mẫu", tt="đang làm việc", nam=4, hd=2, den="2027-01-05")
    g["tc"] = dict(dt=[27_400_000_000, 29_100_000_000, 31_600_000_000], ts=18_250_000_000)
    g["hd"] = dict(tien=9_860_000_000, pccc=310_000_000, cap="III", xong="2024-08-15")
    g["tb"] = dict(gau_sl=1, tai_sl=2, gau="0,8", dao_den="2027-01-03", tai="7", tai_den="2027-06-30")
    return copy.deepcopy(g)

def noi_dung(loai, p):
    V = ngay_vn
    chu = lambda n: p.get("chu") or so_ra_chu(n)
    if loai == "bl": return "THƯ BẢO LÃNH DỰ THẦU", [f"Bên bảo lãnh: {NH}.", f"Bên thụ hưởng: {p['cdt']}.", f"Bên được bảo lãnh: {p['ten_nt']}.", f"Mã TBMT: {p['goi']}. Ngày phát hành: {V(p['ky'])}.", f"Số tiền bảo lãnh: {tien(p['tien'])} đồng (Bằng chữ: {chu(p['tien'])}).", f"Bảo lãnh có hiệu lực trong {p['ngay']} ngày kể từ ngày {V(p['tu'])}, đến hết ngày {V(p['den'])}.", f"Điều kiện thanh toán: {p['dk']}"]
    if loai == "td": return "CAM KẾT CUNG CẤP TÍN DỤNG", [f"Bên cam kết: {NH}.", f"Khách hàng: {p.get('kh') or CTY}.", f"Mã TBMT: {p['goi']}. Ngày phát hành: {V(p['ky'])}.", f"Hạn mức cam kết: {tien(p['tien'])} đồng.", f"Cam kết có hiệu lực đến ngày {V(p['den'])}."]
    if loai == "don": return "ĐƠN DỰ THẦU", [f"Nhà thầu: {p['ten_nt']}.", f"Mã TBMT: {p['goi']}. Ngày lập: {V(p['ky'])}.", f"Giá dự thầu: {tien(p['gia'])} đồng (Bằng chữ: {chu(p['gia'])}).", f"Hiệu lực E-HSDT: {p['hl']} ngày kể từ ngày có thời điểm đóng thầu.", f"Thời gian thực hiện gói thầu: {p['th']} ngày."]
    if loai == "cht": return "LÝ LỊCH CHỈ HUY TRƯỞNG CÔNG TRÌNH", [f"Họ và tên: {p['ten']}.", f"Tình trạng lao động: {p['tt']}.", "Trình độ: Kỹ sư xây dựng dân dụng và công nghiệp.", f"Số năm kinh nghiệm tương tự: {p['nam']} năm.", f"Số hợp đồng tương tự đã tham gia: {p['hd']} hợp đồng.", "Đã phụ trách và hoàn thành công trình Nhà học 03 tầng, cấp III (công trình giả lập), ở vị trí chỉ huy trưởng."]
    if loai == "pccc": return "HỒ SƠ CÁN BỘ PHỤ TRÁCH PCCC", [f"Họ và tên: {p['ten']}.", f"Tình trạng lao động: {p['tt']}.", "Trình độ: Kỹ sư cơ điện.", f"Số năm kinh nghiệm tương tự: {p['nam']} năm.", f"Số hợp đồng tương tự đã tham gia: {p['hd']} hợp đồng.", "Đã phụ trách và hoàn thành phần PCCC của công trình Nhà học 03 tầng, cấp III (công trình giả lập).", f"Chứng nhận bồi dưỡng kiến thức PCCC có hiệu lực đến ngày {V(p['den'])}."]
    if loai == "tc": return "TÓM TẮT BÁO CÁO TÀI CHÍNH", [f"Đơn vị: {CTY}."] + [f"Doanh thu năm {n}: {tien(d)} đồng." for n, d in zip((2023, 2024, 2025), p["dt"])] + [f"Giá trị tài sản ròng năm 2025: {tien(p['ts'])} đồng."]
    if loai == "hd": return "XÁC NHẬN HỢP ĐỒNG TƯƠNG TỰ", ["Công trình: Nhà học 03 tầng, kết cấu bê tông cốt thép, diện tích sàn 1.420 m2 (công trình giả lập).", f"Cấp công trình: cấp {p['cap']}.", f"Giá trị hoàn thành: {tien(p['tien'])} đồng.", f"Trong đó phần phòng cháy chữa cháy: {tien(p['pccc'])} đồng.", f"Ngày nghiệm thu hoàn thành: {V(p['xong'])}."]
    if loai == "tb": return "DANH MỤC THIẾT BỊ THI CÔNG CHỦ YẾU", [f"Máy đào, dung tích gầu {p['gau']} m3. Kiểm định máy đào đến ngày {V(p['dao_den'])}.", f"Số lượng máy đào: {p['gau_sl']} chiếc.", f"Ô tô tự đổ, tải trọng {p['tai']} tấn. Đăng kiểm ô tô đến ngày {V(p['tai_den'])}.", f"Số lượng ô tô tự đổ: {p['tai_sl']} chiếc."]
    raise KeyError(loai)

def _tim_font():
    """Windows: Times New Roman. Linux: Liberation Serif. Không thấy thì để PyMuPDF tự chọn font có sẵn."""
    for thu in filter(None, (os.environ.get("KT_FONT_DIR"), "C:/Windows/Fonts", "/usr/share/fonts/truetype/liberation", "/usr/share/fonts/liberation-serif", "/System/Library/Fonts/Supplemental")):
        for a, b in (("times.ttf", "timesbd.ttf"), ("LiberationSerif-Regular.ttf", "LiberationSerif-Bold.ttf"), ("Times New Roman.ttf", "Times New Roman Bold.ttf")):
            if os.path.isfile(os.path.join(thu, a)) and os.path.isfile(os.path.join(thu, b)): return thu, a, b
_F = _tim_font()
_CSS = (f"@font-face{{font-family:f;src:url('{_F[1]}');}}@font-face{{font-family:f;src:url('{_F[2]}');font-weight:bold;}}*{{font-family:f}}" if _F else "") + "*{font-size:13px;line-height:1.5}h2{font-size:17px;text-align:center}.m{color:#a33;font-size:10px;text-align:center}"

def in_pdf(khoa, p): return in_trang(*noi_dung(khoa.split(":")[0], p))
def in_trang(td, dong):
    h = '<p class="m">DỮ LIỆU GIẢ LẬP - KHÔNG CÓ GIÁ TRỊ PHÁP LÝ</p>' + f"<h2>{html.escape(td)}</h2>" + "".join(f"<p>{html.escape(x)}</p>" for x in dong)
    d = pymupdf.Document(); t = d.new_page(width=595, height=842)
    t.insert_htmlbox(pymupdf.Rect(60, 50, 535, 790), h, css=_CSS, archive=pymupdf.Archive(_F[0]) if _F else None)
    d.subset_fonts()
    b = d.tobytes(garbage=3, deflate=True); d.close()
    return b
