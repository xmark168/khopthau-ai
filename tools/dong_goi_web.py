"""Đóng gói bản chạy trong trình duyệt cho GitHub Pages: python tools/dong_goi_web.py -> docs/"""
import zipfile
from pathlib import Path
G0 = Path(__file__).resolve().parent.parent; RA = G0 / "docs"; RA.mkdir(exist_ok=True); (RA / ".nojekyll").write_text("")
with zipfile.ZipFile(RA / "ma_nguon.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted([G0 / "app.py", *(G0 / "kt").glob("*.py"), *(G0 / "data/hsmt").glob("*"), *(G0 / "data/goi_moi").glob("*"), *(G0 / "data/demo").glob("*"), G0 / "data/ban_ghi.json"]): z.write(f, f.relative_to(G0).as_posix())
t = (G0 / "web/index.html").read_text("utf8"); moc = "<script>\nconst $="; assert t.count(moc) == 1
(RA / "index.html").write_text(t.replace(moc, '<script src="cau_noi.js"></script>\n' + moc), "utf8", newline="\n")
