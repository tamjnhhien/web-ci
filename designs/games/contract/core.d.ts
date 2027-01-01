/**
 * Hợp đồng lõi Kỳ Đài. C++20 biên dịch bằng Emscripten, bọc thành module ES `core.js` đúng hình này.
 *
 * Lõi chỉ hiểu chữ: nhận một dòng lệnh, trả về các dòng trả lời. Cùng lối với UCI, giao thức mà các engine cờ vua dùng.
 * Nhờ vậy cùng một engine chạy được trong Web Worker, trong terminal và trong test.
 * Ô đánh số 1 đến 9, trái sang phải, trên xuống dưới. X luôn đi trước.
 *
 *   uci                                   → id name KyDai / uciok
 *   position startpos [moves 1 5 2 ...]   → (không trả gì) | error ILLEGAL_MOVE <thứ tự nước sai, từ 1>
 *   status                                → status PLAYING X|O | status WIN X|O <ô> <ô> <ô> | status DRAW
 *   legal                                 → legal <ô>...        rỗng khi ván đã xong
 *   go level <1-5> [nodes <N>] [movetime <ms>] [tree <tầng>]
 *                                         → info node ... (mỗi nút một dòng, chỉ khi có tree) / info depth ... / bestmove <ô>
 *                                         | error GAME_OVER | error BAD_LEVEL
 *   perft <độ sâu>                        → perft <số nút của cây đầy đủ, kể cả gốc, không cắt nhánh>
 *   lệnh lạ, thiếu hay sai tham số        → error BAD_COMMAND
 *
 * Có lỗi thì thế cờ đang giữ không đổi. Không bao giờ ném lỗi qua ranh giới JavaScript.
 *
 *   info node <id> <cha> <ô> <tầng> <loại> <điểm> <chắc>     theo thứ tự duyệt; gốc là `0 -1 0 0`
 *     loại: INNER | WIN | DRAW | LIMIT | CUT
 *     chắc: EXACT | UPPER (điểm thật không hơn số này) | LOWER (không kém số này). Nút CUT ghi `- -` ở hai cột cuối.
 *   info depth <d> score <điểm> nodes <nút đã xét> cut <nút bị cắt> time <ms>
 *     nodes và cut chỉ tính lượt đào sâu cuối cùng đã xong, tính cả các tầng không in ra.
 */
export interface Engine { send(line: string): string[] }
export function createEngine(): Promise<Engine>;

/**
 * Luật tìm kiếm, phải đúng từng chữ để khớp expected.json:
 * - Điểm nhìn từ bên đang tới lượt ở gốc. Thắng ở tầng p: 100 − p. Thua: −(100 − p). Hòa: 0.
 * - Hết độ sâu (LIMIT): số hàng chỉ có quân mình trừ số hàng chỉ có quân đối thủ.
 * - Thứ tự thử: 5 1 3 7 9 2 4 6 8. Bằng điểm thì giữ nước thử trước.
 * - Alpha-beta kiểu fail-soft, cửa sổ ở gốc vô hạn. Xong một con mà alpha >= beta thì mọi con còn lại là CUT.
 * - Gọi a, b là cửa sổ lúc vào nút: điểm <= a thì UPPER, >= b thì LOWER, còn lại EXACT. Nút lá luôn EXACT.
 * - Độ sâu theo mức 1..5: 1, 2, 3, 5, 9. Mức thấp chỉ nhìn gần hơn, không được cố ý đi sai.
 * - Đào sâu dần từ 1. `nodes` cộng dồn mọi lượt, `movetime` tính từ đầu lệnh; lượt nào vượt thì bỏ cả lượt.
 *   Lượt 1 luôn được làm xong, nên lúc nào cũng có nước đi.
 */
