# CATATAN_PEMBIMBING_2026-12-14_babIV_rencana_H1.md

**Tanggal keputusan:** 17 Desember 2026 (koreksi bertanggal 17 Des 2026: label "14 Desember 2026" pada berkas ini keliru; tanggal sebenarnya **17 Des 2026**; nama berkas `...2026-12-14...` dipertahankan agar tautan tidak putus)
**Sifat:** **RENCANA PENULISAN.** Tidak ada angka H0/H1 di dokumen ini dan tidak boleh ada sampai ronde dijalankan. Tidak ada VM yang disentuh.
**Dasar:** keputusan Peneliti 17 Des 2026 (label lama "14 Des 2026" keliru) — **cakupan H1 = Opsi 1** (hanya fase yang disentuh rule E0b-1: **Fase 3 / T1059.004** dan **BENIGN**).

---

## 1. Cakupan H1 dan akibat metodologisnya

| Aspek | Isi |
|---|---|
| Fase yang dijalankan di H1 | **Fase 3 (T1059.004)** + **BENIGN** |
| Fase yang TIDAK dijalankan | T1110.001, T1046 → di H1 berstatus **`TIDAK DIUKUR`** (bukan 0, bukan FN) |
| E0a (T1046) dan E2 (T1110) | dirancang **terpisah**, dengan hold-out **baru** masing-masing |
| Unit per fase | 10 iterasi (n = 10), sesuai protokol v3 |
| Metrik gabungan 30:10 | **tidak sah** untuk H1 (komposisi kelas berbeda) |

**Aturan keterbandingan yang mengikat:** H0 dan H1 **wajib** dibandingkan pada **subset unit yang sama** — yaitu skor ulang H0 yang dibatasi pada Fase 3 + BENIGN. Memakai angka H0 penuh (TP/FN/FP gabungan 4 fase) melawan H1 dua fase adalah **perbandingan tidak sah** dan akan ditolak di sidang.

**Yang harus ditulis di Bab IV/keterbatasan:** H1 adalah **deviasi protokol** dari Canon (dua fase, bukan empat), sehingga tabel `Baseline | R1 | R2 | H0 | H1` memuat sel `TIDAK DIUKUR` untuk T1110.001/T1046 pada kolom H1. (Amandemen 17 Des 2026: pembatasan ini kini **diizinkan** `PROJECT_CANON.md` §4.4 — entri bertanggal 17 Des; tetap dicatat sebagai **keterbatasan cakupan**, bukan pelanggaran.)

---

## 2. H1 sebagai hold-out **temporal**, bukan hold-out desain

- Manifest serangan **sama** dengan **B12** (12 Des; nama lama "r2" tidak dipakai lagi): `skrip/art_manifest_fase3.txt` (hash dicatat di bukti ronde). Urutan sub-tes, jumlah iterasi, dan kadens identik.
- Konsekuensi yang **wajib** dinyatakan: karena isi serangan (payload/sub-tes) sama dengan data kalibrasi, H1 hanya menguji **stabilitas temporal** (apakah rule tetap bekerja pada hari/pengulangan lain), **bukan** generalisasi ke payload atau teknik lain. Ini **bukan** hold-out penuh; labelnya “hold-out temporal”.
- Yang **tidak** boleh dilakukan: menambah sub-tes baru di H1 lalu mengklaim generalisasi; mengubah `frequency`/`timeframe`/`ignore` setelah melihat H1 (membatalkan status hold-out, Canon §7 butir 4).

---

## 3. Titik penilaian H1: **FP BENIGN**, bukan recall

**Alasan:** recall T1059.004 pada H1 hampir **pasti** tercapai karena 100311 menyala pada pola burst apa pun yang memenuhi 8 kecocokan — angka recall tinggi di sini adalah **konsekuensi desain**, bukan bukti kualitas. Yang benar-benar berisiko adalah **FP**, karena margin latar belakang BENIGN hanya **6 dari ambang 8** per 20 dtk (75%).

| Endpoint | Peran | Cara ukur |
|---|---|---|
| **FP BENIGN per subkelas** (B_murni, B_near_miss) | **utama** | alert level ≥ 5 yang teratribusi ke unit BENIGN ÷ 10 iterasi |
| Alert 100311 per iterasi | pendukung | jumlah alert rule 100311 per iterasi (uji apakah `ignore=60` bekerja; 2/iterasi = temuan) |
| Recall T1059.004 | pelengkap, bukan bukti | TP ÷ 10; wajib disertai catatan bahwa rule frekuensi mudah menyala |
| Volume 100310 (level 3) | derau | jumlah alert level 3 per iterasi; **tidak** dihitung sebagai deteksi (di bawah ambang 5) |

