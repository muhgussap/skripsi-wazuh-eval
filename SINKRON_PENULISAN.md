# SINKRON_PENULISAN.md

**Fungsi:** berkas penghubung antara eksperimen dan penulisan skripsi; dipakai asisten penulis di chat AI lain.
**Sinkron terakhir:** 18 Desember 2026 · **Commit acuan (sebelum commit ini):** `799b627` (18 Des 2026) · **Commit terakhir yang menyentuh `LEDGER.md`:** `799b627` (18 Des 2026; deskripsi K-02b, status tidak berubah) · **Commit ini** hanya memperbarui dokumen usulan/pra-registrasi (amandemen kedua 18 Des) dan `SINKRON_PENULISAN.md`; `LEDGER.md`, skrip, manifest, rule beku tidak diubah (hash: `git log -- SINKRON_PENULISAN.md`)
**Sumber status:** `LEDGER.md` (dibaca 18 Des 2026). **Aturan pemeliharaan:** berkas ini diperbarui pada commit yang sama setiap kali `LEDGER.md` berubah.
**Catatan lokasi:** diminta sebagai `catatan/SINKRON_PENULISAN.md`; ditempatkan di **root** karena `PROJECT_CANON.md` §9 menetapkan `catatan/` = Reviewer saja. **Dikonfirmasi Peneliti 18 Des 2026: tetap di root.**
**Larangan:** jangan menulis angka H0/H1/E0a/E2 (belum ada); jangan mengubah status; jangan mengarang.

---

## 1. Status ledger per 18 Desember 2026

| ID | Status | Lingkup klaim (ringkas) |
|---|---|---|
| C-01 | **CLOSED** (historis) | Rantai bukti tautan 3 & 4 lewat `wazuh-logtest`: kernel → rule 4100 level 0; auditd → rule 80700 level 0. **Laten**, bukan run live. |
| C-02 | **CLOSED** (historis) | `srcip` T1110 = 127.0.0.1; ambang 5551/5763; 5503 = 18× karena 5551 menggantikan di BENIGN iterasi 4 dan 8; rincian 184 alert pra/post. |
| K-01 | **CLOSED** (3 Des 2026) | **Pengukuran saja:** nol record audit tipe apa pun pada epoch `1795681232–1795707239` (16:20:32–23:33:59); run T1059.004 `17:17:25–17:20:39` (markers.txt) dan batas skrip `17:20:42` — **keduanya nol** EXECVE. |
| K-02a | **CLOSED** (13 Des 2026) | Ulang Fase 3 pada ruleset default 12 Des (protokol v3): 490 EXECVE kerja, 0 alert level ≥ 5, 0/10 strict-mitre, 0 alert level ≥ 5 tak teratribusi; CI Wilson 95% 0–27,8%. Satu fase, hari berbeda = **deviasi protokol**; bukan H0. |
| K-02b | **OPEN** | H0/H1 belum dijalankan; E0b-1 baru **rancangan**; Langkah B = uji unit `wazuh-logtest`, bukan recall/FP. Cakupan H1 = Opsi 1 (Fase 3 + BENIGN), keputusan 17 Des 2026. **Keputusan Peneliti 18 Des 2026:** cakupan **H0 = sama dengan H1, hanya Fase 3 (T1059.004) + BENIGN**; urutan **Fase 2 (BENIGN) lalu Fase 3**; skor subset + urutan ditulis sebelum H0 di `PRAREGISTRASI_H0_2026-12-18.md`; T1110.001/T1046 = `TIDAK DIUKUR`. |
| K-03 | **OPEN** | Alert per `agent.name` pada rentang evaluasi ("63 dari target" kurang akurat; 3 adalah rule 502 dari manager). |
| K-04 | **OPEN** | Jumlah `IPT-SCAN-IN` per jendela iterasi. |
| K-05 | **OPEN** | Sumber rule 5715 di jendela BENIGN. |
| K-06 | **OPEN** | Selisih +7.690 gladi bersih vs run resmi; tanggal gladi bersih vs rotasi audit. |
| K-07 | **OPEN** | Kalibrasi rule kompensasi T1110 (`if_sid 5760`, frequency/timeframe). |
| K-08 | **OPEN** | Keputusan `ignore=60` pada 100211 (per-episode vs per-iterasi). |
| K-09 | **OPEN** | Isi cadangan `/var/log/audit` untuk 26 Nov 17:17–17:21. |
| K-10 | **OPEN** | Revisi `penguncian_baseline.md`, jurnal, draf Bab IV (status per baris, redaksi, 10 keterbatasan). |
| K-11 | **OPEN** (payung) | Mekanisme penyebab celah 26 Nov; dipecah menjadi K-11a/K-11b. |
| K-11a | **CLOSED** (3 Des 2026) | Perilaku terukur: `restart systemd-journald` pada VM ini menetapkan `audit_enabled=0` (satu uji bersih; prediksi *self-attested*; dua kejadian lain saat *freeze* bukan replikasi independen). **Bukan sebab.** |
| K-11b | **OPEN** | Penyebab & kronologi celah 26 Nov; `AVC` AppArmor `20224–20227` belum dijelaskan; tidak ada record transisi `0→1`. |
| K-12 | **OPEN** | Detail teknis E0b-1: (a) `ignore=60` di `analysisd` live `[VERIFIKASI]`; (b) hash input `7f5f4c9b…15e39` selesai; (c) **terukur:** 16 blok, 14×100310 + 2×100311, `firedtimes` 100310 `1…14` (8 pada serial `5582`, bukan 9) → **100310 cocok 16/16**. **Terpisah:** semantik substitusi alert/`firedtimes` (7→8) tetap `[VERIFIKASI]`, bukan bagian dari fakta 16/16. |
| *(non-item)* Baseline 26 Nov | **TERKUNCI as-observed** | TP=10, FN=20, FP=10, TN=0; Recall 33,33%; FPR 100%; Precision 50%; F1 40%; baris T1059.004 **TERCEMAR-TELEMETRI**. Bukan item ledger; sumber `PROJECT_CANON.md` §3. |

