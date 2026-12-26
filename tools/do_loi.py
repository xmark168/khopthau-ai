"""Đo: cài lỗi vào giấy giả lập, in PDF, đọc lại, kiểm. python tools/do_loi.py [--ai]
Lỗi do chính đội cài nên kết quả chỉ cho thấy luật chạy đúng, KHÔNG phải độ chính xác ngoài đời."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); sys.stdout.reconfigure(encoding="utf8")
from dotenv import load_dotenv
from kt import doc as D, giay as G, kiem as K
from kt.llm import AI, LoiAI
GOC = Path(__file__).resolve().parent.parent; load_dotenv(GOC / ".env")
A, B, C = G.GOI
LOI = [  # (tên, gói, giấy, thay đổi, luật phải bắt)
 ("Bảo lãnh 110 ngày", A, "bl:" + A, dict(ngay=110, den="2027-04-20"), "bl_han"),
 ("Bảo lãnh thiếu 2 ngày", B, "bl:" + B, dict(ngay=118, den=G.cong("2026-12-30", 117)), "bl_han"),
 ("Bảo lãnh tính từ ngày cũ", C, "bl:" + C, dict(tu="2026-12-17", den=G.cong("2026-12-17", 120)), "bl_han"),
 ("Bảo lãnh thiếu đúng 1 ngày", A, "bl:" + A, dict(ngay=119, den="2027-04-28"), "bl_han"),
 ("120 ngày nhưng ngày cuối sai", A, "bl:" + A, dict(den="2027-04-03"), "bl_han"),
 ("Số tiền thiếu 1 triệu", A, "bl:" + A, dict(tien=139_000_000), "bl_tien"),
 ("Số tiền thiếu một số 0", C, "bl:" + C, dict(tien=30_800_000), "bl_tien"),
 ("Số và chữ lệch", B, "bl:" + B, dict(chu="một trăm mười ba nghìn đồng chẵn"), "bl_chu"),
 ("Chữ kiểu “hai tỷ, năm triệu”", C, "bl:" + C, dict(tien=2_500_000_000, chu="hai tỷ, năm triệu đồng chẵn"), "bl_chu"),
 ("Sai chủ đầu tư", A, "bl:" + A, dict(cdt="Ủy ban nhân dân xã Yên Thành"), "bl_cdt"),
 ("Dùng lại thư của gói khác", B, "bl:" + B, dict(goi=A), "bl_ma"),
 ("Ký trước ngày phát hành", A, "bl:" + A, dict(ky="2026-12-20"), "bl_ky"),
 ("Sai tên nhà thầu", C, "bl:" + C, dict(ten_nt="CÔNG TY CỔ PHẦN XÂY DỰNG MẪU SỐ MỘT"), "bl_ten"),
 ("Điều kiện: chờ phán quyết", A, "bl:" + A, dict(dk="Ngân hàng chỉ thanh toán khi có phán quyết có hiệu lực của Tòa án."), "bl_dk"),
 ("Điều kiện: cần nhà thầu xác nhận", B, "bl:" + B, dict(dk="Ngân hàng thanh toán sau khi bên được bảo lãnh xác nhận vi phạm bằng văn bản."), "bl_dk"),
 ("Đơn chỉ 60 ngày", B, "don:" + B, dict(hl=60), "don_hl"),
 ("Giá số và chữ lệch", A, "don:" + A, dict(chu="mười ba tỷ bảy trăm tám mươi triệu đồng"), "don_chu"),
 ("Tiến độ vượt", C, "don:" + C, dict(th=250), "don_th"),
 ("Tín dụng thiếu", C, "td:" + C, dict(tien=6_000_000_000), "td_tien"),
 ("Tín dụng hết hạn sớm", B, "td:" + B, dict(den="2027-12-30"), "td_den"),
 ("Doanh thu chỉ một năm đủ", C, "tc", dict(dt=[24_000_000_000, 25_000_000_000, 31_600_000_000]), "dt"),
 ("Hợp đồng quá cũ", A, "hd", dict(xong="2022-11-30"), "hd_xong"),
 ("Hợp đồng thiếu giá trị", C, "hd", dict(tien=9_400_000_000), "hd_tien"),
 ("Chứng nhận PCCC hết hạn", B, "pccc", dict(den="2026-12-29"), "pccc"),
 ("Bảo lãnh bắt đầu sau đóng thầu", A, "bl:" + A, dict(tu="2027-02-01", den="2027-05-31"), "bl_han"),
 ("Cam kết tín dụng cho công ty khác", B, "td:" + B, dict(kh="CÔNG TY CỔ PHẦN KHÁC"), "td_ten"),
 ("Thiếu một ô tô tự đổ", C, "tb", dict(tai_sl=1), "oto"),
 ("Hợp đồng PCCC quá nhỏ", C, "hd", dict(pccc=150_000_000), "hd_pccc"),
 ("Cán bộ PCCC thiếu kinh nghiệm", B, "pccc", dict(nam=1, hd=0), "pccc_nam"),
 ("Đăng kiểm ô tô hết hạn", A, "tb", dict(tai_den="2026-12-15"), "oto"),
]
SACH = [("Bộ chuẩn A", A, None, {}), ("Bộ chuẩn B", B, None, {}), ("Bộ chuẩn C", C, None, {}),
 ("Bảo lãnh dài hơn yêu cầu", A, "bl:" + A, dict(ngay=150, den=G.cong("2026-12-31", 150))), ("Bảo lãnh tính từ ngày ký", B, "bl:" + B, dict(tu="2026-12-23", ngay=140, den=G.cong("2026-12-23", 140))),
 ("Số tiền cao hơn", C, "bl:" + C, dict(tien=310_000_000)), ("Viết “ngàn”, “lẻ”", A, "don:" + A, dict(gia=13_705_005_000, chu="mười ba tỉ bảy trăm lẻ năm triệu không trăm lẻ năm ngàn đồng chẵn")),
 ("Tên viết thường", B, "bl:" + B, dict(ten_nt="Công ty TNHH Xây dựng Mẫu Số Một")), ("Tên chủ đầu tư viết hoa", C, "bl:" + C, dict(cdt="SỞ GIÁO DỤC VÀ ĐÀO TẠO TỈNH GIA LAI")),
 ("Ít năm nhưng đủ hợp đồng", A, "cht", dict(nam=3, hd=1)), ("Hợp đồng cấp II", C, "hd", dict(cap="II")), ("Hạn chứng nhận đúng ngày đóng thầu", B, "pccc", dict(den="2026-12-30"))]

def giay_cua(m): return [*G.CHUNG, *(f"{t}:{m}" for t in ("bl", "td", "don"))]
def ca(m, k, d, ai):
    p = G.mau()
    if k: p[k].update(d)
    F = {f"hsmt:{g}.{t}": v for g in G.GOI for t, v in D.doc((GOC / f"data/hsmt/{g}.txt").read_text("utf8"), D.HSMT, ai)[0].items()}; chu = []
    for g in giay_cua(m):
        t = D.chu_pdf(G.in_pdf(g, p[g])); chu.append(f"[{g}]\n{t}"); F |= {f"{g}.{x}": v for x, v in D.doc(t, D.GIAY[g.split(":")[0]], ai)[0].items()}
    return {l.ma: r["tt"] for l in K.LUAT if (r := K.chay(l, m, F))}, "\n".join(chu)
CHI_TIET = []
def mot_lan(ai, m, chu):
    """Đối chứng: đưa hết cho LLM một lượt, hỏi có lỗi gì."""
    he = "Bạn soát hồ sơ dự thầu so với E-HSMT. Trả JSON; mỗi lỗi khiến hồ sơ không đạt là một phần tử truong: khoa là mã mục, gia_tri là lỗi, trich_dan là câu liên quan. Không có lỗi thì truong rỗng. khac để rỗng. Quy ước: ngày đóng thầu là ngày thứ nhất khi đếm số ngày hiệu lực; tiến độ ngắn hơn yêu cầu là đạt; giá trị, số lượng, thời hạn cao hơn mức tối thiểu là đạt; chỉ báo mục không đạt, không báo mục đạt."
    nd = "Mã mục:\n" + "\n".join(f"{l.ma}: {l.ten}" for l in K.LUAT if not isinstance(l, K.Trung) and l.ma not in ("chua_ro", "ai_nghi")) + f"\n\n<e_hsmt>\n{(GOC / f'data/hsmt/{m}.txt').read_text('utf8')}\n</e_hsmt>\n<ho_so>\n{chu}\n</ho_so>"
    r = ai._goi(he, nd, True).truong
    for t in r: CHI_TIET.append((m, t.khoa, t.gia_tri[:300]))
    return {t.khoa for t in r}
GOI_LAI = dict(khop=0, mot=0)
def lai(ten, f):
    """Mô hình trả sai khuôn JSON thì gọi lại tối đa 2 lần, áp như nhau cho hai bên."""
    for lan in range(3):
        try: return f()
        except LoiAI as e:
            if lan == 2 or "định dạng" not in str(e) and "JSON" not in str(e) and "thiếu" not in str(e): raise
            GOI_LAI[ten] += 1
def mot_ca(x, ai):
    ten, m, k, d = x[:4]; kq, chu = lai("khop", lambda: ca(m, k, d, ai))
    if not ai: return kq, None
    try: return kq, lai("mot", lambda: mot_lan(ai, m, chu))
    except LoiAI as e: GOI_LAI.setdefault("mot_hong", []).append(ten); return kq, set()
def do(ai=None):
    from concurrent.futures import ThreadPoolExecutor
    r = dict(do=0, vang=0, xanh=0); nham = 0; d1 = [0, 0]; dong = []; vang = 0
    with ThreadPoolExecutor(6 if ai else 1) as ex: tat = list(ex.map(lambda x: mot_ca(x, ai), [*LOI, *SACH]))
    for (ten, m, k, d, ma), (kq, b) in zip(LOI, tat):
        r[kq[ma]] += 1; o = ""
        if ai: d1[0] += ma in b; o = " | LLM một lượt: " + ("bắt" if ma in b else "SÓT")
        dong.append(f"{dict(do='bắt', vang='chuyển người', xanh='LỌT')[kq[ma]]:13} {ten}{o}")
    for (ten, m, k, d), (kq, b) in zip(SACH, tat[len(LOI):]):
        x = [a for a, t in kq.items() if t == "do"]; v = [a for a, t in kq.items() if t == "vang" and a not in ("bl_dk", "cht_trung", "tb_trung")]; nham += bool(x); vang += bool(v); o = f" (thêm mục vàng: {', '.join(v)})" if v else ""
        if ai: d1[1] += bool(b); o += f" | LLM một lượt: {'báo nhầm ' + ', '.join(sorted(b)) if b else 'sạch'}"
        dong.append(f"{'BÁO NHẦM' if x else 'sạch':13} {ten} {x or ''}{o}")
    return r, nham, d1, dong
if __name__ == "__main__":
    ai = AI(GOC / ".cache") if "--ai" in sys.argv else None
    if ai and ai.thieu: sys.exit(ai.thieu)
    r, nham, d1, dong = do(ai); print(*dong, sep="\n")
    print(f"\n{len(LOI)} lỗi cài sẵn: máy chặn {r['do']}, chuyển người {r['vang']}, lọt {r['xanh']}. {len(SACH)} bộ đúng: báo nhầm {nham}.")
    if ai: print(f"LLM một lượt: bắt {d1[0]}/{len(LOI)}, báo nhầm {d1[1]}/{len(SACH)}.")
    if ai: print(f"Mô hình đọc: {ai.vai.get('doc', ai.mau)}. Gọi lại vì sai khuôn: {GOI_LAI}.")
