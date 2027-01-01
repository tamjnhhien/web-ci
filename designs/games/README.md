# Mẫu thiết kế Kỳ Đài
Mở `mau.html` bằng trình duyệt để chơi thử. Ảnh: `man-hinh-1360.jpg`, `man-hinh-390.jpg`, `man-hinh-di-thu.jpg` (đang đi thử một nhánh).

**Ý chính:** sau mỗi nước, người chơi thấy cả cây mà máy vừa nghĩ, và bấm vào nhánh nào thì nhánh đó hiện thành số trên bàn cờ. Các trang cờ khác chỉ cho xem nước tốt nhất; trang này cho xem cả những chỗ máy không thèm nghĩ tiếp.

Phải giữ:
- Mặt bàn gỗ là bàn cờ, không có khung hay thẻ. Quân là đĩa gỗ khắc chữ như quân cờ tướng: người đỏ, máy đen.
- Mở trang là đang giữa ván `1 5 2 3`, tới lượt người, và máy đang dọa thắng ở ô 7.
- Cây mọc từ trái sang phải, nhánh dày theo số thế cờ bên trong. Chấm đen là máy thắng, đỏ là bạn thắng, rỗng là hòa.
- Chỗ bị cắt vẽ thành mấu cành bị cưa, và bấm vào phải nói được vì sao cắt.
- Nhánh UPPER, LOWER phải nói là "chưa biết chắc". Đừng ghi điểm như thể máy đã biết.
- Câu "Xét 54 thế cờ và cắt bỏ 38 nhánh. Nếu không cắt thì phải xét 935": ba số lấy từ lõi.
- Cây quá lớn thì chỉ vẽ tới tầng còn đọc được và nói còn bao nhiêu thế cờ chưa vẽ. Số đếm vẫn tính đủ.

Được làm tốt hơn:
- Đặt quân có sức nặng và tiếng gỗ, tổng hợp bằng Web Audio, không tải file. Có nút tắt tiếng, chỉ kêu sau khi người dùng đã bấm.
- Cho cây mọc dần đúng thứ tự máy duyệt (thứ tự `id`), người chơi bấm để bỏ qua. Lúc đó sẽ thấy tận mắt chỗ nào bị cắt.
- Rê chuột vào nhánh thì xem trước trên bàn, bấm thì giữ lại.
- Trên điện thoại cây nằm dưới bàn, đi thử thì không thấy bàn. Tìm cách cho thấy cả hai.

`expected.json` là đáp án do `make_expected.py` sinh ra, viết riêng bằng Python. Lõi C++ phải khớp cả 75 thế cờ trong `cases`, từng nút một ở những thế có `tree` (`[id, cha, ô, tầng, loại, điểm, chắc]`), và 15 ca ngân sách trong `budgets`. Bản JavaScript trong mẫu đã khớp `cases`.

## Đường ống C++ → trình duyệt
Đã chạy được ở dự án Buồng Lái CAN. `mise.toml`: thêm `emsdk = "7.0.5"`, `cmake = "4"`, `ninja = "1"`. Phải dùng `em++`, `emcc` sẽ lỗi liên kết với Embind.
```bash
em++ -std=c++20 -O3 -lembind core.cpp -o core-wasm.mjs -sMODULARIZE -sEXPORT_ES6 -sSINGLE_FILE -sENVIRONMENT=web,worker,node -sALLOW_MEMORY_GROWTH
```
Engine chạy trong Web Worker. GitHub Pages không đặt được header COOP/COEP nên không có `SharedArrayBuffer`: không dùng `-pthread`, và không có lệnh `stop` vì worker đang tính thì không nghe được. Giới hạn bằng `movetime` và `nodes`.

Đoạn script cuối `mau.html` chỉ để mẫu tự chạy, không chép vào sản phẩm.
