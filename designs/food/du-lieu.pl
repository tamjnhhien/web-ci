% Cơ sở tri thức của Tủ Lạnh Biết Luật: 15 nguyên liệu, 8 món, 6 luật thay.
% Chỉ có sự thật, chưa có luật suy luận. Thứ tự các dòng có ý nghĩa: nó quyết định món nào đứng trước khi bằng nhau.
% Gia vị khô (mắm, muối, đường, dầu, tỏi, tiêu) coi như bếp nào cũng có.

% nguyen_lieu(Id, Ten, DonVi).
nguyen_lieu(trung, 'Trứng gà', 'quả').
nguyen_lieu(heo, 'Thịt ba rọi', 'g').
nguyen_lieu(bo, 'Thịt bò', 'g').
nguyen_lieu(ga, 'Đùi gà', 'g').
nguyen_lieu(tom, 'Tôm', 'g').
nguyen_lieu(lap_xuong, 'Lạp xưởng', 'g').
nguyen_lieu(dau_hu, 'Đậu hũ', 'miếng').
nguyen_lieu(com, 'Cơm nguội', 'chén').
nguyen_lieu(nuoc_dua, 'Nước dừa', 'ml').
nguyen_lieu(ca_chua, 'Cà chua', 'quả').
nguyen_lieu(hanh_tay, 'Hành tây', 'g').
nguyen_lieu(khoai_tay, 'Khoai tây', 'g').
nguyen_lieu(hanh_la, 'Hành lá', 'nhánh').
nguyen_lieu(rau_muong, 'Rau muống', 'g').
nguyen_lieu(gung, 'Gừng', 'g').

% nhom(Id, Nhom): thứ người dùng có thể tránh. Lạp xưởng cũng là thịt heo.
nhom(trung, trung).
nhom(heo, heo).
nhom(lap_xuong, heo).
nhom(bo, bo).
nhom(tom, hai_san).
nhom(dau_hu, dau_nanh).
nhom(rau_muong, rau_la).
nhom(hanh_la, hanh).
nhom(hanh_tay, hanh).

% ten_nhom(Nhom, Ten).
ten_nhom(heo, 'thịt heo').
ten_nhom(bo, 'thịt bò').
ten_nhom(hai_san, 'hải sản').
ten_nhom(trung, 'trứng').
ten_nhom(dau_nanh, 'đậu nành').
ten_nhom(rau_la, 'rau lá').
ten_nhom(hanh, 'hành').

% mon(Id, Ten).
mon(thit_kho, 'Thịt kho trứng').
mon(com_chien, 'Cơm chiên trứng').
mon(bo_xao, 'Bò xào hành tây').
mon(canh_ca, 'Canh cà chua trứng').
mon(dau_sot, 'Đậu hũ sốt cà').
mon(ga_kho, 'Gà kho gừng').
mon(tom_rang, 'Tôm rang thịt').
mon(rau_xao, 'Rau muống xào bò').

% can(Mon, Id, LuongMotNguoi).
can(thit_kho, heo, 150).
can(thit_kho, trung, 1).
can(thit_kho, nuoc_dua, 150).
can(com_chien, com, 1).
can(com_chien, trung, 1).
can(com_chien, hanh_la, 1).
can(bo_xao, bo, 120).
can(bo_xao, hanh_tay, 60).
can(canh_ca, ca_chua, 1).
can(canh_ca, trung, 1).
can(canh_ca, hanh_la, 1).
can(dau_sot, dau_hu, 1).
can(dau_sot, ca_chua, 1).
can(dau_sot, hanh_la, 1).
can(ga_kho, ga, 180).
can(ga_kho, gung, 10).
can(tom_rang, tom, 100).
can(tom_rang, heo, 60).
can(tom_rang, hanh_la, 1).
can(rau_xao, rau_muong, 150).
can(rau_xao, bo, 80).

% luat_thay(Mon, ThayChoId, BangId, LuongMotNguoi). Không có dòng nào ở đây thì không được thay.
luat_thay(thit_kho, trung, dau_hu, 1).
luat_thay(com_chien, trung, lap_xuong, 40).
luat_thay(com_chien, hanh_la, hanh_tay, 20).
luat_thay(bo_xao, hanh_tay, khoai_tay, 80).
luat_thay(canh_ca, hanh_la, hanh_tay, 20).
luat_thay(tom_rang, hanh_la, hanh_tay, 20).
