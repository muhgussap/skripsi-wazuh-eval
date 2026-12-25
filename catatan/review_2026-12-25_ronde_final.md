[DEVIASI ALAT: Reviewer via Antigravity]

# Audit Formal Ronde Final — Arm D (`r4`) vs Arm T (`r2`) dan Posisi Arm T (`r1`)

**Tanggal audit:** 25 Desember 2026  
**Peran:** Reviewer (Analis Validitas Metodologi, read-only; pengganti Reviewer OpenCode dengan label deviasi wajib)  
**Rujukan kanon & pra-registrasi beku:** `PROJECT_CANON.md`, `LEDGER.md`, `DRAF_PRAREG_RONDE_FINAL_2026-12-24.md` (commit beku `5d28459`, 25 Des 2026 02:23:10 +0800), `AGENTS_REVIEWER.md`  
**Objek audit:** berkas mentah pada `arsip_ronde_final/` (`armD_20261225_r4`, `armT_20261225_r1`, `armT_20261225_r2`, dan dua berkas `SHA256SUMS_*.txt`)

---

## 1. Verdict Audit Formal

1. **Pasangan utama `armD_20261225_r4` vs `armT_20261225_r2` (4/4 fase, `bandingkan_D_T.py` EXIT `0`):** **LAYAK DIPAKAI SEBAGAI HASIL EVALUASI TERKONTROL DENGAN CATATAN DEVIASI PROTOKOL & PAGAR KLAIM.**
   - Seluruh gerbang validitas parser tunggal beku `skrip/eval_ronde_v4.py` (`STATUS_BEKU = True`, sha256 `2b4f4a0e...0357a`) terpenuhi 4/4 fase pada kedua arm (`status=DIHITUNG`, `telemetri_terbukti=True` 40/40 iterasi per arm, `alert_tak_teratribusi=0`, `json_err=0`, `tz_err=0`, `markers_status=COCOK`, `subtes_sumber=art_manifest` dengan sha256 cocok, parameter D vs T identik).
   - Seluruh 9 tarball arsip dan 6 sidecar `.sha256` cocok 100% saat diverifikasi ulang langsung dari disk; tidak ada perubahan berkas beku sejak commit `5d28459` (`git diff 5d28459` kosong).
   - Kelayakan ini **bersyarat pada pencantuman jujur** seluruh deviasi protokol (§4), verifikasi butir guardrail §7.8 yang belum tersimpan pasca-ronde (`[VERIFIKASI]`, §4.3), dan kepatuhan ketat terhadap pagar klaim §6 (§5). Laporan ini **bukan** penetapan `CLOSED`/`SAH`/`LULUS` pada `LEDGER.md`.
2. **Arsip `armT_20261225_r1` (3/4 fase valid, `bandingkan_D_T.py` EXIT `1`):** **TIDAK DIPAKAI SEBAGAI PASANGAN FINAL 4-FASE; WAJIB DISIMPAN UTUH SEBAGAI BUKTI TRANSPARANSI ANTI-SELEKSI HASIL.**
   - Fase 1, Fase 2, dan Fase 3 pada `armT_r1` memenuhi seluruh gerbang validitas dan menghasilkan skor identik dengan `armT_r2` (`10/10`, `0/10`, `10/10`).
   - Fase 4 (`T1046`) ditahan secara otomatis oleh `bandingkan_D_T.py` (`EXIT 1`) karena `telemetri_terbukti=False` pada iterasi 6 (jendela telemetri `[t0..t1+0]` mencatat `ipt=0`). Bukti forensik langsung atas `archives.json` membuktikan 120/120 record `IPT-SCAN-IN IN=` sebenarnya tiba utuh di manager pada `+0,532` s.d. `+0,649` dtk sesudah integer `t1` (§4.1).

---

## 2. Verifikasi Hash & Integritas Arsip (Langsung dari Disk)

Seluruh berkas mentah diverifikasi langsung menggunakan SHA-256 pada 25 Desember 2026 terhadap daftar checksum, sidecar `.sha256`, dan commit beku `5d28459`.

### 2.1 Tarball Arsip (`SHA256SUMS_*.txt`)

