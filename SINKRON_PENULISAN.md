# SINKRON_PENULISAN.md

**Fungsi:** berkas penghubung antara eksperimen dan penulisan skripsi; dipakai asisten penulis di chat AI lain.
**Sinkron terakhir:** 19 Desember 2026 · **Commit acuan (sebelum commit ini):** `38ce266` (19 Des 2026) · **Commit terakhir yang menyentuh `LEDGER.md`:** `799b627` (18 Des 2026; deskripsi K-02b, status tidak berubah) · **Commit ini** mencatat deviasi **D-H0-7** (19 Des) di `CATATAN_PEMBIMBING_2026-12-19_D-H0-7.md`, `SINKRON_PENULISAN.md`, dan gate baru di `USULAN_RONDE_H0_2026-12-18.md`; `LEDGER.md`, `PRAREGISTRASI_H0_2026-12-18.md`, skrip, manifest, rule beku tidak diubah (hash: `git log -- SINKRON_PENULISAN.md`)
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

**Kalimat yang dilarang meskipun itemnya CLOSED:** (i) "penyebab celah adalah `enabled 0`" (K-01); (ii) "T1059.004 terbukti 0/10 karena celah cakupan ruleset" (baris TERCEMAR); (iii) "B12 (label lama r2)/12 Des adalah H0" (K-02a); (iv) "restart journald menyebabkan celah 26 Nov" (K-11a); (v) "celah cakupan teramati di run live" (C-01).

---

## 3. Placeholder menunggu hasil (jangan diisi angka)

| Item | Status | Catatan |
|---|---|---|
| H0 | **belum ada** | **Belum ada H0 yang sah.** 18 Des 2026 dijalankan **H0 percobaan pertama (cacat)**: Fase 3 tidak memakai `--art-manifest` (terekam `audit(...:3624)` tanpa argumen itu; `[FASE] subtes_sumber=daftar_lokal_bukan_art`; `f3_iter1.cmd` = `bash -c 'printf ART-T1059-004-1'`) → **deviasi D-H0-7, `CLOSED` di `LEDGER.md` 19 Des 2026; Fase 3 TIDAK SAH sebagai H0; angka Fase 3 18 Des tidak dipakai**. Fase 2 (BENIGN) 18 Des = **jejak forensik, TIDAK dipakai untuk skor/Bab 3** bila H0' penuh (bukti ruleset pra-ronde tidak utuh; kanari pra-Fase 3 = GERBANG TIDAK TERBUKTI; lihat entri bertanggal di bawah). **Keputusan Peneliti 19 Des: Opsi B — ulang H0 penuh (Fase 2 lalu Fase 3, satu hari kalender, manifest dipakai)**; `PRAREGISTRASI_H0_2026-12-18.md` tetap beku; K-02b tetap `OPEN`. Rujukan: `CATATAN_PEMBIMBING_2026-12-19_D-H0-7.md`. Metrik gabungan N=20 dari 18 Des hanya "pelengkap, post-hoc, tidak dipra-registrasi". Gate baru: `USULAN_RONDE_H0_2026-12-18.md` §5a. |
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

**Review D-H0-7 (19 Des 2026):** `catatan/review_2026-12-19_D-H0-7.md` — (1) D-H0-7 dapat dipertahankan (label H0 tidak sah; data 0/10 tetap observasi sah untuk beban daftar lokal, bukan H0); (2) Fase 2 18 Des valid **bersyarat**: perlu bukti mentah `[AMBANG-V3]` Fase 2, M4 dengan `sudo`, state `logall_json`, kanari K1, penjelasan 2 alert 18:15:44, deklarasi parser, E-FP-311 + CI; (3) "terbukti blindspot", "H0 SAH", metrik gabungan N=20 sebagai hasil H0 **ditarik** (N=20 hanya lampiran post-hoc dataset cacat, tidak dipra-registrasi); (4) temuan `audit.key=exec_detection` sah dengan redaksi **2.413 dari 18.723** baris ber-`audit.key` (bukan "seluruh 18.723"); (5) usul **D-H0-7 `CLOSED` bersyarat** setelah baris `[FASE]`, `f3_iter1.cmd`, `execve_kerja=32`, EXECVE `3624` disalin Peneliti ke `bukti/H0_18des_D-H0-7/` + sidecar. **`LEDGER.md` tidak diubah** (menunggu syarat bukti/izin); K-02b tetap `OPEN`. Rincian angka dan batas tafsir ada di `catatan/review_2026-12-19_D-H0-7.md`. **Izin ronde/restart adalah kewenangan Peneliti (Canon §2); Supervisor meninjau, bukan memberi izin.**

