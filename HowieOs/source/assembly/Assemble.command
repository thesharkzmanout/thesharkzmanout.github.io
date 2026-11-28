#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
image=HowieOs-2.0-amd64.iso
[[ -f SHA256SUMS ]] || { echo 'Place the release SHA256SUMS beside the ISO parts.'; exit 1; }
target="$image"
if [[ ! -f "$image" ]]; then
    parts=()
    while IFS= read -r line; do
        file=${line#*  }
        if [[ "$file" == "$image.part"* ]]; then
            [[ -f "$file" ]] || { echo "Missing $file"; exit 1; }
            parts+=("$file")
        fi
    done < SHA256SUMS
    (( ${#parts[@]} > 0 )) || { echo 'No parts listed in SHA256SUMS.'; exit 1; }
    cat "${parts[@]}" > "$image.partial"
    target="$image.partial"
fi
expected=$(awk -v file="$image" '$2==file {print $1}' SHA256SUMS)
[[ -n "$expected" ]] || { echo 'The image checksum is missing.'; exit 1; }
if command -v sha256sum >/dev/null; then actual=$(sha256sum "$target" | cut -d' ' -f1)
else actual=$(shasum -a 256 "$target" | cut -d' ' -f1); fi
[[ "$actual" == "$expected" ]] || { echo 'Checksum mismatch. Download the parts again.'; exit 1; }
if [[ "$target" != "$image" ]]; then mv "$target" "$image"; fi
echo "Verified $image. It is ready for your USB image writer."
