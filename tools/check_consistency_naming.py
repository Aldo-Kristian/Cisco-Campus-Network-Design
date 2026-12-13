#!/usr/bin/env python3
"""Verifikasi nama baru 3TIMA. Tidak mengubah file.

Dipakai pada Tahap 1 refactor/naming. Cakupan: dokumen aktif di 00-07,
docs/daftar-nama.md, dan diagram teks. File historis docs/naming-audit.md,
_opencode/, _arsip/, dev-test/, peta historis session-decisions-20261212.md, dan
biner XLSX/PDF/PNG tidak diperiksa.
"""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]

OLD_NAMES = [
    # kampus
    "Kampus A", "Kampus B", "KampusB",
    # perangkat lama
    "CORE-SW1", "CORE-SW2", "EDGE-R1", "ISP-R1",
    "ACC-F1", "ACC-F2", "ACC-F3", "ACC-F4", "ACC-LIB", "ACC-ASRAMA", "ACC-SHARED",
    "CORE-SW1-B", "CORE-SW2-B", "EDGE-R1-B", "ISP-R1-B",
    "ACC-F1-B", "ACC-F2-B", "ACC-F3-B", "ACC-F4-B", "ACC-SHARED-B",
    "ACC-ASRAMA-B", "ACC-LAUT-B",
    "DHCP-DNS-SRV", "DHCP-DNS-SRV-B", "WEB-SRV", "WEB-SRV-B", "DMZ-SRV", "INET-SRV",
    "OPS-SRV", "OPS-SRV-B",
    "PC-MGMT", "PC-MGMT-B", "PC-ADMIN", "PC-ADMIN-B", "PC-LIB", "PC-LIB-B",
    "PC-F1", "PC-F2", "PC-F3", "PC-F4",
    "PC-F1-B", "PC-F2-B", "PC-F3-B", "PC-F4-B",
    "AP-F1", "AP-F2", "AP-F3", "AP-F4", "AP-F1-B", "AP-F2-B", "AP-F3-B", "AP-F4-B",
    "AP-LIB", "AP-SHARED", "AP-SHARED-B", "AP-ASRAMA", "AP-ASRAMA-B1", "AP-ASRAMA-B2",
    "AP-LAUT-B",
    "LAP-CORP", "LAP-CORP-B", "LAP-GUEST", "LAP-GUEST-B", "LAP-ASRAMA", "LAP-ASRAMA-B",
    "LAP-MHS", "LAP-MHS-B",
    # VLAN lama
    "WIFI_MHS_F1", "WIFI_MHS_F2", "WIFI_MHS_F3", "WIFI_MHS_F4", "WIFI_PUSTAKA",
    "ASRAMA_INTL", "ASRAMA_PUTRA", "ASRAMA_PUTRI", "STASIUN_LAUT",
    "CORE_TRANSIT", "LAB_INDUSTRI", "CYBER_LAB", "WLAN_CORP", "AP_MGMT",
    "SERVER_FARM", "PARKING", "NATIVE",
    # ACL lama
    "ACL_FACULTY_IN", "ACL_ADMIN_IN", "ACL_LIBRARY_IN", "ACL_GUEST_IN", "ACL_CORP_IN",
    "ACL_MGMT_IN", "ACL_VTY_MGMT", "V6_CLIENT_IN", "ACL_AP_IN", "ACL_WIFI_MHS_IN",
    "ACL_ASRAMA_IN", "ACL_DMZ_IN", "ACL_LAB_INDUSTRI_IN", "ACL_CYBER_IN", "ACL_LAUT_IN",
    # pool lama
    "AP_POOL", "MGMT_AP",
    # SSID historis (nama kota)
    "Batam-Mahasiswa", "Tanjungpinang-Mahasiswa",
    "Batam-Staf", "Tanjungpinang-Staf",
    "Batam-Tamu", "Tanjungpinang-Tamu",
    "Batam-Asrama", "Tanjungpinang-Asrama",
    "3TIMA-Corporate", "3TIMA-Guest",
    # nama file lama
    "campus-network-device-playbook.md", "campus-network-device-playbook-KampusB.md",
    "campus-cli-per-device.md", "campus-cli-per-device-KampusB.md",
    "A-physical.pkt",
]

