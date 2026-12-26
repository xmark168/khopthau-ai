"""Hồ sơ năng lực: mỗi điều nhà thầu tự khai phải có nguồn thứ hai xác nhận và còn hạn. Dùng được cả khi chưa có gói thầu nào.
AI chỉ đọc giấy. Khớp hay không do code so. Giấy chứng minh ở đây là GIẢ LẬP."""
from datetime import date
from .doc import T, S, M, N, _S, _N
from .giay import CTY, in_trang
from .tien_ich import gon, ngay_vn as V, tien
from .kiem import ten, nguoi, DO, VANG, XANH
SAP = 45                      # còn từ chừng này ngày trở xuống thì nhắc xin lại
MST = "0100000001"
TEN = {"dkkd": "Đăng ký doanh nghiệp", "ccnl": "Chứng chỉ năng lực xây dựng", "ccht": "Chứng chỉ hành nghề chỉ huy trưởng", "bhxh": "Danh sách đóng BHXH", "thue": "Tờ khai và xác nhận thuế", "hdon": "Hóa đơn, biên bản nghiệm thu", "so_huu": "Giấy đăng ký thiết bị", "iso": "Chứng nhận ISO 9001"}
GIAY = {
 "dkkd": {"ten": (T, "Tên doanh nghiệp", r"Tên doanh nghiệp: (.+?)\. Mã số thuế"), "mst": (T, "Mã số thuế", r"Mã số thuế: (\d{10})")},
 "ccnl": {"ten": (T, "Tên tổ chức được cấp", r"Tổ chức được cấp: (.+?)\. Mã số thuế"), "mst": (T, "Mã số thuế", r"Mã số thuế: (\d{10})"), "hang": (T, "Hạng năng lực, số La Mã", r"hạng ([IV]+)"), "den": (N, "Có giá trị đến ngày", rf"có giá trị đến ngày ({_N})")},
 "ccht": {"ten": (T, "Họ tên người được cấp", r"Người được cấp: (.+?)\. Lĩnh"), "den": (N, "Có giá trị đến ngày", rf"có giá trị đến ngày ({_N})")},
 "bhxh": {"ds": (T, "Danh sách người lao động đang đóng, chép nguyên văn", r"Người lao động đang đóng: (.+?)\. Ngày chốt"), "chot": (N, "Ngày chốt danh sách", rf"Ngày chốt: ({_N})")},
 "thue": {f"dt{n}": (S, f"Doanh thu kê khai năm {n}", rf"Doanh thu kê khai năm {n}: ({_S}) đồng") for n in (2023, 2024, 2025)} | {"no": (S, "Số tiền thuế còn nợ", rf"Số thuế còn nợ: ({_S}) đồng"), "chot": (N, "Ngày xác nhận", rf"Ngày xác nhận: ({_N})")},
 "hdon": {"tien": (M, "Tổng giá trị đã xuất hóa đơn", rf"Tổng giá trị đã xuất hóa đơn: ({_S}) đồng"), "xong": (N, "Ngày nghiệm thu", rf"Ngày nghiệm thu: ({_N})")},
 "so_huu": {"dao": (S, "Số máy đào đứng tên nhà thầu", r"Máy đào đứng tên nhà thầu: (\d+)"), "oto": (S, "Số ô tô tự đổ đứng tên nhà thầu", r"Ô tô tự đổ đứng tên nhà thầu: (\d+)")},
 "iso": {"den": (N, "Có giá trị đến ngày", rf"có giá trị đến ngày ({_N})")},
}
def mau(p):
    """Bộ giấy chứng minh khớp với kho đang có (p là tham số các giấy trong kho)."""
    a, b, c = p["tc"]["dt"]
    return {"dkkd": dict(ten=CTY, mst=MST), "ccnl": dict(ten=CTY, mst=MST, hang="II", den="2028-04-15"), "ccht": dict(ten=p["cht"]["ten"], den="2027-11-20"), "bhxh": dict(ds=f"{p['cht']['ten']}; {p['pccc']['ten']}; Lê Thị Mẫu", chot="2026-12-01"),
            "thue": dict(dt=(a, b, c), no=0, chot="2026-12-10"), "hdon": dict(tien=p["hd"]["tien"], xong=p["hd"]["xong"]), "so_huu": dict(dao=p["tb"]["gau_sl"], oto=p["tb"]["tai_sl"]), "iso": dict(den="2027-08-31")}
