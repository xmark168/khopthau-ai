"""20 thư bảo lãnh do một agent soạn mà không xem mã hay luật. python tools/do_doc_lap.py  (cần key AI)
Vẫn là dữ liệu giả lập, nhưng câu chữ khác hẳn mẫu của đội."""
import json, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
GOC = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(GOC)); sys.stdout.reconfigure(encoding="utf8")
from dotenv import load_dotenv
from kt import doc as D, giay as G, kiem as K
from kt.llm import AI
load_dotenv(GOC / ".env"); ai = AI(GOC / ".cache"); A = "IB2600638532"
if ai.thieu: sys.exit(ai.thieu)
nen = {f"hsmt:{g}.{t}": v for g in G.GOI for t, v in D.doc((GOC / f"data/hsmt/{g}.txt").read_text("utf8"), D.HSMT)[0].items()}; nen[f"don:{A}.ten_nt"] = dict(v=G.CTY, q="", cach="luật")
def chay(x):
    F, loai, _ = D.doc(x["text"], D.GIAY["bl"], ai); T = nen | {f"bl:{A}.{k}": v for k, v in F.items()}
    return {l.ma: K.chay(l, A, T) for l in K.LUAT if l.loai == "bl"}, loai
de = json.loads((GOC / "data/doc_lap.json").read_text("utf8"))
with ThreadPoolExecutor(6) as ex: kq = list(ex.map(chay, de))
c = dict(chan=0, nguoi=0, lot=0, sach=0, nham=0); vang = 0
for x, (r, loai) in zip(de, kq):
    do = [m for m, v in r.items() if v["tt"] == "do"]; sai = [m for m in do if m != x["loi"]]
    if x["dung"]: k = "nham" if do else "sach"
    else: k = "chan" if x["loi"] in do else "nguoi" if r[x["loi"]]["tt"] == "vang" else "lot"
    c[k] += 1; doc_hut = [m for m, v in r.items() if v["loi"].startswith("Chưa đọc được")]; vang += len(doc_hut)
    ngo = " | AI nghi điều kiện" if "đáng ngờ" in r["bl_dk"]["loi"] else ""
    print(f"{x['id']:2} {'đúng' if x['dung'] else x['loi']:8} -> {dict(chan='CHẶN', nguoi='chuyển người', lot='LỌT', sach='không báo lỗi', nham='BÁO NHẦM')[k]:14} đỏ: {', '.join(f'{m} ({r[m][chr(108)+chr(111)+chr(105)][:90]})' for m in do) or '-'}{' | không đọc được: ' + ', '.join(doc_hut) if doc_hut else ''}{ngo}{' | loại: ' + str(loai) if loai else ''}")
print(f"\n12 thư có lỗi: chặn {c['chan']}, chuyển người {c['nguoi']}, lọt {c['lot']}. 8 thư đúng: báo nhầm {c['nham']}.")