REQUIRED_NEW = [
    "Batam-Core-1", "Batam-Core-2", "Batam-Edge", "Batam-ISP",
    "Batam-Access-FTIM", "Batam-Access-FTDS", "Batam-Access-FMPL", "Batam-Access-FBPI",
    "Batam-Access-Perpustakaan", "Batam-Access-Asrama", "Batam-Access-Rektorat-IT",
    "Batam-WLC",
    "Tanjungpinang-Core-1", "Tanjungpinang-Core-2", "Tanjungpinang-Edge",
    "Tanjungpinang-ISP", "Tanjungpinang-Access-FKP", "Tanjungpinang-Access-FPP",
    "Tanjungpinang-Access-FAPP", "Tanjungpinang-Access-FKBM",
    "Tanjungpinang-Access-Asrama", "Tanjungpinang-Access-Stasiun-Laut",
    "Tanjungpinang-Access-Rektorat-IT", "Tanjungpinang-WLC",
    "KABEL-FTIM", "KABEL-FKP", "WIFI-MAHASISWA-FTIM", "WIFI-MAHASISWA-FKP",
    "ACL-FAKULTAS-MASUK", "ACL-AKSES-REMOTE-ADMIN", "ACL-IPV6-KLIEN-MASUK",
    "AP-UTAMA-VLAN95",
    "mhs-f1", "pustaka", "AG-F1",
    "Kampus-Mahasiswa-F1", "Kampus-Mahasiswa-Pustaka",
    "Kampus-Staf", "Kampus-Tamu", "Kampus-Asrama",
    "Kampus-Asrama-Putra", "Kampus-Asrama-Putri",
    "3TIMA-BTM-FTIM", "3TIMA-TJP-FKP", "WIFI-FLAT-VLAN99",
    "AG-BTM-FTIM", "AG-TJP-FKP",
]

TEXT_SUFFIXES = {".md", ".txt", ".tex", ".json", ".svg", ".d2"}
SKIP_DIRS = {"_opencode", "_opencode-build", "_arsip", "_backup", "dev-test", "tools",
             "node_modules", ".git", ".venv", "08-Packet-Tracer"}


def active_files():
    for p in ROOT.rglob("*"):
        if not p.is_file() or p.suffix.lower() not in TEXT_SUFFIXES:
            continue
        if set(p.parts) & SKIP_DIRS:
            continue
        if p.name == "NOTES.txt":
            continue
        if p.as_posix() in ("docs/naming-audit.md", "docs/daftar-nama.md", "docs/cli-migration-naming.md", "docs/pt-rename-checklist.md", "docs/naming-audit-sesudah.md"):
            continue
        if p.name in {"naming-audit.md", "daftar-nama.md", "cli-migration-naming.md", "pt-rename-checklist.md", "naming-audit-sesudah.md", "session-decisions-20261212.md"}:
            continue
        yield p



def check_cli_objects():
    errors = []
    for name in ("cli-batam.md", "cli-tanjungpinang.md"):
        p = ROOT / "04-Implementation" / name
        if not p.exists():
            continue
        t = p.read_text(encoding="utf-8", errors="ignore")
        defs = set(re.findall(r"^(?:ip access-list (?:extended|standard)|ipv6 access-list) ([A-Za-z0-9-]+)$", t, re.M))
        defs |= set(re.findall(r"^ip dhcp pool ([A-Za-z0-9-]+)$", t, re.M))
        refs = set(re.findall(r"(?:ip access-group|access-class|ipv6 traffic-filter) ([A-Za-z0-9-]+)", t))
        for ref in sorted(refs - defs):
            errors.append(f"{name}: objek dirujuk tetapi tidak didefinisikan: {ref}")
    return errors

def main():
    errors = check_cli_objects()
    text = {}
    for p in active_files():
        text[p] = p.read_text(encoding="utf-8", errors="ignore")

    for p, t in text.items():
        for old in OLD_NAMES:
            pat = r"(?<![A-Za-z0-9_-])" + re.escape(old) + r"(?![A-Za-z0-9_-])"
            if re.search(pat, t):
                errors.append(f"{p.relative_to(ROOT)}: nama lama masih ada: {old}")

    joined = "\n".join(text.values())
    for new in REQUIRED_NEW:
        if new not in joined:
            errors.append(f"nama baru tidak ditemukan di dokumen aktif: {new}")

    # nama file yang dirujuk harus ada
    for ref in ["playbook-batam.md", "playbook-tanjungpinang.md",
                "cli-batam.md", "cli-tanjungpinang.md",
                "Aldo_Intelligence_Complete.pkt"]:
        if not list(ROOT.rglob(ref)):
            errors.append(f"file rujukan tidak ditemukan: {ref}")

    print(f"ERRORS: {len(errors)}")
    for e in errors:
        print(" -", e)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
