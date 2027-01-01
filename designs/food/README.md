# Mẫu thiết kế Tủ Lạnh Biết Luật
Mở `mau.html` bằng trình duyệt và bấm thử. Ảnh: `man-hinh-1360.jpg`, `man-hinh-vi-sao.jpg`, `man-hinh-390.jpg` (trong tủ), `man-hinh-390-cua.jpg` (trên cửa).

**Ý chính:** các trang tìm món khác chỉ đưa danh sách. Trang này trả lời được "vì sao?", và mỗi câu trả lời là một mệnh đề Prolog thật.

Phải giữ:
- Gian bếp tối, tủ mở cửa là nguồn sáng duy nhất. Thân tủ bên trái có kệ, cửa bên phải dán giấy nhớ.
- Mở trang là đã có đồ trong tủ: 2 người, đúng đầu vào của ca đầu tiên trong `expected.json`.
- Mỗi món đồ có chỗ cố định trên kệ. Lấy ra thì để trống chỗ đó và đồ nằm ngoài tủ. Bỏ vào thì rơi xuống kệ.
- Nhãn dưới kệ: nền vàng là còn 2 ngày trở xuống, nền đỏ và hình xám là đã hỏng. Luôn có chữ đi kèm màu.
- Giấy vàng là nấu được ngay. Giấy trắng là danh sách đi chợ. Món bị loại thì gạch ngang, không xếp lẫn với món khác.
- Bấm "Vì sao?" thì chuỗi lý do hiện trên cửa, và những món đồ không liên quan trong tủ mờ đi. Dưới mỗi câu có mệnh đề Prolog gốc.
- Màn hình hẹp chỉ thấy một phía: nút dưới đáy đóng và mở cửa tủ.

Được làm tốt hơn:
- Kéo đồ vào tủ và kéo ra ngoài bằng chuột và bằng tay. Bấm vẫn phải dùng được.
- Cửa tủ quay thật khi đóng mở trên màn hình hẹp, đèn trong tủ sáng dần.
- Khi đổi một thứ làm danh sách món thay đổi, giấy nhớ trượt tới chỗ mới thay vì nhảy.
- Trong phần "Vì sao?", bấm vào một mệnh đề thì hiện đúng luật Prolog đã dùng, lấy từ file .pl thật.

Hình vẽ 15 nguyên liệu (`HINH` trong mẫu) là đường SVG tôi tự vẽ, được chép vào sản phẩm.

## Dữ liệu và đáp án
- `du-lieu.pl` là cơ sở tri thức: chỉ có sự thật, chưa có luật. Chép nguyên vào `core/`, viết luật ở file riêng. Lượng là ước lượng để học, không phải công thức nấu chuẩn.
- `expected.json` do `make_expected.py` sinh ra, viết riêng bằng Python: 200 ca, mỗi ca có `input` và `result`; 60 ca đầu có thêm `proofs` của cả 8 món. Bản JavaScript trong mẫu khớp toàn bộ. Một bản Prolog nháp chạy trên Tau cũng khớp đủ 480 chuỗi trong `proofs`.

## Đường ống Prolog → trình duyệt
Đã chạy thử trong cả Node 22 và Chromium. Dùng `tau-prolog` 0.3.4 (BSD-3-Clause), gói xong khoảng 212 KB. Ba cái bẫy, đừng mất công mò lại:

1. Tau dùng biến toàn cục không khai báo, chạy trong module ES sẽ báo `tau_file_system is not defined`. Khai báo bù bằng banner.
2. Tau gọi `require("fs")`, `require("path")`, `require("readline-sync")`. Thay bằng file rỗng `rong.js` (`export default {};`).
3. `consult(chuỗi)` mặc định thử coi chuỗi là id HTML, địa chỉ web hoặc tên file trước. Phải tắt hết.

```bash
esbuild core/core.js --bundle --minify --format=esm --outfile=dist/core.js --loader:.pl=text \
  --alias:readline-sync=./core/rong.js --alias:fs=./core/rong.js --alias:path=./core/rong.js \
  "--banner:js=var tau_file_system,tau_user_input,tau_user_output,tau_user_error,nodejs_file_system,nodejs_user_input,nodejs_user_output,nodejs_user_error;"
```
```js
import pl from "tau-prolog/modules/core.js";
import lists from "tau-prolog/modules/lists.js";
lists(pl);
const session = pl.create(200000); // giới hạn số bước suy luận, để luật viết sai không treo trang
session.consult(program, { text: true, script: false, html: false, url: false, file: false, success, error });
```
`answer` trả lời bất đồng bộ, và có bốn cửa: `success`, `fail`, `error`, `limit`. Xử lý cả bốn.
Sự thật của lần hỏi (`trong_tu/3`, `tranh/1`) có thể không có dòng nào, nên phải khai `:- dynamic`.

Đoạn script cuối `mau.html` chỉ để mẫu tự chạy, không chép vào sản phẩm.