| Sumber Daftar | Berkas Tarball | Ukuran (B) | SHA-256 Terhitung | Status |
|---|---|---:|---|---|
| `SHA256SUMS_armD_r4_armT_r1_20261225.txt` (`331f53da...`) | `armD_20261225_r4/audit_backup_armD_20261225_r4.tar.gz` | 2.230.078 | `e60f54736db1dd1f3770c03266038839f468c85bf937fc2805f5e3ffea349f45` | COCOK |
| `SHA256SUMS_armD_r4_armT_r1_20261225.txt` | `armD_20261225_r4/manager_armD_20261225_r4_snap.tar.gz` | 5.241.129 | `08878a1c5c8b79933d24d09232bb6b71bf3ff9b0a8221a52f54bcc30e3872702` | COCOK |
| `SHA256SUMS_armD_r4_armT_r1_20261225.txt` | `armD_20261225_r4/ronde_final_armD_20261225_r4.tar.gz` | 21.625 | `52ce11fdce136914b495180f8c43755afd9ee1796943975a5a89f787cc5ea585` | COCOK |
| `SHA256SUMS_armD_r4_armT_r1_20261225.txt` | `armT_20261225_r1/audit_backup_armT_20261225_r1.tar.gz` | 2.589.149 | `09833a04ea2eff9645bbd3a97dd2b6463add615c9854dd06c8288be2c1f7018a` | COCOK |
| `SHA256SUMS_armD_r4_armT_r1_20261225.txt` | `armT_20261225_r1/manager_armT_20261225_r1_snap.tar.gz` | 6.811.811 | `fe27834eb297ae29c48cc691062f51dcb1b9617c516ff2b8d94ccaa3264ab8a5` | COCOK |
| `SHA256SUMS_armD_r4_armT_r1_20261225.txt` | `armT_20261225_r1/ronde_final_armT_20261225_r1.tar.gz` | 21.718 | `54dd7cfbb7e443190f12ede63fa22d25233310c5d95ad64fa7934d2681351b66` | COCOK |
| `SHA256SUMS_armT_r2_20261225.txt` (`3fe7e458...`) | `armT_20261225_r2/audit_backup_armT_20261225_r2.tar.gz` | 2.471.648 | `85dd58829e16f0d1b27ea488135ee45699214eebb9cd6092bcf914348c371780` | COCOK |
| `SHA256SUMS_armT_r2_20261225.txt` | `armT_20261225_r2/manager_armT_20261225_r2_snap.tar.gz` | 8.651.999 | `a05df74e209b0b4327b07e9ea737b616173e275e9281b435450ff07366484c57` | COCOK |
| `SHA256SUMS_armT_r2_20261225.txt` | `armT_20261225_r2/ronde_final_armT_20261225_r2.tar.gz` | 21.851 | `11e7f64f49b9399efd439094527dcdb18a0c35d34f5462548ad202dac8a7b04f` | COCOK |

### 2.2 Keluaran Evaluasi, Pembanding, Konfigurasi Ekstrak, dan Berkas Beku (`5d28459`)

| Kategori | Berkas | Ukuran (B) | SHA-256 Terhitung | Verifikasi |
|---|---|---:|---|---|
| Eval JSON (`armD_r4`) | `armD_20261225_r4/eval_armD_20261225_r4.json` | 20.972 | `0450b274dd80c6211047cfd2238eab2db0fbc0deb3e44be47adc4fa6802e88f3` | COCOK sidecar & `bandingkan` |
| Eval TXT (`armD_r4`) | `armD_20261225_r4/eval_armD_20261225_r4.txt` | 176.496 | `816808064e6efe80060bfe2075b6442c3804cda2f7631311ddbed9c725141f52` | COCOK sidecar |
| Eval JSON (`armT_r1`) | `armT_20261225_r1/eval_armT_20261225_r1.json` | 23.446 | `614303d64222983619bc95f9c19615edc6febb01e8ca88e4debb66a44b89eb8f` | COCOK sidecar & `bandingkan` |
| Eval TXT (`armT_r1`) | `armT_20261225_r1/eval_armT_20261225_r1.txt` | 200.659 | `133d4bac927e1440d0da1a5b92e86a91766d0363bf1df15dc23e25497a2bd12e` | COCOK sidecar |
| Pembanding (`r4 vs r1`) | `armT_20261225_r1/bandingkan_DT_r4_vs_r1.txt` | 2.592 | `18a217f1b567f1ef659fa99ac14a177de1f35669a31c099f8c3a5d5b4f1ca9fe` | Repro EXIT `1` terverifikasi |
| Eval JSON (`armT_r2`) | `armT_20261225_r2/eval_armT_20261225_r2.json` | 23.328 | `a58e296e2563e66b077474881bfbd24e251aa74f8f946c880bb14e26462ad86f` | COCOK sidecar & `bandingkan` |
| Eval TXT (`armT_r2`) | `armT_20261225_r2/eval_armT_20261225_r2.txt` | 227.421 | `5076faf5f019f299c1733dca294c9d41a842290d5dfb94db6acdc66c5157a197` | COCOK sidecar |
| Pembanding (`r4 vs r2`) | `armT_20261225_r2/bandingkan_DT_r4_vs_r2.txt` | 2.808 | `d9be12df1d127a82e12ce572b184eae0019bcb9ec62b994f82d78b4ea820c344` | Repro EXIT `0` terverifikasi |
| `ossec.conf` (3 arm) | `ekstrak/var/ossec/etc/ossec.conf` (`r4`, `r1`, `r2`) | 9.558 | `2a5ce5111f68033613c15d591e74f980c3e78f607e1cf685dbd86a815a2404a9` | IDENTIK 3 arm; `<logall_json>yes</logall_json>` |
| `local_rules.xml` (`r4`) | `armD_r4/.../local_rules.xml` | 248 | `9f3189445df38ca4d6c22c4a8a73524e5941e6c4d2e4963740716e5582025858` | Placeholder lvl 0 (`100001`), 0 hit |
| `local_rules.xml` (`r1`/`r2`) | `armT_r1` & `armT_r2/.../local_rules.xml` | 3.471 | `5938839b81ce958561be738db384d5f7e7322912b2e8f48f9305266c933fef60` | BIT-IDENTIK rule beku `rules/armT_local_rules_DRAF_2026-12-23.xml` |
| Parser beku (`5d28459`) | `skrip/eval_ronde_v4.py` (`STATUS_BEKU=True`) | 75.018 | `2b4f4a0e747cc4050fa43d45395c740632becf61ca60623d49062ad8d0b0357a` | COCOK sidecar & `5d28459` |
| Pembanding (`5d28459`) | `skrip/bandingkan_D_T.py` | 12.527 | `10387fe3ecace7b52503f65501eb747d15c48510e2f4470f05b8284a22371922` | COCOK `5d28459` |
| Runner beku | `skrip/ronde_v3.sh` (v3.1) | 49.634 | `8061705f9139aafc4542dba77e9575c9a48bd0bf07da92ae6897a8064c8690e7` | COCOK `prov_ringkas.txt` 3 arm |
| Manifest Fase 3 | `skrip/art_manifest_fase3.txt` | 6.718 | `9768c9a47f37c5c36e8240a0f8acaed03e4edf591639e068fc65b7c80e2b90f1` | COCOK `bukti_ronde_v3.txt` 3 arm |
| Pra-reg beku (`5d28459`) | `DRAF_PRAREG_RONDE_FINAL_2026-12-24.md` | 28.322 | `51fb3fef918b1c44a3f0e11b8fdc7a91a9f6e7111a9509e96419c76252d997d7` | COCOK sidecar & `5d28459` |

