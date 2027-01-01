/**
 * Hợp đồng lõi Lịch Xứ. Ruby tính mọi thứ lúc build, trình duyệt chỉ nhận HTML: trang này KHÔNG có dist/core.js.
 * File này tả hình dạng dữ liệu bằng TypeScript cho dễ đọc; trong Ruby là Hash hoặc Data cùng tên trường.
 *
 *   LichXu.easter(year)                 → Date
 *   LichXu.lunar(date)                  → Lunar
 *   LichXu::Calendar.new(year).days     → [Day], đủ 365 hoặc 366 ngày
 *   LichXu::Parish.new(data).agenda(date)     → [Gathering], theo giờ bắt đầu
 *   LichXu::Parish.new(data).shortages(date)  → [Shortage], từ hôm đó tới hết ba ngày sau
 * Lõi không đọc đồng hồ hệ thống: ngày nào là "hôm nay" do lệnh build truyền vào.
 */
export interface Lunar { day: number; month: number; leap: boolean; /** "Đinh Mùi" */ year: string }
export type Rank =
  | "SOLEMNITY" | "FEAST" | "MEMORIAL"   // lễ trọng, lễ kính, lễ nhớ
  | "TET"                                // mồng 1, 2, 3
  | "COMMEMORATION"                      // 2/11, Lễ Các Đẳng
  | "HOLY"                               // Lễ Tro, thứ Hai tới thứ Năm Tuần Thánh
  | "TRIDUUM"                            // thứ Sáu và thứ Bảy Tuần Thánh
  | "SUNDAY" | "WEEKDAY";
export interface Feast { key: string; name: string; rank: Rank }
export interface Day {
  date: string; lunar: Lunar;
  season: "ADVENT" | "CHRISTMAS" | "ORDINARY" | "LENT" | "EASTER";
  /** Tuần trong mùa. null ở Mùa Giáng Sinh, 0 từ Lễ Tro tới hết thứ Bảy, 6 là Tuần Thánh. */
  week: number | null;
  /** Tên của ngày khi chưa xét lễ: "Thứ Bảy tuần IV Thường Niên". */ label: string;
  /** Tên được cử hành. Không có lễ nào thắng thì bằng label. */ title: string;
  key: string | null; rank: Rank;
  color: "WHITE" | "RED" | "GREEN" | "PURPLE" | "ROSE";
  sundayCycle: "A" | "B" | "C"; weekdayCycle: "I" | "II";
  /** Giữ chay và kiêng thịt: Lễ Tro (theo ngày đã dời) và thứ Sáu Tuần Thánh. */ fast: boolean;
  /** Ngày gốc, khi lễ này bị dời tới đây. */ movedFrom: string | null;
  /** Lễ nhớ rơi vào ngày thường Mùa Chay, 17 đến 24/12, Bát Nhật Giáng Sinh: được nhớ, không buộc. */ alsoOptional: Feast[];
  /** Lễ đáng lẽ mừng hôm nay mà không được. movedTo là ngày dời tới, null là bỏ năm nay. */
  impeded: (Feast & { movedTo: string | null })[];
}
export interface Role { role: string; need: number; have: number; people: string[] }
export interface Gathering { id: string; title: string; start: string; end: string; place: string; roles: Role[] }
export interface Shortage { date: string; daysLeft: number; id: string; title: string; start: string; role: string; missing: number }

