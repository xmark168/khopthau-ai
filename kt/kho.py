"""Trạng thái buổi demo: nạp giấy, nhận thay đổi, lan truyền, soạn nháp, duyệt."""
import hashlib, re, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from . import doc as D, giay as G, kiem as K, lenh as L, nang_luc as N, vnpt as V
from .llm import LoiAI
from .tien_ich import gon, ngay_vn, tien

GOC = Path(__file__).resolve().parent.parent
TIN, GIAN = 0.95, 3        # OCR dưới 95% thì không cho xanh; mở mục chưa đủ 3 giây thì chưa cho duyệt
class Kho:
    def __init__(s, ai, lam=None):
        s.reader, s.voice = V.Reader(), V.Voice(); s.ai, s.khoa_ = ai, threading.RLock(); s.lam = Path(lam or GOC / "data/dang_chay"); s.dat_lai()
    def dat_lai(s):
        s.p = G.mau(); s.text, s.pdf = {}, {}
        for f in sorted((GOC / "data/hsmt").glob("*.txt")): s.text["hsmt:" + f.stem] = f.read_text("utf8")
        for k, p in s.p.items(): b = G.in_pdf(k, p); s.text[k] = D.chu_pdf(b); s._luu(k, b)
        s.goi = sorted((k[5:] for k in s.text if k.startswith("hsmt:")), key=list(G.GOI).index)
        s.tieng, s.muc_dem = None, 10; s.bot = None; s.nk, s.duyet, s.nhap, s.luu_y = [], {}, {}, []; s.vua = s.xet = s.tin = None; s.che_do = "luật"; s.F = {}
        for k in s.text: s._nap(k, *D.doc(s.text[k], s._bang(k)))
        s.np, s.C, s.nl_vua = N.mau(s.p), {}, None
        for k in s.np: s._in_cm(k)
        s.ghi("Nạp 3 E-HSMT thật và 14 giấy giả lập bằng luật đọc.")
    def _luu(s, k, b):
        """Bản dùng thật nằm trong bộ nhớ; file trên đĩa để người xem lấy ra thử."""
        s.pdf[k] = b
        try: s.lam.mkdir(parents=True, exist_ok=True); (s.lam / (k.replace(":", "_") + ".pdf")).write_bytes(b)
        except OSError: pass                              # đang có chương trình khác mở file
    def _bang(s, k): return D.HSMT if k.startswith("hsmt:") else D.GIAY[k.split(":")[0]]
    def _nap(s, k, F, loai=(), khac=()):
        for x in [x for x in s.F if x.startswith(k + ".")]: del s.F[x]
        s.F |= {f"{k}.{t}": v for t, v in F.items()}
        s.luu_y = [x for x in s.luu_y if x["giay"] != k] + [dict(giay=k, y=f"Loại “{t}”: {l}.") for t, l in loai] + [dict(giay=k, y=y) for y in khac]
    def ghi(s, x): s.nk.insert(0, x)

    def kq(s):
        ra = {}
        for m in s.goi:
            for l in K.LUAT:
                r = K.chay(l, m, s.F)
                if not r: continue
                if r["tt"] == K.VANG and s.duyet.get((m, l.ma)) == K.chu_ky(l, m, s.F): r = dict(tt=K.XANH, loi=r["loi"] + " Đã có người duyệt.", nguoi=True)
                ra[m, l.ma] = r
        for x in N.soat(s.F, s.C):                         # năng lực mâu thuẫn với nguồn thứ hai thì gói không được xanh, có duyệt cũng không
            for m in s.goi if x["sai"] else ():
                for l in x["luat"]:
                    if (m, l) in ra and ra[m, l]["tt"] == K.XANH: ra[m, l] = dict(tt=K.VANG, loi=ra[m, l]["loi"] + f" Nhưng hồ sơ năng lực chưa khớp. {x['loi']}", nl=True)
            for m in s.goi if x["xem"] and not x["sai"] else ():          # chỉ cần người xem thì vẫn duyệt được
                for l in x["luat"]:
                    if (m, l) in ra and ra[m, l]["tt"] == K.XANH and not ra[m, l].get("nguoi"):
                        d = s.duyet.get((m, l)) == K.chu_ky(K.THEO_MA[l], m, s.F)
                        ra[m, l] = dict(tt=K.XANH, loi=ra[m, l]["loi"] + " Đã có người duyệt.", nguoi=True) if d else dict(tt=K.VANG, loi=ra[m, l]["loi"] + " " + x["loi"])
        return ra
    def _doi(s, ten, doi, truoc):
        """So trước/sau; chỉ những cặp trong lan() mới được phép đổi."""
        sau, soat = s.kq(), [(m, l.ma) for m, l in K.lan(doi, s.goi)]
        hong = [x for x in soat if x in sau and sau[x]["tt"] != truoc.get(x, {}).get("tt")]
        s.vua = dict(ten=ten, soat=[x for x in soat if x in sau], doi=hong, tong=len(sau)); goi_doi = {x[5:].split(".")[0] for x in doi if x.startswith("hsmt:")}; s.nhap = {k: v for k, v in s.nhap.items() if k not in soat and k[0] not in goi_doi}
        s.ghi(f"{ten} Soát lại {len(s.vua['soat'])}/{len(sau)} mục, {len(hong)} mục đổi trạng thái.")

    def gia_han(s, m, n):
        if m not in s.goi or not 1 <= n <= 60: raise ValueError("Gói hoặc số ngày không hợp lệ.")
        cu = s.F[f"hsmt:{m}.dong"]["v"]; moi = G.cong(cu, n)
        return s.sua_doi(f"Mã TBMT: {m}. Chủ đầu tư gia hạn thời điểm đóng thầu từ ngày {ngay_vn(cu)} đến ngày {ngay_vn(moi)}.")
    def sua_doi(s, text, ai=False):
        """Mỗi câu trong thông báo hoặc thành thay đổi có câu trích, hoặc bắt người đọc. Không câu nào bị bỏ im lặng."""
        ma, F, sot = D.doc_sua(text)
        if len(ma) != 1 or ma[0] not in s.goi: raise ValueError("Thông báo phải có đúng một mã TBMT của gói đang theo dõi." + (f" Thấy {len(ma)} mã." if ma else ""))
        m, k, can_doc = ma[0], f"hsmt:{ma[0]}", []
        if ai:
            bang = {t: v for t, v in D.SUA.items() if t != "ma"}; kq = s.ai.trich(text, bang); A, loai = D.soat_ai(text, bang, kq.truong)
            for t, v in A.items():
                if t in F and F[t]["v"] == v["v"]: F[t]["cach"] = "luật và AI"; continue
                if F.get(t) or s.F.get(f"{k}.{t}", {}).get("v") == v["v"]: continue
                F[t] = v; can_doc.append(f"AI hiểu là {D.SUA[t][1].lower()}: {s._gt(t, v['v'])}, từ câu “{v['q']}”")
            for t in F.keys() & A.keys():
                if F[t]["v"] != A[t]["v"]: can_doc.append(f"luật đọc {s._gt(t, F[t]['v'])}, AI đọc {s._gt(t, A[t]['v'])}")
            q = [gon(v["q"]).casefold() for v in A.values()]; sot = [c for c in sot if not any(x in c.casefold() or c.casefold() in x for x in q)]
        for t in list(F):
            v = F[t]["v"]; cu = s.F.get(f"{k}.{t}", {}).get("v")
            if (t == "dong" and cu and not G.cong(cu, -60) <= v <= G.cong(cu, 365)) or (t == "bl_ngay" and not 30 <= v <= 730): can_doc.append(f"giá trị bất thường, chưa áp dụng: “{F.pop(t)['q']}”")
        can_doc += [f"chưa hiểu câu “{c}”" for c in sot]
        if not F and not can_doc: raise ValueError("Không thấy thay đổi nào trong thông báo.")
        truoc = s.kq(); doi = {f"{k}.{t}" for t in F}
        for t, v in F.items(): s.F[f"{k}.{t}"] = v
        if can_doc:
            cu = s.F.get(f"{k}.chua_ro", {}).get("v"); s.F[f"{k}.chua_ro"] = dict(v=(cu + " | " if cu else "") + "; ".join(can_doc)[:1500], q=gon(text)[:600], cach="thông báo"); doi.add(f"{k}.chua_ro")
        nhan = {"dong": "đóng thầu", "bl_tien": "giá trị bảo lãnh", "bl_ngay": "thời hạn bảo lãnh", "dt": "doanh thu"}
        s._doi(f"{G.GOI[m]['ten']}: " + ("đổi " + ", ".join(f"{nhan[t]} thành {s._gt(t, v['v'])}" for t, v in F.items()) if F else "có thông báo sửa đổi") + (f", còn {len(can_doc)} chỗ cần người đọc" if can_doc else "") + ".", doi, truoc)
    @staticmethod
    def _gt(t, v): return ngay_vn(v) if t == "dong" else f"{v} ngày" if t == "bl_ngay" else tien(v) + " đồng"
    def xet_goi(s, text, ai=False):
        """Gói chưa theo dõi: kho hồ sơ sẵn có đáp ứng tới đâu, còn phải xin giấy gì. Không đổi trạng thái 3 gói kia."""
        F, loai, khac = D.doc(text, D.HSMT, s.ai if ai else None); m = F.get("ma", {}).get("v", "gói mới")
        if len(F) < 5: raise ValueError("Đọc được quá ít yêu cầu trong văn bản này. Dán phần Thông báo mời thầu, Chương II và Chương III.")
        T = s.F | {f"hsmt:{m}.{t}": {a: b for a, b in v.items() if a != "mot"} for t, v in F.items()}; muc = []
        for l in K.LUAT:
            if l.loai not in G.CHUNG or isinstance(l, K.Trung): continue
            r = K.chay(l, m, T) or dict(tt=K.VANG, loi="Không thấy yêu cầu này trong đoạn đã dán. Cần người xác nhận.")
            mot = {F[k.split(".")[-1]].get("mot") for k in l.dau_vao(m) if k.startswith("hsmt:") and k in T} - {None}
            if mot: r = dict(tt=K.VANG if r["tt"] == K.XANH else r["tt"], loi=r["loi"] + f" Yêu cầu này chỉ {mot.pop()} đọc ra, xem lại câu trích.")
            muc.append(dict(ten=l.ten, **r, q=[v["q"] for k in l.dau_vao(m) if k.startswith("hsmt:") and k in T for v in [T[k]]][:2]))
        h = lambda t, f=tien: f(F[t]["v"]) if t in F else "(chưa đọc được)"
        den = ngay_vn(G.cong(F["dong"]["v"], F["bl_ngay"]["v"] - 1)) if {"dong", "bl_ngay"} <= set(F) else "(chưa đọc được)"
        can = [f"Thư bảo lãnh dự thầu {h('bl_tien')} đ, hiệu lực đến ít nhất {den}.", f"Cam kết tín dụng {h('td_tien')} đ, hiệu lực đến {h('td_den', ngay_vn)}.", f"Đơn dự thầu, hiệu lực {h('hl')} ngày, tiến độ tối đa {h('th')} ngày."]
        s.xet = dict(ma=m, dong=F.get("dong", {}).get("v"), muc=muc, can=can, khac=khac + [f"Loại “{t}”: {l}." for t, l in loai], cach="AI" if ai else "luật")
        s.ghi(f"Xét gói {m}: {sum(x['tt'] == 'xanh' for x in muc)}/{len(muc)} điều kiện năng lực đạt.")
    # --- Đệm an toàn: thử trước mọi mức gia hạn khi chưa có gì xảy ra
    def dem(s, toi=60):
        ra = {}
        for m in s.goi:
            k = f"hsmt:{m}.dong"; ls = [l for l in K.LUAT if k in l.dau_vao(m) and not isinstance(l, K.Trung)]; do = lambda F: {l.ma for l in ls if (r := K.chay(l, m, F)) and r["tt"] == K.DO}
            nay, gay = do(s.F), {}
            for n in range(1, toi + 1):
                for ma in do(s.F | {k: s.F[k] | {"v": G.cong(s.F[k]["v"], n)}}) - nay: gay.setdefault(ma, n)
            ra[m] = dict(nay=sorted(nay), gay=[dict(ma=a, ten=K.THEO_MA[a].ten, n=n) for a, n in sorted(gay.items(), key=lambda x: x[1])], chiu=min(gay.values(), default=toi + 1) - 1)
        return ra
    def _dem_giay(s, n):
        """Giấy nào phải xin dài hơn để cả 3 gói chịu được gia hạn thêm n ngày. Gom theo giấy, không theo gói."""
        can = {}
        for m, d in s.dem(n).items():
            dong = G.cong(s.F[f"hsmt:{m}.dong"]["v"], n)
            for ma in d["nay"] + [x["ma"] for x in d["gay"]]:
                if ma == "bl_han": can[f"bl:{m}"] = dict(ngay=s.F[f"hsmt:{m}.bl_ngay"]["v"] + n, den=G.cong(dong, s.F[f"hsmt:{m}.bl_ngay"]["v"] - 1), tu=s.F[f"hsmt:{m}.dong"]["v"])
                elif ma in ("dao", "oto", "pccc"):
                    g, t = {"dao": ("tb", "dao_den"), "oto": ("tb", "tai_den"), "pccc": ("pccc", "den")}[ma]; x = can.setdefault(g, {}); x[t] = max(x.get(t, ""), dong)
        return can
    def xin_mot_lan(s, n):
        if not 1 <= n <= 60: raise ValueError("Số ngày đệm phải từ 1 đến 60.")
        can = s._dem_giay(n)
        if not can: raise ValueError(f"Hồ sơ đã chịu được gia hạn {n} ngày.")
        truoc, doi = s.kq(), set()
        for k, d in can.items(): doi |= s._in(k, **d)
        s._doi(f"Giả lập: xin một lần {len(can)} giấy, đủ chịu gia hạn {n} ngày.", doi, truoc)

    # --- Hồ sơ năng lực: đối chiếu điều tự khai với nguồn thứ hai
    def _nap_cm(s, k, b, t, doan=(), ai=None):
        kq = D.doc(t, N.GIAY[k], ai)[0]
        if not kq: raise ValueError(f"Không đọc được trường nào của giấy {N.TEN[k]}.")
        for x in [x for x in s.C if x.startswith(k + ".")]: del s.C[x]
        s.C |= {f"{k}.{x}": v | ({"ocr": d} if doan and (d := s._tin(doan, v.get("q") or "")) < TIN else {}) for x, v in kq.items()}; s.pdf["cm_" + k] = b
    def _in_cm(s, k, /, **doi): p = s.np[k] | doi; b = N.in_pdf(k, p); s._nap_cm(k, b, D.chu_pdf(b)); s.np[k] = p
    def tai_cm(s, b, ai=False):
        """Nạp một giấy chứng minh bất kỳ: tự nhận loại, đọc, đối chiếu lại."""
        t, doan = s._chu(b); k = N.nhan_loai(t)
        if not k: raise ValueError("Chưa nhận ra loại giấy. Đang nhận: " + ", ".join(N.TEN.values()) + ".")
        truoc = {x["ma"]: x["tt"] for x in N.soat(s.F, s.C)}; s._nap_cm(k, b, t, doan, s.ai if ai else None); s._ghi_nl(f"Nạp {N.TEN[k]}", truoc)
    def _ghi_nl(s, viec, truoc):
        doi = [x for x in N.soat(s.F, s.C) if x["tt"] != truoc[x["ma"]]]; s.nl_vua = [x["ma"] for x in doi]
        s.ghi(f"{viec}. Đối chiếu lại hồ sơ năng lực: {len(doi)} mục đổi" + (": " + ", ".join(x["ten"] for x in doi) if doi else "") + ".")
    def thu_nl(s, viec):
        """Tình huống giả lập từ bên ngoài, đi qua đúng đường: in giấy mới, đọc lại từ PDF, đối chiếu."""
        a, b, c = s.p["tc"]["dt"]; v = {"thue": ("Giả lập: tờ khai thuế 2024 thấp hơn báo cáo tài chính", "thue", dict(dt=(a, b - 2_400_000_000, c))), "bhxh": ("Giả lập: BHXH bổ sung chỉ huy trưởng hiện tại", "bhxh", dict(ds=f"{s.p['cht']['ten']}; {s.p['pccc']['ten']}; Lê Thị Mẫu")), "ccht": ("Giả lập: nhận chứng chỉ của chỉ huy trưởng hiện tại", "ccht", dict(ten=s.p["cht"]["ten"]))}[viec]
        truoc = {x["ma"]: x["tt"] for x in N.soat(s.F, s.C)}; s._in_cm(v[1], **v[2]); s._ghi_nl(v[0], truoc)
    def nang_luc(s):
        """Kèm các gói đang dùng năng lực đó, để biết hỏng thì ảnh hưởng đâu."""
        kq = s.kq(); return [x | dict(goi=[G.GOI[m]["ten"] for m in s.goi if any((m, l) in kq for l in x["luat"])]) for x in N.soat(s.F, s.C)]

    # --- Tin báo bằng lời
    def nghe(s, wav): s.nhan_tin(s.voice.nghe(wav))
    def nhan_tin(s, chu):
        if not gon(chu): raise ValueError("Chưa có nội dung tin báo.")
        de, sot = L.hieu(chu[:2000], {m: s.F[f"hsmt:{m}.dong"]["v"] for m in s.goi}, s.p["cht"]["ten"], None if s.ai.thieu else s.ai)
        s.tin = dict(chu=gon(chu)[:2000], de=[d | {"id": i} for i, d in enumerate(de)], sot=sot); s.ghi(f"Nhận tin báo: hiểu {len(de)} việc, {len(sot)} đoạn chưa hiểu. Chờ người xác nhận.")
    def lam_lenh(s, i, ok):
        d = next((x for x in (s.tin or {}).get("de", []) if x["id"] == i), None)
        if not d: raise ValueError("Việc này không còn trong danh sách chờ.")
        if ok:
            if d["viec"] == "nghi_viec": s.nghi_viec()
            elif d["viec"] == "may_hong": s._thay("tb", "Bớt một máy đào.", gau_sl=max(0, s.p["tb"]["gau_sl"] - 1))
            else:
                from datetime import date
                s.gia_han(d["goi"], (date.fromisoformat(d["gt"]) - date.fromisoformat(s.F[f"hsmt:{d['goi']}.dong"]["v"])).days)
        else: s.ghi(f"Bỏ qua: {d['ten']}.")
        s.tin["de"].remove(d)
    def ban_tin(s, m=None):
        """Lời báo cho giám đốc. Mọi chữ và số do code ghép từ trạng thái, không qua LLM."""
        kq, dem, ra = s.kq(), s.dem(), []
        for g in [m] if m else sorted(s.goi, key=lambda g: s.F[f"hsmt:{g}.dong"]["v"]):
            x = {t: [K.THEO_MA[a].ten for (b, a), r in kq.items() if b == g and r["tt"] == t] for t in ("do", "vang")}
            c = f"{G.GOI[g]['ten']}, đóng thầu ngày {ngay_vn(s.F[f'hsmt:{g}.dong']['v'])}: "
            c += f"chưa nộp được, {len(x['do'])} lỗi: {', '.join(x['do'])}." if x["do"] else f"còn {len(x['vang'])} mục chờ người đọc: {', '.join(x['vang'])}." if x["vang"] else "khớp mọi phần đã kiểm."
            if not x["do"]: c += f" Nếu gia hạn thì chịu được {dem[g]['chiu']} ngày." if dem[g]["chiu"] < 60 else ""
            ra.append(c)
        return " ".join(ra)
    def tra_bot(s, hoi):
        """Cho thẻ API của SmartBot gọi vào: tên gói -> câu trả lời. Chỉ đọc, không đổi gì."""
        g = L._goi(hoi); return s.ban_tin(g) if g else "Tôi đang theo dõi: " + ", ".join(G.GOI[m]["ten"] for m in s.goi) + ". Bạn hỏi gói nào?"
    def hoi_bot(s, hoi):
        """Mô phỏng khung chat SmartBot trên trang demo; câu trả lời là của tra_bot thật."""
        s.bot = dict(hoi=gon(hoi)[:300], tra=s.tra_bot(gon(hoi)[:300])); s.ghi("Trả lời giám đốc từ kết quả kiểm tra hiện có, số liệu do mã nguồn ghép.")
    def doc_tin(s): s.tieng = dict(chu=s.ban_tin(), link=None if s.voice.thieu else s.voice.noi(s.ban_tin()))
    def nghi_viec(s):
        s._thay("cht", f"{s.p['cht']['ten']} nghỉ việc.", tt="đã nghỉ việc")
    def _in(s, k, /, **doi):
        """In PDF rồi đọc lại. Đọc lỗi thì không đổi gì cả."""
        p = s.p[k] | doi; b = G.in_pdf(k, p); t = D.chu_pdf(b); kq = D.doc(t, s._bang(k), s.ai if s.che_do == "AI" and not s.ai.thieu else None)
        cu = {x for x in s.F if x.startswith(k + ".")}; s.p[k], s.text[k] = p, t; s._luu(k, b); s._nap(k, *kq)
        return cu | {x for x in s.F if x.startswith(k + ".")}
    def _thay(s, k, viec, /, **doi): truoc = s.kq(); s._doi(viec, s._in(k, **doi), truoc)
    def giay_moi(s, k):
        """Giả lập bên phát hành trả giấy đã sửa: in PDF mới theo yêu cầu hiện hành rồi ĐỌC LẠI từ PDF."""
        if k not in s.p: raise ValueError("Không có giấy này.")
        p, loai, d = s.p[k], k.split(":")[0], {}
        y = lambda t: [s.F[f"hsmt:{m}.{t}"]["v"] for m in s.goi if f"hsmt:{m}.{t}" in s.F]
        if ":" in k:
            m = k.split(":")[1]; h = {t: s.F[f"hsmt:{m}.{t}"]["v"] for t in D.HSMT if f"hsmt:{m}.{t}" in s.F}
            if loai == "bl": d.update(tien=h["bl_tien"], chu=None, tu=h["dong"], ngay=h["bl_ngay"], den=G.cong(h["dong"], h["bl_ngay"] - 1))
            if loai == "td": d.update(tien=max(p["tien"], h["td_tien"]), den=max(p["den"], h["td_den"]))
            if loai == "don": d.update(hl=max(p["hl"], h["hl"]), th=min(p["th"], h["th"]), chu=None)
        elif loai == "cht": d.update(ten="Đỗ Văn Mẫu", tt="đang làm việc", nam=max(y("cht_nam")) + 1, hd=2)
        elif loai == "pccc": d.update(den=G.cong(max(y("dong")), 365), tt="đang làm việc", nam=max(d["nam"], 5))
        elif loai == "tb": d.update(dao_den=G.cong(max(y("dong")), 180), tai_den=G.cong(max(y("dong")), 180))
        else: raise ValueError("Năng lực thật (doanh thu, hợp đồng) không thể xin giấy mới. Cần liên danh hoặc bỏ gói.")
        s._thay(k, f"Nhận giấy mới: {G.TEN[loai]}{' - ' + G.GOI[m]['ten'] if ':' in k else ''}.", **d)
    def _chu(s, b):
        """PDF có lớp chữ thì đọc thẳng; bản quét thì qua SmartReader, kèm độ tin."""
        try: return D.chu_pdf(b), []
        except D.AnhQuet:
            if not s.reader.thieu: return s.reader.ocr(b)
            if s.ai.vnpt and not s.ai.thieu:
                s.ai.goc, s.ai.lan = hashlib.sha256(b).hexdigest(), 0
                return D.ocr_hai_lan(b, s.ai.anh)
            raise
    @staticmethod
    def _tin(doan, q=""):
        """Độ tin thấp nhất của các đoạn nằm trong câu trích; không khớp đoạn nào thì lấy thấp nhất cả giấy."""
        q = gon(q).casefold(); gan = [d for t, d in doan if q and (x := gon(t).casefold()) and (x in q or q in x)]
        return min(gan or [d for _, d in doan], default=1)
    def sua_tep(s, m, b, ai=False):
        """Tệp sửa đổi E-HSMT đính kèm thông báo. Người dùng chọn gói; tệp ghi mã gói khác thì từ chối."""
        if m not in s.goi: raise ValueError("Không có gói này.")
        t, doan = s._chu(b); tin = s._tin(doan); ma = set(re.findall(r"IB\d{10}", t))
        if ma - {m}: raise ValueError("Tệp này ghi mã gói khác: " + ", ".join(sorted(ma - {m})) + ".")
        s.sua_doi((t if ma else f"Mã TBMT: {m}.\n{t}") + (f"\nBản quét, độ tin OCR thấp nhất {tin:.0%}, phải so lại với tệp gốc" if tin < TIN else ""), ai)
    def tai_len(s, k, b):
        if k not in s.p: raise ValueError("Không có giấy này.")
        t, doan = s._chu(b); truoc = s.kq(); cu = {x for x in s.F if x.startswith(k + ".")}
        kq = D.doc(t, s._bang(k), s.ai if s.che_do == "AI" and not s.ai.thieu else None)
        if doan: kq = ({x: v | ({"ocr": d} if (d := s._tin(doan, v.get("q") or "")) < TIN else {}) for x, v in kq[0].items()}, *kq[1:])
        s.text[k] = t; s._nap(k, *kq); s._luu(k, b)
        s._doi(f"Nạp file cho {G.TEN[k.split(':')[0]]}.", cu | {x for x in s.F if x.startswith(k + ".")}, truoc)
    def doc_ai(s):
        doc = lambda k: D.doc(s.text[k], s._bang(k), s.ai)
        if s.ai.ncc == "ghi": kq = {k: doc(k) for k in s.text}          # phát lại thì không cần luồng, trình duyệt cũng không có luồng
        else:
            with ThreadPoolExecutor(4) as ex: kq = dict(zip(s.text, ex.map(doc, s.text)))
        truoc, giu, cu = s.kq(), {k: v for k, v in s.F.items() if k.startswith("hsmt:")}, set(s.F)
        doi = {f"hsmt:{m}.{t}" for m in s.goi for t in (*D.SUA, "chua_ro", "ai_nghi") if t != "ma" and f"hsmt:{m}.{t}" in giu and giu.get(f"hsmt:{m}.{t}", {}).get("v") != D.doc_luat(s.text[f"hsmt:{m}"], D.HSMT).get(t, {}).get("v")}
        for k, v in kq.items(): s._nap(k, *v)
        for x in doi: s.F[x] = giu[x]                      # thông báo sửa đổi thắng bản gốc
        s.che_do = "AI"; lech = sum("lech" in v for v in s.F.values()); loai = sum(len(v[1]) for v in kq.values())
        s._doi(f"AI ({s.ai.mau}) đọc lại {len(kq)} văn bản: {len(s.F)} trường, {lech} trường lệch với luật, {loai} trường bị loại vì trích dẫn sai.", cu | set(s.F), truoc)
    def phan_bien(s, m):
        """AI đi tìm yêu cầu mà luật chưa kiểm. Chỉ được nêu nghi vấn kèm câu trích thật; không được đổi đỏ/xanh của luật."""
        if m not in s.goi: raise ValueError("Không có gói này.")
        k = f"hsmt:{m}"; t = s.text[k]; gs = [x for x in s.text if x in G.CHUNG or x.endswith(":" + m) and x != k]
        ds = s.ai.phan_bien(t, "\n\n".join(f"[{G.TEN[x.split(':')[0]]}]\n{s.text[x]}" for x in gs), [l.ten for l in K.LUAT if (r := K.chay(l, m, s.F)) and l.ma != "ai_nghi"])
        goc = gon(t).casefold(); tot = [x for x in ds if trich_that(x.trich_dan, goc)][:6]
        truoc = s.kq(); s.F.pop(f"{k}.ai_nghi", None)
        if tot: s.F[f"{k}.ai_nghi"] = dict(v=" ".join(f"({i}) {x.gia_tri.rstrip('.')}." for i, x in enumerate(tot, 1)), q=" | ".join(gon(x.trich_dan)[:200] for x in tot), cach="AI")
        s._doi(f"AI phản biện gói {G.GOI[m]['ten']}: nêu {len(tot)} điểm, loại {len(ds) - len(tot)} điểm không có câu trích thật.", {f"{k}.ai_nghi"}, truoc)
    def duyet_muc(s, m, ma, giay=None):
        """giay: thời gian từ lúc mở câu trích đến lúc bấm. Bấm quá nhanh nghĩa là chưa đọc."""
        if giay is not None and giay < GIAN: raise ValueError("Bạn vừa mở mục này. Đọc câu trích rồi hãy xác nhận.")
        r = s.kq().get((m, ma))
        if not r or r["tt"] != K.VANG: raise ValueError("Chỉ duyệt được mục đang vàng. Mục đỏ phải sửa giấy.")
        if r.get("nl"): raise ValueError("Năng lực này đang mâu thuẫn với nguồn thứ hai. Bổ sung giấy chứng minh, không duyệt qua được.")
        if any(k not in s.F for k in K.THEO_MA[ma].dau_vao(m)): raise ValueError("Trường chưa đọc được thì không duyệt được. Nạp lại giấy.")
        s.duyet[m, ma] = K.chu_ky(K.THEO_MA[ma], m, s.F); s.ghi(f"Người duyệt xác nhận: {K.THEO_MA[ma].ten} - {G.GOI[m]['ten']}{f', đọc {giay:.0f} giây' if giay else ''}.")

    def soan(s, m, ma):
        l = K.THEO_MA.get(ma); r = s.kq().get((m, ma))
        if not r or r["tt"] != K.DO: raise ValueError("Chỉ soạn bản sửa cho mục đỏ.")
        h = lambda t: s.F[f"hsmt:{m}.{t}"]["v"]; dk = {"Nhà thầu": G.CTY, "Mã TBMT": m, "Chủ đầu tư": h("cdt")}
        if l.loai == "bl":
            nhan, viec = G.NH, "Đề nghị ngân hàng phát hành sửa đổi thư bảo lãnh dự thầu"
            dk |= {"Số tiền bảo lãnh": tien(h("bl_tien")) + " đồng", "Hiệu lực từ ngày": ngay_vn(h("dong")), "Số ngày hiệu lực": f"{h('bl_ngay')} ngày", "Hiệu lực đến hết ngày": ngay_vn(G.cong(h("dong"), h("bl_ngay") - 1))}
        elif l.loai == "td": nhan, viec = G.NH, "Đề nghị ngân hàng cấp lại cam kết tín dụng"; dk |= {"Hạn mức tối thiểu": tien(h("td_tien")) + " đồng", "Hiệu lực đến ngày": ngay_vn(h("td_den"))}
        elif l.loai == "cht": nhan, viec = "Phòng Nhân sự", "Đề nghị cử chỉ huy trưởng thay thế"; dk |= {"Kinh nghiệm tối thiểu": f"{h('cht_nam')} năm hoặc {h('cht_hd')} hợp đồng tương tự", "Cần xong trước ngày đóng thầu": ngay_vn(h("dong"))}
        elif l.loai == "pccc": nhan, viec = "Phòng Nhân sự", "Đề nghị bổ sung hồ sơ cán bộ PCCC"; dk |= {"Còn hiệu lực đến ít nhất ngày": ngay_vn(h("dong"))}
        elif l.loai == "tb": nhan, viec = "Đội thiết bị", "Đề nghị kiểm định lại hoặc thay thiết bị"; dk |= {"Kiểm định còn hiệu lực đến ít nhất ngày": ngay_vn(h("dong")), "Dung tích gầu tối thiểu": f"{h('gau')} m3".replace(".", ","), "Tải trọng ô tô tối thiểu": f"{h('tai')} tấn".replace(".", ",")}
        elif l.loai == "don": nhan, viec = "Phòng Dự thầu", "Yêu cầu lập lại đơn dự thầu"; dk |= {"Hiệu lực E-HSDT tối thiểu": f"{h('hl')} ngày", "Thời gian thực hiện tối đa": f"{h('th')} ngày"}
        else: raise ValueError("Mục này thuộc năng lực thật, không sửa được bằng giấy. Cần liên danh hoặc bỏ gói.")
        dk = {"Kính gửi": nhan} | dk; bang = "\n".join(f"- {k}: {v}" for k, v in dk.items() if k not in ("Kính gửi", "Nhà thầu")); mau = f"Kính gửi: {nhan}\n\n{G.CTY} {viec[0].lower() + viec[1:]} với các nội dung sau:\n" + bang + "\n\nTrân trọng."
        nguon, chu = "mẫu có sẵn", mau
        if not s.ai.thieu:
            ai_dk = {"Kính gửi": nhan, "Nhà thầu": G.CTY}; t = s.ai.soan(viec, ai_dk); loi = soat_nhap(t)
            if loi: t = s.ai.soan(viec, ai_dk, loi); loi = soat_nhap(t)          # hỏi lại đúng một lần, vẫn sai thì dùng mẫu
            if loi: nguon = f"mẫu có sẵn (bản AI bị loại: {loi})"
            else: nguon, chu = f"lời văn của AI {s.ai.mau}, số liệu do phần mềm chèn", re.sub(r"[\s:.,;]*\[SO_LIEU\][\s.,;]*", lambda _: ":\n" + bang + "\n\n", t)
        s.nhap[m, ma] = dict(chu=chu, nguon=nguon); s.ghi(f"Soạn nháp: {viec}. Chưa gửi đi đâu.")

    def xem(s):
        kq = s.kq(); vua = s.vua or dict(ten="", soat=[], doi=[], tong=len(kq)); goi = []
        cap = lambda a: "do" if "do" in a else "vang" if "vang" in a else "xanh"
        canh = {}
        for (m, ma), r in kq.items():
            l = K.THEO_MA[ma]; g = l.loai if l.loai in G.CHUNG else f"{l.loai}:{m}"; canh.setdefault((g, m), []).append((ma, r["tt"]))
        for m in s.goi:
            muc = []
            for l in K.LUAT:
                if (m, l.ma) not in kq: continue
                bc = [dict(k=k, giay="E-HSMT" if k.startswith("hsmt") else G.TEN[k.split(":")[0].split(".")[0]], **s.F[k]) for k in l.dau_vao(m) if k in s.F]
                muc.append(dict(ma=l.ma, ten=l.ten, giay=l.loai if l.loai in G.CHUNG else f"{l.loai}:{m}", nang=l.nang, **kq[m, l.ma], bc=bc, vua=(m, l.ma) in vua["soat"], doi=(m, l.ma) in vua["doi"], nhap=s.nhap.get((m, l.ma))))
            t = [x["tt"] for x in muc]
            goi.append(dict(ma=m, ten=G.GOI[m]["ten"], tinh=G.GOI[m]["tinh"], cdt=G.GOI[m]["cdt"], dong=s.F[f"hsmt:{m}.dong"]["v"], tt=cap(t), dem={c: t.count(c) for c in ("do", "vang", "xanh")}, muc=muc))
        return dict(goi=goi, giay=[dict(k=k, ten=G.TEN[k.split(":")[0]], goi=G.GOI[k.split(":")[1]]["ten"] if ":" in k else "Kho dùng chung") for k in [*G.CHUNG, *(f"{t}:{m}" for m in s.goi for t in ("bl", "td", "don"))]],
            canh=[dict(giay=g, goi=m, tt=cap([x[1] for x in v]), vua=any((m, x[0]) in vua["soat"] for x in v), doi=any((m, x[0]) in vua["doi"] for x in v)) for (g, m), v in canh.items()],
            vua=dict(ten=vua["ten"], soat=len(vua["soat"]), doi=len(vua["doi"]), tong=vua["tong"]), nk=s.nk[:12], tin=s.tin, dem=s.dem(), xin=[f"{G.TEN[k.split(':')[0]]}{' - ' + G.GOI[k[3:]]['ten'] if ':' in k else ''}: đến {' và '.join(ngay_vn(v) for t, v in d.items() if t.endswith('den'))}" for k, d in s._dem_giay(s.muc_dem).items()], muc_dem=s.muc_dem, tieng=s.tieng, bot=s.bot, vnpt=[dict(ten=x.nhan, noi=not x.thieu) for x in (s.reader, s.voice, V.Bot())], xet=s.xet, nl=s.nang_luc(), nl_vua=s.nl_vua, luu_y=s.luu_y, che_do=s.che_do, ai=dict(san=not s.ai.thieu, mau=s.ai.mau, thieu=s.ai.thieu, ghi=s.ai.ncc == "ghi"))

def trich_that(q, goc):
    """Mô hình hay nối nhiều đoạn trích bằng “/”, “;” hoặc “...”. Mọi đoạn đều phải có nguyên văn trong E-HSMT, đoạn dài nhất từ 15 ký tự."""
    q = gon(q).casefold(); d = [x for x in re.split(r"\s*(?:\.{3}|…|\s/\s|;|\|)\s*", q) if x]
    return bool(q) and (q in goc or max(map(len, d), default=0) >= 15 and all(x in goc for x in d))

def soat_nhap(t):
    """AI chỉ viết lời. Mọi con số do phần mềm chèn, nên lời văn có số nào là loại."""
    if t.count("[SO_LIEU]") != 1: return "không chừa đúng một chỗ chèn số liệu"
    x = t.replace("[SO_LIEU]", " ")
    if re.search(r"\d|%|(?i:\b(?:triệu|tỷ|tỉ|nghìn|ngàn|phần trăm)\b)", x): return "có số liệu lạ"
    return "quá dài" if len(x) > 1500 else ""
