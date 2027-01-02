# Bản thử của Claude: trọn đường ống, DuckDB lo dữ liệu, Julia lo mô hình.  julia --project=. thu-nghiem.jl shots.csv out/
using DuckDB, DataFrames, JSON3, LinearAlgebra, Statistics
nguon, ra = ARGS
db = DBInterface.connect(DuckDB.DB, ":memory:")
hoi(sql) = DataFrame(DBInterface.execute(db, sql))
DBInterface.execute(db, """
  CREATE TABLE shots AS SELECT *, comp IN ('World_Cup','European_Championship') AS cup,
    (100 - x) * 1.05 AS dx, (y - 50) * 0.68 AS dy FROM read_csv('$nguon')""")
DBInterface.execute(db, """     -- mỗi lần execute chỉ được một câu lệnh
  CREATE VIEW feat AS SELECT cup, sqrt(dx*dx + dy*dy) AS d, atan2(7.32*dx, dx*dx + dy*dy - 7.32*7.32/4) AS a,
    head, counter, on_target, goal FROM shots WHERE kind = 'OPEN'""")

logistic(z) = 1 / (1 + exp(-z))
"Hồi quy logistic bằng Newton (IRLS). Dừng khi bước đi nhỏ hơn 1e-12."
function fit(X, t)
    b = zeros(size(X, 2))
    for _ in 1:60
        p = logistic.(X * b)
        bước = (X' * (X .* (p .* (1 .- p)))) \ (X' * (t .- p))
        b += bước
        maximum(abs, bước) < 1e-12 && return b
    end
    error("không hội tụ")
end
function auc(p, t)                                   # hạng trung bình khi trùng nhau
    thứ = sortperm(p); hạng = zeros(length(p)); i = 1
    while i <= length(p)
        j = i; while j < length(p) && p[thứ[j+1]] == p[thứ[i]]; j += 1; end
        hạng[thứ[i:j]] .= (i + j) / 2; i = j + 1
    end
    k = sum(t); (sum(hạng[t .== 1]) - k * (k + 1) / 2) / (k * (length(t) - k))
end
logloss(p, t) = -mean(@. t * log(p) + (1 - t) * log(1 - p))

f = hoi("SELECT * FROM feat"); học = .!f.cup; t = Float64.(f.goal)
ma(cột...) = hcat(ones(nrow(f)), (Float64.(f[!, c]) for c in cột)...)
X = ma(:d, :a, :head, :counter); b = fit(X[học, :], t[học]); p = logistic.(X[.!học, :] * b); g = t[.!học]
Z = ma(:d, :a, :head, :counter, :on_target); q = logistic.(Z[.!học, :] * fit(Z[học, :], t[học]))
mép = [0, .02, .04, .07, .1, .15, .25, .4, 1]
đếm(w) = only(eachrow(hoi("SELECT count(DISTINCT match_id)::INT AS matches, count(*)::INT AS shots, sum(goal)::INT AS goals FROM shots WHERE $w")))
h, c, e = đếm("kind='OPEN' AND NOT cup"), đếm("kind='OPEN' AND cup"), đếm("kind='PENALTY' AND NOT cup")
model = (coef = (; zip((:intercept, :distance, :angle, :head, :counter), b)...), penalty = (shots = e.shots, goals = e.goals), train = NamedTuple(h),
    test = (; NamedTuple(c)..., expected = sum(p), auc = auc(p, g), logLoss = logloss(p, g), brier = mean(abs2, p .- g), baseLogLoss = logloss(fill(mean(t[học]), length(g)), g),
        bins = [(lo = l, hi = u, shots = sum(m), goals = Int(sum(g[m])), mean = mean(p[m])) for (l, u) in zip(mép, mép[2:end]) for m in [(p .>= l) .& (p .< u)]]),
    leak = (auc = auc(q, g), logLoss = logloss(q, g)))
mkpath(ra); write(joinpath(ra, "model.json"), JSON3.write(model))
n = hoi("SELECT x, y, head, count(*)::INT AS shots, sum(goal)::INT AS goals FROM shots WHERE kind='OPEN' GROUP BY ALL ORDER BY x, y, head")
write(joinpath(ra, "near.json"), JSON3.write([collect(r) for r in eachrow(n)]))
