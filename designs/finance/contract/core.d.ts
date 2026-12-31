/** Hợp đồng lõi Sổ Kép. Bản Java biên dịch bằng TeaVM phải xuất module ES `core.js` đúng hình này. */
export type Side = "NO" | "CO";
/** Số tiền là số nguyên đồng, dương, và phải qua Number.isSafeInteger. */
export interface Posting { account: string; side: Side; amount: number }
export interface JournalEntry { requestId: string; description: string; postings: Posting[] }
/** Bút toán đảo có `reverses`; giao diện tự đặt câu chữ từ số này. */
export interface PostedEntry extends JournalEntry { entryNo: number; reverses?: number }
export type RejectReason =
  /** requestId hoặc account thiếu hay rỗng, side khác "NO"/"CO", description không phải chuỗi, postings không phải mảng. */
  | "BAD_ENTRY"
  | "EMPTY"
  /** Có số tiền sai, hoặc tổng một vế hay số dư sau khi ghi vượt Number.MAX_SAFE_INTEGER. */
  | "BAD_AMOUNT"
  | "UNBALANCED"
  | "REQUEST_ID_REUSED"
  | "NOT_FOUND"
  | "ALREADY_REVERSED";
export type PostResult =
  | { status: "POSTED"; entryNo: number }
  /** Cùng requestId và cùng nội dung (kể cả thứ tự dòng): trả lại số bút toán cũ, không ghi thêm. */
  | { status: "DUPLICATE"; entryNo: number }
  /** difference = tổng Nợ trừ tổng Có, chỉ khác 0 khi reason là UNBALANCED. */
  | { status: "REJECTED"; reason: RejectReason; difference: number };
/**
 * Không hàm nào ném lỗi vì dữ liệu sai; dữ liệu sai thì trả REJECTED.
 * Thứ tự kiểm: BAD_ENTRY, mã giao dịch, EMPTY, BAD_AMOUNT, UNBALANCED.
 * Bút toán bị từ chối không giữ mã: sửa xong gửi lại cùng mã vẫn ghi được.
 */
export interface Ledger {
  post(entry: JournalEntry): PostResult;
  /** Không sửa bút toán cũ; ghi một bút toán mới đổi bên Nợ và Có. Bút toán đảo cũng đảo được. */
  reverse(entryNo: number, requestId: string): PostResult;
  /** Tổng Nợ trừ tổng Có của tài khoản. */
  balanceOf(account: string): number;
  /** Mới nhất đứng trước. */
  journal(): readonly PostedEntry[];
}
export function createLedger(): Ledger;
