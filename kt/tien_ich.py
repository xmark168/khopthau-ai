"""Đọc ngày, tiền và số viết bằng chữ tiếng Việt."""
import re, unicodedata
from datetime import date

def gon(s): return re.sub(r"\s+", " ", unicodedata.normalize("NFC", s or "").replace("\xad", "-")).strip()

def ngay(s):
    """Mọi ngày có trong chuỗi, dạng YYYY-MM-DD."""
    ra = []
    for d, m, y in re.findall(r"(?<!\d)(\d{1,2})\s*(?:/|-|\s+tháng\s+)\s*(\d{1,2})\s*(?:/|-|\s+năm\s+)\s*(\d{4})(?!\d)", s or ""):
        try: ra.append(date(int(y), int(m), int(d)).isoformat())
        except ValueError: pass
    return ra + re.findall(r"(?<!\d)\d{4}-\d\d-\d\d(?!\d)", s or "")

_SO = r"\d{1,3}(?:\.\d{3})+(?:,\d+)?(?!\d)|\d{1,3}(?:,\d{3}){2,}(?!\d)|\d{1,3}(?: \d{3}){2,}(?!\d)|\d+(?:[.,]\d+)?"
_HE = {"nghìn": 10**3, "ngàn": 10**3, "triệu": 10**6, "tỷ": 10**9, "tỉ": 10**9}
def _mot(x):
    if re.fullmatch(r"\d{1,3}(?:\.\d{3})+(?:,\d+)?", x): x = x.replace(".", "")
    elif re.fullmatch(r"\d{1,3}(?:[ ,]\d{3}){2,}", x): x = re.sub("[ ,]", "", x)
    return float(x.replace(",", "."))
def so(s):
    """Mọi số trong chuỗi. 1.234.567 | 1,234,567 | 1 234 567 | 0,8 | 350 triệu | 2 tỷ 500 triệu."""
    ra = []; s = s or ""
    for m in re.finditer(rf"({_SO})(?:\s*(tỷ|tỉ)\s+({_SO})\s*(triệu)\b|\s*(nghìn|ngàn|triệu|tỷ|tỉ)\b)?", s, re.I):
        v = _mot(m[1]) * 10**9 + _mot(m[3]) * 10**6 if m[2] else _mot(m[1]) * _HE.get((m[5] or "").lower(), 1)
        v = round(v, 6); ra.append(int(v) if v == int(v) else v)
        m0, m1 = m.span()
        if re.search(r"(?:^|[^\w)])[-−–]$|\bâm\s*$", s[:m0]) or (s[:m0].endswith("(") and s[m1:m1 + 1] == ")" and ra[-1] > 999): ra[-1] = -ra[-1]
    return ra

def tien(n): return f"{int(n):,}".replace(",", ".")
def ngay_vn(iso): y, m, d = iso.split("-"); return f"{d}/{m}/{y}"

_D = "không một hai ba bốn năm sáu bảy tám chín".split()
_G = {**{t: i for i, t in enumerate(_D)}, "mốt": 1, "tư": 4, "lăm": 5, "nhăm": 5, "bẩy": 7}
_BO = {"đồng", "chẵn", "linh", "lẻ", "vnd", "và"}

def chu_ra_so(s):
    """'hai tỷ, năm triệu đồng chẵn' -> 2005000000. Từ lạ hoặc sai thứ tự hàng thì trả None, không đoán."""
    ty = None; tong = 0; he_cu = 10**9; nghin = None      # nghin: nhóm "x nghìn" vừa đọc, để hiểu "x nghìn triệu"
    n, cho, bac, co = 0, None, 3, False                    # bac: 3 chưa có gì, 2 đã qua trăm, 1 đã qua chục, 0 đã có đơn vị
    def nhom(): return n + (cho or 0)
    for t in re.findall(r"\w+", gon(s).lower().replace("việt nam", " ")):
        if t in _BO: continue
        if t in _G:
            if cho is not None or bac == 0: return None
            cho, co = _G[t], True
        elif t == "mười":
            if cho is not None or bac < 2: return None
            n, bac, co = n + 10, 1, True
        elif t == "mươi":
            if cho is None or bac < 2: return None
            n, cho, bac = n + cho * 10, None, 1
        elif t == "trăm":
            if cho is None or bac < 3: return None
            n, cho, bac = cho * 100, None, 2
        elif t in _HE:
            he = _HE[t]
            if he == 10**9:
                if ty is not None or not (co or tong) or tong + nhom() >= 10**6: return None
                ty, tong, he_cu, nghin = tong + nhom(), 0, 10**9, None
            elif not co:
                if he != 10**6 or nghin is None or tong != nghin * 1000: return None
                tong, he_cu, nghin = nghin * 10**9, 10**6, None
            else:
                if he >= he_cu: return None
                nghin = nhom() if he == 1000 else None; tong += nhom() * he; he_cu = he
            n, cho, bac, co = 0, None, 3, False
        else: return None
    if ty is None and not tong and not co: return None
    return (ty or 0) * 10**9 + tong + nhom()

def so_ra_chu(n):
    def ba(x, day):
        t, c, d = x // 100, x // 10 % 10, x % 10; r = []
        if t or day: r += [_D[t], "trăm"]
        if c == 0 and d and r: r.append("linh")
        elif c == 1: r.append("mười")
        elif c > 1: r += [_D[c], "mươi"]
        if d: r.append("mốt" if d == 1 and c > 1 else "lăm" if d == 5 and c else _D[d])
        return r
    ra, dau = [], False
    for he, ten in ((10**9, "tỷ"), (10**6, "triệu"), (10**3, "nghìn"), (1, "")):
        x, n = divmod(n, he)
        if x: ra += ba(x, dau) + ([ten] if ten else []); dau = True
    return " ".join(ra) + " đồng"