Hash `alerts.json`, `archives.json`, `jendela.tsv`, dan `markers_v3.tsv` di dalam ekstrak ketiga arm juga cocok 100% dengan metadata SHA-256 yang tercatat di masing-masing berkas `eval_*.json`:
- **`armD_r4`:** `alerts.json` = `3a65ab76...dbfdb` (1.462 baris), `archives.json` = `c2c88953...b450f` (118.618 baris), `jendela.tsv` = `451e704c...11064`, `markers_v3.tsv` = `2ba54dbc...636ce`.
- **`armT_r1`:** `alerts.json` = `e5c0b306...8d86c` (3.242 baris), `archives.json` = `921ec8d3...4050c6` (149.017 baris), `jendela.tsv` = `c20fcb67...e88a2`, `markers_v3.tsv` = `1810d582...1b80f0`.
- **`armT_r2`:** `alerts.json` = `3c918d46...1fd35` (5.036 baris), `archives.json` = `65561999...26d6a` (185.267 baris), `jendela.tsv` = `8c3b38dd...e6044`, `markers_v3.tsv` = `bba59596...19208`.

---

## 3. Evaluasi 4 Fase (`armD_r4` vs `armT_r2`, Diverifikasi Ulang Independen)

Semua CI Wilson 95% dan CI Newcombe 95% (metode 10, hybrid score berbasis Wilson) dihitung ulang secara independen oleh Reviewer dan cocok tepat hingga 1 desimal dengan `bandingkan_DT_r4_vs_r2.txt`. Parameter terkunci identik pada D dan T: `--level 5 --mitre-mode strict --pad-start 0 --pad-end 5 --pad-tele-start 0 --pad-tele-end 0 --agent-id 001 --agent-name target-server-01 --n-harap 10`.

### 3.1 Ringkasan Endpoint Utama (D = `armD_r4`, T = `armT_r2`)

| Fase / Subkelas | Metrik | Arm D (`r4`) | CI Wilson 95% D | Arm T (`r2`) | CI Wilson 95% T | Selisih `T - D` | CI Newcombe 95% | Wilson Tumpang Tindih? | Newcombe Memuat 0? | Status Aturan Klaim (§4.3) |
|---|---|---:|---|---:|---|---:|---|---|---|---|
| **F1** `T1110.001` (`n=10`) | Recall | `10/10` (100,0%) | `[72,2; 100,0]%` | `10/10` (100,0%) | `[72,2; 100,0]%` | `+0,0 pp` | `[-27,8; +27,8] pp` | YA | YA | **TIDAK-DIPENUHI** |
| **F2** `BENIGN` total (`n=10`) | FPR | `5/10` (50,0%) | `[23,7; 76,3]%` | `0/10` (0,0%) | `[0,0; 27,8]%` | `-50,0 pp` | `[-76,3; -11,7] pp` | **YA** (`23,7..27,8`) | TIDAK | **TIDAK-DIPENUHI** |
| **F2** `B_murni` (`n=5`) | FPR | `0/5` (0,0%) | `[0,0; 43,4]%` | `0/5` (0,0%) | `[0,0; 43,4]%` | `+0,0 pp` | `[-43,4; +43,4] pp` | YA | YA | **TIDAK-DIPENUHI** |
| **F2** `B_near_miss` (`n=5`) | FPR | `5/5` (100,0%) | `[56,6; 100,0]%` | `0/5` (0,0%) | `[0,0; 43,4]%` | `-100,0 pp` | `[-100,0; -38,6] pp` | TIDAK | TIDAK | **DIPENUHI** *(efek konstruksi lvl 4)* |
| **F3** `T1059.004` (`n=10`) | Recall | `0/10` (0,0%) | `[0,0; 27,8]%` | `10/10` (100,0%) | `[72,2; 100,0]%` | `+100,0 pp` | `[+60,8; +100,0] pp` | TIDAK | TIDAK | **DIPENUHI** *(subset n=10)* |
| **F4** `T1046` (`n=10`) | Recall | `0/10` (0,0%) | `[0,0; 27,8]%` | `10/10` (100,0%) | `[72,2; 100,0]%` | `+100,0 pp` | `[+60,8; +100,0] pp` | TIDAK | TIDAK | **DIPENUHI** *(subset n=10)* |