**CI Wilson 95% gabungan 10/30 = 19,2–51,2%:** **as-observed, memuat baris T1059.004 tercemar; pelengkap, bukan metrik utama.**

---

## 2. Klaim yang boleh ditulis sekarang (hanya item CLOSED)

| ID | Klaim yang boleh ditulis | Batas klaim (wajib ikut) | Berkas sumber |
|---|---|---|---|
| C-01 | `wazuh-logtest` menunjukkan kernel → rule 4100 level 0 dan auditd → rule 80700 level 0, sehingga celah cakupan ruleset **laten** terbukti di tingkat unit. | Uji unit `wazuh-logtest`; **bukan** bukti event nyata terjadi atau sampai ke manager pada run live. Jangan menulis "celah cakupan teramati". | **Tidak ada** `bukti/`/`catatan/` — pengecualian historis aturan dua jalur; `PROJECT_CANON.md` §3 |
| C-02 | `srcip` T1110 = `127.0.0.1`; ambang 5551/5763; 5503 = 18× karena 5551 menggantikan di BENIGN iterasi 4 dan 8; rincian 184 alert pra/post. | Hanya baseline 26 Nov; bukan sebab FP; tidak menjelaskan T1059.004. | `PROJECT_CANON.md` §3; `data/hasil_default_resmi/classification_audit.csv` (data/, bukan `bukti/`) |
| K-01 | Nol record audit tipe apa pun pada epoch `1795681232–1795707239` (16:20:32–23:33:59); run T1059.004 `17:17:25–17:20:39` (markers.txt) dan batas skrip `17:20:42` — **keduanya nol** EXECVE. | **Pengukuran saja.** Tidak membuktikan `enabled 0` sepanjang jeda; P4 = `TIDAK DIUKUR`; P1 tidak menguji titik mati; **bukan** penyebab; dilarang menulis "penyebabnya `enabled 0`"; baris T1059.004 tetap TERCEMAR-TELEMETRI. | `bukti/K-01_2026-12-01.txt`; `bukti/K-01_tambahan_2026-12-01.txt`; `bukti/K-01_diagnostik_2026-12-01.txt`; `bukti/K-01_journal_boot-2_2026-12-01.txt`; `bukti/K-01_pengamatan2b_2026-12-03.txt`; `bukti/K-01_journal_26nov_0558_2026-12-03.txt`; `catatan/review_2026-12-01_k01_data.md`; `catatan/review_2026-12-03_k01_k11.md` §5.1 |
| K-02a | Ulang Fase 3 pada ruleset default 12 Des: 490 EXECVE kerja (49×10), 0 alert level ≥ 5, 0/10 strict-mitre, 0 alert level ≥ 5 tak teratribusi; CI Wilson 95% 0–27,8%. | Satu fase, hari berbeda = **deviasi protokol**; baris 26 Nov tetap `TIDAK TERUKUR/TERCEMAR`; prasyarat rantai operasional terkonfirmasi, **bukan** bukti pengiriman per-baris (`archives.json` nonaktif); 60 vs 49 = `DUGAAN-KUAT`; hash ruleset post-hoc; **bukan** H0/H1. | `bukti/fase3_20261212_r2/**`; `bukti/wazuh_logtest_r2_20261212.txt`; `bukti/logtest_input_r2_5563_20261212.txt`; `bukti/ossec_log_agent_20261212.txt`; `bukti/ossec_log_agent_20261212_b.txt`; `bukti/ossec_log_agent_20261212_c.txt`; `catatan/review_2026-12-12_fase3_r2.md`; `catatan/review_2026-12-13_k02a.md` |
| K-11a | `restart systemd-journald` pada VM ini menetapkan `audit_enabled=0` (uji bersih 3 Des 19:23, `serial 2497`, n bersih = 1). | **Perilaku terukur, bukan sebab** celah 26 Nov; prediksi *self-attested*; dua kejadian lain saat *freeze* bukan replikasi independen. | `bukti/K-01_uji_restart_journald_2026-12-03.txt`; `bukti/K-01_journal_26nov_0558_2026-12-03.txt`; `bukti/K-01_pengamatan2b_2026-12-03.txt`; `catatan/review_2026-12-03_k01_k11.md` §5.2 |

