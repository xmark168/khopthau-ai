"""Phát lại câu trả lời thật của VNPT AI đã ghi sẵn (data/ban_ghi.json), để demo chạy được mà không cần khóa.
Chỉ khâu gọi mô hình là phát lại. Soát trích dẫn, 28 luật và lan truyền thay đổi vẫn chạy thật trên máy này."""
import hashlib, json, time
from pathlib import Path
from .llm import AI, HE_DOC, KetQua, LoiAI, VNPT

TEP = Path(__file__).resolve().parent.parent / "data/ban_ghi.json"
TEN = dict(doc="Đọc văn bản, trích dữ liệu kèm câu trích", tin="Hiểu tin báo", anh="Đọc ảnh quét", nghi="Phản biện hồ sơ", soan="Soạn lời văn")
class ChuaGhi(LoiAI): pass

def _nd(nd): return nd if isinstance(nd, str) else "[ảnh trang giấy]"
def khoa(ai, he, nd, viec):
    """Ảnh thì lấy khóa theo tệp gốc và thứ tự lần đọc, vì mỗi máy vẽ lại trang giấy hơi khác nhau.
    Font khác nhau thì PDF xuống dòng khác chỗ và dấu gạch nối có thể đọc ra ký tự khác, nên cả hai được quy về một dạng."""
    if viec == "anh": ai.lan = getattr(ai, "lan", 0) + 1; nd = f"{ai.goc}|{ai.lan}"
    return hashlib.sha256(" ".join(f"{viec}|{he}|{nd}".replace("\xad", "-").split()).encode()).hexdigest()[:20]
def vet(viec, mau, giay, nd, ra, ghi): return dict(viec=TEN[viec], mau=mau.split("/")[-1], giay=round(giay, 1), vao=_nd(nd)[-1800:], cat=len(_nd(nd)) > 1800, ra=ra[:3000], ghi=ghi)

class PhatLai(AI):
    def __init__(s, tep=TEP):
        super().__init__(); s.vnpt, s.ncc, s.vai, s.mau = True, "ghi", VNPT, "VNPT V Flash, V Pro, V Swift"
        s.ban = json.loads(Path(tep).read_text("utf8")); s.vet, s.tat = [], False
    @property
    def thieu(s): return "Phần này chỉ có bản ghi trên hồ sơ gốc. Bấm Đặt lại hoặc nút Demo của mục này để xem." if s.tat else None
    def _goi(s, he, nd, json_=False, viec="doc"):
        if s.tat: raise LoiAI(s.thieu)
        b = s.ban.get(khoa(s, he, nd, viec))
        if not b: raise ChuaGhi("Nội dung này chưa có trong bản ghi demo.")
        s.vet.append(vet(viec, b["mau"], b["giay"], nd, b["ra"], True))
        return KetQua.model_validate_json(b["ra"]) if json_ else b["ra"]
    def trich(s, text, bang): return s._goi(HE_DOC, s.de_doc(text, bang), True, "doc")

class GhiThat(AI):
    """Gọi mô hình thật và ghi lại. Chỉ tools/ghi_demo.py dùng."""
    def __init__(s, ban): super().__init__(); s.ban, s.vet = ban, []
    def _goi(s, he, nd, json_=False, viec="doc"):
        k = khoa(s, he, nd, viec)
        if k not in s.ban:
            t = time.time(); r = super()._goi(he, nd, json_, viec)
            s.ban[k] = dict(viec=viec, mau=s.vai.get(viec, s.mau), giay=round(s.tre[-1] if s.tre else time.time() - t, 1), ra=r.model_dump_json() if json_ else r); print(viec, s.ban[k]["giay"], "giây", flush=True)
        r = s.ban[k]["ra"]; return KetQua.model_validate_json(r) if json_ else r
    trich = PhatLai.trich
