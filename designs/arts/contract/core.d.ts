/**
 * Hợp đồng lõi Phòng Tranh Tối. JavaScript thuần, module ES, không đụng DOM, WebGL, mạng hay đồng hồ:
 * giao diện đưa vào thời gian và vị trí, lõi trả lời. dist/core.js xuất đúng các hàm dưới đây, và build.mjs cũng dùng chung.
 *
 * Ba hệ tọa độ, nhầm là sai hết:
 *   ảnh   điểm ảnh của tranh sau khi cắt mép, gốc ở góc trên trái (3772 × 2776)
 *   màn   điểm CSS trong khung tường, gốc ở góc trên trái khung
 *   máy   điểm vật lý = màn × dpr. Chỉ pickLevel cần tới.
 */
export interface Size { w: number; h: number }
/** x, y: điểm ảnh nằm giữa khung. scale: số điểm CSS cho một điểm ảnh. w, h: khung tường, điểm CSS. */
export interface View { x: number; y: number; scale: number; w: number; h: number }

// ---- Kim tự tháp ô ảnh (IIIF Image API 3, level 0) ----
export interface Level { factor: number; w: number; h: number; cols: number; rows: number }
/** factor 1, 2, 4… cho tới mức cả hai cạnh ≤ tile. w = ceil(size.w / factor), h tương tự; cols = ceil(w / tile). */
export function pyramid(size: Size, tile: number): Level[];
/** Mức nhỏ nhất mà vẫn nét: chỉ số của factor lớn nhất có factor × scale × dpr ≤ 1. Không có thì 0. */
export function pickLevel(levels: Level[], scale: number, dpr: number): number;
export interface Tile { level: number; col: number; row: number; /** bytes khi nằm trong GPU: rộng × cao × 4 */ bytes: number; url: string }
/** url tương đối đúng chuẩn IIIF và đúng tên file sharp ghi ra: "2048,0,1724,2048/431,512/0/default.jpg". Cạnh ô = ceil(cạnh vùng / factor).
 *  Vùng phủ trọn bức tranh thì ghi "full": "full/472,347/0/default.jpg". */
export function tileAt(size: Size, tile: number, levels: Level[], level: number, col: number, row: number): Tile;
/** Các ô của một mức giao với khung nhìn (chạm mép mà diện tích 0 thì không tính). Ô có tâm gần đèn nhất đứng trước; bằng nhau thì theo row, rồi col. light: tọa độ ảnh. */
export function wantedTiles(size: Size, tile: number, levels: Level[], level: number, view: View, light: { x: number; y: number }): Tile[];

// ---- Bộ nhớ GPU ----
export interface Cached { url: string; bytes: number; /** lần dùng cuối, ms */ used: number }
/**
 * base là ô của mức thô nhất, luôn được giữ để không bao giờ có lỗ đen.
 * load: base còn thiếu, rồi wanted còn thiếu theo đúng thứ tự. drop: thứ không thuộc base hay wanted, cũ nhất bỏ trước
 * (used bằng nhau thì theo url), chỉ bỏ vừa đủ để tổng ≤ budget. Bỏ hết mà vẫn vượt thì bớt load từ cuối, không bớt base.
 * bytes: tổng sau khi làm theo kế hoạch.
 */
export function planCache(cached: Cached[], base: Tile[], wanted: Tile[], budget: number): { load: string[]; drop: string[]; bytes: number };

// ---- Khung nhìn ----
/** Cả bức nằm gọn trong khung, chừa margin điểm CSS mỗi bên. Trả về scale. */
export function fitScale(image: Size, area: Size, margin: number): number;
/** Theo từng trục: tranh (theo điểm CSS) cộng hai lần margin mà vừa khung thì đặt giữa; không thì mép tranh không lùi vào quá margin. */
export function clampView(view: View, image: Size, margin: number): View;
/** Nhân scale với k, kẹp trong [min, max], điểm ảnh dưới (sx, sy) đứng yên, rồi clampView với margin. */
export function zoomAt(view: View, image: Size, k: number, sx: number, sy: number, min: number, max: number, margin: number): View;
/**
 * Đèn ra gần mép khung thì khung trôi theo. Vùng mép rộng e = 0.2 × cạnh tương ứng. Vào sâu u (0 tới 1, kẹp) thì vận tốc 900 × u² điểm CSS mỗi giây,
 * nhân dt giây, chia scale ra điểm ảnh. Rồi clampView với margin. Không ở mép thì trả về view đã kẹp.
 */
export function follow(view: View, image: Size, sx: number, sy: number, dt: number, margin: number): View;

// ---- Lời kể ----
export interface Spot { id: string; name: string; x: number; y: number; r: number; /** scale tối thiểu để thấy rõ */ near: number; far: string; text: string }
export interface Look { spot: string | null; depth: "NONE" | "GLIMPSE" | "SEEN"; /** theo thứ tự tìm thấy */ found: string[]; justFound: string | null }
/**
 * step được gọi mỗi khung hình với thời gian t (ms, tăng dần).
 *  - Đang ở một chỗ thì giữ chỗ đó tới khi tâm đèn ra quá 1.25 × r. Nhờ vậy lời kể không nhấp nháy ở mép.
 *  - Không thì chọn chỗ có khoảng cách ≤ r; nhiều chỗ thì lấy r nhỏ hơn, rồi theo thứ tự trong dữ liệu.
 *  - scale < near là GLIMPSE, ngược lại SEEN.
 *  - Ở SEEN liên tục trên cùng một chỗ đủ 500 ms (tính từ bước SEEN đầu tiên) thì vào found, và justFound có giá trị ở đúng một bước.
 *    Đổi chỗ hoặc rơi về GLIMPSE thì đếm lại từ đầu.
 */
export function createWatcher(spots: Spot[]): { step(t: number, x: number, y: number, scale: number): Look };

// ---- Luật của bảo tàng, build.mjs gọi và dừng build nếu có lỗi ----
export type Fault = "RIGHTS" | "CREDIT" | "SPOT_ID" | "SPOT_OUTSIDE" | "SPOT_TEXT";
/**
 * Trả về các lỗi có mặt, theo đúng thứ tự ở trên, mỗi loại một lần.
 *  RIGHTS: rights không phải CC0 1.0 hoặc Public Domain Mark 1.0 (đúng hai địa chỉ creativecommons.org/publicdomain/{zero,mark}/1.0/).
 *  CREDIT: title, artist, year, holder, accession hoặc sourceUrl thiếu hay chỉ có khoảng trắng.
 *  SPOT_ID: id trống hoặc trùng. SPOT_OUTSIDE: tâm nằm ngoài ảnh đã cắt. SPOT_TEXT: text trống, hoặc near > 0 mà far trống.
 */
export function checkArtwork(artwork: object): Fault[];
