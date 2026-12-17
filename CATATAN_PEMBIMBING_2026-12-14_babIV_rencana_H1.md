# CATATAN_PEMBIMBING_2026-12-14_babIV_rencana_H1.md

**Tanggal keputusan:** 14 Desember 2026 (dicatat 17 Des 2026)
**Sifat:** **RENCANA PENULISAN.** Tidak ada angka H0/H1 di dokumen ini dan tidak boleh ada sampai ronde dijalankan. Tidak ada VM yang disentuh.
**Dasar:** keputusan Peneliti 14 Des 2026 — **cakupan H1 = Opsi 1** (hanya fase yang disentuh rule E0b-1: **Fase 3 / T1059.004** dan **BENIGN**).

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

**Yang harus ditulis di Bab IV/keterbatasan:** H1 adalah **deviasi protokol** dari Canon (dua fase, bukan empat), sehingga tabel `Baseline | R1 | R2 | H0 | H1` memuat sel `TIDAK DIUKUR` untuk T1110.001/T1046 pada kolom H1.

---

## 2. H1 sebagai hold-out **temporal**, bukan hold-out desain

- Manifest serangan **sama** dengan r2: `skrip/art_manifest_fase3.txt` (hash dicatat di bukti ronde). Urutan sub-tes, jumlah iterasi, dan kadens identik.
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

| Teknik | Baseline (26 Nov) | R1 | R2 | H0 (subset) | H1 (subset) |
|---|---|---|---|---|---|
| T1110.001 | 10/10 | — | — | `TIDAK DIUKUR` | `TIDAK DIUKUR` |
| T1059.004 | 0/10 **TERCEMAR** | — | — | 0/10 (r2, bukan H0) | `belum ada` |
| T1046 | 0/10 | — | — | `TIDAK DIUKUR` | `TIDAK DIUKUR` |
| FP BENIGN (per subkelas) | 47 alert / 10 iterasi | — | — | skor ulang subset | `belum ada` |
| Alert 100311/iterasi | n/a | — | — | 0 (rule tidak ada) | `belum ada` |

Catatan wajib di tabel: R1/R2 = **bias optimistis** (design-set); H0/H1 = hold-out; sel `TIDAK DIUKUR` tidak boleh diisi 0.

---

## 6. Pertentangan dengan Canon (dilaporkan, belum diamandemen)

| Lokasi Canon | Isi | Benturan |
|---|---|---|
| §4.4 butir B | “evaluasi independen pada ronde hold-out **H0 (default) vs H1 (tuned)**” | tidak menyebut pembatasan fase; H1 dua fase adalah penafsiran sempit |
| §6 butir 5 | “H0 dan H1, skrip v3 **identik**, satu hari kalender masing-masing” | “identik” dapat dibaca sebagai empat fase; pembatasan fase harus dicatat sebagai **deviasi** |
| §6 butir 6 | tabel meminta “**recall per teknik**” | untuk H1 hanya T1059.004 yang terukur |
| §3 | `logall_json` **nonaktif** | usulan kanari v2 menghidupkannya untuk H0+H1 |
| §3 | Wazuh **v4.14.10-rc2** | terukur `v4.14.11` (`rc2`) — dikoreksi lewat entri bertanggal 14 Des 2026 |

**Usul amandemen (menunggu konfirmasi Peneliti, tidak saya terapkan sendiri kecuali butir versi):** tambahkan ke §4.4/§6 satu kalimat: “H1 dapat dibatasi pada fase yang disentuh rule yang diuji; perbandingan H0 vs H1 dilakukan pada subset unit yang sama dan sel lainnya ditandai `TIDAK DIUKUR`.”

---

## 7. Yang belum ada (jangan diisi)

1. H0 belum dijalankan (data r2 **bukan** H0; r2 = design-set observasional + kandidat).
2. H1 belum dijalankan; belum ada `alerts.json` H1, belum ada angka FP/recall.
3. K-12(a) (`ignore=60` di analysisd live) masih `[VERIFIKASI]`; H1 adalah satu-satunya cara mengukurnya.
4. Kanari `logall_json` dan gate `agent_control -l` masih **usulan** (`CATATAN_TEKNIS_2026-12-13_k12_dan_pembekuan_e0b1.md` §5).