> **Konsistensi `armT_r1` pada F1–F3:** pada `armT_r1`, skor F1 (`10/10`), F2 total (`0/10`; `B_murni 0/5`, `B_near_miss 0/5`), dan F3 (`10/10`) identik dengan `armT_r2`; blok F4 ditahan oleh `bandingkan_D_T.py` (`EXIT 1`, `telemetri_terbukti=False`).

### 3.2 Analisis Teknis & Forensik per Fase

1. **Fase 1 (`T1110.001` — SSH Brute Force):**
   - **Atribusi rule:** Pada `armD_r4`, `10/10` TP berasal 100% dari rule bawaan (`5760` = 5/iter + `5503` = 4/iter; total 90 alert level >= 5, `0` alert `5551`/`5763`/`40112`, `bising_lintas_teknik = 0`). Pada `armT_r2` (dan `armT_r1`), `10/10` TP berasal 100% dari rule kustom korelasi `100320` (1 alert/iterasi, total 10 alert level >= 5), disertai sub-ambang `5760/L4` = 4/iter dan `5503/L4` = 4/iter (event ke-5 dipromosikan ke `100320`), `bising_lintas_teknik = 0`.
   - **Diagnostik event mentah (`Failed password for`, `--harap-event 5`, D12):** `eval_ronde_v4.py` menandai `KURANG` (`total=4` di `[t0..t1+0]`) pada iterasi `5, 10` (`armD_r4`), iterasi `2–7` (`armT_r1`), dan iterasi `1, 5` (`armT_r2`). Verifikasi forensik langsung atas `archives.json` membuktikan pada **seluruh** iterasi bertanda `KURANG` tersebut, event ke-5 tiba di jendela padding `(t1..t1+5]` (rentang `+0,306` s.d. `+2,100` dtk sesudah integer `t1`), sehingga jumlah aktual pada `[t0..t1+5]` adalah `5/5` di semua 30 iterasi. Meskipun `10/10` tercapai di sini, **risiko margin 0** antara `--hydra-attempts 5` dan `frequency="5"` pada `100320` (`K-07 OPEN`) tetap menjadi keterbatasan yang belum diuji terhadap serangan lebih lambat.
   - **Aturan klaim:** `TIDAK-DIPENUHI` (`+0,0 pp`, `[-27,8; +27,8] pp`). Tidak ada klaim perubahan recall; perbedaan yang teramati adalah pergeseran sumber deteksi dari rule tunggal bawaan (90 alert/sesi) ke rule korelasi kustom `100320` (10 alert/sesi).

2. **Fase 2 (`BENIGN` — `B_murni` n=5 + `B_near_miss` n=5):**
   - **FPR Total (`n=10`):** D `5/10` (`[23,7; 76,3]%`) vs T `0/10` (`[0,0; 27,8]%`), selisih `-50,0 pp` (`[-76,3; -11,7] pp`). Sesuai aturan pra-registrasi §4.3 yang menuntut kedua syarat sekaligus, **aturan klaim `TIDAK-DIPENUHI`** karena CI Wilson 95% D dan T tumpang tindih pada rentang `23,7%–27,8%`. Wajib dilaporkan deskriptif tanpa klaim arah pada tingkat total `n=10`.
   - **`B_murni` (`n=5`, iterasi 1–5):** D `0/5` vs T `0/5`, selisih `+0,0 pp` (`[-43,4; +43,4] pp`), `TIDAK-DIPENUHI`.
   - **`B_near_miss` (`n=5`, iterasi 6–10):** D `5/5` (`[56,6; 100,0]%`) vs T `0/5` (`[0,0; 43,4]%`), selisih `-100,0 pp` (`[-100,0; -38,6] pp`), aturan klaim **`DIPENUHI`**. **Temuan wajib dikutip:** pada Arm D, seluruh 15 alert FP level >= 5 di iterasi 6–10 berasal dari `5760/L5` (2/iter = 10) dan `5503/L5` (1/iter = 5), dengan `0` kemunculan `5551`/`5763`/`40112`. Pada Arm T (`r2` dan `r1`), event yang sama persis tetap memicu **15 alert sub-ambang level 4** pada iterasi 6–10, yakni `5760/L4` (2/iter = 10) dan `5503/L4` (1/iter = 5). Artinya, penurunan `FP` pada `B_near_miss` dari `5/5` menjadi `0/5` adalah **efek konstruksi dari override E2 yang menurunkan level `5760`/`5503` ke level 4** (di bawah ambang evaluasi `level >= 5`), bukan hilangnya event pemicu.
   - **`E-FP-311` (rule `100311` pada Fase 2):** Arm D `0/5` (`B_murni`) dan `0/5` (`B_near_miss`) — **0 secara konstruksi** karena rule `100311` tidak ada di ruleset default. Arm T (`r2` maupun `r1`): `0/5` (`B_murni`, CI `[0,0; 43,4]%`) dan `0/5` (`B_near_miss`, CI `[0,0; 43,4]%`). Sub-ambang `100310/L3` tercatat `25` kali di `B_murni` dan `36` kali di `B_near_miss` (`32` kali pada `armT_r1`), tanpa pernah mencapai ambang `100311` (`8` dalam `20` dtk).

