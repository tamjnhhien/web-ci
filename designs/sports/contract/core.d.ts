/**
 * Hợp đồng Phòng Phân Tích. Hai phần:
 *  A. pipeline/ bằng Julia + DuckDB, chạy lúc build: đọc data/*.csv|json, huấn luyện, chấm mô hình, ghi dist/data/*.json.
 *  B. core/ bằng JavaScript, chạy trong trình duyệt: chỉ ÁP DỤNG mô hình đã huấn luyện. Không huấn luyện, không có hệ số gõ tay.
 *
 * Hệ tọa độ: x, y là phần trăm của sân, nhìn từ đội đang tấn công. x = 100 là vạch cầu môn đối phương, y = 0 là biên trái, y = 100 là biên phải.
 * Sân quy ước 105 × 68 m, cầu môn rộng 7,32 m.
 */
export interface Spot { x: number; y: number }
/** Mọi thứ biết được TRƯỚC khi chân chạm bóng. Cố ý không có chỗ cho kết quả cú sút. */
export interface Shot extends Spot { head: boolean; counter: boolean }

/** dist/data/model.json */
export interface Model {
  /** logit p = intercept + distance·d + angle·a + head·[đánh đầu] + counter·[phản công]; d mét, a radian */
  coef: { intercept: number; distance: number; angle: number; head: number; counter: number };
  /** Phạt đền không qua mô hình: tỉ lệ thành bàn của các quả phạt đền trong tập huấn luyện. */
  penalty: { shots: number; goals: number };
  /** Huấn luyện: cú sút OPEN của 5 giải quốc gia 2017/18. */
  train: { matches: number; shots: number; goals: number };
  /** Chấm điểm: cú sút OPEN của World Cup 2018 và Euro 2016, mô hình chưa từng thấy. */
  test: {
    matches: number; shots: number; goals: number; /** tổng xG */ expected: number;
    auc: number; logLoss: number; brier: number;
    /** logLoss nếu cú nào cũng đoán bằng tỉ lệ chung của tập huấn luyện */ baseLogLoss: number;
    /** Nhóm theo mép cố định 0 .02 .04 .07 .1 .15 .25 .4 1, nửa mở [lo, hi). */
    bins: { lo: number; hi: number; shots: number; goals: number; /** xG trung bình */ mean: number }[];
  };
  /** Mô hình gian lận: thêm cột on_target (chỉ biết SAU cú sút). Chỉ để dạy vì sao không được làm vậy. */
  leak: { auc: number; logLoss: number };
}
/** dist/data/near.json: số cú sút OPEN thật ở mỗi ô 1%, cả 7 giải. Mỗi dòng [x, y, head 0|1, shots, goals], xếp theo x, y, head. */
export type NearTable = [number, number, 0 | 1, number, number][];

/** d: mét tới giữa cầu môn. a: góc nhìn cầu môn, radian, từ 0 tới π. */
export function geometry(s: Spot): { distance: number; angle: number };
/** Xác suất thành bàn, từ 0 tới 1. Ném RangeError khi x, y ngoài 0..100 hoặc không phải số. */
export function xg(model: Model, shot: Shot): number;
/** Cú sút thật cùng kiểu (chân hoặc đầu) cách chỗ đó không quá radius mét. */
export function near(table: NearTable, s: Spot, head: boolean, radius: number): { shots: number; goals: number };

/** dist/data/match.json, xem design/match.json. */
export interface MatchEvent {
  id: number; /** tính cả 45 phút của hiệp một */ minute: number; half: 1 | 2; team: "FRA" | "CRO"; player: string;
  /** OWN_GOAL: tọa độ theo đội của người đá phản, nên nằm gần cầu môn nhà họ. Bàn tính cho đội kia, không có xG. */
  kind: "OPEN" | "PENALTY" | "OWN_GOAL";
  x: number; y: number; head: boolean; counter: boolean; goal: boolean; onTarget: boolean; blocked: boolean;
  /** Các đường chuyền ngay trước cú sút, cũ trước mới sau: [x1, y1, x2, y2]. */ passes: [number, number, number, number][];
}
/** Tỉ số và tổng xG tính tới hết một mốc: mọi sự kiện có (half, minute) không sau mốc. */
export function stateAt(model: Model, events: MatchEvent[], half: 1 | 2, minute: number): Record<"FRA" | "CRO", { goals: number; xg: number }>;