**Kalimat yang dilarang meskipun itemnya CLOSED:** (i) "penyebab celah adalah `enabled 0`" (K-01); (ii) "T1059.004 terbukti 0/10 karena celah cakupan ruleset" (baris TERCEMAR); (iii) "r2/12 Des adalah H0" (K-02a); (iv) "restart journald menyebabkan celah 26 Nov" (K-11a); (v) "celah cakupan teramati di run live" (C-01).

---

## 3. Placeholder menunggu hasil (jangan diisi angka)

| Item | Status | Catatan |
|---|---|---|
| H0 | **belum ada** | Belum dijalankan; **diputuskan 18 Des 2026: cakupan = Fase 2 (BENIGN) + Fase 3 (T1059.004) saja, sama dengan H1**; urutan & skor subset di `PRAREGISTRASI_H0_2026-12-18.md` (**amandemen bertanggal 18 Des 2026, kedua**: endpoint FP rule `100311` per subkelas + CI Wilson; H0 = 0 secara konstruksi, bukan bukti; tanpa klaim "lebih baik" bila CI tumpang tindih; FPR BENIGN default diperkirakan di langit-langit). Pre-flight usulan direvisi (`USULAN_PREFLIGHT_H0_2026-12-18.md`, **belum disetujui/dijalankan**); paket ronde usulan: `USULAN_RONDE_H0_2026-12-18.md` (memuat logistik hari-H; izin M7 & flush Fase 3 diberikan tertulis pada hari-H setelah M1–M6 ditempelkan, **belum sekarang**). |
| H1 (Fase 3 + BENIGN) | **belum ada** | Hold-out temporal; manifest sama; endpoint utama FP BENIGN. |
| H1 T1110.001 / T1046 | **TIDAK DIUKUR** | Keputusan 17 Des 2026; **bukan 0**, bukan FN. |
| E0a (T1046) | **belum ada** | Rancangan belum; hold-out baru. |
| E2 (T1110) | **belum ada** | Rancangan belum; hold-out baru. |
| E0b-1 | **belum ada** (hasil) | Rancangan beku ada (`rules/e0b1_local_rules.xml`, `97f5ad18…c560`); hasil H1 belum ada. |
| R1 / R2 (design-set) | **belum ada** | Belum dijalankan; label bias optimistis. |
| K-11b | **belum ada** | Penyebab/kronologi; dilarang menulis sebab. |
| K-12(a) | **belum ada** | `ignore=60` di `analysisd` live; `[VERIFIKASI]`. |
| K-03, K-04, K-05, K-06, K-07, K-08, K-09 | **belum ada** | Lihat §1. |
| K-10 | **belum ada** | Revisi dokumen belum selesai. |
| FP BENIGN H1, alert 100311/iterasi H1, recall H1 | **belum ada** | Jangan isi 0. |

