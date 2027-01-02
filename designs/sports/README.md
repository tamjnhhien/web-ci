# Mẫu thiết kế Phòng Phân Tích
Mở `mau.html` bằng trình duyệt: kéo quả bóng, chạm vào một cú sút, kéo mốc phút, bấm "Xem lại trận", rồi cuộn xuống đọc phần kiểm mô hình. Ảnh: `man-hinh-1360.jpg`, `man-hinh-keo.jpg` (kéo bóng sang phần sân kia), `man-hinh-chuyen.jpg` (chọn bàn của Pogba), `man-hinh-kiem.jpg`, `man-hinh-360.jpg`.
**Đừng mở `shots.csv` (2,2 MB) hay `san-mau.js` bằng công cụ đọc file.** Xem vài dòng bằng `head -c 1000`.

**Ý chính:** bảng chiến thuật vẽ phấn, sân bóng là cả màn hình. Người xem đặt bóng ở đâu, xác suất thành bàn hiện ngay ở đó. Rồi trang trả lời câu hỏi khó hơn: con số ấy có đáng tin không?

Phải giữ:
- Sân chiếm gần hết màn hình đầu. Màn hình ngang thì sân nằm ngang, màn hình dọc thì sân dựng đứng, Pháp đá lên trên.
- Bóng tấn công cầu môn ở nửa sân nó đang đứng. Tam giác vàng nối bóng với hai cột dọc, con số % to nằm cạnh bóng.
- Dưới sân có một câu đọc thành lời ("Cứ 100 cú sút từ đây, khoảng 24 cú thành bàn") và số cú sút có thật quanh chỗ đó. Hai số này lệch nhau thì cứ để lệch.
- Pháp tấn công sang trái để tỉ số đọc đúng thứ tự 4-2.
- Cú sút là vòng tròn, diện tích theo xG. Bàn thắng tô vàng. Bàn phản lưới có viền răng cưa, không có xG, tính cho đội kia.
- Chọn một cú sút thì các đường chuyền trước đó tự vẽ bằng phấn, nét liền là bóng đi, nét chấm là chỗ dữ liệu bị hở.
- Chỉ bốn màu trong brief. Nét phấn làm bằng bộ lọc SVG, chỉ áp vào đường kẻ, không áp vào chữ.
- **Không tỉ lệ kèo, không đoán kết quả trận sắp tới, không link nhà cái.**

Được làm tốt hơn:
- Con số % tránh đè lên cú sút và tên cầu thủ. Mẫu mới tránh được một phần.
- Bản đồ nhiệt xG hiện mờ dưới cỏ khi đang kéo bóng.
- Chạm hai cú sút để so cạnh nhau.

Chưa làm ở lần này: mạng chuyền bóng, dòng thời gian thế trận, Elo.

## Dữ liệu
- `shots.csv`: 45.869 cú sút của 1.941 trận: 5 giải quốc gia 2017/18, World Cup 2018, Euro 2016. Chép vào `data/` cùng `match.json` (23 sự kiện của trận chung kết). Build không gọi mạng. `make_data.py` cho biết nó được dựng thế nào.
- Nguồn: Wyscout, công bố trong Pappalardo và cộng sự, *Scientific Data* 6, 236 (2019), https://doi.org/10.1038/s41597-019-0247-7. Giấy phép **CC BY 4.0**: trang phải ghi nguồn. Ghi vào `docs/sources.md` và `data/LICENSE.md`, kèm câu "đã rút gọn và đổi tên cột".
- **Không dùng dữ liệu StatsBomb.** Thỏa thuận của họ cấm phát lại dữ liệu. StatsBomb chỉ là chỗ tham khảo giao diện.
- Vị trí làm tròn 1% sân, tức khoảng một mét. Trang đã nói điều này, giữ lại.
- `on_target` là điều chỉ biết **sau** cú sút. Nó chỉ được dùng cho mô hình gian lận.

## Đường ống Julia + DuckDB đã thử, chạy được
`mise.toml`: `julia = "1.13.6"`, `node = "22"`. Gói: `DuckDB`, `DataFrames`, `JSON3`. Commit cả `Project.toml` và `Manifest.toml`. Cài và biên dịch trước lần đầu khoảng 95 giây, chạy trọn đường ống khoảng 5 giây.

`thu-nghiem.jl` là bản thử của tôi, khớp đáp án tới 1e-15. Chia nó thành các bước rõ ràng (đọc, đặc trưng, huấn luyện, chấm, xuất), mỗi bước một file. **Chủ dự án muốn học Julia ở đây**, nên:
- Tự viết hồi quy logistic bằng phép Newton như bản thử, không gọi gói có sẵn. Chú thích vì sao mỗi bước là một bài toán bình phương tối thiểu có trọng số.
- DuckDB lo lọc, gộp, đếm bằng SQL; Julia lo toán. Đừng làm việc của DuckDB bằng vòng lặp.
- Dùng multiple dispatch ở chỗ hợp lý, ví dụ `xg(model, ::OpenShot)` và `xg(model, ::Penalty)`.
- DuckDB.jl chỉ nhận một câu lệnh mỗi lần `execute`.

Trình duyệt chỉ áp dụng công thức với hệ số đọc từ `model.json`. Không hệ số nào được gõ tay, kể cả trong test.

## Đáp án
`expected.json` do `make_expected.py` viết riêng bằng Python: toàn bộ `model.json`, 13 ca `geometry`, 52 ca `xg`, 52 ca `near`, 11 ca `stateAt`. Sai số tối đa: 1e-9 cho số thực, số nguyên phải bằng nhau.

Ba luật, mỗi luật một test đúng và một test cố tình vi phạm:
1. **xG chỉ dùng điều có trước lúc sút.** Danh sách cột của mô hình nằm ở một chỗ. Thêm `on_target` hay `goal` vào đó thì build phải dừng.
2. **Chấm trên trận chưa từng thấy.** Tập học và tập chấm không được chung `match_id` nào.
3. **Phản lưới và phạt đền không qua mô hình.**

## Số để đối chiếu
Học 40.461 cú, 4.271 bàn. Chấm 2.617 cú, 221 bàn, mô hình đoán 243,4. AUC 0,787; mô hình gian lận 0,937. Chung kết: Pháp 4 bàn từ 1,18 xG, Croatia 2 bàn từ 1,29 xG. xG của trang khác các trang khác là bình thường, vì mô hình này không biết hậu vệ và thủ môn đứng ở đâu. Trang phải nói rõ điều đó.

Đoạn script cuối `mau.html` chỉ để mẫu tự chạy, không chép vào sản phẩm.