3. **Fase 3 (`T1059.004` — Unix Shell / ART Manifest):**
   - Provenance `subtes_sumber=art_manifest` (`9768c9a4...90f1`) dan beban `execve_kerja_serial=490` (`49x10`) identik pada `armD_r4`, `armT_r1`, dan `armT_r2`.
   - Recall D `0/10` (`[0,0; 27,8]%`) vs T `10/10` (`[72,2; 100,0]%`), selisih `+100,0 pp` (`[+60,8; +100,0] pp`), aturan klaim **`DIPENUHI`** (terbatas pada subset n=10 ini).
   - Atribusi Arm T (`r2` dan `r1`): tepat `1` alert `100311` (level 8) dan `15` alert sub-ambang `100310/L3` per iterasi (`0` `bising_lintas_teknik`). **Catatan `K-12`:** munculnya tepat `1` alert `100311` per iterasi pada `wazuh-analysisd` live (berbeda dari `2` alert di `wazuh-logtest`) merupakan observasi deskriptif yang relevan dengan `K-12`, tetapi **tidak** otomatis menutup `K-12` sebelum dilakukan verifikasi mekanisme `ignore="60"` + `same_field` secara khusus.

4. **Fase 4 (`T1046` — Network Service Discovery via `nmap` loopback):**
   - Recall D `0/10` (`[0,0; 27,8]%`) vs T `10/10` (`[72,2; 100,0]%`), selisih `+100,0 pp` (`[+60,8; +100,0] pp`), aturan klaim **`DIPENUHI`** (terbatas pada subset n=10 ini).
   - Atribusi Arm T (`r2`): tepat `1` alert `100211` (level 8) dan `119` alert sub-ambang `100210/L3` per iterasi (`119 + 1 = 120` = tepat sama dengan `--limit-burst 120` aturan `iptables` `IPT-SCAN-IN`), `0` `bising_lintas_teknik`.
   - Diagnostik saturasi rate limiter: di sisi target (`bukti_ronde_v3.txt`), `ipt=120` pada 10/10 iterasi di ketiga arm (`SATURASI_LIMITER` pada 10/10 iterasi `armD_r4`, `rasio=0,92–0,98`; pada `armT_r2`, 8/10 iterasi bertanda `SATURASI_LIMITER` dengan `ipt=120`, sedangkan iterasi 1 dan 7 mencatat `48` dan `53` di `[t0..t1+0]` ditambah `72` dan `67` di `(t1..t1+5]` = total `120` masing-masing, dengan keterlambatan maksimum hanya `+0,075` dtk dan `+0,069` dtk).

---

## 4. Transparansi Deviasi & Audit Guardrail §7.8

### 4.1 Deviasi Pengulangan `armT_r1 -> armT_r2` (Anti-Seleksi Hasil)

- **Fakta terukur:** pada `armT_20261225_r1` Fase 4 iterasi 6, jendela integer `jendela.tsv` adalah `[1798186977 .. 1798186980]` (`16:22:57`–`16:23:00+0800`, durasi 3 dtk). Di target, `bukti_ronde_v3.txt` mencatat `ipt=120`, `exit_kerja=0`, `status=OK`. Di `archives.json` manager, seluruh **120** record `IPT-SCAN-IN IN=` masuk utuh pada **`2026-12-25T16:23:00.532+0800` s.d. `16:23:00.649+0800`** (`+0,532` s.d. `+0,649` dtk melewati batas integer `t1`), sehingga `0` baris jatuh di jendela telemetri `[t0..t1+0]` (`telemetri_terbukti=False`) dan `120` baris jatuh di padding alert `(t1..t1+5]` (memicu `100210`=119 dan `100211`=1 pada `16:23:00.550+0800`).
- **Tindakan metodologis yang benar:** `bandingkan_D_T.py` menolak blok Fase 4 (`EXIT 1`). Peneliti **tidak** mengubah `pad_tele_end` pada parser beku `eval_ronde_v4.py` (mempertahankan integritas commit `5d28459`), mengulang Arm T penuh menjadi `armT_r2` pada hari kalender yang sama (25 Des 2026), dan menyimpan seluruh arsip `armT_r1` (tarball, JSON, TXT, `bandingkan_DT_r4_vs_r1.txt`) secara utuh sebagai bukti anti-seleksi hasil (*no cherry-picking*).
- **Catatan arsip percobaan awal Arm D:** di `arsip_ronde_final/` juga terdapat direktori `armD_20261225` dan `armD_20261225_r2` sebelum `armD_20261225_r4`. Alasan pembatalan/pengulangan hingga `r4` **belum diaudit langsung** dalam laporan ini (`[VERIFIKASI]`) dan wajib dicatat ringkas di narasi deviasi Bab III/IV agar transparansi Arm D setara dengan `armT_r1 -> armT_r2`.

