/**
 * Hợp đồng lõi Tủ Lạnh Biết Luật. Mọi suy luận viết bằng Prolog, chạy bằng Tau Prolog, gói thành module ES `core.js`.
 * JavaScript trong lõi chỉ làm ba việc: kiểm đầu vào, nạp sự thật của lần hỏi này, đổi câu trả lời Prolog thành JSON.
 */
export type ItemId = string;
export type DishId = string;
export type GroupId = string;

export interface Item { id: ItemId; amount: number; /** 0 là hết hạn hôm nay, vẫn dùng được. Số âm là đã hỏng. */ daysLeft: number }
/** Thứ tự trong items và avoids không được ảnh hưởng tới kết quả. */
export interface Question { items: Item[]; people: number; avoids: GroupId[] }

export interface Use { item: ItemId; amount: number; /** Có khi món này được thay cho nguyên liệu gốc. */ insteadOf?: ItemId }
export interface Dish {
  id: DishId;
  /** COOKABLE: nấu được ngay. MISSING: mua thêm là nấu được. EXCLUDED: chứa thứ người dùng tránh và không có luật thay. */
  status: "COOKABLE" | "MISSING" | "EXCLUDED";
  /** Đồ dùng trong món mà daysLeft <= 2. Gấp nhất đứng trước, bằng nhau thì theo thứ tự nguyen_lieu/3. */
  rescues: { item: ItemId; daysLeft: number }[];
  uses: Use[];
  /** amount là lượng còn phải mua, đã trừ phần còn tốt trong tủ. */
  missing: Use[];
  blockedBy: { item: ItemId; group: GroupId }[];
}
export interface Answer { ok: true; dishes: Dish[]; /** Đồ đã hỏng, theo thứ tự nguyen_lieu/3. */ spoiled: ItemId[] }

/** Một mắt trong chuỗi "vì sao?": [mệnh đề, các mệnh đề làm chứng cho nó]. Ví dụ [["du","heo"], [[["can","heo",300],[]], ...]] */
export type Proof = [goal: [name: string, ...args: (string | number)[]], because: Proof[]];

export type Failure = { ok: false; error: "BAD_PEOPLE" | "UNKNOWN_ITEM" | "DUPLICATE_ITEM" | "BAD_AMOUNT" | "BAD_DAYS" | "UNKNOWN_GROUP" | "UNKNOWN_DISH" | "BAD_INPUT" };

export interface Kitchen {
  catalog(): { items: { id: ItemId; name: string; unit: string }[]; groups: { id: GroupId; name: string }[]; dishes: { id: DishId; name: string }[] };
  suggest(q: Question): Promise<Answer | Failure>;
  explain(q: Question, dish: DishId): Promise<{ ok: true; proof: Proof } | Failure>;
}
export function createKitchen(): Promise<Kitchen>;

/**
 * Kiểm đầu vào theo đúng thứ tự này, gặp lỗi đầu tiên thì dừng, không bao giờ ném lỗi:
 *   sai hình dạng BAD_INPUT → people nguyên 1..12 → từng item theo thứ tự: id có thật, không trùng, amount nguyên 1..100000,
 *   daysLeft nguyên -365..3650 → từng nhóm có thật (nhóm lặp lại thì coi như một) → explain: món có thật.
 * Chỉ id đã đối chiếu với danh mục mới được ghép vào chương trình Prolog. Chuỗi như "trung), halt" phải ra UNKNOWN_ITEM.
 *
 * Luật cho từng nguyên liệu N của món M, lượng cần = lượng một người × people, thử lần lượt:
 *   1. N không bị tránh, còn tốt và đủ                                            → du(N)
 *   2. Có luat_thay(M,N,S,_), S không bị tránh, còn tốt và đủ                      → thay(N,S)
 *   3. N bị tránh, có luat_thay với S không bị tránh, nhưng S chưa đủ              → thieu(S, phần còn thiếu)
 *   4. N bị tránh và không có luật thay nào dùng được                              → chan(N), cả món bị loại
 *   5. Còn lại                                                                     → thieu(N, phần còn thiếu)
 * Món bị loại chỉ kể các chan(N); uses, missing và rescues để rỗng.
 *
 * Xếp thứ tự: COOKABLE, rồi MISSING, rồi EXCLUDED. Trong COOKABLE và MISSING so lần lượt: ít thứ thiếu hơn, daysLeft nhỏ nhất
 * trong đồ sẽ dùng, nhiều rescues hơn, ít lần thay hơn, thứ tự mon/2. EXCLUDED theo thứ tự mon/2.
 *
 * Mệnh đề trong Proof:
 *   gốc   nau_duoc(M) | con_thieu(M) | loai(M)
 *   du(N)        ← can(N,Lượng), con_tot(N,Có,Ngày), khong_tranh(N)
 *   thay(N,S)    ← LÝ DO, luat_thay(M,N,S), can(S,Lượng), con_tot(S,Có,Ngày), khong_tranh(S)
 *   thieu(N,X)   ← LÝ DO
 *   thieu(S,X)   ← tranh(N,Nhóm), luat_thay(M,N,S), da_hong(S,Ngày) | khong_du(S,Cần,Có)        khi N bị tránh
 *   chan(N)      ← tranh(N,Nhóm), khong_co_luat_thay(M,N)
 *   LÝ DO là một trong: tranh(N,Nhóm) | da_hong(N,Ngày) | khong_du(N,Cần,Có)
 */
