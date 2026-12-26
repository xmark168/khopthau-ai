# KhớpThầu AI

Trợ lý AI giúp nhà thầu giữ năng lực và khớp nhiều hồ sơ thầu cùng một lúc. Bản thử nghiệm của đội Sadream, VNPT AI Hackathon 2026, Track 1, chủ đề 06.

Demo theo dõi 3 gói thầu cùng lúc. Khi một thứ đổi (gia hạn, sửa yêu cầu, người nghỉ việc), hệ thống chỉ ra giấy nào hỏng, gói nào phải chặn nộp.

## Xem ngay
**https://xmark168.github.io/khopthau-ai/** — không cần cài gì. Trang tải Python về trình duyệt nên lần đầu chờ khoảng nửa phút; dữ liệu bạn nhập không rời khỏi máy.

## Chạy trên máy
Cần Python 3.12 trở lên. **Không cần khóa hay tài khoản nào.**

- Windows: chạy `chay.bat`
- Linux, macOS: `sh chay.sh`
- Hoặc tự cài: `pip install -r requirements.txt` rồi `python app.py`

Mở http://127.0.0.1:5178, chọn một dòng trong cột **Demo từng tình huống**. Dòng đó mở ra từng bước: AI nhận gì, trả về gì, mã nguồn soát ra sao, gói nào đổi trạng thái.

## Các tình huống demo

| Nút | Xem được gì |
|---|---|
| Chủ đầu tư gia hạn đóng thầu | Gia hạn 10 ngày làm bảo lãnh thiếu hiệu lực; chỉ soát lại mục liên quan |
| Tin nhắn từ công trường | V Pro hiểu tin từ công trường, người dùng xác nhận rồi mới áp dụng |
| Tin báo bằng giọng nói | Mô phỏng SmartVoice, sau đó xử lý như tin nhắn |
| Thông báo sửa hồ sơ mời thầu | V Flash đọc thông báo sửa E-HSMT, so với luật đọc |
| Đọc bản quét thư bảo lãnh | V Swift đọc ảnh thư bảo lãnh hai lần, phát hiện bảo lãnh chỉ có 110 ngày |
| Soạn thư gửi ngân hàng | V Pro viết lời văn, phần mềm chèn số liệu |
| AI phản biện hồ sơ | V Pro tìm yêu cầu bộ luật chưa kiểm; ý không có câu trích thật bị loại |
| Kiểm chứng năng lực | Tờ khai thuế khác báo cáo tài chính, các gói liên quan không được duyệt |
| Giám đốc hỏi trạng thái | Mô phỏng giám đốc hỏi qua SmartBot |
| Cân nhắc một gói mới | Đối chiếu một gói thật với kho hồ sơ |
| AI đọc lại 17 văn bản | V Flash đọc lại toàn bộ, so với luật đọc |

### Phần nào chạy thật, phần nào phát lại
- **Phát lại:** câu trả lời của V Flash, V Pro, V Swift là bản ghi thật ngày 26/12/2026, giữ nguyên văn trong `data/ban_ghi.json`.
- **Chạy thật trên máy bạn:** đọc PDF, soát câu trích, 28 luật kiểm, đồ thị giấy–gói, in giấy mới.
- **Mô phỏng:** SmartVoice và SmartBot, chưa gọi dịch vụ thật. SmartReader chưa có trong demo.
- Tự gõ nội dung khác ví dụ thì hệ thống dùng luật đọc và báo rõ điều đó.

## Hồ sơ năng lực

`kt/nang_luc.py`: mỗi điều nhà thầu tự khai được so với nguồn thứ hai (BHXH, tờ khai thuế, hóa đơn, giấy đăng ký thiết bị, chứng chỉ) và canh hạn. Mâu thuẫn thì mọi gói dùng năng lực đó không được xanh và không duyệt qua được. Người không có trong danh sách BHXH của nhà thầu thì chỉ chuyển "cần xem", vì có thể huy động bằng hợp đồng khác. Nút **Xuất hồ sơ đã kiểm chứng** chỉ in điều đã khớp. Giấy chứng minh trong demo là giả lập.

## Nối VNPT AI
**V Flash, V Pro, V Swift đã gọi thật** qua gateway của VNPT (`kt/llm.py`). Các dịch vụ dưới đây đã viết phần nối (`kt/vnpt.py`) nhưng **chưa gọi thật**, mới kiểm với máy chủ giả trong `tests/`.

| Dịch vụ | Việc | Khuôn API lấy từ đâu |
|---|---|---|
| SmartReader | PDF quét → chữ + độ tin; dưới 95% hoặc có cảnh báo thì không được xanh | mã công khai của một đội khác (github.com/nganhuongg/AI-Navigation-SDK, không ghi license; chỉ tham khảo đường dẫn và khuôn dữ liệu, không chép mã), phải đối chiếu lại khi có tài liệu |
| SmartVoice | nút **Nói**, **Đọc bản tin** | tài liệu tích hợp công khai của VNPT |
| SmartBot (đọc) | thay LLM ở khâu đọc, phản biện, soạn | như trên |
| SmartBot (thẻ API) | bot gọi `GET /bot/goi?hoi=...`, nhận `{"tra_loi": "..."}` do code ghép | HDSD SmartBot |

