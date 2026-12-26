"""Luật kiểm và đồ thị phụ thuộc. Mỗi luật khai báo đúng những trường nó đọc,
nên khi một trường đổi, máy biết ngay luật nào, giấy nào, gói nào phải soát lại."""
from .tien_ich import chu_ra_so, tien, ngay_vn as V, gon
from .giay import cong, GOI
DO, VANG, XANH = "do", "vang", "xanh"

class Luat:
    def __init__(s, ma, ten, loai, yc, gi, ham, nang=False):
        s.ma, s.ten, s.loai, s.yc, s.gi, s.ham, s.nang = ma, ten, loai, yc.split(), gi.split(), ham, nang
    def dau_vao(s, m):
        g = s.loai if s.loai in ("cht", "pccc", "tc", "hd", "tb") else f"{s.loai}:{m}"
        return [f"hsmt:{m}.{k}" for k in s.yc] + [(f"don:{m}.{k[4:]}" if k.startswith("don.") else f"{g}.{k}") for k in s.gi]

class Trung(Luat):
    """Một người, một máy đề xuất cho nhiều gói: không bị cấm, nhưng phải chứng minh huy động được. Luôn chuyển người."""
    def dau_vao(s, m): return [f"{s.loai}.{k}" for k in s.gi] + [f"hsmt:{g}.{k}" for g in GOI for k in ("dong", "th")]
def trung(m, l, F):
    kh = [(g, F[f"hsmt:{g}.dong"]["v"], cong(F[f"hsmt:{g}.dong"]["v"], F[f"hsmt:{g}.th"]["v"])) for g in GOI]
    _, a, b = next(x for x in kh if x[0] == m); ds = [GOI[g]["ten"] for g, c, d in kh if g != m and c <= b and a <= d]
    ai = F["cht.ten"]["v"] if l.loai == "cht" else "Máy đào và ô tô trong danh mục"
    return (VANG, f"{ai} cũng đang đề xuất cho {', '.join(ds)}, thời gian thi công chồng nhau. Nếu trúng nhiều gói, cần phương án huy động hoặc thay thế.") if ds else (XANH, "Không trùng thời gian với gói khác đang theo dõi.")

def ss(ok, tot, xau): return (XANH, tot) if ok else (DO, xau)
_TAT = {"trách nhiệm hữu hạn": "tnhh", "cổ phần": "cp", "ủy ban": "uỷ ban", "ubnd": "uỷ ban nhân dân", "ban qlda": "ban quản lý dự án"}
def ten(s):
    s = gon(s).casefold()
    for a, b in _TAT.items(): s = s.replace(a, b)
    return s

def bl_han(dong, n, tu, ngay, den):
    """Ngày đóng thầu tính là ngày 1 (khoản 32 Điều 4 Luật Đấu thầu 2023), nên n ngày kết thúc ở đóng thầu + n - 1."""
    from datetime import date
    can = cong(dong, n - 1); con = (date.fromisoformat(den) - date.fromisoformat(dong)).days + 1
    if tu > dong: return DO, f"Hiệu lực từ {V(tu)}, sau ngày đóng thầu {V(dong)}."
    if den < can: return DO, f"Chỉ còn {max(con, 0)} ngày tính từ ngày đóng thầu {V(dong)}, cần {n} ngày (đến {V(can)})."
    if cong(tu, ngay) != den and cong(tu, ngay - 1) != den: return VANG, f"Thư tự mâu thuẫn: {ngay} ngày kể từ {V(tu)} không ra {V(den)}."
    return XANH, f"Hiệu lực đến {V(den)}, cần đến {V(can)}."
def chu_khop(s, c):
    n = chu_ra_so(c)
    if n is None: return VANG, f"Không đọc chắc được số bằng chữ: “{c}”."
    return ss(n == s, "Số và chữ khớp.", f"Bằng số {tien(s)}, bằng chữ là {tien(n)}.")
def dk(q):
    x = ten(q); xau = [w for w in ("bản án", "phán quyết", "trừ trường hợp", "đồng ý của bên được bảo lãnh", "với điều kiện", "chỉ thanh toán khi") if w in x]
    return (DO, f"Có cụm từ nghi bất lợi cho Chủ đầu tư: {', '.join(xau)}.") if xau else (VANG, "Máy không thấy cụm từ cấm, nhưng điều khoản pháp lý phải có người đọc.")
def nguoi(tt): return ten(tt) == "đang làm việc"

