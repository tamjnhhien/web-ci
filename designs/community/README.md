# Mẫu thiết kế Lịch Xứ
Mở `mau.html` bằng trình duyệt, xé vài tờ và bấm hết. Ảnh: `man-hinh-1360.jpg`, `man-hinh-390.jpg`, `man-hinh-thang.jpg`, `to-a4.pdf` (tờ ngày khi in).

**Ý chính:** đây là tờ lịch bloc thật, không phải ứng dụng lịch. Các trang khác liệt kê lễ; trang này nói được vì sao hôm nay không mừng một vị thánh, lễ nào bị dời và dời đi đâu.

Phải giữ:
- Tường vôi vàng, một tờ lịch lớn có nẹp đỏ hai đinh. Số ngày là thứ to nhất trang, màu theo áo lễ (trắng thì dùng vàng sẫm).
- Huy hiệu đổi theo mùa: mai ngày Tết, mão gai Mùa Chay, mặt trời Phục Sinh, sao Giáng Sinh, lúa Thường Niên, lá thiên tuế khi áo đỏ. Đường SVG trong mẫu (`HUY`) là tôi tự vẽ, được chép.
- Câu in nghiêng về lễ bị dời hoặc không mừng, lấy từ `impeded`, `movedFrom`, `alsoOptional`.
- "Còn thiếu người" đứng đầu cột phải, tính từ ngày của tờ đó tới ba ngày sau. Đủ người thì nói là đủ.
- Tờ in A4 đầy khổ: nẹp, số, lễ, âm lịch, giờ sinh hoạt. Không có nút, cột phải hay nền tường. Tờ tháng in A4 ngang, vừa một trang.
- Trên điện thoại tờ lịch đứng trước, cột phải xuống dưới.

Được làm tốt hơn:
- **Xé tờ không cần JavaScript:** mỗi ngày là một trang, "Xé tờ" là thẻ `<a>`. Chuyển động dùng View Transitions giữa hai tài liệu (`@view-transition { navigation: auto }`). Trình duyệt không hỗ trợ thì chỉ là bấm sang trang, vẫn đúng.
- Mép giấy rách ở đầu tờ dày lên theo số ngày đã xé trong tháng.
- Tờ tháng có thêm giờ của những sinh hoạt chỉ diễn ra một lần.

JavaScript chỉ được dùng cho hai việc nhỏ, và thiếu nó trang vẫn dùng được: nút In gọi `window.print()` (ẩn khi tắt JavaScript), và ở `index.html`, nếu ngày theo giờ Việt Nam khác ngày lúc build thì chuyển sang tờ đúng ngày.

## Dữ liệu và đáp án
- `le-co-dinh.yml`: 101 lễ cố định (lễ trọng, kính, nhớ buộc). `sinh-hoat.yml`: giáo xứ tưởng tượng. Chép nguyên vào `data/`, không sửa.
- `expected.json` do `make_expected.py` sinh ra, viết riêng bằng Python:
  - `easter`, `lunarNewYear`: 50 năm, 2027 đến 2076.
  - `days`: từng ngày của 2024, 2026, 2027, 2028, theo thứ tự ngày, không phải đủ mọi năm.
  - `moves`: mọi lễ bị dời từ 2022 tới 2076, gồm cả những năm hai lễ trọng đụng nhau (2057, 2068).
  - `parish`: sinh hoạt và ca thiếu từ 25/1 tới 10/4/2027.
- Bản tham chiếu đã được đối chiếu độc lập: ngày lễ trọng và lễ kính khớp thư viện romcal trong 55 năm (trừ các lễ Việt Nam mừng khác lịch chung); âm lịch khớp vị trí mặt trăng tính bằng ephem; Tết khớp 50 năm.
- Nguồn cho chỗ riêng của Việt Nam: [thông báo của HĐGM về Lễ Tro 2026](https://hdgmvietnam.com/chi-tiet/uy-ban-phung-tu-thong-bao-ve-viec-cu-hanh-le-tro-nam-2026), [lịch Việt Nam của GCatholic](https://gcatholic.org/calendar/2027/VN-H-vi), [lịch giáo phận Ban Mê Thuột 11/2025](https://gpbanmethuot.net/lich-phung-vu/lich-phung-vu-thang-11-2025.html).
- Đây là bản để học. Chân trang cần ghi: "Khi khác với lịch của giáo phận, xin theo lịch giáo phận."

## Ruby
`mise.toml`: `ruby = "3.4"`, cài khoảng 8 giây vì có bản dựng sẵn. YAML, ERB, Date, Minitest có sẵn, không cần gem nào khác. Từ Ruby 3.4, `csv` và `base64` không còn đi kèm.

Bẫy khi viết ICS: dòng kết thúc bằng CRLF; gập dòng ở 75 **byte**, không phải 75 ký tự, và không được cắt giữa một chữ tiếng Việt; dấu phẩy, chấm phẩy phải thoát; `UID` phải giữ nguyên giữa các lần build, không thì điện thoại nhân đôi sự kiện.

Đoạn script cuối `mau.html` chỉ để mẫu tự chạy, không chép vào sản phẩm.
