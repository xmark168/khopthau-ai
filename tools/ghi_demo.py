"""Ghi lại câu trả lời của mô hình VNPT cho các nút Demo -> data/ban_ghi.json. Cần khóa của gateway VNPT trong biến môi trường."""
import json, os, sys, tempfile
from pathlib import Path
G0 = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(G0)); sys.stdout.reconfigure(encoding="utf8")
from dotenv import load_dotenv; load_dotenv(os.environ.get("KT_ENV", G0 / ".env"))
os.environ.setdefault("AI_NHIP", "9"); os.environ.setdefault("AI_CHO", "8")
from kt import demo, kiem as K, giay as G
from kt.ghi import GhiThat, TEP
from kt.kho import Kho
ban = json.loads(TEP.read_text("utf8")) if TEP.exists() else {}
luu = lambda: TEP.write_text(json.dumps(ban, ensure_ascii=False, indent=0), "utf8")
ai = GhiThat(ban); k = Kho(ai, tempfile.mkdtemp())
def thu(ten, f):
    try: f(); print("xong", ten, flush=True)
    except Exception as e: print("LỖI", ten, repr(e), flush=True)
    luu()
for v in demo.VIEC: thu(v, lambda: demo.chay(k, v))
for m in k.goi:
    k.dat_lai(); thu("phản biện " + m, lambda: k.phan_bien(m))
    k.dat_lai(); thu("sửa đổi " + m, lambda: k.sua_doi(demo.SUA.replace(demo.G1, m), True))
k.dat_lai(); k.gia_han(demo.G1, 10); k.nghi_viec(); [k._thay(x, "thử", tt="đã nghỉ việc") for x in ("pccc",)]; k.sua_doi(demo.SUA, True)
for (m, ma), r in list(k.kq().items()):
    if r["tt"] == "do" and K.THEO_MA[ma].loai not in ("tc", "hd"): thu(f"soạn {ma}", lambda: k.soan(m, ma))