**Deviasi D-H0-7 (19 Des 2026; insiden 18 Des):** Fase 3 H0 18 Des dijalankan **tanpa `--art-manifest`** — terbukti dari rekaman audit `EXECVE msg=audit(1797601543.916:3624)` (`argc=14`, tanpa `--art-manifest`) di `H0_arsip_20261218/audit_backup_H0_20261218T231221.tar.gz`; `bukti_ronde_v3.txt` mencetak `[FASE] subtes_sumber=daftar_lokal_bukan_art jumlah=10` dan `f3_iter1.cmd` = `bash -c 'printf ART-T1059-004-1'`; `execve_kerja=32` (vs 490 di B12). **Konsekuensi:** Fase 3 H0 18 Des **TIDAK SAH sebagai H0**; klaim "terbukti blindspot" dan "H0 SAH" **ditarik**; Fase 2 (BENIGN) 18 Des tetap valid; temuan `audit.key=exec_detection` dan rule `T1059_*` tertutup tetap berlaku (dari seluruh `archives.json`); angka Fase 3 18 Des **tidak** ditulis sebagai hasil H0; metrik gabungan N=20 18 Des hanya **"pelengkap, post-hoc, tidak dipra-registrasi"**. **Keputusan Peneliti 19 Des: Opsi B — ulang H0 penuh** (Fase 2 lalu Fase 3, satu hari kalender, manifest dipakai). `PRAREGISTRASI_H0` tetap beku; **`LEDGER.md` tidak diubah sampai review** (`catatan/review_2026-12-19_D-H0-7.md` diminta). Rincian: `CATATAN_PEMBIMBING_2026-12-19_D-H0-7.md`.

**Entri bertanggal 19 Des 2026 (revisi 4; bukan amandemen `PRAREGISTRASI_H0`):**
1. **Koreksi epoch `audit.log.1`:** `1797425481` = **2026-12-16 20:51:21 +08:00** (16 Des), bukan "sekitar 17 Des" di `catatan/review_2026-12-19_bukti_D-H0-7.md` §5 #9; catatan review lama tidak disunting.
2. **RB19-11 (pelaporan endpoint pra-registrasi §5.2):** E-FP-311 `B_murni` **0/5** & `B_near_miss` **0/5**; CI Wilson 95% per subkelas (n=5) **0,0–43,4%**; label "**0 secara konstruksi** karena rule `100311` tidak ada pada ruleset default; **bukan bukti peningkatan**". CI Wilson 95% **FPR Fase 2** per subkelas: `B_murni` 0/5 = **0,0–43,4%**; `B_near_miss` 5/5 = **56,6–100,0%**.
3. **Koreksi label Fase 2 18 Des (06/07/08):** **TIDAK dipakai untuk skor/Bab 3** bila H0' penuh; hanya **jejak forensik** (kalimat "valid sebagai pengukuran fase BENIGN (bersyarat)" ditarik untuk pemakaian skor). K1 `KANARI_H0_20261218T122532Z` latensi **0,623 dtk**; 10/10 `[TELEMETRI]` OK (`[SELESAI] kode=0`) terarsip, tetapi bukti ruleset pra-ronde (M3/M4/M8) **tidak utuh** (hanya korroborasi `post_f3_mgr_20261218.txt`: `LOCAL_RULES_TIDAK_ADA`, mtime `/var/ossec/etc/rules` Dec 13 14:45, PID 6845) → **bukan bukti K-02a (a)**.
4. **Koreksi label kanari pra-Fase 3 18 Des:** status = **GERBANG TIDAK TERBUKTI** (bukan "minor non-pemutus"). `kanari_H0_f3_target` (`KANARI_H0F3_20261218T133705Z`, 21:37:05) tidak cocok dengan `kanari_H0_f3_manager` (`KANARI_H0F3_20261218T133305Z`, 21:33:05, di tengah restart 21:32:46–21:33:42); `kanari_H0_f3b_manager` (`KANARI_H0F3B_20261218T133805Z`, 21:38:05) tanpa pasangan target di arsip. **Syarat wajib H0' & H1:** 1 ID unik per pasangan, bukti target & manager tertaut ID sama, lulus sebelum marker START. Dicatat terpisah tanpa menebak sebab: disk manager 31G→34G (+6,42 MB log) dan call trace `native_safe_halt` 18:49:03 di T3 (K-11b `OPEN`).
5. **Jalur minimum sebelum H0' (tanpa RB19 baru):** tutup D-H0-7 (selesai 19 Des di `LEDGER.md`); satu skrip parser langkah-2 ber-hash (RB19-09; deklarasi 8 butir dalam satu berkas; 18 Des = post-hoc); perbaiki label RB19-10 (`start-1s..end+5s` vs `start..end`); gate `subtes_sumber=art_manifest` + sha256 `9768c9a47f37c5c36e8240a0f8acaed03e4edf591639e068fc65b7c80e2b90f1` + cek `[AMBANG-V3]` ≈490; kanari berpasangan tertaut ID sebelum START.