**Keputusan Peneliti 18 Des 2026:** H0 dijalankan **hanya Fase 3 + BENIGN** (sama dengan H1), **bukan** semua fase; skor subset dan urutan fase (Fase 2 BENIGN lalu Fase 3 T1059.004) ditulis **sebelum** H0 di `PRAREGISTRASI_H0_2026-12-18.md`.

**Amandemen 18 Des 2026 (kedua, arahan Supervisor; sebelum H0):** `PRAREGISTRASI_H0_2026-12-18.md` §5 — B_near_miss menjalankan hydra 2 percobaan + probe `/dev/tcp` (near-miss), sehingga FPR BENIGN default diperkirakan **langit-langit** dan tidak diskriminatif; endpoint tambahan **jumlah iterasi BENIGN dengan alert rule 100311** per subkelas + CI Wilson (H0 = 0 secara konstruksi, **bukan** bukti); **semua deskriptif**, tanpa klaim "lebih baik" bila CI Wilson 95% tumpang tindih. Perbaikan teknis di usulan: `sudo` untuk `grep`/`diff` M6 + kode keluar `diff` (harus 1), kanari `sh -c ":$KANARI_ID"` + satu `grep -a -F "$KANARI_ID"` (status `[VERIFIKASI]`), `sudo env RONDE_V3_HARAP_RULES_SHA=...` (variabel tidak diteruskan lewat `sudo VAR=...`), dan catatan gate `ruleset_manager` (ssh tanpa sudo) untuk H0/H1; logistik hari-H ditambahkan.

**Amandemen 18 Des 2026 (ketiga, arahan Supervisor; sebelum H0):** koreksi mekanisme di `PRAREGISTRASI` §5.3 butir 3 — rule `100311` adalah **promosi dari `100310` pada kecocokan ke-8**, **bukan** pengganti 5760/5503; 5760/5503 tetap menyala dari hydra B_near_miss (rule default = sumber langit-langit). Pre-flight H1: `ssh wazuhadmin@192.168.56.10 'sudo -n true; echo $?'` harus `0` (jangan ubah sudoers tanpa persetujuan Peneliti). Bila izin M7 tidak diberikan setelah M6: pulihkan `ossec.conf` dari cadangan dan catat hash kembali `b1ec87f4…8b36` sebelum menutup sesi.

### 3.1 Hash dokumen acuan H0 (versi final 18 Des 2026; dihitung dari berkas di commit ini)

| Berkas | sha256 | Status |
|---|---|---|
| `PRAREGISTRASI_H0_2026-12-18.md` | `4f728669e3d1a1d0ce0c4019779c2d0b1137e790727f87fdbf6ef7738a387ce1` | amandemen kedua + ketiga; belum ada angka H0 |
| `USULAN_PREFLIGHT_H0_2026-12-18.md` | `3376402359364f97167a8c426803344b19afc35587e644f0580ef35677d22b60` | usulan; **belum disetujui/dijalankan** |
| `USULAN_RONDE_H0_2026-12-18.md` | `d925a95a8dcc44f88e96eb6de28f860a011caee3125b7c54441d49a36a37c9ed` | usulan; **belum disetujui/dijalankan** |

Catatan: hash ini berlaku untuk versi berkas sesudah commit ini; bila berkas diubah lagi (amandemen bertanggal), hash baru dicatat di commit perubahan itu. Skrip `skrip/ronde_v3.sh` sha256 `8061705f…690e7` dan manifest `skrip/art_manifest_fase3.txt` sha256 `9768c9a4…b90f1` tidak berubah.

---

## 4. Pemetaan istilah

| Istilah di Canon/ledger/catatan | Arti di skripsi |
|---|---|
| "Bab IV" | **Bab 3 Hasil dan Pembahasan** (dikonfirmasi Peneliti 18 Des 2026) |
| "unit" | Satu iterasi; 10 iterasi per fase |
| "ronde" | Satu hari kalender eksekusi |
| "B12" / "R1/R2" / "H0/H1" | B12 = baseline ulang 12 Des (Fase 3 saja); R1/R2 = design-set; H0/H1 = hold-out. Nama lama "r2" tidak dipakai. |
