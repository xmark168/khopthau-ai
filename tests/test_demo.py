"""Mọi nút Demo phải chạy hết bằng bản ghi, không cần khóa."""
import sys, tempfile, unittest
from unittest import mock
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import app
from kt import demo, giay
from kt.ghi import PhatLai
from kt.kho import Kho, trich_that

class Demo(unittest.TestCase):
    @classmethod
    def setUpClass(c): app.KHO = Kho(PhatLai(), tempfile.mkdtemp())
    def chay(s, v, **d): return app.lam_ghi(v, d), app.KHO.xem()
    def test_moi_nut_demo(s):
        for v in demo.VIEC:
            with s.subTest(v): q, x = s.chay("demo", viec=v); s.assertFalse(q["lui"]); s.assertTrue(q["ai"] or q["code"])
    def test_ket_qua(s):
        s.assertEqual({d["viec"] for d in s.chay("demo", viec="tin")[1]["tin"]["de"]}, {"nghi_viec", "may_hong"})
        s.assertEqual(s.chay("demo", viec="quet")[1]["goi"][0]["tt"], "do")
        s.assertIn("lời văn của AI", next(m["nhap"]["nguon"] for m in s.chay("demo", viec="soan")[1]["goi"][0]["muc"] if m["nhap"]))
    def test_phan_bien_soat_tung_doan(s):
        s.assertIn("nêu 2 điểm", s.chay("demo", viec="phan_bien")[0]["code"][-1])
        for q, dung in (("máy đầm dùi 1,5 kW / máy hàn điện 23 kW", True), ("máy đầm dùi 1,5 kW / máy lu 9 tấn", False), ("1 / 2", False), ("", False)): s.assertEqual(trich_that(q, "có 1 máy đầm dùi 1,5 kw và 2 máy hàn điện 23 kw"), dung, q)
    def test_ngoai_ban_ghi_thi_dung_luat(s):
        s.chay("dat_lai"); q, x = s.chay("tin", chu="Gói Quang Hưng gia hạn đến 05/01/2027"); s.assertTrue(q["lui"]); s.assertEqual(len(x["tin"]["de"]), 1); s.assertIsNone(app.KHO.ai.thieu)
    def test_sau_khi_ai_doc_van_doi_giay_duoc(s):
        s.chay("demo", viec="doc_ai"); s.assertTrue(s.chay("giay_moi", giay="cht")[0]["lui"])
class MayKhac(unittest.TestCase):
    """Máy không có Times New Roman: PDF xuống dòng khác chỗ, bản ghi vẫn phải khớp."""
    def test_khong_co_font(s):
        with mock.patch.object(giay, "_F", None), mock.patch.object(giay, "_CSS", "*{font-size:14px;line-height:1.5}"):
            k = Kho(PhatLai(), tempfile.mkdtemp())
            for v in demo.VIEC:
                with s.subTest(v): demo.chay(k, v)
if __name__ == "__main__": unittest.main()
