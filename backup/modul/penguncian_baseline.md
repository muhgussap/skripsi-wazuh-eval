# Pernyataan Penguncian Baseline & Roadmap Fase Tuning

Tanggal: 26 November 2026 | Status: **BASELINE DIKUNCI (LOCKED)**

## 1. Angka yang dikunci

| Metrik | Nilai |
|---|---|
| TP / FN / FP / TN | 10 / 20 / 10 / 0 (40 unit iterasi) |
| Detection Rate / Recall | 33,33% |
| False Positive Rate | 100,00% |
| Precision | 50,00% |
| F1-Score | 40,00% |
| Alert tak teratribusi | 0 |
| Rentang evaluasi | 2026-11-26 16:53:14 s.d. 17:56:30 WITA |

## 2. Rantai bukti akar FN (4 tautan, lengkap)

1. **Event terjadi di target** — 983 `type=EXECVE` (audit.log) dan 233 `IPT-SCAN-IN`
   (kern.log) tercatat selama run resmi.
2. **Jalur target→manager hidup pada jam run** — agent ID 001 Active, dan 63 alert
   level <5 yang berasal dari target (5501/5502/5402/5715) masuk ke manager dalam
   rentang evaluasi; log lain dari target terkirim normal.
3. **Decoder manager mengenali kedua jenis event** — `wazuh-logtest`: log kernel
   iptables didecode decoder `kernel` (field lengkap), log auditd didecode decoder
   `auditd` (field `audit.type=EXECVE`, `audit.execve.a0..a2`).
4. **Ruleset default tidak menilai kedua event** — kernel iptables berhenti di rule
   4100 (level 0), auditd berhenti di rule 80700 (level 0). Rule level 0 tidak
   menghasilkan alert sama sekali → FN T1046/T1059 = **celah deteksi ruleset**
   (ruleset memilih tidak menaikkan event ini), bukan celah koleksi.

## 3. Koreksi redaksi untuk Bab IV (WAJIB)

1. Ganti frasa *"mengevaluasi keduanya pada level 0 (di bawah ambang alerting ≥5)"*
   → *"**tidak menghasilkan alert sama sekali** — kedua jenis event hanya menembus
   rule pengelompok (grouping) level 0 (4100 dan 80700), yang secara desain tidak
   pernah memicu alert"*.
2. Hapus/koreksi klaim "120 event IPT-SCAN-IN terverifikasi masuk ke sistem":
   120 event tersebut berasal dari **sesi gladi bersih 24 November** (di luar
   `--since` run resmi), terdeteksi saat Cek A pra-eksekusi. Ganti dengan rantai
   bukti 4 tautan di atas.
3. Tambahkan satu kalimat di subbab Limitasi: *"Manajer berjalan dengan konfigurasi
   bawaan `<logall_json>` nonaktif, sehingga tidak ada arsip manager-side dari run
   resmi; rantai bukti koleksi ditutup secara tidak langsung melalui uji decoder
   (wazuh-logtest), status agent Active, dan bukti aliran log target lain yang
   tercatat pada rentang run resmi."*

## 4. Checklist penguncian artefak

```bash
# di wazuh-manager:
cd ~/hasil_resmi
sha256sum alerts.json markers.txt hasil_default_resmi/* > SHA256SUMS.txt
tar czf baseline_locked_2026-11-26.tar.gz alerts.json markers.txt SHA256SUMS.txt hasil_default_resmi/
# salin keluar VM (host / cloud drive) — jangan hanya di dalam VM

# di target-server-01:
cd ~/hasil_eksperimen
sha256sum */eksekusi.log */iter*.out > SHA256SUMS_target.txt
tar czf eksekusi_baseline_locked_2026-11-26.tar.gz .
```

Setelah ini: **jangan mengubah apa pun** pada `local_rules.xml.disabled`, `ossec.conf`,
dan skrip skenario hingga run tuning pertama selesai — perubahan konfigurasi apa pun
antara baseline dan tuning harus dicatat di jurnal.

## 5. Roadmap fase tuning (prediksi kuantitatif dari data audit CSV resmi)

