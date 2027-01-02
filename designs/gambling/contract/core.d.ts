/**
 * Hợp đồng lõi Nhà Cái Luôn Thắng. Toàn bộ xác suất viết bằng R, trong MỘT file (core/song-bac.R).
 * File đó chạy bằng webR ở hai nơi: trong Node lúc build, và trong trình duyệt khi người đọc muốn chơi lại.
 * Cùng params thì hai nơi ra kết quả giống hệt từng số. dist/core.js xuất đúng các hàm dưới đây.
 *
 * Tiền tính bằng "phần", luôn là số nguyên. Không có đơn vị tiền thật nào trong trang.
 */
export type Strategy =
  /** Ván nào cũng đặt đúng base. */
  | "FLAT"
  /** Gấp thếp: thắng thì về base, thua thì ván sau gấp đôi. */
  | "MARTINGALE";
export interface Params {
  seed: number; players: number; nights: number; /** số ván mỗi đêm */ spins: number;
  /** vốn ban đầu */ start: number; base: number; /** trần mỗi ván của bàn */ tableMax: number; strategy: Strategy;
}
/**
 * Luật một ván, roulette châu Âu 37 ô, luôn đặt cửa đỏ, ăn 1 đền 1:
 *  1. Với MỌI người chơi, kể cả người đã hết cuộc, rút một ô: x <- sample.int(37L, players, replace = TRUE). Thắng khi x ≤ 18.
 *     Rút cho cả người đã hết cuộc để thứ tự số ngẫu nhiên không phụ thuộc vào ai còn ai hết.
 *  2. Người còn chơi đặt bet. FLAT: bet = base. MARTINGALE: bet = base ở ván đầu và sau mỗi ván thắng; sau ván thua thì bet = 2 × bet vừa đặt,
 *     nhưng nếu số đó lớn hơn tableMax hoặc lớn hơn vốn đang có thì quay về base.
 *  3. Thắng cộng bet, thua trừ bet. Ai còn ít hơn base thì hết cuộc ngay, giữ nguyên số lẻ còn lại, không bao giờ chơi lại.
 * Chuỗi thua của gấp thếp nối từ đêm này sang đêm khác.
 * Trước ván đầu tiên: set.seed(seed, kind = "Mersenne-Twister", normal.kind = "Inversion", sample.kind = "Rejection").
 */
export interface Night {
  /** 0 là trước khi chơi */ night: number;
  alive: number; /** số người đang có nhiều hơn start */ ahead: number;
  /** trung bình trên MỌI người, kể cả người đã hết cuộc */ mean: number;
  /** quantile(type = 1) trên mọi người */ p10: number; p50: number; p90: number; max: number;
  /** cộng dồn: tổng tiền đã đặt xuống bàn, và tổng tiền nhà cái đã lấy */ wagered: number; take: number;
}
export interface Run {
  params: Params;
  /** Night[] dài nights + 1. */ nights: Night[];
  /** Vốn của người p sau đêm d nằm ở vị trí d × players + p. */ bankroll: Uint16Array;
  /** Ván (tính từ 1, qua mọi đêm) mà người p hết cuộc; 0 là vẫn còn. */ bustSpin: Uint16Array;
}

/** Đọc file .run do build tạo ra. Hỏng, cụt hay sai phiên bản thì ném Error. Không cần R. */
export function readRun(bytes: Uint8Array): Run;
/** Kỳ vọng mỗi 1 phần đặt cửa ăn 1 đền 1, đúng bằng −1/37. */
export const EDGE: number;

export interface Engine {
  simulate(params: Params): Promise<Run>;
  /**
   * Không mô phỏng: nhân ma trận chuyển, ra xác suất đúng cho chiến thuật FLAT với start chia hết cho base.
   * Trả về sau mỗi đêm (kể cả đêm 0): alive là xác suất còn chơi, mean là vốn trung bình đúng.
   */
  exactFlat(params: Params): Promise<{ alive: number; mean: number }[]>;
  close(): void;
}
/** Tải và mở webR. baseUrl là thư mục webR tự chứa trong trang, không dùng CDN. Lỗi mạng thì Promise bị từ chối, gọi lại được. */
export function openEngine(baseUrl: string): Promise<Engine>;
/** Params sai (không nguyên, âm, players > 20000, nights × spins > 65535, base > start, tableMax < base, vốn có thể vượt 65535…) thì trả về câu lý do; đúng thì null. */
export function checkParams(params: Params): string | null;
