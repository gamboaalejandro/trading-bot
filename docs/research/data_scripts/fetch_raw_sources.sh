#!/usr/bin/env bash
# Fetch ONLY the raw files needed to regenerate the local datasets, pinned to exact commits.
#   crypto perps (USDT-M, 15m + funding): github.com/kbsingh1399/Backtesting_Data @ 735eb87f...
#   QQQ 1m SIP (Alpaca, RAW, pre/post):    github.com/ramires666/rtharb           @ 3c95880f...
# Uses blobless clones + non-cone sparse checkout, so only the listed blobs are downloaded.
# WARNING: never run `git ls-tree --long` (or anything that needs blob sizes) in these clones:
# in a blobless clone it lazily fetches every blob one by one (~2 GB for Backtesting_Data).
# Usage: fetch_raw_sources.sh [RAW_DIR] [SYMBOLS...]   (defaults: /home/user/harness/data/raw, BTC ETH SOL BNB XRP)
set -euo pipefail

RAW="${1:-/home/user/harness/data/raw}"
shift || true
SYMBOLS=("${@:-BTC ETH SOL BNB XRP}")
read -r -a SYMBOLS <<< "${SYMBOLS[*]}"

BT_URL=https://github.com/kbsingh1399/Backtesting_Data.git
BT_COMMIT=735eb87ffafb5c431162d7fec0d9bb3bf88d6d47
RT_URL=https://github.com/ramires666/rtharb.git
RT_COMMIT=3c95880f5b9977f84e042a4076b96669f2f8f895

sparse_fetch() {  # dir url commit path...
  local dir="$1" url="$2" commit="$3"; shift 3
  rm -rf "$dir"
  git -c gc.auto=0 clone -q --filter=blob:none --no-checkout "$url" "$dir"
  git -C "$dir" config gc.auto 0
  git -C "$dir" config maintenance.auto false
  git -C "$dir" sparse-checkout init --no-cone
  printf '%s\n' "$@" > "$dir/.git/info/sparse-checkout"
  git -C "$dir" -c gc.auto=0 checkout -q "$commit"
  test "$(git -C "$dir" rev-parse HEAD)" = "$commit"
}

mkdir -p "$RAW"
bt_paths=(/Binance_Data/verification_report.json)
for s in "${SYMBOLS[@]}"; do
  bt_paths+=("/Binance_Data/${s}USDT_15m_master_2020_2026.parquet" "/Binance_Data/${s}USDT_dataset_manifest.json")
done
sparse_fetch "$RAW/bt" "$BT_URL" "$BT_COMMIT" "${bt_paths[@]}"
sparse_fetch "$RAW/rt" "$RT_URL" "$RT_COMMIT" \
  /data_cache/QQQ_1m.parquet /data_cache/mega_cap_sip_manifest.json /data_cache/market_calendar.csv \
  /rtharb/data/download_mega_cap.py

# Record the git blob ids of the fetched files (content-addressed provenance).
for d in bt rt; do
  c=$([ "$d" = bt ] && echo "$BT_COMMIT" || echo "$RT_COMMIT")
  git -C "$RAW/$d" ls-tree -r "$c" -- Binance_Data data_cache 2>/dev/null \
    | grep -E 'master_2020_2026\.parquet|QQQ_1m\.parquet' > "$RAW/$d.blobs.txt" || true
done
du -sh "$RAW/bt" "$RAW/rt"
