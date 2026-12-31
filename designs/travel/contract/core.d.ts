/** Hợp đồng lõi Cung Đường. Bản Go biên dịch sang WASM, bọc bằng module ES `core.js` đúng hình này. */
export interface RoutePoint { km: number; lat: number; lon: number; elevation: number }
export interface PlanInput {
  /** YYYY-MM-DD theo giờ Việt Nam (UTC+7). */
  date: string;
  /** Phút tính từ 0:00. */
  departMinute: number;
  speedKmh: number;
  rests: { km: number; minutes: number }[];
  /** km tăng dần, ít nhất 2 điểm. */
  route: RoutePoint[];
}
export interface Passing {
  km: number;
  /** Có thể vượt 1440 nếu sang ngày hôm sau. Ở chỗ nghỉ thì là lúc tới, chưa cộng giờ nghỉ. */
  minute: number;
  sunriseMinute: number;
  sunsetMinute: number;
  isDark: boolean;
}
export interface Plan {
  passings: Passing[];
  arriveMinute: number;
  /** Số km chạy khi mặt trời đã lặn hoặc chưa mọc. */
  darkKm: number;
  /** Giờ đi muộn nhất để tới nơi trước hoàng hôn tại điểm cuối. null nếu không thể. */
  latestDepartMinute: number | null;
}
export type PlanResult = { ok: true; plan: Plan } | { ok: false; error: "BAD_DATE" | "BAD_ROUTE" | "BAD_SPEED" | "BAD_REST" };
export function init(): Promise<void>;
export function planDay(input: PlanInput): PlanResult;