**Entri bertanggal 20 Des 2026 — pembekuan parser pra-H0' (`d21b6bf`) & cek manual Checkpoint J:**
1. **Pembekuan parser (pra-H0'):** commit `d21b6bf` (HEAD 20 Des 2026) membekukan `skrip/eval_ronde_v3.py` (**46.842 B, 1.061 baris LF, CR=0, tanpa BOM**, SHA-256 `339cf43ec502c7120b4d2c4420a21e6d7319f8818de0548ce8ecaf101577d7a3`) dan `skrip/eval_ronde_v3.py.sha256` (**83 B, berakhiran LF**: 64+2+16+1; SHA-256 sidecar `fa53f8b772697d0ccc24ea37348a3ce38f1573552a1473e746cfcfa18b94aec6`). Tinjauan `@reviewer` **putaran 3 = SIAP BEKU** (0 bug validitas; 3 catatan opsional; hash/byte/git diverifikasi ulang di Host oleh Pembimbing 20 Des 2026). **D7 aktif:** setelah data H0' dilihat, perubahan apa pun pada parser = **DEVIASI** dan hasilnya wajib dilabeli "post-hoc". **Koreksi aritmetika tinjauan:** sidecar 83 B = 64+2+16+1 **dengan** LF akhir (bukan "64+2+17 tanpa LF"); byte terakhir `0x0A` terverifikasi. **Jalur minimum Host pra-H0' selesai; tersisa 2 gate hari-H:** (a) `subtes_sumber=art_manifest` + sha256 manifest `9768c9a47f37c5c36e8240a0f8acaed03e4edf591639e068fc65b7c80e2b90f1`; (b) kanari berpasangan tertaut ID sama, lulus sebelum marker START.
2. **Rekam jejak commit:** paket bukti sebelumnya = `55820a1` (`bukti/H0_18des_D-H0-7/`, 17 berkas, 1.890 baris tambahan, hash cocok `SHA256SUMS.txt`); `K-02b` tetap **OPEN**; H0' **belum dijadwalkan/dijalankan** (izin ronde/flush/restart = kewenangan Peneliti; Canon §2). Baris header "Sinkron terakhir" (baris 4) tidak diubah pada commit ini sesuai instruksi; status berlaku = entri ini.
3. **Keterbatasan & cek manual Checkpoint J (dari putaran 3 Reviewer; wajib masuk Bab keterbatasan):** (i) `SKOR=TIDAK SAH / TIDAK DIHITUNG` **tetap keluar dengan exit code 0** — pembacaan otomatis wajib memeriksa teks keluaran, bukan hanya exit code; (ii) `jendela.tsv` **tidak gagal-keras** bila memuat fase campur (hanya mencetak `kolom_fase` vs `--fase`; gejala `unit=n` anomali); (iii) `audit_enabled=0` dan `bukti_telemetri=TIDAK TERBUKTI` hanya `[PERINGATAN]` (bukan gate), dan `tz_err` "dilaporkan, tidak menahan skor" — cek manual wajib: `--archives` diberikan, `audit_enabled=1`, `TERBUKTI` semua iterasi, `tz_err=0`; (iv) filter agen `[D4-AGEN]` (`--agent-id` 001 / `--agent-name` target-server-01; alert manager `000` dilaporkan terpisah) adalah **deklarasi operasional eksplisit**, bukan turunan literal `PRAREGISTRASI_H0` §2.4 baris 31.
4. **Catatan operasional CRLF (Windows):** `git add` memunculkan peringatan LF→CRLF karena `skrip/eval_ronde_v3.py` dan `.sha256` belum tercakup `-text` di `.gitattributes`; **blob repo tetap LF byte-identik** (`eval_ronde_v3.py` blob 46.842 B sha256 `339cf43e…7d7a3`; sidecar blob 83 B). Hindari `git checkout`/`restore` di Windows; verifikasi blob lewat `cmd /c "git show d21b6bf:skrip/eval_ronde_v3.py.sha256"` (bukan file working tree). Menambah `-text` untuk kedua path = perubahan `.gitattributes` (di luar izin tugas ini; usul terpisah bila dikehendaki).
5. **Errata redaksi bertanggal (tanpa mengubah berkas sumber):** (a) `USULAN_RONDE_H0_2026-12-18.md:173` menulis invokasi `EXECVE 3624` epoch `1797601543.892`; aktualnya `.892` = **serial 3614** (`sudo`), sedangkan **serial 3624** (`bash`) = `1797601543.916` (selisih 24 ms; margin tunggu 120 dtk terhadap ≈9–10 dtk preflight+wordlist tetap >10×); rujukan benar: `BAHAN_SALINAN_H0_18DES_20261219.md:11-13`. (b) Kalimat lama "metrik gabungan N=20 … pelengkap, post-hoc" di `SINKRON_PENULISAN.md:56` dan `CATATAN_PEMBIMBING_2026-12-19_D-H0-7.md:36` (#6) adalah **residu historis** dan **dilarang dikutip terpisah** karena klaim N=20 sudah **ditarik** (lihat review D-H0-7); tidak dihapus dari berkas.

### 3.1 Hash dokumen acuan H0 (versi final 18 Des 2026; dihitung dari berkas di commit ini)

| Berkas | sha256 | Status |
|---|---|---|
| `LEDGER.md` | `5a9778a7d9ef6b93dd1d200a41f0c539a76a2aa614f035f1cfaab46d88f194e1` | **D-H0-7 ditambahkan `CLOSED` 19 Des 2026** (teks review §2.3 + kualifikasi Fase 2 = jejak forensik + jalur 06–10); K-02b tetap `OPEN` dengan rujukan D-H0-7/Opsi B; status lain tidak diubah |
| `PRAREGISTRASI_H0_2026-12-18.md` | `4f728669e3d1a1d0ce0c4019779c2d0b1137e790727f87fdbf6ef7738a387ce1` | amandemen kedua + ketiga; belum ada angka H0 |
| `USULAN_PREFLIGHT_H0_2026-12-18.md` | `753fd7951ee124be53800c9939fac102f0a3fecf2a532250a98dc82f09960fae` | usulan; **belum disetujui/dijalankan**; revisi 19 Des (izin M7 = **izin tertulis Peneliti** setelah tinjauan Supervisor, Canon §2). Hash 18 Des (`33764023…7d22b60`) digantikan. |
| `USULAN_RONDE_H0_2026-12-18.md` | `a628326773767e819a1f926c7e162d605f4d6bdbdfcf2ffe215dd2313cc358e2` | usulan; **belum disetujui/dijalankan**; revisi 19 Des: header D-H0-7, §5a dipecah **5a.1 cek awal** (`subtes_sumber` + sha256 manifest + `f3_iter1.cmd` memuat `Invoke-AtomicTest`) dan **5a.2 cek akhir fase** (`execve_kerja_serial` ≈ 490 vs B12; `grep -L` 10 `.cmd` kosong), izin ulang = **izin tertulis Peneliti**, larangan rollback `logall_json` H0→H1, flush+restart sebelum Fase 2 dan Fase 3. Hash 18 Des (`d925a95a…7c9ed`), revisi pertama (`5bb4cccb…c684f`), dan revisi kedua (`d7cd05fc…13aa01`) digantikan. |
| `CATATAN_PEMBIMBING_2026-12-19_D-H0-7.md` | `be92ac10ed8b15e7a27fb58909c150a71d525ed35c74e23c4d005f19af09d003` | catatan deviasi D-H0-7 (19 Des); sebab di luar fakta EXECVE `3624` tidak ditebak; *shadowing* auditd `[VERIFIKASI]`; pembanding B12 |
| `BAHAN_SALINAN_H0_18DES_20261219.md` | `9bf3c17c55ca45fd2708681e11eab33479a423408a1509fb141fe397d72f21b0` | baris mentah read-only (EXECVE `3614`/`3620`/`3624` + 2 alert `18:15:44`) untuk disalin **Peneliti** ke `bukti/H0_18des_D-H0-7/` |
| `catatan/review_2026-12-19_D-H0-7.md` | `590d56a8d3f33947fd3658f5e5f1702e50178d05203530238e7361aff2f70cde` | review Reviewer (19 Des); usul D-H0-7 `CLOSED` **bersyarat**; belum ditutup di `LEDGER.md` |
| `catatan/review_2026-12-19_bukti_D-H0-7.md` | `b1b44fbecd5895517ae6ffea0381eb3aad31fb2de4dae4798b4218b3be47d951` | review Reviewer paket `bukti/H0_18des_D-H0-7/` (19 Des): fakta D-H0-7 cukup secara teknis; **secara prosedural belum** (salin `eval_H0_lengkap` + `CATATAN_DEVIASI` ke `bukti/`, baris `LEDGER.md` belum ada); Fase 2 "valid sebagai pengukuran fase" **bersyarat** (M4 `sudo`, K1, `[TELEMETRI]`, 15 baris alert); E-FP-311=0 konstruksi; CI subkelas n=5; deklarasi parser perlu 8 butir tambahan |
| `skrip/eval_ronde_v3.py` (+ `.sha256`) | `339cf43ec502c7120b4d2c4420a21e6d7319f8818de0548ce8ecaf101577d7a3` | **DIBEKUKAN pra-H0'** di commit `d21b6bf` (20 Des 2026): 46.842 B, 1.061 baris LF, CR=0, tanpa BOM; sidecar 83 B (berakhiran LF, 64+2+16+1; SHA-256 sidecar `fa53f8b772697d0ccc24ea37348a3ce38f1573552a1473e746cfcfa18b94aec6`); `@reviewer` putaran 3 = **SIAP BEKU**; D7 aktif (setelah data H0' dilihat, perubahan apa pun = deviasi + wajib "post-hoc") |

Catatan: hash ini berlaku untuk versi berkas sesudah commit ini; bila berkas diubah lagi (amandemen bertanggal), hash baru dicatat di commit perubahan itu. Skrip `skrip/ronde_v3.sh` sha256 `8061705f…690e7` dan manifest `skrip/art_manifest_fase3.txt` sha256 `9768c9a4…b90f1` tidak berubah.

---

## 4. Pemetaan istilah

| Istilah di Canon/ledger/catatan | Arti di skripsi |
|---|---|
| "Bab IV" | **Bab 3 Hasil dan Pembahasan** (dikonfirmasi Peneliti 18 Des 2026) |
| "unit" | Satu iterasi; 10 iterasi per fase |
| "ronde" | Satu hari kalender eksekusi |
| "B12" / "R1/R2" / "H0/H1" | B12 = baseline ulang 12 Des (Fase 3 saja); R1/R2 = design-set; H0/H1 = hold-out. Sebutan lama "r2" diganti "B12" (tidak dipakai); **path arsip historis** (mis. `bukti/fase3_20261212_r2/`, `bukti/wazuh_logtest_r2_20261212.txt`) dipertahankan apa adanya. |
