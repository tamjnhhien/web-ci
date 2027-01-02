# Mẫu thiết kế Từ Điển Một Hơi
Mở `mau.html` bằng trình duyệt rồi gõ: `nuoc mam`, `hocs`, `vac xin`, `thuowng`. Bấm `=` để bật tắt chỉ mục, `↑` `↓` `Enter` `Esc` để đi lại. Ảnh: `man-hinh-1360.jpg`, `man-hinh-tat.jpg` (tắt chỉ mục), `man-hinh-chon.jpg` (đang chọn mục thứ ba), `man-hinh-390.jpg`.
**Đừng mở `tu-dien-mau.js`, `tu-dien.jsonl` hay `expected.json` bằng công cụ đọc file:** hai file đầu nặng 4 MB và 9 MB, sẽ làm đầy ngữ cảnh. Xem vài dòng bằng `head -c 2000`.

**Ý chính:** một trang từ điển in khổ lớn mà gõ tới đâu, cả trang sắp lại tới đó. Không hiệu ứng, không ảnh, không hộp bo tròn. Tốc độ là thứ duy nhất được khoe, và khoe bằng số đo thật.

Phải giữ:
- Chữ đang gõ là thứ to nhất trang. Gõ ở đâu trên trang cũng vào ô này.
- Hai từ ở hai góc trên là từ đầu và từ cuối của trang, như từ điển in.
- Mục từ chảy hai cột, có vạch giữa; điện thoại một cột. Từ đầu mục được tô vàng đúng phần đã gõ, kể cả khi gõ không dấu.
- Dòng đo thời gian: số to là lần tra vừa rồi, bảng bên cạnh là từng phím đã gõ, mỗi cách tra một hàng. Bật tắt thì đo lại đúng các phím đó.
- Xanh `#0047bb` là có chỉ mục, đen là duyệt từng từ.
- Nhóm gần giống nằm dưới dòng "Có phải bạn định gõ".
- **Không có chuyển động nào**, kể cả hiện dần.

Được làm tốt hơn:
- Từ trong nghĩa kiểu "Như kỳ diệu", "Xem điện ứng" bấm được để tra tiếp.
- In ra giấy (Ctrl+P) ra đúng một trang từ điển đẹp.
- Gõ một chữ cái là chỗ chỉ mục không giúp được gì (xem bảng đo). Nghĩ cách làm nhanh hơn, ví dụ cất sẵn các từ đứng đầu cho mỗi phần đầu ngắn. Đo trước và sau, ghi vào PR.

## Đo cho đúng
`performance.now()` trên GitHub Pages chỉ chính xác tới 0,1 ms ở Chrome và 1 ms ở Safari, Firefox. Đo một lần rồi ghi "38 µs" là bịa. Cách làm:
1. Tra và vẽ kết quả trước, trong chính sự kiện gõ phím.
2. Sau khi vẽ xong mới đo: chạy lặp cho tới khi đủ vài mili giây, chia cho số lần, làm ba lượt, lấy lượt giữa. Gõ tiếp thì hủy lượt đo đang chờ.
3. Máy có đồng hồ thô 1 ms thì mỗi lượt phải dài hơn (từ 10 ms).
4. Chỗ hiện số có một câu ngắn nói rõ đây là trung bình của nhiều lần chạy.

Số đo thật của bản Rust tôi viết thử, trọn 41.895 từ, WASM trong Node 22, micro giây:

| Gõ | Có chỉ mục | Duyệt từng từ |
|---|---|---|
| `h` | 324 | 343 |
| `n` | 575 | 471 |
| `học` | 11 | 239 |
| `nuoc mam` | 255 | 3.401 |
| `may tih` | 335 | 3.082 |
| `zzzzzz` | 70 | 2.265 |

Nghĩa là duyệt cả quyển cũng chỉ mất khoảng 3 ms, chưa chậm tới mức tay cảm thấy. Trang phải kể đúng như vậy, không phóng đại. Chỉ mục thắng lớn ở tra gần đúng, và không thắng khi mới gõ một chữ.

