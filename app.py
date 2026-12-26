"""Chạy: python app.py  rồi mở http://127.0.0.1:5178"""
import base64, hmac, json, os, sys, time
from urllib.parse import parse_qs, urlsplit
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
try: from dotenv import load_dotenv
except ImportError: load_dotenv = lambda *a: None          # chạy trong trình duyệt
GOC = Path(__file__).resolve().parent; load_dotenv(GOC / ".env")
from kt import demo, nang_luc as N
from kt.ghi import ChuaGhi, PhatLai
from kt.kho import Kho
from kt.llm import AI, LoiAI
CONG = int(os.environ.get("KT_PORT", 5178)); KHO = None

def lam(viec, d):
    s = KHO
    {"dat_lai": lambda: s.dat_lai(), "gia_han": lambda: s.gia_han(d["goi"], d["ngay"] if type(d["ngay"]) is int else 0), "sua_doi": lambda: s.sua_doi(str(d["chu"])[:20000], not s.ai.thieu),
     "sua_tep": lambda: s.sua_tep(d["goi"], base64.b64decode(d["b64"], validate=True), not s.ai.thieu), "xet": lambda: s.xet_goi(str(d["chu"])[:200000], not s.ai.thieu), "nghi_viec": s.nghi_viec, "tin": lambda: s.nhan_tin(str(d["chu"])), "nghe": lambda: s.nghe(base64.b64decode(d["b64"], validate=True)), "lenh": lambda: s.lam_lenh(d["id"], d["ok"] is True), "xin": lambda: s.xin_mot_lan(s.muc_dem), "ban_tin": s.doc_tin,
     "muc_dem": lambda: setattr(s, "muc_dem", d["n"] if type(d["n"]) is int and 1 <= d["n"] <= 60 else s.muc_dem), "giay_moi": lambda: s.giay_moi(d["giay"]), "tai_len": lambda: s.tai_len(d["giay"], base64.b64decode(d["b64"], validate=True)),
     "thu_nl": lambda: s.thu_nl(d["viec"]), "tai_cm": lambda: s.tai_cm(base64.b64decode(d["b64"], validate=True), not s.ai.thieu), "doc_ai": s.doc_ai, "demo": lambda: demo.chay(s, d["viec"]), "hoi_bot": lambda: s.hoi_bot(str(d["hoi"])), "phan_bien": lambda: s.phan_bien(d["goi"]), "duyet": lambda: s.duyet_muc(d["goi"], d["ma"], float(d["giay"])), "soan": lambda: s.soan(d["goi"], d["ma"])}[viec]()

def lam_ghi(viec, d):
    """Chạy một việc và giữ lại từng bước để trang hiển thị. Nội dung không có trong bản ghi thì chạy lại chỉ bằng luật."""
    ai = KHO.ai; ai.vet = []; cu, truoc = KHO.nk, len(KHO.nk); lui = False
    try: lam(viec, d)
    except ChuaGhi: ai.tat = lui = True; ai.vet = []; lam(viec, d)
    finally: ai.tat = False
    moi = KHO.nk if KHO.nk is not cu else KHO.nk[:len(KHO.nk) - truoc]
    return dict(viec=viec, ten=demo.VIEC[d["viec"]][0] if viec == "demo" else "", ai=ai.vet, code=moi[::-1], lui=lui)

def tra_loi(duong, than=None):
    """Bản chạy trong trình duyệt (docs/) gọi thẳng vào đây thay cho máy chủ. Trả (mã, chuỗi JSON hoặc bytes PDF)."""
    ra = lambda ma, x: (ma, json.dumps(x, ensure_ascii=False))
    if duong == "/api/xem": return ra(200, KHO.xem())
    if duong == "/vi-du-goi-moi": return 200, (GOC / "data/goi_moi/IB2600633589.txt").read_text("utf8")
    if duong == "/giay/ho_so_nang_luc": return 200, N.ho_so(N.soat(KHO.F, KHO.C))
    if duong.startswith("/giay/"): return (200, KHO.pdf[duong[6:]]) if duong[6:] in KHO.pdf else ra(404, {"loi": "Không có."})
    try: q = lam_ghi(duong.removeprefix("/api/"), json.loads(than or "{}")); return ra(200, KHO.xem() | {"qua": q})
    except (LoiAI, ValueError) as e: return ra(400, {"loi": str(e)})
    except (KeyError, TypeError): return ra(400, {"loi": "Thiếu hoặc sai tham số."})