def in_pdf(k, p):
    n = {"dkkd": lambda: [f"Tên doanh nghiệp: {p['ten']}.", f"Mã số thuế: {p['mst']}."],
         "ccnl": lambda: [f"Tổ chức được cấp: {p['ten']}.", f"Mã số thuế: {p['mst']}.", f"Thi công xây dựng công trình dân dụng, hạng {p['hang']}.", f"Chứng chỉ có giá trị đến ngày {V(p['den'])}."],
         "ccht": lambda: [f"Người được cấp: {p['ten']}.", "Lĩnh vực: Chỉ huy trưởng công trình dân dụng.", f"Chứng chỉ có giá trị đến ngày {V(p['den'])}."],
         "bhxh": lambda: [f"Đơn vị: {CTY}.", f"Người lao động đang đóng: {p['ds']}.", f"Ngày chốt: {V(p['chot'])}."],
         "thue": lambda: [f"Người nộp thuế: {CTY}."] + [f"Doanh thu kê khai năm {y}: {tien(d)} đồng." for y, d in zip((2023, 2024, 2025), p["dt"])] + [f"Số thuế còn nợ: {tien(p['no'])} đồng.", f"Ngày xác nhận: {V(p['chot'])}."],
         "hdon": lambda: ["Công trình: Nhà học 03 tầng (công trình giả lập).", f"Tổng giá trị đã xuất hóa đơn: {tien(p['tien'])} đồng.", f"Ngày nghiệm thu: {V(p['xong'])}."],
         "so_huu": lambda: [f"Máy đào đứng tên nhà thầu: {p['dao']} chiếc.", f"Ô tô tự đổ đứng tên nhà thầu: {p['oto']} chiếc."],
         "iso": lambda: [f"Tổ chức: {CTY}.", f"Chứng nhận có giá trị đến ngày {V(p['den'])}."]}[k]()
    return in_trang(TEN[k].upper(), n)
def nhan_loai(text):
    """Tự nhận loại giấy theo tiêu đề. Không chắc đúng một loại thì trả None để người chọn."""
    t = gon(text).casefold(); ds = [k for k, v in TEN.items() if v.casefold() in t]
    return ds[0] if len(ds) == 1 else None

class ViecNL:
    """khai: trường trong kho; chung: trường ở giấy chứng minh; han: các trường ngày hết hạn; ham trả danh sách chỗ lệch."""
    def __init__(s, ma, ten, khai, chung, ham, han="", goi="", nhac=None): s.nhac = nhac; s.ma, s.ten, s.khai, s.chung, s.ham, s.han, s.goi = ma, ten, khai.split(), chung.split(), ham, han.split(), goi.split()
def _nguoi(t, tt, ds, *cc):
    if not nguoi(tt): return [f"{t} {tt}"]
    return ([f"chứng chỉ hành nghề cấp cho {cc[0]}, không phải {t}"] if cc and ten(cc[0]) != ten(t) else [])
def _bhxh(t, tt, ds, *cc):
    """Không có tên trong danh sách BHXH chưa phải là sai: nhà thầu có thể huy động người bằng hợp đồng khác. Chỉ để người xem."""
    return [] if not nguoi(tt) or ten(t) in [ten(x) for x in ds.split(";")] else [f"{t} không có trong danh sách đóng BHXH của nhà thầu, cần xem hợp đồng lao động hoặc tài liệu chứng minh huy động được"]
