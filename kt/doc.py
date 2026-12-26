"""Đọc văn bản thành trường dữ liệu. Hai cách: luật (regex) và AI. Trường nào cũng kèm câu trích."""
import re
from .tien_ich import gon, ngay, so, chu_ra_so

T, S, N, C, M = "chuỗi", "số", "ngày", "tiền chữ", "tiền"
_N = r"\d{1,2}/\d{1,2}/\d{4}"; _S = r"\d[\d.,]*\d|\d"
# khóa: (kiểu, mô tả cho AI, regex có nhóm 1 là giá trị)
HSMT = {
 "ma": (T, "Mã TBMT, dạng IB...", r"Mã TBMT:?\s*(IB\d+)"),
 "cdt": (T, "Tên chủ đầu tư", r"Chủ đầu tư: (.+?) Ngày đăng tải"),
 "phat_hanh": (N, "Ngày đăng tải thông báo", rf"Ngày đăng tải:\s*({_N})"),
 "dong": (N, "Ngày đóng thầu", rf"Thời điểm đóng thầu ({_N})"),
 "th": (S, "Thời gian thực hiện gói thầu, số ngày", r"Thời gian thực hiện gói thầu (\d+) ngày"),
 "hl": (S, "Hiệu lực E-HSDT tối thiểu, số ngày", r"Thời hạn hiệu lực của E-HSDT là: ≥ (\d+) ngày"),
 "bl_tien": (M, "Giá trị bảo đảm dự thầu, VND", rf"Giá trị bảo đảm dự thầu: ({_S}) VND"),
 "bl_ngay": (S, "Hiệu lực bảo đảm dự thầu tối thiểu, số ngày", r"hiệu lực của bảo đảm dự thầu: ≥ (\d+) ngày"),
 "dt": (M, "Doanh thu bình quân hằng năm tối thiểu, VND", rf"Doanh thu bình quân.{{0,250}}?tối thiểu là ({_S}) VND"),
 "td_tien": (M, "Cam kết tín dụng tối thiểu, VND", rf"- Giá trị tối thiểu: ({_S}) VND"),
 "td_den": (N, "Cam kết tín dụng phải có hiệu lực đến ngày", rf"có hiệu lực đến ngày ({_N})"),
 "hd_tien": (M, "Giá trị V (hoặc V1) của công trình tương tự, VND", rf"có giá trị là:? \(?V1?\)?:?(?: \(13\))? ({_S})(?: \(13\))? VND"),
 "hd_pccc": (M, "Giá trị V2 của hạng mục phòng cháy chữa cháy tương tự, VND; bỏ qua nếu không yêu cầu", rf"chữa cháy\) , có giá trị là: V2 ({_S})"),
 "hd_tu": (N, "Mốc tính hợp đồng tương tự: từ ngày", r"Từ ngày (\d+ tháng \d+ năm \d{4}) \(10\)"),
 "cht_nam": (S, "Số năm kinh nghiệm tối thiểu của chỉ huy trưởng", r"Chỉ huy trưởng.*?Tối thiểu (\d+) năm"),
 "cht_hd": (S, "Hoặc số hợp đồng tối thiểu của chỉ huy trưởng", r"Chỉ huy trưởng.*?hoặc tối thiểu (\d+) hợp đồng"),
 "pccc": (T, "Câu yêu cầu chứng nhận PCCC của nhân sự; bỏ trống nếu không có", r"(Có chứng nhận bồi dưỡng kiến thức về PCCC theo quy định, còn hiệu lực đến thời điểm đóng thầu)"),
 "gau": (S, "Dung tích gầu máy đào tối thiểu, m3", r"Máy đào[^≥>]{0,30}(?:≥|>=)\s?([\d,]+)\s?m3"),
 "tai": (S, "Tải trọng ô tô tự đổ tối thiểu, tấn", r"tự đổ[^≥>]{0,20}(?:≥|>=)\s?([\d,]+)\s?(?:T|tấn)"),
 "pccc_nam": (S, "Số năm kinh nghiệm tối thiểu của cán bộ PCCC; bỏ qua nếu không yêu cầu", r"lắp đặt PCCC \d+ Tối thiểu (\d+) năm"),
 "pccc_hd": (S, "Hoặc số hợp đồng tối thiểu của cán bộ PCCC; bỏ qua nếu không yêu cầu", r"lắp đặt PCCC \d+ Tối thiểu \d+ năm hoặc tối thiểu (\d+) hợp đồng"),
 "gau_sl": (S, "Số lượng máy đào tối thiểu", r"Máy đào[^≥>]{0,30}(?:≥|>=)\s?[\d,]+\s?m3;?(?: \([^)]*\))? (\d{1,2})\b"),
 "tai_sl": (S, "Số lượng ô tô tự đổ tối thiểu", r"tự đổ[^≥>]{0,20}(?:≥|>=)\s?[\d,]+\s?(?:T|tấn)(?: \(chiếc\) Hoạt động.{0,900}?\)| \([^)]*\))? (\d{1,2})\b"),
}
GIAY = {
 "bl": {"cdt": (T, "Bên thụ hưởng", r"Bên thụ hưởng: (.+?)\. Bên được"), "ten_nt": (T, "Bên được bảo lãnh", r"Bên được bảo lãnh: (.+?)\. Mã"), "goi": (T, "Mã TBMT ghi trên thư", r"Mã TBMT: (IB\d+)"), "ky": (N, "Ngày phát hành thư", rf"Ngày phát hành: ({_N})"),
   "tien": (M, "Số tiền bằng số", rf"Số tiền bảo lãnh: ({_S}) đồng"), "chu": (C, "Số tiền bằng chữ, chép nguyên văn", r"Bằng chữ: (.+?)\)"), "ngay": (S, "Số ngày hiệu lực", r"hiệu lực trong (\d+) ngày"), "tu": (N, "Hiệu lực kể từ ngày", rf"kể từ ngày ({_N})"), "den": (N, "Hiệu lực đến hết ngày", rf"đến hết ngày ({_N})"),
   "dk": (T, "Điều kiện thanh toán, chép nguyên văn", r"Điều kiện thanh toán: (.+)$"),
   "ngo": (T, "Đoạn khiến ngân hàng có thể từ chối, trì hoãn hoặc đòi thêm điều kiện trước khi trả tiền cho bên thụ hưởng (cần nhà thầu đồng ý, cần bản án, cần chứng minh thiệt hại, được miễn trả…); chép nguyên văn. Bỏ qua khóa này nếu thư cam kết trả vô điều kiện", r"(?!)")},
 "td": {"kh": (T, "Khách hàng được cấp tín dụng", r"Khách hàng: (.+?)\. Mã"), "goi": (T, "Mã TBMT", r"Mã TBMT: (IB\d+)"), "tien": (M, "Hạn mức cam kết", rf"Hạn mức cam kết: ({_S}) đồng"), "den": (N, "Hiệu lực đến ngày", rf"hiệu lực đến ngày ({_N})")},
 "don": {"ten_nt": (T, "Tên nhà thầu", r"Nhà thầu: (.+?)\. Mã"), "goi": (T, "Mã TBMT", r"Mã TBMT: (IB\d+)"), "gia": (M, "Giá dự thầu bằng số", rf"Giá dự thầu: ({_S}) đồng"), "chu": (C, "Giá dự thầu bằng chữ, chép nguyên văn", r"Bằng chữ: (.+?)\)"), "hl": (S, "Hiệu lực E-HSDT, số ngày", r"Hiệu lực E-HSDT: (\d+) ngày"), "th": (S, "Thời gian thực hiện, số ngày", r"Thời gian thực hiện gói thầu: (\d+) ngày")},
 "cht": {"ten": (T, "Họ tên", r"Họ và tên: (.+?)\. Tình"), "tt": (T, "Tình trạng lao động", r"Tình trạng lao động: (.+?)\. Trình"), "nam": (S, "Số năm kinh nghiệm", r"kinh nghiệm tương tự: (\d+) năm"), "hd": (S, "Số hợp đồng tương tự", r"đã tham gia: (\d+) hợp đồng")},
 "pccc": {"ten": (T, "Họ tên", r"Họ và tên: (.+?)\. Tình"), "tt": (T, "Tình trạng lao động", r"Tình trạng lao động: (.+?)\. Trình"), "nam": (S, "Số năm kinh nghiệm", r"kinh nghiệm tương tự: (\d+) năm"), "hd": (S, "Số hợp đồng tương tự", r"đã tham gia: (\d+) hợp đồng"), "den": (N, "Chứng nhận PCCC hiệu lực đến", rf"hiệu lực đến ngày ({_N})")},
 "tc": {f"dt{n}": (S, f"Doanh thu năm {n}", rf"Doanh thu năm {n}: ((?:[-−–]|âm )?\(?(?:{_S})\)?) đồng") for n in (2023, 2024, 2025)} | {"ts": (S, "Giá trị tài sản ròng", rf"tài sản ròng năm 2025: ((?:[-−–]|âm )?\(?(?:{_S})\)?) đồng")},
 "hd": {"pccc": (M, "Giá trị phần phòng cháy chữa cháy trong hợp đồng", rf"phòng cháy chữa cháy: ({_S}) đồng"), "cap": (T, "Cấp công trình, số La Mã", r"Cấp công trình: cấp ([IV]+)"), "tien": (M, "Giá trị hoàn thành", rf"Giá trị hoàn thành: ({_S}) đồng"), "xong": (N, "Ngày nghiệm thu hoàn thành", rf"nghiệm thu hoàn thành: ({_N})")},
 "tb": {"gau_sl": (S, "Số lượng máy đào", r"Số lượng máy đào: (\d+)"), "tai_sl": (S, "Số lượng ô tô tự đổ", r"Số lượng ô tô tự đổ: (\d+)"), "gau": (S, "Dung tích gầu máy đào, m3", r"dung tích gầu ([\d,]+) m3"), "dao_den": (N, "Kiểm định máy đào đến ngày", rf"Kiểm định máy đào đến ngày ({_N})"), "tai": (S, "Tải trọng ô tô tự đổ, tấn", r"tải trọng ([\d,]+) tấn"), "tai_den": (N, "Đăng kiểm ô tô đến ngày", rf"Đăng kiểm ô tô đến ngày ({_N})")},
}
SUA = {k: HSMT[k] for k in ("ma", "dong", "bl_tien", "bl_ngay", "dt")}      # các thay đổi máy tự áp dụng được
_BO_QUA = r"(?i)^(?:thông báo (?:sửa đổi|gia hạn)|kính gửi|căn cứ|trân trọng|mã tbmt|số tbmt)\b(?!.*(?:thành|đến|thêm|giảm|bỏ|nay là))"
_DICH = r"(?i)\b(?:thành|nay là|còn)\b"
def doc_sua(text):
    """Luật đọc thông báo sửa đổi, từng câu một. Câu nào không hiểu chắc thì trả lại cho người, không bỏ im lặng."""
    F, sot = {}, []; ma = sorted(set(re.findall(r"IB\d{10}", text)))
    for c in re.split(r"[;\n]+|\.(?=\s|$)", text.replace("\xad", "-")):
        c = gon(c); q = gon(re.sub(r"\([^)]*\)", " ", re.sub(r"IB\d{10}", " ", c))); x = q.casefold()
        if len(re.findall(r"[^\W\d_]{2,}", q)) < 2 or re.search(_BO_QUA, q): continue
        if re.search(r"giữ nguyên|không thay đổi|không gia hạn", x) and not re.search(r"ngoài ra|riêng|nhưng|trừ", x): continue
        k = v = None; sau = re.split(_DICH, q); d = sau[-1] if len(sau) == 2 else ""
        if "đóng thầu" in x and not re.search(r"làm rõ|hiệu lực|tín dụng|bảo đảm|mở thầu|không", x):
            dich = {n for m in re.finditer(rf"(?i)(?:đến|thành|sang|nay là)\s+(?:[^/;]{{0,30}}?)({_N}|\d{{1,2}} tháng \d{{1,2}} năm \d{{4}}|\d{{1,2}}-\d{{1,2}}-\d{{4}})", q) for n in ngay(m[1])}
            if len(dich) == 1: k, v = "dong", dich.pop()
        elif "bảo đảm dự thầu" in x and "hiệu lực" in x and "giá trị" not in x:
            m = re.fullmatch(r"\s*(?:≥|tối thiểu|ít nhất)?\s*(\d{1,3}) ngày\s*", d)
            if m: k, v = "bl_ngay", int(m[1])
        elif ("giá trị" in x and "bảo đảm dự thầu" in x and "hiệu lực" not in x) or "doanh thu bình quân" in x:
            n = so(d)
            if len(n) == 1 and n[0] >= 10**6 and not re.search(r"rưỡi|%|lần", d): k, v = "dt" if "doanh thu" in x else "bl_tien", n[0]
        if k and k not in F: F[k] = dict(v=v, q=c, cach="luật")
        else: sot.append(c)
    return ma, F, sot

