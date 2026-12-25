# DRAF RINGKASAN HASIL RONDE FINAL — Arm D (`r4`) vs Arm T (`r2`) (25 Desember 2026)

**Status:** **DRAF HASIL (SIAP TINJAU PENELITI/SUPERVISOR)** — disusun oleh Pembimbing berdasarkan bukti mentah terverifikasi dan laporan audit formal Reviewer (`catatan/review_2026-12-25_ronde_final.md`, SHA-256 `dae8f90cc434c350cce02016514755e6f98e31dc08aa4efd4885a80abfbcdeef`, berlabel `[DEVIASI ALAT: Reviewer via Antigravity]`).  
**Dasar beku:** `DRAF_PRAREG_RONDE_FINAL_2026-12-24.md` (commit beku `5d28459`, SHA-256 `51fb3fef918b1c44a3f0e11b8fdc7a91a9f6e7111a9509e96419c76252d997d7`), parser tunggal beku `skrip/eval_ronde_v4.py` (`STATUS_BEKU = True`, SHA-256 `2b4f4a0e747cc4050fa43d45395c740632becf61ca60623d49062ad8d0b0357a`), pembanding `skrip/bandingkan_D_T.py` (SHA-256 `10387fe3...2371922`), dan runner `skrip/ronde_v3.sh` v3.1 (SHA-256 `8061705f...8690e7`).  
**Larangan klaim:** Draf ini **tidak** mengubah berkas beku, `data/`, `bukti/`, maupun `LEDGER.md`. Tidak ada status `CLOSED`/`SAH`/`LULUS` pada `LEDGER.md` yang lahir otomatis dari draf ini.

---

## 1. Verdict Ringkas Evaluasi Ronde Final

1. **Pasangan utama (`armD_20261225_r4` vs `armT_20261225_r2`):** **LAYAK DIPAKAI DENGAN CATATAN DEVIASI PROTOKOL & PAGAR KLAIM** (verdict Reviewer di `catatan/review_2026-12-25_ronde_final.md` §1). Seluruh **4/4 fase** lulus gerbang parser beku `eval_ronde_v4.py` (`status=DIHITUNG`, `status_beku=True`, `telemetri_terbukti=True` pada 40/40 iterasi per arm, `markers_status=COCOK`, `alert_tak_teratribusi=0`, `json_err=0`, `tz_err=0`) dan perbandingan `bandingkan_DT_r4_vs_r2.txt` keluar kode **`0`**.
2. **Arsip `armT_20261225_r1`:** **DISIMPAN UTUH SEBAGAI BUKTI ANTI-SELEKSI HASIL** (3/4 fase valid dengan skor identik terhadap `armT_r2`; Fase 4 iterasi 6 ditahan oleh `bandingkan_DT_r4_vs_r1.txt` kode keluar `1` akibat `telemetri_terbukti=False`).

---

## 2. Identitas Berkas & Integritas Arsip

Seluruh 9 tarball pada `arsip_ronde_final/SHA256SUMS_armD_r4_armT_r1_20261225.txt` (6/6) dan `arsip_ronde_final/SHA256SUMS_armT_r2_20261225.txt` (3/3), 6 sidecar `eval_*.{json,txt}.sha256`, serta berkas beku commit `5d28459` diverifikasi **100% cocok** oleh Reviewer (`catatan/review_2026-12-25_ronde_final.md` §2):

| Objek | Jalur Berkas | SHA-256 | Catatan |
|---|---|---|---|
| Eval JSON Arm D (`r4`) | `arsip_ronde_final/armD_20261225_r4/eval_armD_20261225_r4.json` | `0450b274dd80c6211047cfd2238eab2db0fbc0deb3e44be47adc4fa6802e88f3` | `STATUS_BEKU=True`, 4/4 `DIHITUNG` |
| Eval JSON Arm T (`r2`) | `arsip_ronde_final/armT_20261225_r2/eval_armT_20261225_r2.json` | `a58e296e2563e66b077474881bfbd24e251aa74f8f946c880bb14e26462ad86f` | `STATUS_BEKU=True`, 4/4 `DIHITUNG` |
| Pembanding Utama (`r4 vs r2`) | `arsip_ronde_final/armT_20261225_r2/bandingkan_DT_r4_vs_r2.txt` | `d9be12df1d127a82e12ce572b184eae0019bcb9ec62b994f82d78b4ea820c344` | EXIT `0` (4/4 fase dibandingkan) |
| Eval JSON Arm T (`r1`, arsip deviasi) | `arsip_ronde_final/armT_20261225_r1/eval_armT_20261225_r1.json` | `614303d64222983619bc95f9c19615edc6febb01e8ca88e4debb66a44b89eb8f` | F1–F3 identik `r2`; F4 iter 6 `telemetri=False` |
| Pembanding `r4 vs r1` | `arsip_ronde_final/armT_20261225_r1/bandingkan_DT_r4_vs_r1.txt` | `18a217f1b567f1ef659fa99ac14a177de1f35669a31c099f8c3a5d5b4f1ca9fe` | EXIT `1` (F4 ditahan; disimpan utuh) |
| Laporan Audit Reviewer | `catatan/review_2026-12-25_ronde_final.md` | `dae8f90cc434c350cce02016514755e6f98e31dc08aa4efd4885a80abfbcdeef` | `[DEVIASI ALAT: Reviewer via Antigravity]` |