/**
 * ƯU TIÊN, số nhỏ thắng. Lễ và ngày cùng mức 2 thì lễ thắng (Thăng Thiên thay Chúa Nhật VII Phục Sinh).
 *   1  Thứ Sáu, thứ Bảy Tuần Thánh, Chúa Nhật Phục Sinh
 *   2  Giáng Sinh, Hiển Linh, Thăng Thiên, Hiện Xuống; Chúa Nhật Mùa Vọng, Mùa Chay, Phục Sinh; Lễ Tro;
 *      thứ Hai tới thứ Năm Tuần Thánh; Tuần Bát Nhật Phục Sinh
 *   3  Lễ trọng của lịch chung và 2/11        4  Lễ trọng riêng của Việt Nam, Mân Côi, ba ngày Tết
 *   5  Lễ kính Chúa (of_lord)                 6  Chúa Nhật Mùa Giáng Sinh và Thường Niên
 *   7  Lễ kính                                8  Lễ kính riêng của Việt Nam (proper)
 *   9  17 đến 24/12, Bát Nhật Giáng Sinh, ngày thường Mùa Chay
 *   10 Mẹ Hội Thánh, Trái Tim Vô Nhiễm Đức Mẹ 11 Lễ nhớ                 13 Ngày thường
 *
 * LỄ DI ĐỘNG, E là Chúa Nhật Phục Sinh: Lễ Tro E−46, Lễ Lá E−7, Thăng Thiên E+42, Hiện Xuống E+49, Mẹ Hội Thánh E+50,
 *   Ba Ngôi E+56, Mình Máu Thánh E+63, Thánh Tâm E+68, Trái Tim Vô Nhiễm E+69.
 *   Hiển Linh: Chúa Nhật từ 2 đến 8/1. Chịu phép rửa: Chúa Nhật kế, hoặc thứ Hai liền sau nếu Hiển Linh là 7 hay 8/1.
 *   Mùa Vọng: bốn Chúa Nhật trước 25/12. Kitô Vua: Chúa Nhật trước đó. Thánh Gia: Chúa Nhật từ 26 đến 31/12, không có thì 30/12.
 *   Mân Côi: Chúa Nhật đầu tháng 10. Tử Đạo Việt Nam: mừng trọng thể Chúa Nhật XXXIII, và 24/11; 24/11 là Chúa Nhật thì chỉ còn lần đầu.
 *
 * DỜI LỄ:
 *   a. Lễ Tro trùng mồng 1, 2, 3 Tết thì dời sang mồng 4 (đặc ân của Tòa Thánh cho Việt Nam, 1998). Tên mùa vẫn tính từ thứ Tư.
 *   b. Thánh Giuse rơi từ Lễ Lá tới thứ Bảy Tuần Thánh: lùi về thứ Bảy trước Lễ Lá.
 *   c. Gioan Tẩy Giả trùng Thánh Tâm: lùi về 23/6.
 *   d. Lễ trọng mức 3, 4 khác (không tính Tết) gặp ngày mạnh hơn: dời tới ngày đầu tiên sau đó không có gì từ mức 8 trở lên.
 *      Hai lễ cùng mức 3 thì Ba Ngôi, Mình Máu Thánh, Thánh Tâm, Kitô Vua thắng.
 *   Lễ kính và lễ nhớ không bao giờ dời: thua thì bỏ năm đó.
 *
 * ÂM LỊCH: múi giờ 7, không phải giờ Trung Quốc. Tháng 11 chứa Đông chí; năm có 13 tháng thì tháng đầu tiên không có trung khí là nhuận.
 * RRULE: chỉ FREQ=DAILY, WEEKLY;BYDAY, MONTHLY;BYDAY=nXX. Gặp luật khác thì báo lỗi lúc build, không lặng lẽ bỏ qua.
 *
 * TRANG XUẤT RA: lệnh `ruby bin/lich --today YYYY-MM-DD --out dist`
 *   dist/index.html            tờ của hôm nay
 *   dist/YYYY/MM/DD/index.html mỗi ngày một tờ, trọn năm của hôm nay và năm sau
 *   dist/YYYY/MM/index.html    tờ tháng
 *   dist/le-YYYY.ics           lễ trong năm, sự kiện cả ngày
 *   dist/sinh-hoat.ics         sinh hoạt, dùng RRULE và EXDATE thật, có VTIMEZONE Asia/Ho_Chi_Minh
 */