def ep(kieu, s):
    s = gon(str(s))
    if kieu == N: v = ngay(s); return v[0] if v else None
    if kieu in (S, M):
        v = so(s); return v[0] if v and (kieu == S or v[0] >= 10**6) else None
    if m := re.search(r"\bIB\d{10}\b", s): return m[0]
    return s.rstrip(' .;,') or None      # dấu câu cuối không thuộc giá trị

def doc_luat(text, bang):
    t, ra = gon(text), {}
    for k, (kieu, _, rx) in bang.items():
        ds = [(m, ep(kieu, m[1])) for m in re.finditer(rx, t)]
        if not ds or ds[0][1] is None: continue
        m, v = ds[0]; ra[k] = dict(v=v, q=m[0] if len(m[0]) < 400 else "…" + m[0][-300:], cach="luật")
        khac = [w for _, w in ds if w != v]
        if khac and bang is not HSMT: ra[k]["lech"] = khac[0]       # một giấy ghi hai giá trị khác nhau
    return ra

def soat_ai(text, bang, truong):
    """Chỉ nhận trường AI trả về khi câu trích có thật trong văn bản và chứa đúng giá trị."""
    t, ra, loai = gon(text).casefold(), {}, []
    for f in truong:
        k, q = f.khoa, gon(f.trich_dan)
        if k not in bang or not gon(f.gia_tri): continue
        kieu = bang[k][0]; v = ep(kieu, f.gia_tri)
        if v is None: loai.append((k, "giá trị sai kiểu")); continue
        if not q or q.casefold() not in t: loai.append((k, "câu trích không có trong văn bản")); continue
        co = v in ngay(q) if kieu == N else v in so(q) if kieu in (S, M) else v.casefold() in q.casefold()
        if not co: loai.append((k, "câu trích không chứa giá trị")); continue
        ra[k] = dict(v=v, q=q, cach="AI")
    return ra, loai