## Dữ liệu và đáp án
- `tu-dien.jsonl`: 41.895 dòng, mỗi dòng một từ. `w` từ, `f` độ hay gặp, `ipa` giọng Sài Gòn, `en` nghĩa tiếng Anh, `m` các nghĩa (`p` từ loại, `s[].g` nghĩa, `s[].v` ví dụ), `n` nguồn gốc. Chép vào `data/`. Build đọc file này, không gọi mạng. `make_data.py` cho biết nó được dựng thế nào.
- Nguồn: Wiktionary tiếng Việt và tiếng Anh, qua bản trích của kaikki.org ngày 2/12/2026. Giấy phép CC BY-SA 4.0: trang phải ghi nguồn, và `data/` phải giữ cùng giấy phép này. Ghi vào `docs/sources.md` và `data/LICENSE.md`. Tôi đã bỏ các ví dụ trích từ sách báo.
- `f` đếm số lần từ đó xuất hiện trong chính văn bản của Wiktionary, không phải trong đời sống. Từ nhiều nghĩa địa danh có thể đứng cao hơn bạn nghĩ.
- `expected.json` do `make_expected.py` viết riêng bằng Python, không có chỉ mục: 48 ca `keyOf`, 319 ca `search`. `hits` là `[id, nhóm, distance]`. Bản Rust thử và bản JavaScript trong mẫu đều khớp đủ, ở cả `INDEX` và `SCAN`.

## Đường ống Rust → trình duyệt đã thử, chạy được
`mise.toml`:
```toml
rust = { version = "1.92", targets = "wasm32-unknown-unknown" }
"github:wasm-bindgen/wasm-bindgen" = "0.2.132"
```
`Cargo.toml`: `fst = "0.4"`, `unicode-normalization = "0.1"`, `wasm-bindgen = "=0.2.132"`, `crate-type = ["cdylib", "rlib"]`. Hai số phiên bản wasm-bindgen phải giống hệt nhau. Commit cả `Cargo.lock`.
```bash
cargo build --release --target wasm32-unknown-unknown --lib
wasm-bindgen --target web --out-dir build/pkg target/wasm32-unknown-unknown/release/<tên_crate>.wasm
```
Đừng dùng `wasm-pack`: nó tự biên dịch `wasm-bindgen-cli` mất hơn 2 phút mỗi lần. File wasm ra khoảng 300 KB, FST của cả bộ 320 KB.

Gợi ý cho lõi:
- Khóa của FST là `fold`, giá trị trỏ tới nhóm từ có cùng khung. `Str::new(..).starts_with()` lo phần đầu.
- Tra gần đúng: tự viết một `Automaton` giữ một hàng của bảng Levenshtein, `can_match` cắt nhánh khi số nhỏ nhất trong hàng vượt mức. Automaton có sẵn trong crate phải dựng cả bảng trước, chậm và có giới hạn kích thước.
- Chỉ mục dựng lúc build bằng một chương trình Rust trong cùng workspace, ghi ra một file có 4 byte nhận dạng và số phiên bản. Mở trang không phải tính lại khóa của 41.895 từ (việc đó mất khoảng 100 ms).

## Nghĩa của từ và chạy khi mất mạng
- Lõi chỉ giữ từ để tìm. Nghĩa chia thành các file JSON nhỏ theo `id`, mỗi file khoảng 100 KB trước khi nén; cần mục nào tải file đó.
- Màn hình đầu chỉ chờ lõi, chỉ mục và một file nghĩa. Sau đó service worker lặng lẽ cất phần còn lại.
- Chân trang nói rõ đã cất được bao nhiêu phần. Chỉ ghi "tắt mạng vẫn tra được" khi đã cất đủ.
- Tên cache bắt đầu bằng `reference-` và có mã theo nội dung. Bản mới lên thì cache cũ bị xóa, nhưng **chỉ xóa cache của trang này**, vì các trang cùng một origin. Service worker đăng ký với phạm vi `./`.
- Nghĩa tới chậm thì vẫn hiện từ và phát âm trước, giữ đúng thứ tự. Kết quả của lần gõ cũ tới sau không được đè lên lần gõ mới.

Đoạn script cuối `mau.html` chỉ để mẫu tự chạy, không chép vào sản phẩm.