Parameter evaluasi terkunci identik pada D dan T: `--level 5 --mitre-mode strict --pad-start 0 --pad-end 5 --pad-tele-start 0 --pad-tele-end 0 --agent-id 001 --agent-name target-server-01 --n-harap 10`; lingkungan eksekusi: AMD-V 4 vCPU, 25 Desember 2026 (`ossec.conf` identik `2a5ce511...` dengan `<logall_json>yes</logall_json>`; `local_rules.xml` Arm T bit-identik `5938839b...` dengan `rules/armT_local_rules_DRAF_2026-12-23.xml`).

---

## 3. Hasil Utama 4 Fase (`armD_r4` vs `armT_r2`)

Rujukan langsung: `arsip_ronde_final/armT_20261225_r2/bandingkan_DT_r4_vs_r2.txt` (baris 8–52) dan verifikasi hitung ulang independen pada `catatan/review_2026-12-25_ronde_final.md` §3.1.

| Fase / Subkelas | Metrik | Arm D (`r4`) | CI Wilson 95% D | Arm T (`r2`) | CI Wilson 95% T | Selisih `T - D` | CI Newcombe 95% | Aturan Klaim (§4.3) |
|---|---|---:|---|---:|---|---:|---|---|
| **Fase 1** — `T1110.001` (`n=10`) | Recall | `10/10` (`100,0%`) | `[72,2; 100,0]%` | `10/10` (`100,0%`) | `[72,2; 100,0]%` | `+0,0 pp` | `[-27,8; +27,8] pp` | **TIDAK-DIPENUHI** (`[KLAIM-TIDAK-DIPENUHI]`) |
| **Fase 2** — `BENIGN` Total (`n=10`) | FPR | `5/10` (`50,0%`) | `[23,7; 76,3]%` | `0/10` (`0,0%`) | `[0,0; 27,8]%` | `-50,0 pp` | `[-76,3; -11,7] pp` | **TIDAK-DIPENUHI** *(Wilson tumpang tindih `23,7–27,8%`)* |
| └─ `B_murni` (`n=5`) | FPR | `0/5` (`0,0%`) | `[0,0; 43,4]%` | `0/5` (`0,0%`) | `[0,0; 43,4]%` | `+0,0 pp` | `[-43,4; +43,4] pp` | **TIDAK-DIPENUHI** |
| └─ `B_near_miss` (`n=5`) | FPR | `5/5` (`100,0%`) | `[56,6; 100,0]%` | `0/5` (`0,0%`) | `[0,0; 43,4]%` | **`-100,0 pp`** | `[-100,0; -38,6] pp` | **DIPENUHI** *(efek konstruksi level 4 `5760`/`5503`)* |
| **Fase 3** — `T1059.004` (`n=10`) | Recall | `0/10` (`0,0%`) | `[0,0; 27,8]%` | `10/10` (`100,0%`) | `[72,2; 100,0]%` | **`+100,0 pp`** | `[+60,8; +100,0] pp` | **DIPENUHI** *(terbatas subset `n=10`)* |
| **Fase 4** — `T1046` (`n=10`) | Recall | `0/10` (`0,0%`) | `[0,0; 27,8]%` | `10/10` (`100,0%`) | `[72,2; 100,0]%` | **`+100,0 pp`** | `[+60,8; +100,0] pp` | **DIPENUHI** *(terbatas subset `n=10`)* |