---

## 4. Aturan atribusi dan ambang

1. Ambang evaluasi tetap **`level >= 5`** + `--strict-mitre`.
2. **100311 level 8 melewati ambang** → dihitung sebagai **TP** T1059.004 **hanya bila teratribusi** ke unit/iterasi yang benar.
3. **100310 level 3 tidak melewati ambang** → tidak dihitung TP/FN; dilaporkan sebagai **derau** (volume), bukan kegagalan.
4. **`Alert tak teratribusi = 0`** tetap syarat sah; bila ada alert level ≥ 5 yang tidak bisa diatribusikan, ronde **tidak sah** dan harus diulang/dianalisis, bukan dirata-ratakan.

---

## 5. Kerangka tabel Bab IV (belum diisi)

**Penamaan (dibakukan 17 Des 2026 agar ronde 12 Des dan R2 design-set tidak tertukar):**

| Nama | Arti | Bukti/sumber |
|---|---|---|
| **B12** | **Baseline ulang 12 Des 2026** — ruleset default, **Fase 3 saja** | `bukti/fase3_20261212_r2/**` |
| **R1 / R2** | Ronde **design-set** tuning (kandidat rule; **belum dijalankan**) | — |
| **H0 / H1** | Ronde **hold-out** default vs tuned (belum dijalankan) | — |

Nama lama "r2" (huruf kecil) untuk ronde 12 Des **tidak dipakai lagi**; ronde 12 Des selalu disebut **B12**. B12 **bukan** H0 dan **bukan** ronde R1/R2 design-set.

| Teknik | Baseline 26 Nov | B12 (12 Des, default, Fase 3 saja) | R1 | R2 | H0 (subset) | H1 (subset) |
|---|---|---|---|---|---|---|
| T1110.001 | 10/10 | tidak dijalankan (Fase 3 saja) | — | — | `belum ada` | `TIDAK DIUKUR` |
| T1059.004 | 0/10 **TERCEMAR** | 0/10 (0 alert level ≥ 5; 490 EXECVE kerja) | — | — | `belum ada` | `belum ada` |
| T1046 | 0/10 | tidak dijalankan (Fase 3 saja) | — | — | `belum ada` | `TIDAK DIUKUR` |
| FP BENIGN — satuan unit (iterasi ber-FP) | 10/10 = 100% (FP=10, TN=0; CI Wilson 95% 72,2–100,0%) | tidak dijalankan (Fase 3 saja) | — | — | `belum ada` | `belum ada` |
| FP BENIGN — volume alert | 47 alert / 10 iterasi (rincian per rule di bawah) | tidak dijalankan (Fase 3 saja) | — | — | `belum ada` | `belum ada` |
| Alert 100311/iterasi | 0 (rule kustom tidak aktif di baseline) | — | — | — | `belum ada` | `belum ada` |

Catatan wajib di tabel: R1/R2 = **bias optimistis** (design-set); H0/H1 = hold-out; sel `TIDAK DIUKUR` tidak boleh diisi 0; kolom **H0 = `belum ada`** karena ronde H0 belum dijalankan.

**Sumber angka Baseline 26 Nov:** `data/hasil_default_resmi/window_units.csv` (10 unit BENIGN, semuanya `FP`, 4–5 alert per iterasi) dan `data/hasil_default_resmi/classification_audit.csv` (384 baris data; 47 di antaranya `FP-EVIDENCE`); cocok dengan `data/hasil_default_resmi/summary.txt` (FP=10, TN=0, FPR 100%). Satuan resmi = **iterasi** (unit analisis).

**FP BENIGN per rule id (Baseline 26 Nov; dari 47 baris `FP-EVIDENCE`, n=10 iterasi):**