LUAT = [
 Luat("bl_tien", "Giá trị bảo lãnh", "bl", "bl_tien", "tien", lambda y, a: ss(a >= y, f"{tien(a)} đ, cần {tien(y)} đ.", f"{tien(a)} đ, thiếu {tien(y - a)} đ."), True),
 Luat("bl_chu", "Bảo lãnh: số và chữ", "bl", "", "tien chu", chu_khop, True),
 Luat("bl_han", "Hiệu lực bảo lãnh", "bl", "dong bl_ngay", "tu ngay den", bl_han, True),
 Luat("bl_cdt", "Đơn vị thụ hưởng", "bl", "cdt", "cdt", lambda y, a: ss(ten(y) == ten(a), "Đúng tên chủ đầu tư.", f"Thư ghi “{a}”, E-HSMT ghi “{y}”."), True),
 Luat("bl_ma", "Mã gói trên bảo lãnh", "bl", "ma", "goi", lambda y, a: ss(y == a, "Đúng mã gói.", f"Thư ghi {a}, gói này là {y}."), True),
 Luat("bl_ky", "Ngày ký bảo lãnh", "bl", "phat_hanh dong", "ky", lambda y, d, a: ss(y <= a <= d, f"Ký {V(a)}, sau khi phát hành E-HSMT và trước đóng thầu.", f"Ký {V(a)}; phải từ {V(y)} đến {V(d)}."), True),
 Luat("bl_ten", "Tên nhà thầu khớp đơn", "bl", "", "ten_nt don.ten_nt", lambda a, b: ss(ten(a) == ten(b), "Tên trên thư và đơn giống nhau.", f"Thư ghi “{a}”, đơn ghi “{b}”."), True),
 Luat("bl_dk", "Điều kiện bất lợi", "bl", "", "dk", dk, True),
 Luat("don_hl", "Hiệu lực E-HSDT", "don", "hl", "hl", lambda y, a: ss(a >= y, f"{a} ngày, cần {y}.", f"{a} ngày, cần {y}.")),
 Luat("don_chu", "Giá dự thầu: số và chữ", "don", "", "gia chu", chu_khop),
 Luat("don_th", "Tiến độ thực hiện", "don", "th", "th", lambda y, a: ss(a <= y, f"{a} ngày, tối đa {y}.", f"{a} ngày, vượt mức tối đa {y}.")),
 Luat("don_ma", "Mã gói trên đơn", "don", "ma", "goi", lambda y, a: ss(y == a, "Đúng mã gói.", f"Đơn ghi {a}, gói này là {y}.")),
 Luat("td_tien", "Hạn mức tín dụng", "td", "td_tien", "tien", lambda y, a: ss(a >= y, f"{tien(a)} đ, cần {tien(y)} đ.", f"{tien(a)} đ, thiếu {tien(y - a)} đ.")),
 Luat("td_den", "Thời hạn tín dụng", "td", "td_den", "den", lambda y, a: ss(a >= y, f"Đến {V(a)}, cần {V(y)}.", f"Chỉ đến {V(a)}, cần {V(y)}.")),
 Luat("td_ma", "Mã gói trên cam kết", "td", "ma", "goi", lambda y, a: ss(y == a, "Đúng mã gói.", f"Cam kết ghi {a}, gói này là {y}.")),
 Luat("td_ten", "Tên khách hàng trên cam kết", "td", "", "kh don.ten_nt", lambda a, b: ss(ten(a) == ten(b), "Tên trên cam kết và đơn giống nhau.", f"Cam kết cho “{a}”, đơn ghi “{b}”.")),
 Luat("dt", "Doanh thu bình quân", "tc", "dt", "dt2023 dt2024 dt2025", lambda y, a, b, c: ss((a + b + c) / 3 >= y, f"Bình quân {tien((a + b + c) / 3)} đ, cần {tien(y)} đ.", f"Bình quân {tien((a + b + c) / 3)} đ, cần {tien(y)} đ.")),
 Luat("ts", "Tài sản ròng", "tc", "", "ts", lambda a: ss(a > 0, "Dương.", "Không dương.")),
 Luat("hd_tien", "Giá trị hợp đồng tương tự", "hd", "hd_tien", "tien", lambda y, a: ss(a >= y, f"{tien(a)} đ, cần {tien(y)} đ.", f"{tien(a)} đ, cần {tien(y)} đ.")),
 Luat("hd_pccc", "Hợp đồng tương tự: phần PCCC", "hd", "hd_pccc", "pccc", lambda y, a: ss(a >= y, f"{tien(a)} đ, cần {tien(y)} đ.", f"{tien(a)} đ, cần {tien(y)} đ.")),
 Luat("hd_xong", "Mốc hợp đồng và cấp công trình", "hd", "hd_tu dong", "xong cap", lambda y, d, a, c: ss(y <= a <= d and c in ("I", "II", "III"), f"Xong {V(a)}, cấp {c}.", f"Xong {V(a)}, cấp {c}; cần từ {V(y)}, cấp III trở lên.")),
 Luat("cht", "Chỉ huy trưởng", "cht", "cht_nam cht_hd", "ten tt nam hd", lambda n, h, t, tt, a, b: (DO, f"{t}: {tt}.") if not nguoi(tt) else ss(a >= n or b >= h, f"{t}: {a} năm, {b} hợp đồng; cần {n} năm hoặc {h} hợp đồng.", f"{t}: {a} năm, {b} hợp đồng; cần {n} năm hoặc {h} hợp đồng.")),
 Luat("pccc", "Cán bộ PCCC", "pccc", "pccc dong", "ten tt den", lambda _, d, t, tt, a: (DO, f"{t}: {tt}.") if not nguoi(tt) else ss(a >= d, f"Chứng nhận đến {V(a)}, đóng thầu {V(d)}.", f"Chứng nhận hết hạn {V(a)}, trước ngày đóng thầu {V(d)}.")),
 Luat("dao", "Máy đào", "tb", "gau dong gau_sl", "gau dao_den gau_sl", lambda y, d, n, a, k, b: ss(a >= y and k >= d and b >= n, f"{b} chiếc, gầu {a} m3, kiểm định đến {V(k)}.", f"{b} chiếc (cần {n}), gầu {a} m3 (cần {y}), kiểm định đến {V(k)}, đóng thầu {V(d)}.")),
 Luat("oto", "Ô tô tự đổ", "tb", "tai dong tai_sl", "tai tai_den tai_sl", lambda y, d, n, a, k, b: ss(a >= y and k >= d and b >= n, f"{b} chiếc, {a} tấn, đăng kiểm đến {V(k)}.", f"{b} chiếc (cần {n}), {a} tấn (cần {y}), đăng kiểm đến {V(k)}, đóng thầu {V(d)}.")),
 Luat("chua_ro", "Thông báo sửa đổi: phần cần người đọc", "don", "chua_ro", "", lambda t: (VANG, t)),
 Luat("ai_nghi", "AI phản biện: điểm luật chưa kiểm", "don", "ai_nghi", "", lambda t: (VANG, t)),
 Luat("pccc_nam", "Cán bộ PCCC: kinh nghiệm", "pccc", "pccc_nam pccc_hd", "nam hd", lambda n, h, a, b: ss(a >= n or b >= h, f"{a} năm, {b} hợp đồng; cần {n} năm hoặc {h} hợp đồng.", f"{a} năm, {b} hợp đồng; cần {n} năm hoặc {h} hợp đồng.")),
 Trung("cht_trung", "Chỉ huy trưởng: huy động đồng thời", "cht", "", "ten", None),
 Trung("tb_trung", "Thiết bị: huy động đồng thời", "tb", "", "gau tai", None),
]
TUY_CHON = ("pccc", "chua_ro", "hd_pccc", "pccc_nam", "ai_nghi")      # chỉ hiện khi có yêu cầu hoặc có điểm cần đọc
THEO_MA = {l.ma: l for l in LUAT}

