#!/usr/bin/env bash
# Tạo repo cho một trang mới: khung mẫu, brief, prompt, thiết kế, Pages, CI lần đầu.
#   bash web-ci/tools/new_repo.sh <id trong catalog> <tên repo>
# Repo nằm cạnh web-ci. Có sẵn trên máy thì giữ nguyên, có sẵn trên GitHub thì clone về.
set -euo pipefail
export GH_PAGER=cat GIT_PAGER=cat
OWNER=tamjnhhien
[ $# -eq 2 ] || { echo "Cách dùng: new_repo.sh <id> <tên-repo>"; exit 2; }
id=$1 repo=$2
[[ $repo =~ ^[a-z0-9-]+$ ]] || { echo "Tên repo chỉ gồm chữ thường, số, gạch nối"; exit 2; }
cd "$(dirname "$0")/../.."
[ "$(gh api user --jq .login)" = "$OWNER" ] || { echo "gh đang không đăng nhập bằng $OWNER, dừng."; exit 1; }
me() { git -C "$repo" config user.name "$OWNER"; git -C "$repo" config user.email "$(gh api user --jq '"\(.id)+\(.login)@users.noreply.github.com"')"; }

if [ -d "$repo/.git" ]; then echo "$repo đã có trên máy, giữ nguyên."; me; exit 0; fi
if out=$(gh api "repos/$OWNER/$repo" 2>&1); then
  gh repo clone "$OWNER/$repo" "$repo"; me; echo "Đã clone $repo."; exit 0
fi
[[ $out == *"404"* ]] || { echo "Không hỏi được GitHub: $out"; exit 1; }

python3 web-ci/tools/identity.py new "$id" "$repo"
git -C "$repo" init -q -b main; me
git -C "$repo" add . && git -C "$repo" commit -qm "Khởi tạo $repo"
gh repo create "$OWNER/$repo" --public
git -C "$repo" remote add origin "https://github.com/$OWNER/$repo.git"
git -C "$repo" push -q -u origin main
gh api -X POST "repos/$OWNER/$repo/pages" -f build_type=workflow >/dev/null
# Dùng gh api thay cho các cờ mới của gh, để bản gh cũ cũng chạy được.
last() { gh api "repos/$OWNER/$repo/actions/runs?event=workflow_dispatch&per_page=1" --jq '.workflow_runs[0].id // empty'; }
gh workflow run site.yml -R "$OWNER/$repo"   # lần push đầu có thể đỏ ở deploy vì lúc đó Pages chưa bật
run=""
for _ in $(seq 12); do sleep 5; run=$(last); [ -n "$run" ] && break; done
[ -n "$run" ] || { echo "Chưa thấy CI chạy, xem https://github.com/$OWNER/$repo/actions"; exit 1; }
gh run watch "$run" -R "$OWNER/$repo" --exit-status
echo "Xong: https://github.com/$OWNER/$repo và https://$OWNER.github.io/$repo/"