class H(BaseHTTPRequestHandler):
    def tra(s, ma, b, kieu="application/json; charset=utf-8"):
        b = b if isinstance(b, bytes) else json.dumps(b, ensure_ascii=False).encode()
        s.send_response(ma); s.send_header("Content-Type", kieu); s.send_header("Content-Length", str(len(b))); s.send_header("Cache-Control", "no-store"); s.send_header("X-Content-Type-Options", "nosniff"); s.end_headers(); s.wfile.write(b)
    def cua(s):
        """Đặt KT_PASS (từ 12 ký tự) khi mở demo ra ngoài: mọi trang đều hỏi mật khẩu, tài khoản khopthau. Không đặt thì chỉ máy này vào được."""
        mk = os.environ.get("KT_PASS", "")
        if not mk: return s.hop_le() or s.tra(403, {"loi": "Sai địa chỉ."})
        dung = "Basic " + base64.b64encode(f"khopthau:{mk}".encode()).decode()
        if len(mk) >= 12 and hmac.compare_digest((s.headers.get("Authorization") or "").encode(), dung.encode()): return True
        if s.headers.get("Authorization"): time.sleep(1)
        b = "Cần mật khẩu.".encode(); s.close_connection = True
        s.send_response(401); s.send_header("WWW-Authenticate", 'Basic realm="KhopThau", charset="UTF-8"'); s.send_header("Content-Type", "text/plain; charset=utf-8"); s.send_header("Content-Length", str(len(b))); s.end_headers(); s.wfile.write(b)
    def hop_le(s): return s.headers.get("Host") in (f"127.0.0.1:{CONG}", f"localhost:{CONG}")
    def bot(s):
        """Thẻ API của VNPT SmartBot gọi vào đây. Chỉ mở khi đặt KT_BOT_PASS; Basic Auth, tài khoản khopthau."""
        mk = os.environ.get("KT_BOT_PASS", ""); dung = "Basic " + base64.b64encode(f"khopthau:{mk}".encode()).decode()
        if len(mk) < 12 or not hmac.compare_digest((s.headers.get("Authorization") or "").encode(), dung.encode()): return s.tra(401, {"loi": "Không được phép."})
        q = parse_qs(urlsplit(s.path).query).get("hoi", [""])[0][:300]
        with KHO.khoa_: return s.tra(200, {"tra_loi": KHO.tra_bot(q)})
    def do_GET(s):
        if urlsplit(s.path).path == "/bot/goi": return s.bot()
        if not s.cua(): return
        if s.path == "/": return s.tra(200, (GOC / "web/index.html").read_bytes(), "text/html; charset=utf-8")
        if s.path == "/api/xem":
            with KHO.khoa_: return s.tra(200, KHO.xem())
        if s.path == "/vi-du-goi-moi": return s.tra(200, (GOC / "data/goi_moi/IB2600633589.txt").read_bytes(), "text/plain; charset=utf-8")
        if s.path.startswith("/giay/"):
            k = s.path[6:]
            if k == "ho_so_nang_luc":
                with KHO.khoa_: return s.tra(200, N.ho_so(N.soat(KHO.F, KHO.C)), "application/pdf")
            if k in KHO.pdf: return s.tra(200, KHO.pdf[k], "application/pdf")
        s.tra(404, {"loi": "Không có."})
    def do_POST(s):
        if not s.cua(): return
        if s.headers.get("Content-Type") != "application/json": return s.tra(403, {"loi": "Yêu cầu không hợp lệ."})
        try: n = int(s.headers.get("Content-Length") or 0)
        except ValueError: n = -1
        if n < 0: return s.tra(400, {"loi": "Yêu cầu không hợp lệ."})
        if n > 15_000_000: return s.tra(413, {"loi": "File quá lớn (tối đa khoảng 10 MB)."})
        try:
            try: d = json.loads(s.rfile.read(n) or b"{}")
            except ValueError: d = None
            if not isinstance(d, dict): raise KeyError
            with KHO.khoa_: q = lam_ghi(s.path.removeprefix("/api/"), d); return s.tra(200, KHO.xem() | {"qua": q})
        except (LoiAI, ValueError) as e: s.tra(400, {"loi": str(e)})
        except (KeyError, TypeError): s.tra(400, {"loi": "Thiếu hoặc sai tham số."})
        except Exception as e: print("LỖI", repr(e), file=sys.stderr); s.tra(500, {"loi": "Lỗi máy chủ, xem cửa sổ dòng lệnh."})
    def log_message(s, *a): pass

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8"); sys.stderr.reconfigure(encoding="utf8")
    that = AI(GOC / ".cache"); KHO = Kho(PhatLai() if that.thieu else that); print(f"KhớpThầu AI: http://127.0.0.1:{CONG}   AI: {KHO.ai.mau}{', phát lại bản ghi' if isinstance(KHO.ai, PhatLai) else ''}", flush=True)
    try: ThreadingHTTPServer(("127.0.0.1", CONG), H).serve_forever()
    except OSError: sys.exit(f"Không mở được cổng {CONG}. Đặt biến môi trường KT_PORT=số khác rồi chạy lại.")