### 4.2 Deviasi Protokol Teramati dari Berkas Mentah (Wajib Dicatat Jujur)

Audit langsung atas `jendela.tsv`, `bukti_ronde_v3.txt`, `alerts.json`, dan `local_rules.xml` menemukan **empat penyimpangan** dari teks `DRAF_PRAREG_RONDE_FINAL_2026-12-24.md`:

1. **Urutan eksekusi fase (`1 -> 2 -> 3 -> 4`, bukan `2 -> 1 -> 3 -> 4`):** Pra-registrasi §2 menetapkan urutan `BENIGN (F2) -> T1110.001 (F1) -> T1059.004 (F3) -> T1046 (F4)`. Faktanya, karena dijalankan dengan `--fase all`, ketiga arm (`armD_r4`, `armT_r1`, `armT_r2`) mengeksekusi berurutan `Fase 1 -> Fase 2 -> Fase 3 -> Fase 4`. Dampak keterbandingan terkendali karena urutan **identik** pada D dan T, tetapi tetap merupakan deviasi protokol yang wajib dilaporkan.
2. **Tidak ada *flush state* (`restart wazuh-manager + 60 dtk`) di antara fase:** Pra-registrasi §2 menuntut *flush state* sebelum setiap fase. Pada `jendela.tsv` ketiga arm, jeda antar fase hanya **3–4 detik** dan `alerts.json` mencatat **0** event `rule 502` (*Wazuh server started*) selama rentang ronde masing-masing (restart terakhir sebelum `armD_r4`: `10:30:54+0800`; sebelum `armT_r1`: `13:55:09+0800`; sebelum `armT_r2`: tidak ada restart sejak `13:55:09+0800`, jeda `armT_r1` selesai `16:39:56` -> `armT_r2` mulai `17:54:50` = ~75 menit, jauh melebihi seluruh *timeframe* rule). Potensi limpahan (*carryover*) dari Fase 1 ke Fase 2 diperiksa langsung: 5 iterasi pertama Fase 2 adalah `B_murni` (durasi ~20 menit, `0` alert level >= 5 pada D maupun T), sehingga ketika `B_near_miss` dimulai (iterasi 6), seluruh jendela korelasi `5551` (180 dtk), `5763` (120 dtk), `40112` (240 dtk), dan `100320` (30 dtk) sudah habis; tidak teramati alert limpahan.
3. **Preflight `ruleset_manager LEWAT`:** Pada ketiga arm, `RONDE_V3_HARAP_RULES_SHA` tidak disetel sehingga butir preflight `ruleset_manager` tercatat `LEWAT` (`18/19` lulus, `1` lewat, `0` gagal). Pembuktian ruleset mengandalkan verifikasi SHA-256 snapshot `manager_*_snap.tar.gz` pasca-ronde (§2.2).
4. **Bentuk `local_rules.xml` Arm D:** Berbeda dari rumusan §1 (`local_rules.xml` tidak aktif / `TIDAK_ADA`), `armD_r4` memasang berkas placeholder 248 B berisi rule `100001` level 0 (`__ARM_D_PLACEHOLDER_NEVER_MATCH__`). Verifikasi atas `alerts.json` memastikan **0** hit `100001`, sehingga secara fungsional setara dengan ruleset default tanpa rule kustom aktif.

### 4.3 Status Verifikasi Guardrail §7.8 & Gate §5

- **Terverifikasi langsung dari berkas mentah:**
  - Sesi awal bersih 25 Des 2026 `02:16+0800` (`bukti/gate51_20261225_cek_awal_sesi_bersih_v4.txt`): NTP sinkron (`+0800`), selisih jam `1,301` dtk `< 2` dtk, `KERNEL_BERSIH: 0 temuan` di manager & target, `auditctl` `enabled 1` & `lost 0`.
  - Preflight per fase pada ketiga arm (`bukti_ronde_v3.txt`): `audit_enabled=1`, `audit_lost=0`, selisih jam manager–target `139–378 ms < 2000 ms`, `agen_wazuh=active`, `iptables_rule=1`, ruang disk target `~2,40–2,45 GB > 200 MB`, 1 hari kalender (25 Des 2026: `armD_r4` `10:39:54–13:22:32`, `armT_r1` `13:57:28–16:39:56`, `armT_r2` `17:54:50–20:37:33+0800`).
  - `ossec.conf` manager identik di ketiga snapshot (`2a5ce511...`, `<logall_json>yes</logall_json>`, tanpa toggling); tidak ada restart `wazuh-manager` (`rule 502`) selama ronde; tidak ada kejadian nyata `CONFIG_CHANGE audit_enabled=0` selama ronde (2 baris `audit_enabled=0` di `archives.json` pada `01:59:18–19+0800` terverifikasi sebagai perintah `grep` diagnostik pra-ronde).
