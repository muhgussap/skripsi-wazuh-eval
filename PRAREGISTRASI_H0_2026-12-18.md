# PRAREGISTRASI_H0_2026-12-18.md — Skor Subset dan Urutan Fase H0

**Status:** **PRA-REGISTRASI — ditulis 18 Desember 2026, SEBELUM H0 dijalankan; belum ada hasil.** Tidak ada VM yang disentuh dan tidak ada perintah yang dijalankan.
**Dasar:** keputusan Peneliti 18 Des 2026 (H0 = hanya Fase 3 + BENIGN, sama dengan H1); `PROJECT_CANON.md` §4.4 amandemen bertanggal 17 Des 2026; `SINKRON_PENULISAN.md`.
**Sifat mengikat:** isi berkas ini ditetapkan sebelum H0; **tidak boleh diubah setelah H0 dimulai/dilihat hasilnya**. Perubahan = deviasi yang wajib dilaporkan, bukan dasar penyetelan ulang.

---

## 1. Cakupan dan urutan (ditetapkan sebelum H0)

| Hal | Keputusan |
|---|---|
| Fase yang dijalankan pada H0 | **Fase 2 (BENIGN)** dan **Fase 3 (T1059.004)** — sama dengan cakupan H1 |
| Fase yang tidak dijalankan | Fase 1 (T1110.001) dan Fase 4 (T1046) → **`TIDAK DIUKUR`** (bukan 0, bukan FN) |
| Unit per fase | 10 iterasi (`n = 10`), `--jeda 250` |
| **Urutan fase (H0 dan H1)** | **Fase 2 (BENIGN) lebih dulu, lalu Fase 3 (T1059.004)**; satu hari kalender per ronde |
| Alasan urutan | Canon §7: BENIGN → T1110.001 → T1059.004 → T1046; fase yang tidak dijalankan dihapus; urutan sama untuk H0 dan H1 |
| Skrip | `skrip/ronde_v3.sh` v3.1 beku, sha256 `8061705f9139aafc4542dba77e9575c9a48bd0bf07da92ae6897a8064c8690e7` |
| Manifest Fase 3 | `skrip/art_manifest_fase3.txt`, sha256 `9768c9a47f37c5c36e8240a0f8acaed03e4edf591639e068fc65b7c80e2b90f1` |
| Gate ruleset H0 | `RONDE_V3_HARAP_RULES_SHA=TIDAK_ADA` (tanpa `local_rules.xml` aktif) |
| Gate ruleset H1 | hash `local_rules.xml` yang terpasang dan dibekukan sebelum H1 |
| `logall_json` | aktif identik selama H0 dan H1 (Canon §4.4 amandemen 17 Des 2026; tanpa toggling di tengah) |

---

## 2. Unit analisis dan atribusi

1. **Unit = 1 iterasi**; 10 unit per fase yang dijalankan (Fase 2 dan Fase 3).
2. Marker `logger -t ronde_v3` (tercatat di `markers_v3.tsv`) menjadi batas atribusi tiap iterasi.
3. Ambang evaluasi: **`level >= 5`** + `--strict-mitre`.
4. **`Alert tak teratribusi = 0`** adalah syarat sah. Bila ada alert level ≥ 5 yang tidak dapat diatribusikan → ronde **tidak sah**; dilaporkan, bukan dirata-ratakan.
5. Telemetri runtuh (skrip abort kode 3 / status `RUNTUH` / selisih `EXECVE` kurang dari jumlah iterasi) → ronde **tidak sah**; tidak ada skor parsial.

---

## 3. Skor subset (definisi sebelum H0)

### 3.1 T1059.004 — Fase 3 (n = 10)

- **TP unit** = 1 bila ada ≥ 1 alert level ≥ 5 yang tervalidasi `--strict-mitre` untuk T1059.004 dan teratribusi ke marker iterasi tersebut; selain itu **FN**.
- **Recall** = jumlah TP unit / 10, disertai jumlah TP/FN dan **CI Wilson 95%** (n = 10).
- Alert level < 5 (mis. rule 100310 level 3) dilaporkan sebagai **derau**, bukan TP/FN.

### 3.2 BENIGN — Fase 2 (n = 10)

- **FP unit (iterasi)** = 1 bila ada ≥ 1 alert level ≥ 5 yang teratribusi ke marker iterasi BENIGN tersebut; **FPR** = jumlah unit FP / 10 (n = 10).
- Subkelas sesuai default skrip (`--benign-murni 5`): **B_murni** = iterasi 1–5 (5 unit), **B_near_miss** = iterasi 6–10 (5 unit); FPR per subkelas = unit FP / 5.
- **Volume:** jumlah alert level ≥ 5 per iterasi dan per subkelas; rata-rata alert per iterasi.
- Rincian **per rule_id dan level** dilaporkan terpisah (termasuk rule tuned di H1). Alert level < 5 = derau, bukan FP.

### 3.3 Perbandingan H0 vs H1

- H0 = default (`HARAP=TIDAK_ADA`); H1 = tuned (`HARAP` = hash rule yang dibekukan sebelum H1); skrip, kadens, manifest, struktur hari, dan `logall_json` identik.
- Perbandingan hanya pada **subset unit yang sama** (Fase 2 + Fase 3). **Tidak ada metrik gabungan lintas 4 teknik / rasio 30:10** untuk H0/H1. Tidak ada klaim generalisasi di luar subset; n = 10; laporkan CI Wilson 95%.
- Tidak ada perubahan rule setelah hasil H1 dilihat (Canon §7.4); bila terjadi, status hold-out batal.

---

## 4. Larangan

1. Jangan mengubah berkas ini, definisi unit, ambang, atau urutan fase setelah H0 dimulai.
2. Jangan memakai data B12/r2 sebagai H0 (B12 bukan H0; Canon §7.4).
3. Jangan mengisi sel `TIDAK DIUKUR` dengan 0.
4. Jangan menulis angka H0/H1 sebelum ada keluaran mentah.
