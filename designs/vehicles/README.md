# Mẫu thiết kế Buồng Lái CAN
Mở `mau.html` bằng trình duyệt để bấm thử. Ảnh: `man-hinh-1360.jpg`, `man-hinh-390.jpg`, `man-hinh-loi.jpg` (đã rút dây ABS).

**Ý chính:** bấm vào một kim đồng hồ là thấy đúng những bit đang quay nó, và phép tính từ bit ra số. Các công cụ CAN khác (cabana, SavvyCAN, CANviz) là bảng số cho kỹ sư; trang này nối thẳng bit với thứ người lái nhìn thấy.

Phải giữ:
- Hai đồng hồ tròn lớn là nhân vật chính. Màu cam `#ff7a1a` luôn là tốc độ, xanh `#35d0ba` luôn là vòng tua, ở mọi chỗ: kim, bit, phép tính, bảng.
- Hàng 64 bit và phép tính `0x16C8 = 5.832 × 0,01 = 58,32 km/h` đổi theo từng khung.
- Tốc độ là Intel (byte thấp trước), vòng tua là Motorola (byte cao trước). Người học phải thấy được sự khác nhau này.
- Mất tin hay sai kiểm tổng thì số thành `--` và kim về 0. Không bao giờ giữ số cũ.
- Vệt tốc độ cả chuyến vừa là biểu đồ vừa là thanh tua.

Được làm tốt hơn:
- Kim có quán tính (lò xo tắt dần), nhưng số và bit phải là giá trị thật, không làm mượt.
- Bấm vào một ô bit để đổi ngược 0 và 1, xem kim nhảy đi đâu. Đây là cách học bit cao, bit thấp nhanh nhất.
- Bảng khung trên điện thoại đang phải vuốt ngang.
- Rút dây rồi tua lui về trước lúc rút thì phải chạy bình thường (mẫu đang xóa lỗi khi tua).

Dữ liệu, tự đặt để học, không phải của hãng xe nào:
- `trip.log`: 60 giây, 9.603 khung, định dạng candump nên mở được bằng can-utils.
- `cluster.dbc`: ba thông điệp, kèm chu kỳ và mã lỗi. `make_trip.py` sinh lại `trip.log`.
- `expected.json`: đáp án tại vài mốc, do thư viện `cantools` của Python giải ra. Lõi C++ phải khớp.

## Đường ống C++ → trình duyệt đã thử, chạy được
`mise.toml`: thêm `emsdk = "7.0.5"`, `cmake = "4"`, `ninja = "1"`. Phải dùng `em++`, `emcc` sẽ lỗi liên kết với Embind.
```bash
em++ -std=c++20 -O3 -lembind core.cpp -o core-wasm.mjs -sMODULARIZE -sEXPORT_ES6 -sSINGLE_FILE -sENVIRONMENT=web,worker,node -sALLOW_MEMORY_GROWTH
```
`-sSINGLE_FILE` gói wasm vào trong file JS nên không lo đường dẫn dưới `/buong-lai-can/`. Test lõi thì biên dịch bằng g++ của máy với GoogleTest lấy qua Conan, không cần Emscripten.

Đoạn script cuối `mau.html` chỉ để mẫu tự chạy, không chép vào sản phẩm.