## Cách hoạt động
Văn bản → trường dữ liệu kèm câu trích (AI hoặc luật) → 28 luật kiểm bằng code (và 2 ô ghi điều máy chưa rõ) → đồ thị giấy–gói.
- AI chỉ đọc và soạn nháp. Đúng/sai do code quyết định.
- Câu trích không có thật trong văn bản: loại. AI và luật đọc lệch nhau, hoặc chỉ một bên đọc ra: vàng.
- Thiếu dữ liệu: vàng, không bao giờ xanh. Bản nháp AI có số lạ: loại.

## Dữ liệu
- `data/hsmt/`: trích E-HSMT thật của IB2600638532, IB2600638529, IB2600632364, lấy ngày 24/12/2026 từ muasamcong.mof.gov.vn. Không phải toàn văn.
- `data/goi_moi/`: trích E-HSMT thật IB2600633589.
- `data/so_lieu/`: cách đếm tần suất sửa thông báo mời thầu.
- `data/doc_lap.json`: 20 thư bảo lãnh do một AI agent khác viết, không xem mã nguồn.
- `data/tin_bao.json`, `data/tin_bao_2.json`: 100 tin báo do AI agent khác viết, không xem mã nguồn.
- Hồ sơ nhà thầu: giả lập hoàn toàn, in ra PDF ở `data/dang_chay/`.

## Đo và kiểm thử
Lệnh có `--ai` gọi mô hình thật nên cần cấu hình gateway riêng; các lệnh khác chạy ngay.
```
python tools/do_loi.py         # luật
python tools/do_loi.py --ai    # AI, có đối chứng "hỏi LLM một lượt" (khoảng 90 lượt gọi)
python tools/do_doc_lap.py --ai
python tools/do_tin.py --ai data/tin_bao_2.json   # hiểu tin báo
python -m unittest discover tests
```
Kết quả 24–25/12/2026, chế độ AI. Dòng nào không ghi tên model thì đo bằng DeepSeek:

| Bộ | KhớpThầu AI | Hỏi LLM một lượt |
|---|---|---|
| 30 lỗi cài sẵn, 24/12 | chặn 29, chuyển người 1, lọt 0 | bắt 28, sót 2 |
| 30 lỗi cài sẵn, 25/12 (log ở `data/so_lieu/`) | chặn 29, chuyển người 1, lọt 0 | bắt 30 |
| 50 tin báo bộ 1, lần đầu | đúng 32/38 việc, nhầm 4/22 tin | chưa đo |
| 50 tin báo bộ 2, sau khi sửa, lần đầu | đúng 38/38, nhầm 0/22 | chưa đo |
| 50 tin báo bộ 1, V Pro bật suy luận, 25/12 (đã dùng để chỉnh) | đúng 37/38, nhầm 0/22 | chưa đo |
| 12 bộ đúng | báo nhầm 0 | báo nhầm 0 |
| 20 thư độc lập, lần đầu | chặn 10/12, chuyển người 2, báo nhầm 2/8 | chưa đo |
| 20 thư độc lập, sau khi sửa theo chính bộ này | chặn 10/12, chuyển người 2, báo nhầm 0/8 | chưa đo |

Lỗi do đội tự cài theo đúng luật đang có, nên con số chỉ chứng minh máy chạy đúng, chưa phải độ chính xác ngoài đời.

## Chưa có
- Chưa gọi thật SmartReader, SmartVoice, SmartBot (chưa có token). Không có SmartReader thì PDF quét do V Swift đọc hai lần, hai lần lệch nhau thì chuyển người; đo trên bản quét giả (`tools/do_quet.py`).
- Hồ sơ năng lực chỉ so các giấy được nạp vào; chưa tra thẳng BHXH, thuế, Bộ Xây dựng, và không phát hiện được khi cả hai nguồn cùng bị làm giả.

Đo bằng model VNPT ngày 26/12/2026, mỗi phép một lần (log trong `data/so_lieu/vnpt`):
- 30 lỗi cài sẵn, V Flash: chặn 29, chuyển người 1, lọt 0, báo nhầm 0/12. Hỏi thẳng V Flash một lượt: bắt 20/30, báo nhầm 4/12.
- 50 tin bộ 2 (không dùng để chỉnh), V Pro: đúng 35/38 việc, nhầm 1/22.
- 11 bản quét giả, V Swift: đúng 63/63 trường.
- Regex đọc giấy nhà thầu viết theo mẫu giả lập; giấy ngoài đời cần chế độ AI.
- Đếm ngày: ngày đóng thầu là ngày thứ nhất (khoản 32 Điều 4 Luật Đấu thầu 2023).
- Chưa kiểm mẫu cam kết bảo lãnh theo Thông tư 79/2025 (đã sửa bởi Thông tư 134/2026); chưa chọn luật theo ngày phát hành.
- Chưa kiểm: bảng giá, bản vẽ, nhân sự và thiết bị ngoài các loại đã nêu.
