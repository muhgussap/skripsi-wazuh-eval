# CHECKPOINT_2026-12-03.md — Posisi akhir sesi (3 Des 2026, malam)

**Untuk:** melanjutkan besok tanpa mengulang.
**Larangan yang masih berlaku:** **tidak ART, tidak scan, tidak ronde.** `auditctl -s` wajib `enabled 1` sebelum ronde apa pun.

---

## 1. Status ledger (tidak diubah malam ini)

| Item | Status |
|---|---|
| K-01 (klaim pengukuran) | `CLOSED` |
| K-11a (perilaku terukur: restart journald ⇒ `audit_enabled=0`) | `CLOSED` |
| K-11b (penyebab/kronologi 26 Nov) | `OPEN` |
| K-02 (ulang Fase 3 + H0/H1) | `OPEN` — eksekusi ditunda |

## 2. Bukti baru malam ini

`bukti/K-01_k11b_2026-12-03.txt` (SHA-256 `49fe56ed157b1725594d53b752f0838d033529a006ec6d6e6a6c94f731142c68`, cocok dengan sidecar dan dengan hash Host).

| Serial | Epoch | Waktu (UTC+8) | Tipe |
|---|---|---|---|
| 20223 | 1795643913.124 | 05:58:33.124 | `CONFIG_CHANGE … audit_enabled=0 old=1` |
| 20224 | 1795643914.360 | **05:58:34.360** | `AVC` AppArmor snap-confine |
| 20225 | 1795645080.481 | 06:18:00.481 | `AVC` AppArmor snap-confine |
| 20226 | 1795657804.496 | 09:50:04.496 | `AVC` AppArmor snap-confine |
| 20227 | 1795681231.802 | 16:20:31.802 | `AVC` AppArmor snap-confine |

## 3. Apa yang berubah dalam tafsir (belum diterapkan ke dokumen)

> **Pembaruan 9 Des 2026:** koreksi tafsir di bawah **sudah diterapkan** ke `PRAREGISTRASI_K01.md` §11.4/§11.5, `CATATAN_EKSEKUSI_K01.md` §7.2, dan `LEDGER.md` (K-11b + entri riwayat). Status **tidak** dinaikkan. Lihat `catatan/review_2026-12-09_k11b.md`.

1. **F-3 dijawab:** `20224–20227` **semuanya** `type=AVC`; **tidak ada** `CONFIG_CHANGE` di antaranya. Dugaan (a) di `PRAREGISTRASI_K01.md` §11.5 butir 3 ("salah satu record itu adalah `CONFIG_CHANGE` yang menyalakan audit") **terbantah — jangan dipakai**.
2. **"Audit mati total" salah.** AVC tetap tercatat **1,2 detik** setelah `enabled=0` (20224 pada 05:58:34.360). Yang terhenti adalah **EXECVE/syscall**, bukan AVC AppArmor. Kalimat "tidak ada log yang dihasilkan" harus diganti "tidak ada record yang tercatat".
3. **Jendela 05:58:33–16:20:31 berisi 3 record AVC** (05:58:34, 06:18:00, 09:50:04) — konsisten dengan aritmetika serial (F-1: `20227 − 20223 − 1 = 3`). Jadi tidak ada "kekosongan total" di jendela itu.
4. **K-01 tetap sah:** nol record pada `1795681232–1795707239` (16:20:32–23:33:59) tetap benar sebagai **hasil ukur**.

## 4. Pertanyaan K-11b yang masih terbuka

1. Mengapa AVC AppArmor lolos saat `audit_enabled=0`, sedangkan EXECVE tidak?
2. Mengapa tidak ada record `audit_enabled=1 old=0` pada 23:34 (transisi pemulihan tidak terekam)?
3. Apa peran journald: bertepatan, atau memegang socket audit?

## 5. Urutan besok

1. **Reviewer** menilai `bukti/K-01_k11b_2026-12-03.txt`; **jangan** ubah status sebelum ada catatan review.
2. Terapkan koreksi tafsir ke `PRAREGISTRASI_K01.md` §11.4/§11.5 dan `CATATAN_EKSEKUSI_K01.md` §7.
3. Putuskan mitigasi journald (belum diputuskan): harus identik untuk semua ronde.
4. **Manifest ART Fase 3 belum ada** — penghalang Opsi A.

## 6. Commit sesi ini

`5d0833a` → `8ad1ae3` → `31e8f08` → `0682ebb` → `dd9e999` → `55171c7` → (commit bukti K-11b + berkas ini).