def doc(text, bang, ai=None):
    luat = doc_luat(text, bang)
    if not ai: return luat, [], []
    kq = ai.trich(text, bang)
    ra, loai = soat_ai(text, bang, kq.truong)
    hoi = {k: bang[k] for k in bang if k not in ra and (k in luat or k in dict(loai))}
    if hoi:                           # hỏi lại một lần, chỉ các trường thiếu; vẫn soát trích dẫn như cũ
        them, loai = soat_ai(text, hoi, ai.trich(text, hoi).truong); ra |= them
    for k in luat.keys() - ra.keys(): ra[k] = luat[k] | {"mot": "luật"}
    for k in ra.keys() - luat.keys(): ra[k]["mot"] = "AI"
    for k, f in ra.items():           # hai cách đọc lệch nhau -> không cho xanh
        a, b = f["v"], luat.get(k, {}).get("v")
        if b is not None and (a.casefold().rstrip(' .;') != b.casefold().rstrip(' .;') if isinstance(a, str) and isinstance(b, str) else a != b): f["lech"] = b
        elif "lech" in luat.get(k, {}): f["lech"] = luat[k]["lech"]
    return ra, loai, kq.khac

class AnhQuet(ValueError): pass
def ocr_hai_lan(b, doc_anh, dpi=(120, 170)):
    """Bản quét: cho mô hình đọc ảnh hai lần ở hai độ nét. Dòng giống nhau thì tin 0.99, lệch thì 0: để người đọc."""
    import pymupdf
    ra = []
    with pymupdf.open(stream=b) as d:
        if len(d) > 5: raise ValueError("Bản quét dài quá 5 trang.")
        for p in d:
            x, y = (doc_anh(p.get_pixmap(dpi=n, colorspace=pymupdf.csGRAY).tobytes("png")) for n in dpi)
            gop = re.sub(r"\W+", "", y.casefold())
            ra += [(c, 0.99 if "[?]" not in c and re.sub(r"\W+", "", c.casefold()) in gop else 0.0) for c in map(gon, x.splitlines()) if c]
    if sum(len(c) for c, _ in ra) < 20: raise ValueError("Không đọc ra chữ trong bản quét.")
    return "\n".join(c for c, _ in ra), ra
def chu_pdf(du_lieu):
    import pymupdf
    try:
        with pymupdf.open(stream=du_lieu, filetype="pdf") as d: s = "\n".join(p.get_text() for p in d)
    except Exception: raise ValueError("File PDF hỏng hoặc không phải PDF.") from None
    if len(gon(s)) < 20: raise AnhQuet("File là ảnh quét, không có lớp chữ. Cần dịch vụ đọc bản quét; bản demo chỉ kèm một bản quét mẫu, bấm Demo để xem.")
    return s
