#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
assets_dir="$(cd "$script_dir/../assets/icons/cisco" && pwd)"
tmp_dir="$(mktemp -d)"
trap 'rm -rf "$tmp_dir"' EXIT

zip_url="https://www.cisco.com/c/dam/en_us/about/ac50/ac47/3015_eps.zip"

curl -fsSL "$zip_url" -o "$tmp_dir/3015_eps.zip"
unzip -q "$tmp_dir/3015_eps.zip" -d "$tmp_dir/eps"

find_eps() {
  find "$tmp_dir/eps" -type f -name "$1" -print -quit
}

convert_role() {
  local role="$1"
  local eps_name="$2"
  local eps
  eps="$(find_eps "$eps_name")"
  if [[ -z "$eps" ]]; then
    echo "missing EPS asset: $eps_name" >&2
    exit 1
  fi

  gs -q -dSAFER -dBATCH -dNOPAUSE -dEPSCrop \
    -sDEVICE=pdfwrite \
    -sOutputFile="$tmp_dir/$role.pdf" \
    "$eps"
  pdftocairo -svg "$tmp_dir/$role.pdf" "$assets_dir/$role.svg"

  if [[ ! -s "$assets_dir/$role.svg" ]]; then
    echo "conversion produced an empty SVG: $role" >&2
    exit 1
  fi
  echo "converted $eps_name -> assets/icons/cisco/$role.svg"
}

convert_role "router"   "router.eps"
convert_role "l3-switch" "layer 3 switch.eps"
convert_role "l2-switch" "layer 2 remote switch.eps"
convert_role "server"   "software based server.eps"
convert_role "wlc"      "wireless.eps"
convert_role "pc"       "pc.eps"
convert_role "laptop"   "laptop.eps"
convert_role "cloud"    "cloud.eps"
