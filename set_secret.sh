#!/bin/bash
# .env の値を GitHub の Secrets に登録する(トークンを画面に出さない)。使い方:bash set_secret.sh EAR_IG_USER_ID EAR_IG_ACCESS_TOKEN
cd "$(dirname "$0")"
for name in "$@"; do
  val=$(grep "^${name}=" .env | cut -d= -f2-)
  if [ -z "$val" ]; then echo "× .env に ${name} がありません"; continue; fi
  printf '%s' "$val" | gh secret set "$name" && echo "✓ ${name}"
done
