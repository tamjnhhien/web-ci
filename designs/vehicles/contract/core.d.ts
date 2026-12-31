/** Hợp đồng lõi Buồng Lái CAN. C++20 biên dịch bằng Emscripten, bọc thành module ES `core.js` đúng hình này. */
export type ByteOrder = "INTEL" | "MOTOROLA";
export interface SignalInfo { name: string; messageId: number; startBit: number; length: number; byteOrder: ByteOrder; signed: boolean; factor: number; offset: number; unit: string }
export interface MessageInfo { id: number; name: string; dlc: number; /** 0 nếu DBC không khai GenMsgCycleTime. */ periodMs: number; signals: SignalInfo[] }

/** Lỗi được tiêm vào log. Có hiệu lực từ fromMs trở đi. DROP: khung biến mất. BAD_CHECKSUM: byte 7 bị XOR với 0x5A. */
export interface Fault { messageId: number; kind: "DROP" | "BAD_CHECKSUM"; fromMs: number }

/**
 * OK: khung tốt gần nhất cách đây không quá 5 chu kỳ.
 * STALE: quá 5 chu kỳ không có khung nào tới.
 * BAD_CHECKSUM: khung vẫn tới nhưng quá 5 chu kỳ không có khung nào đúng kiểm tổng.
 * NEVER_SEEN: chưa từng có khung nào. Thông điệp có periodMs = 0 thì không bao giờ STALE.
 */
export type MessageStatus = "OK" | "STALE" | "BAD_CHECKSUM" | "NEVER_SEEN";
export interface MessageState { id: number; name: string; status: MessageStatus; /** Khung tới gần nhất, kể cả khung sai kiểm tổng. */ bytes: number[]; ageMs: number }
export interface SignalState {
  name: string; messageId: number;
  raw: number;
  /** raw × factor + offset, lấy từ khung tốt gần nhất. null khi thông điệp không OK: không được trả số cũ. */
  value: number | null;
  /** Các ô bit của tín hiệu, bit cao nhất trước. Ô = byte × 8 + (7 − bit trong byte), tức đánh số trái sang phải như khi in khung ra. */
  cells: number[];
}
/** PENDING khi thông điệp vừa hết OK; CONFIRMED khi không OK liên tục từ 1000 ms. Mã lấy từ thuộc tính DtcLost, DtcInvalid trong DBC. */
export interface Dtc { code: string; messageId: number; state: "PENDING" | "CONFIRMED"; sinceMs: number }
export interface Snapshot { atMs: number; messages: MessageState[]; signals: SignalState[]; dtcs: Dtc[] }

export type LoadResult =
  | { ok: true; messages: MessageInfo[]; frames: number; durationMs: number; /** Số thứ tự các dòng log không đọc được, tính từ 1. Dòng sai thì bỏ qua, không làm hỏng cả file. */ badLines: number[] }
  | { ok: false; error: "BAD_DBC" | "EMPTY_LOG"; line: number };

export interface Player {
  /** log theo định dạng candump: `(giây.micro) can0 2B4#C816000000000ED0`. Mốc 0 là khung đầu tiên. */
  load(dbcText: string, logText: string): LoadResult;
  /**
   * Hàm thuần: cùng atMs và faults thì luôn ra cùng kết quả, tua tới hay lui đều đúng.
   * Phải đủ nhanh để gọi 60 lần mỗi giây. atMs ngoài khoảng thì kẹp về [0, durationMs].
   */
  snapshot(atMs: number, faults: Fault[]): Snapshot;
  /** Giá trị một tín hiệu lấy mẫu đều, để vẽ vệt cả chuyến. Chỗ không có số thì NaN. */
  trace(signalName: string, messageId: number, points: number): number[];
}
/** Kiểm tổng: thông điệp có tín hiệu tên CHECKSUM thì byte 7 = XOR của byte 0 đến 6. Không có thì coi như luôn đúng. */
export function createPlayer(): Promise<Player>;