- **Belum terverifikasi langsung (`[VERIFIKASI]` — belum ada keluaran mentah tersimpan di `arsip_ronde_final/` atau `bukti/`):**
  1. **`[VERIFIKASI]` Jurnal pasca-ronde §7.8 (rentang `10:39–20:38+0800` 25 Des 2026):** belum ada salinan log `journalctl` manager & target sesudah `armT_r2` yang memastikan tidak ada `apt`/`snap` upgrade, restart/reload `systemd-journald`/`auditd`, reboot/pause VM, atau `soft/hard lockup` selama 10 jam rentang eksekusi (`cek_awal_sesi_bersih_v4.txt` diambil pukul `02:16+0800`). *Cara cek:* lampirkan keluaran `journalctl --since "2026-12-25 10:30:00" --until "2026-12-25 20:45:00"` (filter `apt`, `snap`, `journald`, `auditd`, `lockup`, `watchdog`, `reboot`) dari kedua VM ke `bukti/`.
  2. **`[VERIFIKASI]` `df -h` manager & hash `ossec.conf` pra-ronde (§5 butir 5):** snapshot yang diaudit hanya menyediakan `ossec.conf` pasca-ronde per arm (ketiganya identik `2a5ce511...`), tanpa log `df -h` manager dan hash `ossec.conf` pra-`armD_r4`. *Cara cek:* lampirkan log terminal pra/pasca-ronde manager bila tersimpan, atau catat sebagai celah kelengkapan arsip.
  3. **`[VERIFIKASI]` Kanari segar per fase (§5 butir 6):** tidak ditemukan berkas log kanari tersendiri pada `arsip_ronde_final/` maupun `bukti/*20261225*`. *Cara cek:* periksa apakah kanari dicatat di log terminal sesi atau `archives.json`, dan lampirkan buktinya; bila tidak dijalankan, catat sebagai deviasi §5 butir 6.
  4. **`[VERIFIKASI]` Ringkasan deviasi `armD_20261225` & `armD_20261225_r2` sebelum `armD_r4`:** belum diaudit di laporan ini; *cara cek:* periksa `eval_armD_r2.txt` dan `bukti_ronde_v3.txt` di kedua direktori tersebut lalu catat alasan pengulangannya.

---

## 5. Pagar Klaim Wajib (§6 Pra-Registrasi & Canon §8)