def chay(l, m, F):
    if l.ma in TUY_CHON and f"hsmt:{m}.{l.ma}" not in F: return None     # gói không yêu cầu
    kh = l.dau_vao(m); thieu = [k for k in kh if k not in F]
    if thieu: return dict(tt=VANG, loi="Chưa đọc được: " + ", ".join(k.split(".")[-1] for k in thieu) + ". Cần người xem.")
    try: tt, loi = trung(m, l, F) if isinstance(l, Trung) else l.ham(*[F[k]["v"] for k in kh])
    except (TypeError, ValueError, OverflowError): return dict(tt=VANG, loi="Giá trị đọc được sai kiểu. Cần người xem.")
    if l.ma == "bl_dk" and f"bl:{m}.ngo" in F and tt == VANG: tt, loi = dk(F[f"bl:{m}.ngo"]["v"])
    if l.ma == "bl_dk" and tt == VANG and f"bl:{m}.ngo" in F: loi = f"AI chỉ ra đoạn đáng ngờ: “{F[f'bl:{m}.ngo']['v']}”. Đọc kỹ trước khi xác nhận."
    lech = [k for k in kh if "lech" in F[k]]
    if lech and tt == XANH: tt, loi = VANG, "Đọc ra hai giá trị khác nhau: " + ", ".join(f"{F[k]['v']} / {F[k]['lech']}" for k in lech)
    mot = [F[k]["mot"] for k in kh if "mot" in F[k]]
    if mot and tt == XANH: tt, loi = VANG, f"{loi} Nhưng chỉ {mot[0]} đọc ra, chưa có cách đọc thứ hai xác nhận. Xem câu trích rồi xác nhận."
    mo = [F[k]["ocr"] for k in kh if "ocr" in F[k]]
    if mo and tt == XANH: tt, loi = VANG, f"{loi} Nhưng giấy là bản quét, độ tin OCR thấp nhất {min(mo):.0%}. So lại với bản gốc rồi xác nhận."
    return dict(tt=tt, loi=loi)

def _can(l, m): return l.dau_vao(m) + ([f"bl:{m}.ngo"] if l.ma == "bl_dk" else [])
def chu_ky(l, m, F):
    if isinstance(l, Trung): return repr(chay(l, m, F))              # đổi ngày mà vẫn trùng như cũ thì xác nhận còn giá trị
    return repr([(F.get(k, {}).get("v"), F.get(k, {}).get("lech"), F.get(k, {}).get("ocr")) for k in _can(l, m)])   # AI nêu đoạn đáng ngờ mới hay đọc lệch thì phải xác nhận lại

def lan(doi, goi):
    """Từ tập trường vừa đổi, ra đúng các cặp (gói, luật) phải soát lại."""
    return [(m, l) for m in goi for l in LUAT if doi & set(_can(l, m))]
