/** Hợp đồng lõi Sổ Kép. Bản Java biên dịch bằng TeaVM phải xuất module ES `core.js` đúng hình này. */
export type Side = "NO" | "CO";
/** Số tiền là số nguyên đồng, dương, và phải qua Number.isSafeInteger. */
export interface Posting { account: string; side: Side; amount: number }
export interface JournalEntry { requestId: string; description: string; postings: Posting[] }
export interface PostedEntry extends JournalEntry { entryNo: number; reverses?: number }
export type RejectReason = "UNBALANCED" | "EMPTY" | "BAD_AMOUNT" | "REQUEST_ID_REUSED" | "NOT_FOUND" | "ALREADY_REVERSED";
export type PostResult =
  | { status: "POSTED"; entryNo: number }
  /** Cùng requestId và cùng nội dung: trả lại số bút toán cũ, không ghi thêm. */
  | { status: "DUPLICATE"; entryNo: number }
  /** difference = tổng Nợ trừ tổng Có. Cùng requestId nhưng khác nội dung thì là REQUEST_ID_REUSED. */
  | { status: "REJECTED"; reason: RejectReason; difference: number };
export interface Ledger {
  post(entry: JournalEntry): PostResult;
  /** Không sửa bút toán cũ; ghi một bút toán mới đổi bên Nợ và Có. */
  reverse(entryNo: number, requestId: string): PostResult;
  /** Tổng Nợ trừ tổng Có của tài khoản. */
  balanceOf(account: string): number;
  /** Mới nhất đứng trước. */
  journal(): readonly PostedEntry[];
}
export function createLedger(): Ledger;
