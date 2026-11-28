#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
image=HowieOs-2.0-amd64.iso
[[ -f SHA256SUMS ]] || { echo 'Place the release SHA256SUMS beside the ISO parts.'; exit 1; }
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
    mv "$image.partial" "$image"
fi
expected=$(awk -v file="$image" '$2==file {print $1}' SHA256SUMS)
[[ -n "$expected" ]] || { echo 'The image checksum is missing.'; exit 1; }
if command -v sha256sum >/dev/null; then actual=$(sha256sum "$image" | cut -d' ' -f1)
else actual=$(shasum -a 256 "$image" | cut -d' ' -f1); fi
[[ "$actual" == "$expected" ]] || { echo 'Checksum mismatch. Download the parts again.'; exit 1; }
echo "Verified $image. It is ready for your USB image writer."
