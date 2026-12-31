# web-ci

CI dùng chung và hồ sơ bản sắc cho bộ 25 trang web theo ngành.

```text
web-ci/catalog ──(identity.py new)──► repo trang mới = web-template + brief + prompt
     │                                        │ push / PR
     │                                        ▼
     └──► site.yml: bản sắc → make check → make build → mở thử 360px và 1280px → Pages
```

| Thư mục | Để làm gì |
|---|---|
| `catalog/sites_src.py` | Nguồn hồ sơ 25 trang. Sửa ở đây rồi chạy để sinh `sites.json` |
| `tools/identity.py` | Kiểm trùng hồ sơ, kiểm trùng code thật, tạo trang mới |
| `tools/new_repo.sh` | Tạo repo trang mới trên GitHub, bật Pages, chờ CI |
| `tools/smoke/` | Mở bản build như trên Pages: lỗi JS, 404, tràn ngang, tương phản, dung lượng |
| `designs/<id>/` | Mẫu giao diện bấm được, ảnh chụp và hợp đồng lõi. `identity.py new` tự chép vào repo trang |
| `fingerprints/` | Dấu vân tay các trang đã làm. `old-*` là các app tháng 12/2026, để không quay lại khuôn cũ |
| `.github/workflows/site.yml` | Workflow các trang gọi tới |

## Tạo trang mới
```bash
mkdir -p ./project && cd ./project
git clone https://github.com/tamjnhhien/web-ci && git clone https://github.com/tamjnhhien/web-template
bash web-ci/tools/new_repo.sh travel cung-duong
```

## Khi một trang được nghiệm thu
```bash
python3 tools/identity.py record ../so-kep --id finance   # rồi commit fingerprints/finance.json
```

## Lưu ý
- Repo này phải **public**: repo public không gọi được workflow nằm trong repo private.
- Bộ kiểm tra so thư viện, bảng dữ liệu, đường dẫn, màu và font. Nó không nhìn được giao diện, nên vẫn cần người xem ảnh chụp.

## Thứ tự làm một trang
Mỗi repo một AI, để hai trang chạy cùng lúc mà không giẫm chân nhau.

1. Thiết kế màn hình đầu, đặt vào `designs/<id>/` cùng `contract/core.d.ts`.
2. Tạo repo bằng `new_repo.sh`.
3. Đưa prompt: `prompts/local.md` cho AI chạy trên máy, `prompts/remote.md` cho AI chạy trên đám mây.
4. Review PR `lat-cat-1`, merge, tự deploy.
