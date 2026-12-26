"""Đo phần hiểu tin báo trên data/tin_bao.json (50 tin do một AI agent khác viết, không xem mã nguồn).
python tools/do_tin.py [data/tin_bao_2.json] [--ai]"""
import json, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
G0 = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(G0)); sys.stdout.reconfigure(encoding="utf8")
from dotenv import load_dotenv; load_dotenv(G0 / ".env")
from kt import giay as G, lenh as L
from kt.llm import AI
ds = json.loads((G0 / next((a for a in sys.argv[1:] if a.endswith(".json")), "data/tin_bao.json")).read_text("utf8")); ai = AI(G0 / ".cache") if "--ai" in sys.argv else None
dong = {m: g["dong"] for m, g in G.GOI.items()}
def mot(x):
    t = time.time()
    for lan in range(3):
        try: de, sot = L.hieu(x["tin"], dong, "Trần Văn Mẫu", ai); break
        except Exception as e:
            if lan == 2: raise
            time.sleep(3)
    return x, {(d["viec"], d["goi"], d["gt"]) for d in de}, {(d["viec"], d.get("goi"), d.get("ngay")) for d in x["dung"]}, sot, time.time() - t
with ThreadPoolExecutor(4) as ex: kq = list(ex.map(mot, ds))
co = [k for k in kq if k[2]]; ko = [k for k in kq if not k[2]]; viec = sum(len(k[2]) for k in co)
print("Chế độ:", "AI và luật" if ai else "chỉ luật")
print(f"Tin có việc: {len(co)}, đúng trọn {sum(k[1] == k[2] for k in co)}. Việc cần rút: {viec}, rút đúng {sum(len(k[1] & k[2]) for k in co)}.")
print(f"Đề nghị sai: {sum(len(k[1] - k[2]) for k in kq)}. Tin không có việc: {len(ko)}, bị đề nghị nhầm {sum(bool(k[1]) for k in ko)}.")
if ai and ai.tre: print(f"Mô hình: {ai.vai.get('tin', ai.mau)}, suy luận {'bật' if ai._them('tin', ai.vai.get('tin', ai.mau)) else 'tắt'}. Thời gian máy chủ trả lời, trung vị {sorted(ai.tre)[len(ai.tre)//2]:.1f} giây, lâu nhất {max(ai.tre):.1f} giây.")
for x, a, b, sot, _ in kq:
    if a != b: print(f"  {x['id']}: {x['tin']}\n     cần {sorted(map(str, b))}\n     ra  {sorted(map(str, a))}")
