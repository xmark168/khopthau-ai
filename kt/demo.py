"""Kịch bản cho các nút Demo trên trang. Mỗi kịch bản bắt đầu lại từ hồ sơ gốc."""
from pathlib import Path
GOC = Path(__file__).resolve().parent.parent
G1, G2 = "IB2600638532", "IB2600638529"
TIN = "anh Mẫu xin nghỉ từ mai, máy đào cháy động cơ rồi"
SUA = f"Thông báo sửa đổi E-HSMT, mã TBMT {G1}. Giá trị bảo đảm dự thầu sửa thành 350.000.000 VND; thời gian có hiệu lực của bảo đảm dự thầu sửa thành 150 ngày."
HOI = "Gói Văn Thành nộp được chưa?"
QUET = GOC / "data/demo/bao_lanh_quet.pdf"

def _soan(k):
    k.gia_han(G1, 10); m = next(b for (a, b), r in k.kq().items() if a == G1 and r["tt"] == "do" and b.startswith("bl"))
    k.soan(G1, m)
VIEC = {
    "tin": ("Người dùng gõ tin từ công trường", lambda k: k.nhan_tin(TIN)),
    "noi": ("Mô phỏng: SmartVoice chuyển lời nói thành chữ, chưa gọi dịch vụ thật", lambda k: k.nhan_tin(TIN)),
    "sua": ("Chủ đầu tư gửi thông báo sửa đổi", lambda k: k.sua_doi(SUA, True)),
    "gia_han": ("Chủ đầu tư gia hạn gói TH Văn Thành thêm 10 ngày", lambda k: k.gia_han(G1, 10)),
    "quet": ("Nạp thư bảo lãnh dạng ảnh quét, V Swift đọc hai lần rồi so hai kết quả", lambda k: k.tai_len("bl:" + G1, QUET.read_bytes())),
    "bot": ("Mô phỏng: giám đốc hỏi qua SmartBot trên Zalo, chưa gọi dịch vụ thật", lambda k: (k.nghi_viec(), k.hoi_bot(HOI))),
    "phan_bien": ("AI tìm yêu cầu mà bộ luật chưa kiểm ở gói THCS Quang Hưng", lambda k: k.phan_bien(G2)),
    "soan": ("Gia hạn 10 ngày làm thiếu hiệu lực bảo lãnh, soạn thư gửi ngân hàng", _soan),
    "nang_luc": ("Tờ khai thuế khác báo cáo tài chính", lambda k: k.thu_nl("thue")),
    "goi_moi": ("Đối chiếu gói thật Mầm non Lương Ngoại với kho hồ sơ", lambda k: k.xet_goi((GOC / "data/goi_moi/IB2600633589.txt").read_text("utf8"), True)),
    "doc_ai": ("AI đọc lại 17 văn bản, so với luật đọc", lambda k: k.doc_ai()),
}
def chay(k, viec):
    if viec not in VIEC: raise ValueError("Không có demo này.")
    k.dat_lai(); k.nk.clear(); VIEC[viec][1](k)