def _thue(*x): return [f"doanh thu {y}: báo cáo tài chính {tien(a)} đ, tờ khai thuế {tien(b)} đ" for y, a, b in zip((2023, 2024, 2025), x[:3], x[3:]) if a != b]
VIEC = [
 ViecNL("phap_ly", "Tư cách pháp lý và hạng năng lực", "", "dkkd.ten dkkd.mst ccnl.ten ccnl.mst ccnl.hang", lambda a, b, c, d, h: ([] if ten(a) == ten(c) else ["tên trên hai giấy khác nhau"]) + ([] if b == d else ["mã số thuế trên hai giấy khác nhau"]), "ccnl.den"),
 ViecNL("cht", "Chỉ huy trưởng", "cht.ten cht.tt", "bhxh.ds ccht.ten", _nguoi, "ccht.den", "cht", _bhxh),
 ViecNL("pccc", "Cán bộ PCCC", "pccc.ten pccc.tt", "bhxh.ds", _nguoi, "pccc.den", "pccc", _bhxh),
 ViecNL("tc", "Doanh thu ba năm", "tc.dt2023 tc.dt2024 tc.dt2025", "thue.dt2023 thue.dt2024 thue.dt2025", _thue, "", "dt"),
 ViecNL("no", "Nghĩa vụ thuế", "", "thue.no", lambda n: [f"còn nợ {tien(n)} đ"] if n else []),
 ViecNL("hd", "Kinh nghiệm: hợp đồng tương tự", "hd.tien hd.xong", "hdon.tien hdon.xong", lambda a, d, b, e: ([] if a <= b else [f"khai {tien(a)} đ, hóa đơn chỉ {tien(b)} đ"]) + ([] if d == e else [f"khai xong {V(d)}, biên bản ghi {V(e)}"]), "", "hd_tien"),
 ViecNL("tb", "Máy móc thi công", "tb.gau_sl tb.tai_sl", "so_huu.dao so_huu.oto", lambda a, b, c, d: ([] if a <= c else [f"khai {a} máy đào, đứng tên {c}"]) + ([] if b <= d else [f"khai {b} ô tô, đứng tên {d}"]) + (["không còn máy đào dùng được"] if a < 1 else []), "tb.dao_den tb.tai_den", "dao oto"),
 ViecNL("iso", "Quản lý chất lượng", "", "", lambda: [], "iso.den"),
]
def soat(F, C, hom=None):
    """F: trường trong kho giấy; C: trường ở giấy chứng minh. Trả từng năng lực: đỏ mâu thuẫn hoặc hết hạn, vàng thiếu nguồn, cần người xem hoặc sắp hết, xanh đã kiểm chứng."""
    hom, ra = hom or date.today(), []
    lay = lambda k: C.get(k) if k.split(".")[0] in GIAY else F.get(k)
    for v in VIEC:
        kh = v.khai + v.chung + v.han; thieu = [k for k in kh if not lay(k)]; mo = [k for k in kh if lay(k) and ("lech" in lay(k) or "mot" in lay(k) or "ocr" in lay(k))]
        bc = [dict(giay=TEN.get(k.split(".")[0]) or {"cht": "Hồ sơ chỉ huy trưởng", "pccc": "Hồ sơ cán bộ PCCC", "tc": "Báo cáo tài chính", "hd": "Hợp đồng tương tự", "tb": "Danh mục thiết bị"}[k.split(".")[0]], v=lay(k)["v"], q=lay(k)["q"]) for k in kh if lay(k)]
        con = min(((date.fromisoformat(lay(k)["v"]) - hom).days for k in v.han if lay(k)), default=None)
        het = min((lay(k)["v"] for k in v.han if lay(k)), default=None)
        sai, xem = [], []
        if thieu: tt, loi = VANG, "Chưa có nguồn xác nhận: " + ", ".join(sorted({x for k in thieu for x in [TEN.get(k.split(".")[0], "giấy trong kho")]})) + "."
        else:
            gt = [lay(k)["v"] for k in v.khai + v.chung]; sai = v.ham(*gt); xem = v.nhac(*gt) if v.nhac else []
            if sai: tt, loi = DO, "Mâu thuẫn: " + "; ".join(sai) + "." + (f" Cần xem: {xem[0]}." if xem else "")
            elif con is not None and con < 0: tt, loi = DO, f"Đã hết hạn từ {V(het)}."
            elif xem: tt, loi = VANG, f"Cần xem: {xem[0]}."
            elif mo: tt, loi = VANG, "Khớp, nhưng có chỗ đọc chưa chắc. Cần người so lại với bản gốc."
            elif con is not None and con <= SAP: tt, loi = VANG, f"Khớp, nhưng hết hạn {V(het)}, còn {con} ngày. Xin lại ngay."
            else: tt, loi = XANH, "Các nguồn khớp nhau" + (f", hạn đến {V(het)}." if het else ".") if v.khai or len(v.chung) > 1 else (f"Còn hạn đến {V(het)}." if het else "Không còn nợ thuế tại ngày xác nhận.")
        ra.append(dict(ma=v.ma, ten=v.ten, tt=tt, loi=loi, het=het, con=con, bc=bc, luat=v.goi, sai=bool(sai), xem=bool(xem)))
    return ra
def ho_so(kq, hom=None):
    """Bản năng lực gửi ra ngoài (chủ đầu tư tư nhân, ngân hàng, đối tác liên danh): chỉ gồm điều đã kiểm chứng, mỗi dòng kèm nguồn."""
    ok = [x for x in kq if x["tt"] == XANH]; cho = [x for x in kq if x["tt"] != XANH]; f = lambda v: V(v) if isinstance(v, str) and len(v) == 10 and v[4] == "-" else tien(v) if isinstance(v, int) else str(v)
    d = [f"Nhà thầu: {CTY}. Lập ngày {V((hom or date.today()).isoformat())}."]
    for x in ok:                                          # không in danh sách BHXH: có tên người không liên quan
        gt = list(dict.fromkeys(f(b["v"]) for b in x["bc"] if b["giay"] != TEN["bhxh"])); ng = list(dict.fromkeys(b["giay"] for b in x["bc"]))
        d.append(f"{x['ten']}: {'; '.join(gt)}. Nguồn đối chiếu: {', '.join(ng)}.")
    return in_trang("HỒ SƠ NĂNG LỰC ĐÃ KIỂM CHỨNG", d + ([f"Chưa đưa vào vì chưa kiểm chứng xong: {', '.join(x['ten'].lower() for x in cho)}."] if cho else []))
