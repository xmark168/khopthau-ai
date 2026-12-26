"""Đo đọc bản quét bằng V Swift. Giấy giả lập -> ảnh xám, nghiêng, nhòe, nhiễu, nén JPEG -> đọc hai lần -> so với bản gốc.
Đây là bản quét GIẢ, dễ hơn giấy thật có dấu và chữ ký đè. python tools/do_quet.py"""
import io, random, re, sys, difflib
from pathlib import Path
G0 = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(G0)); sys.stdout.reconfigure(encoding="utf8")
from dotenv import load_dotenv; load_dotenv(G0 / ".env")
import pymupdf
from PIL import Image, ImageFilter
from kt import doc as D, giay as G
from kt.kho import Kho, TIN
from kt.llm import AI
from kt.tien_ich import gon
random.seed(7); ai = AI(); p = G.mau(); chuan = lambda t: gon(t).casefold()
def quet(pdf, muc):
    ra = pymupdf.open()
    for tr in pymupdf.open(stream=pdf):
        x = tr.get_pixmap(dpi=[150, 130, 110][muc], colorspace=pymupdf.csGRAY); im = Image.frombytes("L", (x.width, x.height), x.samples)
        im = im.rotate([0.5, -1.2, 2][muc], fillcolor=235, resample=Image.BICUBIC).filter(ImageFilter.GaussianBlur([0.4, 0.7, 1.0][muc]))
        im = Image.blend(im, Image.effect_noise(im.size, 60), [0.05, 0.1, 0.18][muc]); b = io.BytesIO(); im.save(b, "JPEG", quality=[80, 60, 40][muc]); ra.new_page(width=tr.rect.width, height=tr.rect.height).insert_image(tr.rect, stream=b.getvalue())
    return ra.tobytes()
tong = dict(truong=0, dung=0, sai_im=0, sai_bao=0, dung_bao=0, mat=0)
for i, k in enumerate([*G.CHUNG, *(f"{t}:{m}" for m in list(G.GOI)[:2] for t in ("bl", "td", "don"))]):
    pdf = G.in_pdf(k, p[k]); goc = D.chu_pdf(pdf); bang = D.GIAY[k.split(":")[0]]
    try: chu, doan = D.ocr_hai_lan(quet(pdf, i % 3), ai.anh)
    except Exception as e: print(k, "LỖI", e); continue
    A, B = D.doc(goc, bang, None)[0], D.doc(chu, bang, None)[0]; n = []
    for t, v in A.items():
        if v.get("v") is None: continue
        tong["truong"] += 1; w = B.get(t)
        if not w or w.get("v") is None: tong["mat"] += 1; n.append(f"mất {t}"); continue
        bao = Kho._tin(doan, w.get("q") or "") < TIN; dung = chuan(str(w["v"])) == chuan(str(v["v"]))
        tong["dung" if dung and not bao else "dung_bao" if dung else "sai_bao" if bao else "sai_im"] += 1
        if not dung: n.append(f"{'BÁO' if bao else 'IM'} {t}: {v['v']} -> {w['v']}")
    print(f"{k:20} mức {i % 3 + 1}  giống bản gốc {difflib.SequenceMatcher(None, chuan(goc), chuan(chu), False).ratio():.1%}  dòng lệch giữa hai lần {sum(d == 0 for _, d in doan)}/{len(doan)}  {'; '.join(n)}", flush=True)
print(f"\nTrường: {tong['truong']}. Đúng: {tong['dung']}. Đúng nhưng chuyển người: {tong['dung_bao']}. Sai và có chuyển người: {tong['sai_bao']}. Mất, chuyển vàng: {tong['mat']}. SAI MÀ KHÔNG BÁO: {tong['sai_im']}.")
