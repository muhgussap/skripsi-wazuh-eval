# CATATAN_PEMBIMBING_2026-12-03_canon_patch.md — Rincian patch `PROJECT_CANON.md`

**Oleh:** Pembimbing (catatan kerja, bukan penilaian Reviewer).
**Dasar:** persetujuan Peneliti 3 Des 2026 atas patch minimal §4.2 dan §4.3, dengan dua syarat: H-G diberi label pasca-data dan tidak ditulis sebagai sebab; butir 3 §4.3 memakai redaksi Reviewer.
**Commit:** `dd9e999` (1 berkas, +2/−2 baris).
**Lokasi:** diminta di `catatan/`, tetapi folder itu menolak tulis (permission denied, sesuai AGENTS.md §9). Karena itu berkas ini di root.

---

## 1. Yang berubah

### §4.2 butir 2 — H-G ditambahkan

Sebelum: daftar hipotesis berakhir di `*clock step*`, status `K-11`.
Sesudah: daftar memuat **H-G restart `systemd-journald`**; status diubah ke **K-11b** (mengikuti pemecahan K-11a/K-11b di `LEDGER.md`), dengan tambahan:

> **H-G — pasca-data 3 Des:** `CONFIG_CHANGE op=set audit_enabled=0 old=1` pada 05:58:33 **bertepatan dengan** restart journald; yang terukur hanyalah perilaku itu (**K-11a**), **bukan** sebab yang terbukti.

Alasan redaksi: "bertepatan dengan" + "perilaku terukur" mencegah H-G dibaca sebagai kausalitas, sesuai larangan §4.2 butir 5 dan `PRAREGISTRASI_K01.md` §11.5.

### §4.3 butir 3 — klaim "tidak terdampak" dibuang

Sebelum: "Baris T1110.001, BENIGN, dan T1046 **tidak terdampak** (T1046 bergantung pada iptables/kernel; masih perlu K-04)."
Sesudah:

> Tidak ada alert mana pun yang berasal dari decoder `auditd` selain `rule 80730` (level 3, kejadian 16:20:31.802, **diabaikan** — di bawah ambang 5). Klaim **"tidak terdampak" tidak dipakai** untuk T1110.001, BENIGN, maupun **T1046** (T1046: **K-04 `OPEN`**; jalur input `IPT-SCAN-IN` belum dipastikan).

Alasan: `catatan/review_2026-12-03_k01_k11.md` F-8 (alert BENIGN/T1110 ber-`location` journald, bukan `auth.log`) dan F-9 (T1046 belum teruji).

---

## 2. Bukti yang mendasari (dihitung ulang, bukan dikutip)

| Klaim | Cara | Hasil |
|---|---|---|
| Hanya 1 alert decoder `auditd` | regex `"decoder":{"name":"auditd"}` pada `data/alerts.json` | 1 (`rule 80730`) |
| Kejadian 80730 = 16:20:31.802 | `full_log` memuat `msg=audit(1795681231.802:20227)`; `timestamp` manager `05:25:27.574` | selisih 10 j 55 m 04 dtk = jam manager belum sinkron |
| Tidak ada alert `auth.log`/`kern.log` | hitung `"location":"/var/log/auth.log"` dan `"/var/log/kern.log"` | 0 dan 0 |
| Alert ber-`location` journald | hitung `"location":"journald"` | 256 |

---

## 3. Ketidakpastian yang masih berlaku (jangan dirapikan dengan cerita)

1. **Tidak ada record `audit_enabled=1 old=0`** pada 23:34; transisi pemulihan tidak terekam.
2. **Tipe `serial 20224–20226` belum pernah dicetak**; hanya `20227` yang diketahui `type=AVC`. Selama belum diperiksa, kesinambungan `enabled 0` dari 05:58:33 **tidak terbukti** (K-11b).
3. **Screenshot 23:34** hanya membuktikan status flag berubah 0→1; perintah penyebabnya tidak dapat dipastikan.
4. **Uji 3 Des bukan replikasi bersih ganda**: n bersih = 1 (19:23); dua kejadian lain saat *freeze*; prediksi *self-attested*.
5. **Dua angka jendela run**: `markers.txt` 17:20:39 vs skrip 17:20:42 (hardcode, +3 dtk). Canon §4.1 masih memakai 17:20:42; tidak diubah karena di luar dua syarat patch.

---

## 4. Yang tidak berubah dan tetap berlaku

- Status ledger: K-01 `CLOSED` (pengukuran), K-11a `CLOSED`, K-11b `OPEN`, K-02 `OPEN` (eksekusi ditunda). **Tidak ada status yang dinaikkan** oleh patch ini.
- Larangan: **tidak ART, tidak scan, tidak ronde** sampai K-02 dan mitigasi journald diputuskan; `auditctl -s` wajib `enabled 1` sebelum ronde apa pun.
- Canon §4.1 (angka pengukuran), §4.2 butir 1/3/4/5, §4.4 (K-02 A+B) tidak disentuh.

---

## 5. Pertanyaan penguji yang perlu siap (untuk Bab IV, bukan untuk sekarang)

1. *"Kenapa 16:20:31 bukan 05:58:33?"* → 16:20:31 adalah record terakhir yang terlihat, bukan transisi; transisi ada di `serial 20223`, 05:58:33, ditemukan lewat `grep CONFIG_CHANGE`, bukan lewat hitung per jendela.
2. *"Kalau audit mati, kenapa ada 4 record di 16:20:31?"* → belum dijawab; tipe `20224–20226` belum diperiksa. Jawaban jujur: K-11b `OPEN`.
3. *"Apa hubungan journald dan audit?"* → hanya **bertepatan**; perilaku terukur (restart journald ⇒ flag 0) sudah `CLOSED` sebagai K-11a, sebabnya tidak.