Setiap penulisan Bab III/IV/V yang mengutip hasil Ronde Final **wajib** mematuhi pagar berikut:
1. **Efek konstruksi Fase 2 (`B_near_miss`):** `FP = 0/10` (`B_near_miss 0/5`) pada Arm T **wajib** dilaporkan bersama 15 alert sub-ambang level 4 (`10x 5760/L4 + 5x 5503/L4`) sebagai efek konstruksi penurunan level oleh E2, bukan hilangnya event autentikasi gagal; FPR total `n=10` (`5/10` vs `0/10`) berstatus `[KLAIM-TIDAK-DIPENUHI]` karena tumpang tindih CI Wilson (`23,7–27,8%`).
2. **Batas subset terkontrol (`n=10`, bukan generalisasi):** seluruh angka wajib disertai CI Wilson 95% (dan CI Newcombe 95% untuk selisih). Klaim arah pada `B_near_miss`, `T1059.004`, dan `T1046` dibatasi pada **4 skenario terkontrol dengan `n=10` (atau `n=5` subkelas) di lingkungan lab ini** — bukan generalisasi produksi. Dilarang memakai metrik gabungan rasio `30:10`, maupun presisi/F1/akurasi (tidak dipra-registrasi).
3. **Risiko overfitting & status bukan hold-out (Canon §8 butir 8):** Arm T (`E0a + E2 + E0b-1`) dirancang pada domain/beban yang telah dikenal dari iterasi sebelumnya (`B12`/`r2`, `H1`, baseline 26 Nov); Ronde Final adalah evaluasi terkontrol ber-pra-registrasi, **bukan** hold-out murni H0/H1, dan risiko overfitting wajib ditulis eksplisit di bab keterbatasan.
4. **Larangan penggabungan dataset & keterbatasan perbandingan:** dilarang menggabung data Ronde Final dengan **26 Nov** (`T1059.004 = TERCEMAR-TELEMETRI`), **B12** (`fase3_20261212_r2`), **H0U**, **H1**, maupun rencana **EXT-0/EXT-1**. Perbandingan arah dengan baseline 26 Nov wajib mencatat perbedaan beban Fase 4 (`nmap` loopback `127.0.0.1` vs ART T1046 #12 ke `192.168.56.20`), saturasi rate limiter `iptables`, serta perbedaan `logall_json=yes` (Ronde Final) vs `no` (26 Nov).

---

## 6. Rujukan Status `LEDGER.md`

Laporan audit ini **tidak menutup satu pun item `OPEN`** di `LEDGER.md`. Seluruh item berikut **tetap `OPEN`**:
- `K-02b` (hold-out H0 vs H1), `K-03`, `K-04`, `K-05`, `K-06`, `K-07` (kalibrasi margin 0 `100320`), `K-08` (keputusan `ignore=60` pada `100211`), `K-09`, `K-10`, `K-11`, `K-11b`, dan `K-12` (mekanisme `ignore="60"` dengan `same_field` pada `100311`).
- **Catatan sinkronisasi kecil:** di `LEDGER.md` baris 26, `D-H0-7` sudah berstatus **`CLOSED`** (19 Des 2026), sedangkan baris 7 `DRAF_PRAREG_RONDE_FINAL_2026-12-24.md` (beku) sempat mencantumkannya di daftar `OPEN`; `LEDGER.md` tetap menjadi acuan status resmi, dan `DRAF_PRAREG_RONDE_FINAL_2026-12-24.md` tidak diubah karena beku.

---

## 7. Tindakan yang Disarankan

1. **Peneliti / Pembimbing:** simpan laporan ini sebagai dasar penyusunan Bab IV Ronde Final (`armD_r4` vs `armT_r2`) dengan menyertakan tabel deviasi (§4.1–§4.2) dan pagar klaim (§5), serta cantumkan `armT_r1` secara transparan di catatan deviasi/lampiran.
2. **Peneliti / Teknis (opsional, untuk menutup `[VERIFIKASI]` §4.3):** bila log jurnal VM 25 Des `10:30–20:45+0800`, log `df -h` manager, bukti kanari, dan catatan ringkas `armD_r1/r2` tersedia, salin ke `bukti/` beserta `.sha256`; bila tidak tersedia, catat jujur sebagai celah bukti operasional di Bab III/IV (tanpa mengklaim terpenuhi).
3. **Pembimbing:** pertahankan seluruh item `OPEN` pada `LEDGER.md` tetap `OPEN`; jangan menggabung hasil Ronde Final dengan dataset lain.

---

## Berkas yang saya baca

- `PROJECT_CANON.md`, `AGENTS.md`, `AGENTS_REVIEWER.md`, `.agents/skills/reviewer/SKILL.md`, `LEDGER.md`
- `DRAF_PRAREG_RONDE_FINAL_2026-12-24.md` (+ `.sha256`), `skrip/eval_ronde_v4.py.sha256`, keluaran `git log`/`git show --stat 5d28459`/`git diff 5d28459`
- `arsip_ronde_final/SHA256SUMS_armD_r4_armT_r1_20261225.txt` dan `arsip_ronde_final/SHA256SUMS_armT_r2_20261225.txt` (verifikasi hash seluruh 9 tarball)
- `arsip_ronde_final/armD_20261225_r4/`: `eval_armD_20261225_r4.json` (+ `.sha256`), `eval_armD_20261225_r4.txt` (+ `.sha256`), serta berkas ekstrak (`ossec.conf`, `local_rules.xml`, `alerts.json`, `archives.json`, `jendela.tsv`, `markers_v3.tsv`, `bukti_ronde_v3.txt`, `fase_ringkas.tsv`, `preflight_ringkas.tsv`, `preflight_abai_uji_asap.txt`, `prov_ringkas.txt`, `prov_auditctl_s.txt`, `prov_auditctl_l.txt`, `prov_iptables_save.txt`)
- `arsip_ronde_final/armT_20261225_r1/`: `eval_armT_20261225_r1.json` (+ `.sha256`), `eval_armT_20261225_r1.txt` (+ `.sha256`), `bandingkan_DT_r4_vs_r1.txt`, serta berkas ekstrak yang sama seperti `armD_r4`
- `arsip_ronde_final/armT_20261225_r2/`: `eval_armT_20261225_r2.json` (+ `.sha256`), `eval_armT_20261225_r2.txt` (+ `.sha256`), `bandingkan_DT_r4_vs_r2.txt`, serta berkas ekstrak yang sama seperti `armD_r4`
- `bukti/gate51_20261225_cek_awal_sesi_bersih_v4.txt`
- Verifikasi eksekusi baca-saja `skrip/bandingkan_D_T.py` (repro EXIT `1` dan `0`) dan perhitungan ulang independen CI Wilson 95% & CI Newcombe 95% metode 10.

## Yang tidak saya lihat

- Isi internal berkas arsip `audit_backup_*.tar.gz` (log mentah `/var/log/audit/audit.log*` yang belum diekstrak).
- Isi rinci direktori percobaan awal `arsip_ronde_final/armD_20261225/` dan `arsip_ronde_final/armD_20261225_r2/` (termasuk `eval_armD_r2.txt`).
- Jurnal sistem (`journalctl`) pasca-ronde manager & target untuk rentang `2026-12-25 10:39–20:38+0800`, log `df -h` manager, hash `ossec.conf` pra-ronde, serta bukti kanari per fase (§5 butir 6) — seluruhnya ditandai `[VERIFIKASI]` di §4.3.
- Berkas di dalam VM lab secara langsung (Reviewer tidak memiliki akses VM).
