/**
 * Hợp đồng lõi Từ Điển Một Hơi. Rust biên dịch sang WASM, module ES `core.js` xuất đúng hình này.
 * Lõi không đụng mạng, DOM hay đồng hồ: giao diện đưa vào các byte của chỉ mục và tự đo thời gian.
 *
 * Mỗi từ được nhìn theo ba lớp. Ví dụ "Quốc":
 *   khung  "quoc"      chữ thường, bỏ hết dấu, đ thành d
 *   mũ     "quôc"      chỉ còn â ă ê ô ơ ư đ
 *   thanh  5           của từng tiếng: 0 ngang, 1 huyền, 2 hỏi, 3 ngã, 4 sắc, 5 nặng   ("quốc" là 4)
 * Thanh tính theo tiếng chứ không theo chữ cái, nên "hoà" và "hòa", "thuỷ" và "thủy" là một.
 */
export interface Key { fold: string; /** chữ có mũ, đã bỏ thanh */ hats: string; /** một số cho mỗi tiếng */ tones: number[] }
/**
 * Chuẩn hóa: Unicode NFD rồi đọc dấu, chữ thường, đổi gạch nối thành dấu cách, gộp mọi khoảng trắng thành một dấu cách, cắt hai đầu. Dấu cách ngăn tiếng.
 * Dấu kết hợp: U+0300 huyền, U+0309 hỏi, U+0303 ngã, U+0301 sắc, U+0323 nặng; U+0302, U+0306, U+031B là mũ, trăng, móc. Dấu khác thì bỏ.
 * Một tiếng có nhiều thanh thì lấy thanh sau cùng. Chữ nhập vào dạng NFC hay NFD phải ra cùng kết quả.
 */
export function keyOf(text: string): Key;

export type Kind =
  /** Cùng khung, mũ và thanh. */
  | "EXACT"
  /** Cùng khung; người gõ bỏ bớt dấu nhưng không dấu nào gõ sai: "quôc" hay "quoc" ra "quốc". */
  | "BARE"
  /** Khung của từ bắt đầu bằng khung đang gõ và dài hơn; dấu đã gõ đều đúng. */
  | "PREFIX"
  /** Gần giống, xem NEAR bên dưới. */
  | "NEAR";
/** id là số thứ tự dòng trong tu-dien.jsonl, từ 0. distance là khoảng cách Levenshtein giữa hai khung, chỉ khác 0 ở NEAR. */
export interface Hit { id: number; word: string; kind: Kind; distance: 0 | 1 | 2 }

/**
 * INDEX: đi trên FST. SCAN: duyệt lần lượt cả 41.895 từ, không dùng FST hay bất kỳ bảng sắp sẵn nào.
 * Hai cách phải cho kết quả GIỐNG HỆT nhau; chỉ khác tốc độ. Đó là toàn bộ ý nghĩa của trang.
 */
export type Mode = "INDEX" | "SCAN";

export interface Dictionary {
  readonly size: number;
  /**
   * "Dấu đã gõ đều đúng" nghĩa là: chữ nào gõ có mũ thì từ phải có đúng chữ đó; tiếng nào gõ có thanh thì từ phải có đúng thanh đó.
   * Chữ không mũ và tiếng không thanh thì khớp với mọi dấu.
   *
   * Thứ tự: EXACT, BARE, PREFIX, NEAR. Trong mỗi nhóm: distance tăng dần, f (độ hay gặp) giảm dần, số ký tự của từ tăng dần, rồi id tăng dần.
   *
   * NEAR chỉ tính khi ba nhóm đầu cộng lại chưa đủ limit, và so với cả từ, không so với phần đầu.
   * Gọi L là số ký tự của khung đang gõ: L < 3 cho phép 0, L từ 3 đến 5 cho phép 1, L ≥ 6 cho phép 2. Khoảng cách 0 ở đây là cùng khung nhưng sai dấu ("học" ra "hóc").
   *
   * Khung rỗng hoặc limit ≤ 0 thì trả []. Không có giới hạn độ dài: chuỗi dài bất thường cũng không được làm sập.
   */
  search(query: string, limit: number, mode: Mode): Hit[];
}
/** bytes: file chỉ mục do lệnh build tạo ra. Hỏng hoặc sai phiên bản thì Promise bị từ chối với Error, không được panic. */
export function openDictionary(bytes: Uint8Array): Promise<Dictionary>;