### E0 — Reaktivasi deteksi (prioritas 1)
- Aktifkan `local_rules.xml` (rule 100210/100211 T1046, teruji logtest) + buat rule
  T1059: parent `<if_sid>80700</if_sid>` match `audit.type` EXECVE (level rendah),
  child frequency (level ≥5, MITRE T1059.004) — pola chaining sama dengan 100210/100211.
- Validasi semua rule via `wazuh-logtest` SEBELUM run.
- Prediksi: DR 33,33% → **100%**; FPR tetap 100% (FP tidak tersentuh).

### E1 — Koreksi rule akumulasi 40112 (prioritas 2)
- Fakta data: timeframe 240 dtk > jeda antar-iterasi benign (±40 dtk), sehingga
  kegagalan iterasi lama "dipinjam" iterasi baru → 40112 (lvl 12) menyala di 7/10
  jendela benign; 5551 (lvl 10) di 2 jendela.
- Tindakan: override 40112 via local_rules (`overwrite="yes"`), turunkan timeframe,
  dan/atau naikkan ambang frequency; pertimbangkan hal sama untuk 5551.
- Prediksi penting: **E1 saja TIDAK menurunkan FPR** (tetap 100%) — setiap jendela
  benign tetap berisi alert 5760/5503 level 5. E1 hanya mengurangi kebisingan
  (47 → 40 alert) dan menghilangkan FP level 12 yang paling merugikan (prioritas
  triase analis di dunia nyata).

### E2 — Penenangan rule per-event + rule korelasi kompensasi (prioritas 3, paling berdampak)
- Fakta data (hitung ulang per jendela):
  - Menurunkan 5760 & 5503 ke level 4 **tanpa kompensasi**: FP benign turun ke
    7/10 (FPR 70%) tapi **DR T1110 anjlok ke 40%** — 6/10 jendela serangan hanya
    berisi alert single-event (masing-masing ±9 alert 5760/5503).
  - Oleh karena itu E2 WAJIB berpasangan dengan rule korelasi kompensasi T1110:
    `<if_sid>5760</if_sid>`, frequency ±8 / timeframe 60 dtk (≈9 alert per jendela
    serangan terukur), level 10, MITRE T1110.001 — memastikan tiap jendela serangan
    tetap punya alert ≥5 ber-MITRE.
- Prediksi setelah E2 lengkap (E1+E2): DR tetap 100%; FPR 100% → 0–20%
  (tersisa jendela yang kena 5551 jika 5551 tidak ikut dibereskan).

### Jadwal run tuning
- **R1** (setelah E0): 4 fase, protokol identik (flush state, marker, sleep 3,
  --strict-mitre) → verifikasi DR 100%.
- **R2** (setelah E1+E2): 4 fase lagi → verifikasi FPR turun tanpa mengorbankan DR.
- Tabel pembanding baseline vs R1 vs R2 per metrik = inti hasil Bab IV.

## 6. Pertanyaan penguji yang harus disiapkan

1. *"Menurunkan level 5760/5503 — bukankah itu men-blindspot deteksi?"* Jawaban:
   tidak, karena alert tunggal tetap ada (level 4, tetap terlihat di dashboard),
   hanya keluar dari ambang "insiden"; deteksi serangan berpindah ke rule korelasi
   yang secara semantik lebih tepat (pola, bukan event tunggal) — dengan bukti
   kuantitatif dari baseline Anda sendiri (6/10 jendela kehilangan TP bila tanpa
   kompensasi → itulah alasan rule kompensasi dibuat).
2. *"Kenapa tidak sekalian naikkan ambang evaluasi ke level ≥10 saja?"* Jawaban:
   itu mengubah alat ukur, bukan sistem; ambang ≥5 adalah definisi operasional
   "insiden" yang tetap sepanjang penelitian, dan tuning dilakukan di sisi ruleset.
3. *"Bagaimana Anda memastikan tuning tidak overfit terhadap beban benign Anda?"*
   Jawaban: parameter korelasi dihitung dari pola beban yang didokumentasikan
   (2 gagal/iterasi, ±40 dtk antar-iterasi; ±9 alert per jendela serangan), dan
   desain near-miss benign tetap dipertahankan di run tuning — bukan dihapus agar
   FP hilang.
