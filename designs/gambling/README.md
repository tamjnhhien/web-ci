# Mẫu thiết kế Nhà Cái Luôn Thắng
Mở `mau.html` bằng trình duyệt rồi cuộn hết trang. Bấm "Ngồi chỗ khác" và "Chơi lại từ đầu" ở gần cuối. Ảnh: `man-hinh-1360.jpg` (màn hình đầu), `man-hinh-roi.jpg` (chấm đang rơi), `man-hinh-gap-thep.jpg`, `man-hinh-360.jpg`.
**Đừng mở `song-bac-mau.js` bằng công cụ đọc file:** nặng 2,2 MB, sẽ làm đầy ngữ cảnh.

**Ý chính:** một bài phóng sự mà cuộn là chơi. Mười nghìn chấm là mười nghìn người. Mỗi lần cuộn thêm một đêm, chấm dạt ra hai phía, và ai hết tiền thì rơi khỏi màn hình. Người đọc là một chấm đỏ trong số đó.

Phải giữ:
- **10.000 chấm thật, mỗi chấm là một người có số thứ tự.** Không vẽ biểu đồ cột rồi giả làm chấm. Cuộn lùi thì người đã rơi quay lại đúng chỗ.
- Ngang là vốn còn lại, mỗi cột rộng 10 phần, cột cuối gộp từ 420 trở lên. Chấm xanh `#5b6b57` là đang có nhiều hơn lúc vào, chấm đen là hòa hoặc lỗ, đỏ `#a4161a` là bạn và phần nhà cái lấy. Không thêm màu.
- Góc phải luôn hiện: đêm thứ mấy, còn bao nhiêu người, bao nhiêu người đang lời, nhà cái đã lấy bao nhiêu. Chấm và các số này phải cùng một đêm.
- Đoạn gấp thếp dùng lại **đúng những lần quay đó**, chỉ đổi cách đặt. Kết luận nằm ở hàng đỏ của bảng: mất trên mỗi 100 phần đặt xuống gần như bằng nhau.
- Một cột chữ hẹp bên trái, hình đứng yên phía sau. Điện thoại: chữ lướt ngang qua hình, giữa hai đoạn phải có khoảng trống đủ nhìn trọn hình.
- Font Old Standard TT tự chứa, đủ dấu tiếng Việt. Không hộp bo góc, không bóng đổ.
- Chuyển động duy nhất là chấm dạt và chấm rơi. `prefers-reduced-motion` thì chấm nhảy thẳng tới chỗ mới, người hết tiền biến mất luôn.
- **Không tiền thật, không nút cược, không link nhà cái, không hình chip, không chữ kiểu "thử vận may".** Nút "Chơi lại từ đầu" chạy lại mô phỏng, không phải đặt cược.
- Chân trang không ghi số điện thoại đường dây nóng nào nếu không có nguồn chính thức kiểm được.

Được làm tốt hơn:
- Chạm hoặc rê vào một chấm để xem người đó đã qua những đêm nào. Phải dùng được bằng bàn phím.
- Chữ trong bài nói về "bạn" ngay lúc bạn rơi, không đợi tới cuối.
- Link kèm số mầm và số ghế (`#37-4210`), mở ra đúng trận đó.

Chưa làm ở lần này: so các trò, tắt mở phương sai.

## Chữ và số
Mọi con số trong bài lấy từ kết quả R, không gõ tay. Với số mầm khác, câu chữ vẫn phải đúng. Ba chỗ dễ sai:
- "gần như bằng nhau, cùng xoay quanh 2,70": mỗi lần chạy lệch một chút. Tôi đã thấy từ 2,54 tới 2,84. Đừng ghi cứng "gấp thếp luôn mất nhiều hơn".
- 15,33 là số **tính đúng** cho cách đặt đều tay (`exactFlat`), không đổi theo số mầm. Số mô phỏng là 14,74 với số mầm 37.
- "bạn" phải có câu đúng cho cả ba trường hợp: hết tiền, còn chơi và đang lời, còn chơi mà đang lỗ.

## R chạy ở hai nơi
Một file R, chạy bằng webR 0.6.1 (R 4.6.0), **không cài R lên máy hay lên CI**.
1. **Lúc build, trong Node:** `npm i webr@0.6.1`, chạy hai cuộc chơi mặc định, ghi ra hai file `.run` để vào `dist/`. Nhờ vậy mở trang là thấy ngay, không phải tải R.
2. **Trong trình duyệt:** chỉ tải webR khi người đọc bấm "Chơi lại từ đầu" lần đầu. Ghi rõ trước khi bấm là sẽ tải khoảng 13 MB. Có tiến độ, có nút hủy, lỗi mạng thì bấm lại được.

`.run`: 4 byte nhận dạng, số phiên bản, params, bảng theo đêm, rồi hai mảng uint16. Hai mảng của một cuộc chơi nặng 840 KB, nén gzip còn 100 tới 160 KB. GitHub Pages có thể không tự nén đuôi file lạ, nên tự nén lúc build và mở bằng `DecompressionStream`, rồi đo lại trên trang thật.

Số đo của bản thử, Chromium trên máy chủ: mở webR 0,9 giây, mỗi cuộc chơi 10.000 người × 2.000 ván khoảng 1,9 giây. Chưa đo trên điện thoại thật.

Hai chỗ tôi đã vấp:
- Trong trình duyệt phải nạp `dist/webr.js`. `dist/webr.mjs` là bản cho Node, nạp vào trình duyệt thì treo mà không báo lỗi.
- GitHub Pages không có COOP/COEP nên phải dùng `channelType: ChannelType.PostMessage`:
```js
import {WebR, ChannelType} from './webr/webr.js';
const r = new WebR({baseUrl: new URL('./webr/', location.href).href, interactive: false, channelType: ChannelType.PostMessage});
await r.init();
```
`PostMessage` không ngắt được R giữa chừng; muốn hủy thì `close()` và mở lại.

Thư mục `dist` của gói nặng 47 MB nhưng chỉ cần đúng 7 file, tổng 21 MB. Tôi đã chạy thử chỉ với chúng và kết quả vẫn khớp từng số:
`webr.js`, `webr-worker.js`, `R.js`, `R.wasm`, `libRblas.so`, `libRlapack.so`, `vfs/usr/lib/R/library/translations/DESCRIPTION`.
Build chép 7 file này từ `node_modules` vào `dist/webr/`. Không commit chúng vào git. Không dùng CDN. R theo GPL: ghi giấy phép và link mã nguồn của webR và R trong `docs/sources.md`.

`thu-nghiem.R` là bản R tôi viết thử, khớp hết đáp án. Đọc để biết luật được hiểu thế nào; được viết lại cho gọn và rõ hơn. Chủ dự án muốn học R từ file này, nên chú thích chỗ nào dùng vector thay vòng lặp và vì sao.

## Đáp án
`expected.json` do `make_expected.py` viết riêng bằng Python, tự dựng lại cách sinh số ngẫu nhiên của R: 8 cuộc chơi nhỏ đủ từng số, 2 cuộc chơi lớn (sha256 của mảng uint16 little-endian và bảng theo đêm), 3 ca tính đúng. Bản R thử khớp đủ 13 ca trong Node; cuộc gấp thếp lớn khớp cả trong Chromium. Số nguyên phải bằng nhau tuyệt đối, số thực lệch tối đa 1e-9.

Đoạn script cuối `mau.html` là JavaScript chỉ để mẫu tự chạy. **Không chép phần luật chơi vào sản phẩm:** xác suất phải do R tính.