| rule_id | level | jumlah alert | iterasi ber-alert | CI Wilson 95% (proporsi iterasi) |
|---|---|---|---|---|
| 5760 | 5 | 20 | 10/10 | 72,2–100,0% |
| 5503 | 5 | 18 | 10/10 | 72,2–100,0% |
| 40112 | 12 | 7 | 7/10 | 39,7–89,2% |
| 5551 | 10 | 2 | 2/10 | 5,7–51,0% |
| **100311** (rule kandidat E0b-1) | 8 | **0** | 0/10 — rule **tidak aktif** di baseline | **n/a** (bukan bukti nol FP; diukur di H1) |
| **total** | | **47** | **10/10** | **72,2–100,0%** |

**CI Wilson 95% untuk recall (Baseline 26 Nov, n=10 per teknik):** T1110.001 10/10 → 72,2–100,0%; T1059.004 0/10 (**TERCEMAR-TELEMETRI**) → 0–27,8%; T1046 0/10 → 0–27,8%; gabungan 10/30 = 33,3% → 19,2–51,2% (**as-observed, memuat baris T1059.004 tercemar; pelengkap, bukan metrik utama**).

---

## 6. Pertentangan dengan Canon (dilaporkan; **diselesaikan dengan amandemen bertanggal 17 Des 2026**, lihat paragraf Status di bawah)

| Lokasi Canon | Isi | Benturan |
|---|---|---|
| §4.4 butir B | “evaluasi independen pada ronde hold-out **H0 (default) vs H1 (tuned)**” | tidak menyebut pembatasan fase; H1 dua fase adalah penafsiran sempit |
| §6 butir 5 | “H0 dan H1, skrip v3 **identik**, satu hari kalender masing-masing” | “identik” dapat dibaca sebagai empat fase; pembatasan fase harus dicatat sebagai **deviasi** |
| §6 butir 6 | tabel meminta “**recall per teknik**” | untuk H1 hanya T1059.004 yang terukur |
| §3 | `logall_json` **nonaktif** | usulan kanari v2 menghidupkannya untuk H0+H1 |
| §3 | Wazuh **v4.14.10-rc2** | terukur `v4.14.11` (`rc2`) — dikoreksi lewat entri bertanggal 17 Des 2026 (label "14 Des" keliru) |

**Status 17 Des 2026:** amandemen **disetujui Supervisor dan ditulis** di `PROJECT_CANON.md` §4.4 sebagai entri bertanggal 17 Des 2026 (tidak menimpa). Kalimat yang dipakai: “H1 dapat dibatasi pada fase yang disentuh rule yang diuji; perbandingan H0 vs H1 dilakukan pada subset unit yang sama dan sel lainnya ditandai `TIDAK DIUKUR`.” Syarat tertulis (a) pembatasan fase ditulis sebelum ronde, (b) T1110.001 dan T1046 tidak dijalankan pada H1, (c) tidak ada perubahan rule setelah H1 dilihat; serta amandemen `logall_json` aktif selama H0+H1 (syarat `df -h` manager lebih dulu dan hash `ossec.conf` sebelum/sesudah) tercantum di sana.

---

## 7. Yang belum ada (jangan diisi)

**Pembaruan 18 Des 2026:** Keputusan Peneliti — **H0 = hanya Fase 3 (T1059.004) + BENIGN**, sama dengan H1; urutan **Fase 2 (BENIGN) lalu Fase 3**; skor subset dan urutan ditulis sebelum H0 di `PRAREGISTRASI_H0_2026-12-18.md`. Pre-flight usulan direvisi (`USULAN_PREFLIGHT_H0_2026-12-18.md`) dan paket ronde (`USULAN_RONDE_H0_2026-12-18.md`); keduanya **belum disetujui/dijalankan**.

1. H0 belum dijalankan (data B12 - nama lama "r2" - **bukan** H0 dan **bukan** ronde R1/R2; B12 = baseline ulang Fase 3, observasi design-set/kandidat).
2. H1 belum dijalankan; belum ada `alerts.json` H1, belum ada angka FP/recall.
3. K-12(a) (`ignore=60` di analysisd live) masih `[VERIFIKASI]`; H1 adalah satu-satunya cara mengukurnya.
4. Kanari `logall_json` **disetujui 17 Des 2026** (aktif sekali selama H0+H1, tanpa toggling; syarat `df -h` manager lebih dulu + hash `ossec.conf` sebelum/sesudah; amandemen `PROJECT_CANON.md` §4.4) dan gate `agent_control -l` setelah tiap restart manager (pre-flight manual; `ronde_v3.sh` beku). **Belum dijalankan.**