### Ringkasan Endpoint Sekunder & Atribusi Rule
- **Fase 1 (`T1110.001`):** Tidak ada klaim perubahan recall (`+0,0 pp`). Perbedaan teramati adalah pergeseran sumber TP dari 100% bawaan pada Arm D (`5760` = 5/iter + `5503` = 4/iter; total 90 alert level >= 5) menjadi 100% kustom pada Arm T (`100320` = 1/iter; total 10 alert level >= 5, disertai sub-ambang `5760/L4` = 4/iter dan `5503/L4` = 4/iter; `bising_lintas_teknik = 0`). Pada iterasi yang bertanda diagnostik `KURANG` (`total=4` di `[t0..t1+0]`, yakni iter 5 & 10 di `armD_r4` dan iter 1 & 5 di `armT_r2`), forensik Reviewer memastikan event ke-5 masuk di padding `(t1..t1+5]`; namun risiko margin 0 (`--hydra-attempts 5` vs `frequency="5"`, `K-07 OPEN`) tetap menjadi keterbatasan.
- **Fase 2 (`BENIGN`):**
  - Pada tingkat total `n=10`, FPR Arm D `5/10` vs Arm T `0/10` dilaporkan **deskriptif** (`[KLAIM-TIDAK-DIPENUHI]` karena tumpang tindih CI Wilson `23,7%–27,8%`, meski CI Newcombe `[-76,3; -11,7] pp` tidak memuat 0).
  - Pada subkelas `B_near_miss` (`n=5`), penurunan `5/5` -> `0/5` memenuhi kedua syarat CI (`DIPENUHI`), tetapi **wajib disertai keterangan efek konstruksi**: 15 alert FP level >= 5 di Arm D (`10x 5760/L5` + `5x 5503/L5`) masih muncul identik di Arm T sebagai **15 alert sub-ambang level 4** (`10x 5760/L4` + `5x 5503/L4`).
  - **`E-FP-311` (`100311` pada BENIGN):** Arm D `0/5` (`B_murni`) & `0/5` (`B_near_miss`) — **0 secara konstruksi** (rule tidak ada di ruleset default); Arm T `0/5` (`B_murni`, CI `[0,0; 43,4]%`) & `0/5` (`B_near_miss`, CI `[0,0; 43,4]%`), dengan sub-ambang `100310/L3` = `25` (`B_murni`) dan `36` (`B_near_miss`).
- **Fase 3 (`T1059.004`):** Arm D `0/10` vs Arm T `10/10` (`TP_kustom=10` melalui `100311` = 1 alert/iter + sub-ambang `100310/L3` = 15/iter; `bising_lintas_teknik=0`; beban identik `execve_kerja_serial=490`, manifest `9768c9a4...`). Munculnya tepat 1 alert `100311`/iterasi dicatat deskriptif dan **tidak** menutup `K-12`.
- **Fase 4 (`T1046`):** Arm D `0/10` vs Arm T `10/10` (`TP_kustom=10` melalui `100211` = 1 alert/iter + sub-ambang `100210/L3` = 119/iter; `bising_lintas_teknik=0`; `119 + 1 = 120` sesuai `--limit-burst 120` `IPT-SCAN-IN`). Di sisi target `ipt=120` pada 10/10 iterasi (`SATURASI_LIMITER` wajar pada 10/10 iterasi `armD_r4` dan 8/10 iterasi `armT_r2`; iterasi 1 & 7 `armT_r2` mencatat `48` & `53` di `[t0..t1+0]` + `72` & `67` di `(t1..t1+5]` dengan jeda maks `+0,075 dtk`).

---

## 4. Transparansi Deviasi Protokol & Butir `[VERIFIKASI]`

Seluruh deviasi yang teramati dari audit mentah (`catatan/review_2026-12-25_ronde_final.md` §4) **wajib dicantumkan secara terbuka** di Bab III/IV skripsi:

1. **Pengulangan penuh Arm T (`armT_r1 -> armT_r2`, anti-seleksi hasil):** Pada `armT_r1`, Fase 1–3 valid dan identik dengan `armT_r2` (`10/10`, `0/10`, `10/10`), namun Fase 4 iterasi 6 gagal gerbang `telemetri_terbukti=False` (`ipt=0` pada `[t0..t1+0]`, sehingga `bandingkan_DT_r4_vs_r1.txt` keluar kode `1`). Forensik atas `archives.json` membuktikan 120/120 record `IPT-SCAN-IN IN=` sebenarnya tiba utuh di manager pada `+0,532..+0,649 dtk` sesudah integer `t1` (memicu `100211` di `[t0..t1+5]`). Peneliti mempertahankan berkas beku tanpa mengubah `pad_tele_end`, mengulang penuh Arm T menjadi `armT_r2` di hari yang sama, dan menyimpan arsip `armT_r1` secara utuh.
2. **Urutan fase `1 -> 2 -> 3 -> 4` (bukan `2 -> 1 -> 3 -> 4`):** Eksekusi `--fase all` pada ketiga arm berjalan berurutan `1 -> 2 -> 3 -> 4` (identik di D dan T sehingga keterbandingan tetap terjaga, tetapi tetap deviasi dari teks pra-registrasi §2).
3. **Tanpa *flush state* (`restart wazuh-manager + 60 dtk`) antar fase:** Jeda antar fase pada `jendela.tsv` hanya 3–4 detik dan `0` event `rule 502` selama ronde. Potensi limpahan (*carryover*) Fase 1 -> Fase 2 diperiksa Reviewer: 5 iterasi awal Fase 2 adalah `B_murni` (~20 menit, `0` alert level >= 5 di D & T), melampaui seluruh *timeframe* rule korelasi (`30–240 dtk`) sebelum `B_near_miss` dimulai; tidak ada alert limpahan teramati.
4. **Preflight `ruleset_manager LEWAT` & bentuk `local_rules.xml` Arm D:** `RONDE_V3_HARAP_RULES_SHA` tidak disetel (`18/19` lulus, `1` lewat); pembuktian ruleset bertumpu pada SHA-256 snapshot manager pasca-ronde. Arm D memakai placeholder `local_rules.xml` 248 B berisi rule `100001` level 0 (`0 hit` di `alerts.json`, setara fungsional dengan ruleset default).
5. **Butir kelengkapan bukti operasional yang masih `[VERIFIKASI]` (§4.3 laporan Reviewer):**
   - `[VERIFIKASI]` Log `journalctl` pasca-ronde §7.8 (`2026-12-25 10:30–20:45+0800`) dari manager & target (cek awal sesi bersih tercatat pukul `02:16+0800`).
   - `[VERIFIKASI]` Log `df -h` manager & hash `ossec.conf` pra-`armD_r4` (snapshot pasca-ronde ketiga arm identik `2a5ce511...`).
   - `[VERIFIKASI]` Berkas bukti kanari segar per fase (§5 butir 6).
   - `[VERIFIKASI]` Catatan ringkas alasan pengulangan arsip awal `armD_20261225` dan `armD_20261225_r2` sebelum `armD_r4`.
   *(Bila bukti operasional tersebut tidak tersimpan, catat jujur sebagai celah bukti operasional di Bab III/IV tanpa mengklaim terpenuhi.)*

---

## 5. Pagar Klaim Wajib & Status `LEDGER.md`

1. **Batas klaim (§6 pra-reg & Canon §8):** Evaluasi terkontrol pada **4 skenario dengan `n=10` (subkelas `n=5`) di lingkungan lab ini** — **bukan generalisasi produksi** dan **bukan hold-out murni H0/H1**. Risiko *overfitting* (Canon §8 butir 8), efek konstruksi penurunan level 4 `5760`/`5503`, perbedaan beban Fase 4 terhadap baseline 26 Nov (`nmap` loopback vs ART T1046 #12), saturasi rate limiter `iptables`, dan `logall_json=yes` vs `no` (26 Nov) wajib ditulis eksplisit.
2. **Larangan penggabungan & metrik tak dipra-registrasi:** Data Ronde Final **tidak digabung** dengan 26 Nov (`T1059.004 = TERCEMAR-TELEMETRI`), B12 (`fase3_20261212_r2`), H0U, H1, maupun EXT-0/EXT-1; dilarang menghitung rasio gabungan `30:10`, presisi, F1, atau akurasi.
3. **Status `LEDGER.md`:** Seluruh item `OPEN` (`K-02b`, `K-03`, `K-04`, `K-05`, `K-06`, `K-07`, `K-08`, `K-09`, `K-10`, `K-11`, `K-11b`, `K-12`) **tetap `OPEN`**. Catatan sinkronisasi kecil: `D-H0-7` sudah berstatus `CLOSED` di `LEDGER.md` sejak 19 Des 2026. Setiap pembaruan `LEDGER.md` menunggu tinjauan dokumen ini dan izin terpisah dari Peneliti.
