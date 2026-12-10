# CATATAN_PEMBIMBING_2026-12-09_bukti.md — Bukti 9 Des 2026 & deviasi lingkungan

**Sifat:** pengamatan **pasca-data**, **bukan** pra-registrasi. Ditulis 11 Des 2026 dari laporan Peneliti.
**Status berkas:** bukti 9 Des **belum ada di Host** saat catatan ini ditulis. Hash di bawah adalah **laporan Peneliti dari sidecar di VM**, belum diverifikasi ulang di Host.

---

## 1. Lima fakta

| # | Fakta | Catatan |
|---|---|---|
| 1 | 9 Des 05:26–05:48 `apt upgrade -y` (percobaan pertama gagal, diulang); kernel **5.15.0-204 → 208**; upgrade kedua selesai **05:48:43** | Perubahan paket/kernel = deviasi lingkungan |
| 2 | 05:48:49–50 restart massal layanan; `systemd-journald` menerima **SIGTERM dari PID 1**; `CONFIG_CHANGE audit_enabled=0 old=1` **serial 25384**, epoch `1796766530` = **9 Des 05:48:50** | **Tanpa** soft lockup/watchdog pada rentang ini |
| 3 | Pemicu ke-3 audit mati lewat restart journald: 26 Nov (watchdog saat beku), 3 Des (restart manual), 9 Des (restart layanan pasca-upgrade) | Hanya **"bertepatan dengan"** — bukan sebab. **K-11b tetap `OPEN`** |
| 4 | Deviasi lingkungan: kernel **208** vs baseline **203**; `wazuh-agent` **4.14.11** vs Canon `v4.14.10-rc2` | Dicatat sebagai deviasi; **tidak** menaikkan status |
| 5 | Log audit ter-rotasi cepat (9 Des 05:29–05:48); record 3 Des (`auditctl -e 1` manual) **terdorong keluar** | **U-1 tidak dapat dijawab** dari log ini — batalkan, jangan diulang dengan asumsi |

## 2. Tambahan 11 Des

VM **dimatikan normal** setelah sesi 9 Des dan dinyalakan **11 Des 05:48:50**. Cek awal sesi 05:53: `auditctl` **`enabled 1`**, jam sinkron, tanpa watchdog/lockup. Dicatat sebagai fakta; bukan bukti tentang 26 Nov.

- 11 Des ~06:05–06:08: percobaan password SSH gagal berulang dari Host (salah ketik); tidak ada perubahan state; kemungkinan menghasilkan `Failed password` di log target.

## 3. Berkas bukti (di VM, hash dari sidecar)

| Berkas | Hash (awal…akhir) |
|---|---|
| `K-01_u1*` | laporan Peneliti, belum dibaca |
| `K-01_jurnal_9des_0548c` | `a1c5d7f8…e812` |
| `K-01_pemicu_9des` | `6edfd4ed…3439` |
| `K-01_lingkungan` | `d69bf297…0e49` |
| `K-01_hash_backup_2026-12-09` | — |

**Sudah diverifikasi di Host (commit `4622148`):** enam `.txt` cocok dengan sidecar-nya (`jurnal_9des_0548`, `_0548b`, `_0548c`, `lingkungan`, `pemicu_9des`, `u1`). `K-01_hash_backup_2026-12-09` hanya berisi hash Host — tanpa pembanding VM, jadi bobotnya lebih rendah.

## 4. Apa yang berubah dalam tafsir

1. **K-11a menguat, bukan berubah:** restart journald ⇒ `audit_enabled=0` kini teramati pada tiga latar berbeda (watchdog, manual, restart layanan pasca-upgrade), dan **tanpa** freeze pada 9 Des. Sebab tetap tidak diketahui.
2. **Hipotesis "penyebabnya beku/freeze" melemah:** 9 Des tidak ada soft lockup, tetap `enabled=0`. Jangan tulis freeze sebagai sebab.
3. **K-01 tidak terpengaruh:** pengukurannya 26 Nov. Yang berubah hanya lingkungan sekarang (kernel/agent), dan itu **deviasi**, bukan angka baru.
4. **U-1 ditutup sebagai tidak dapat dijawab** (log 3 Des sudah terotasi). Jangan menyimpulkan "perilaku kernel" dari ketiadaan data.

## 5. Larangan baru (sudah masuk `PROJECT_CANON.md` §7 butir 8)

Selama ronde: **tidak** `apt`/`snap` upgrade, **tidak** restart/reload `systemd-journald` atau `auditd`, **tidak** reboot/shutdown/pause. Bila terpaksa terjadi: ronde **dibatalkan** dan dicatat sebagai deviasi. **Belum** ditegakkan di pre-flight `skrip/ronde_v3.sh` — harus ditambahkan sebelum ronde pertama.

## 6. Yang tidak boleh ditulis di Bab IV

- "journald menyebabkan audit mati" → hanya bertepatan; sebab `OPEN`.
- "audit mati total" → AVC tetap tercatat saat `enabled=0` (lihat `K-01_k11b`).
- "U-1 membuktikan perilaku kernel" → log sudah hilang.
- Angka baru untuk baseline → tidak ada; 26 Nov tetap `as-observed`.
