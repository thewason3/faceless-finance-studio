#!/usr/bin/env bash
set -euo pipefail
tmp=$(mktemp -d)
ffmpeg -v error -y -i "$1" -pix_fmt gbrpf32le -frames:v 1 "$tmp/in.pfm"
"${OIDN:-oidnDenoise}" --threads 4 --ldr "$tmp/in.pfm" --srgb -o "$tmp/out.pfm"
ffmpeg -v error -y -i "$tmp/out.pfm" -pix_fmt rgb24 -frames:v 1 "$2"
