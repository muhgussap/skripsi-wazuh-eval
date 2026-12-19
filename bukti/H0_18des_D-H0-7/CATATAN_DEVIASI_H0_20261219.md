# Catatan Penutupan & Deviasi Checkpoint H — Ronde H0 (Default Ruleset)

- **Tanggal Ronde H0:** 2026-12-18 (Fase 2: `20:35:26–21:22:24 +08:00`, Fase 3: `21:45:43–22:24:37 +08:00`)
- **Tanggal Penutupan Arsip Host:** 2026-12-19 WITA
- **Lingkungan:** `target-server-01` (`192.168.56.20`) -> `wazuh-manager` (`192.168.56.10`, Wazuh `v4.14.11`)
- **Ruleset:** Default (`local_rules.xml` tidak aktif; hanya `.disabled` Nov 24)
- **Skrip Beku:** `ronde_v3.sh` (`8061705f9139aafc4542dba77e9575c9a48bd0bf07da92ae6897a8064c8690e7`)

## Ringkasan Hasil H0 (Ambang `level >= 5`, `N = 20`, `unattributed = 0`)

- **Non-strict:** `TP=0, FN=10, FP=5, TN=5 | Recall=0,00%, Precision=0,00%, FPR=50,00%, Acc=25,00%, F1=0,00%`
  (`FP=5` berasal dari 15 event `B_near_miss` iter 6–10: `5x 5503` + `10x 5760`, `127.0.0.1`)
- **Strict MITRE (`T1059.004`):** `TP=0, FN=10, FP=0, TN=10 | Recall=0,00%, Precision=N/A (0/0), FPR=0,00%, Acc=50,00%, F1=N/A`
- **Telemetri:** `auditctl lost=0`, NTP aktif, `0` restart `wazuh-analysisd` selama Fase 3 (PID `6845`), `537` event `auditd` pada `[start-1s..end+5s]` Fase 3 (total rentang Fase 3: `878` event `auditd`, `689` `exec_detection`).

## Deviasi & Catatan Integritas

1. **Rollback dini `logall_json` (deviasi H -> I / toggling):**
   - **Rencana peta checkpoint:** `logall_json` dibiarkan aktif (`yes`) lintas `H0` dan `H1` tanpa *toggling*, lalu baru dikembalikan ke `no` setelah Checkpoint I (`H1`) selesai.
   - **Realisasi:** Pada `2026-12-18T23:23:04+08:00`, `ossec.conf` dikembalikan lebih awal dari hash M6 (`2a5ce5111f68033613c15d591e74f980c3e78f607e1cf685dbd86a815a2404a9`, `logall_json=yes`) ke hash asal (`b1ec87f407e0de7ffaa92b5d89ca1d46fd06aeb6c673e08e92523550e5b98b36`, `logall_json=no`), diikuti *restart* `wazuh-manager` (`RESTART_RC=0`, PID `wazuh-analysisd` `9822`, agen `000 Active/Local` & `001 Active`, disk kembali `31G Used / 15G Avail (68%)`).
   - **Dampak & mitigasi:** Bukti `H0` **tidak terdampak** karena snapshot `H0_mgr_snapshot_20261218T231353` diambil sebelum *rollback*. Saat masuk Checkpoint I (`H1`, hari kalender berbeda >= 2026-12-19), `logall_json=yes` harus diaktifkan kembali (`2a5ce511…404a9`) dengan 1x *restart* tambahan dan verifikasi ulang hash + uji kanari sebelum ronde `H1`. Kondisi saat ronde berjalan tetap simetris dengan `H0`.
2. **Self-hash `bukti_ronde_v3.txt` (`FAILED`):** Urutan penulisan footer `[INTEGRITAS]`/`[ARSIP]`/`[SELESAI]` di `ronde_v3.sh` baris `1060–1095` terjadi setelah `SHA256SUMS.txt` dibuat (terjadi konsisten di Fase 2, Fase 3, dan `r2`). Seluruh 30 berkas data artefak Fase 3 lainnya `OK`.
3. **Satu baris JSON terpotong di ekor snapshot (`json_err=1`):** Baris `474/474` (`alerts.json`) dan `18724/18724` (`archives.json`) pada `2026-12-18T23:13:53.717+0800` (`PAM: Login session opened`, ~49 menit pasca-Fase 3). Nol korupsi di dalam Fase 2 maupun Fase 3.
4. **Lonjakan disk manager sementara (+3 GB):** Sempat terbaca `34G Used / 12G Avail (75%)` sebelum *restart*, kembali ke `31G Used / 15G Avail (68%)` pasca-*restart* (non-penghambat).
5. **Shadowing `auditd` `T1059_*` & path biner Ubuntu:** Seluruh `18.723` baris valid `archives.json` hanya memuat `audit.key = exec_detection` (`2.413` terstruktur; `4.826` teks mentah `key="..."`) karena aturan `execve` baris 1–2 mendahului baris 10–13 (`T1059_*`). Path biner aktual Ubuntu tercatat `/usr/bin/bash` dan `/usr/bin/dash`, bukan `/bin/bash` dan `/bin/sh`.
6. **Perbedaan parser evaluasi:** `analyze_wazuh_eval.py` lama mengharapkan marker syslog `(TEST|BENIGN)-iterN`, sedangkan `ronde_v3.sh` menghasilkan `jendela.tsv` (`epoch`) + `markers_v3.tsv` (`ISO8601`). Evaluasi `H0` memakai parser `jendela.tsv` terhadap snapshot (hasil tercatat di `eval_H0_lengkap_20261219.txt`).

## Daftar Arsip & Sidecar SHA-256

- `H0_fase2_20261218.tar.gz` — `6db70c886c8f026237c7d6f837a57173d66896cffeb046a9a361c9003b11551f`
- `H0_fase3_20261218.tar.gz` — `adbdb53036e6868bc895d41e8586e03dc50646c66207f395827ad2526fa44115`
- `audit_backup_H0_20261218T231221.tar.gz` — `886070326d4f623b81389f15404dd8c208e99bdd192666902e4062504d32f1d6`
- `logs_tmp_H0_target_20261218T231221.tar.gz` — `3e3514cff229cae95da714d355d68421bdd3dadb72fae4f187cb623ef4e60a52`
- `H0_mgr_evidence_20261218T231353.tar.gz` — `c68af45f68cb0bbf167e81a9c0c424f6c2d09eefc07034352a2b785c6a14db68`
- `eval_H0_lengkap_20261219.txt` — hash tercatat di `eval_H0_lengkap_20261219.txt.sha256`

## Prasyarat Masuk Checkpoint I (Ronde H1 — E0b-1 Beku)

- Syarat beda hari kalender terpenuhi (`H0`: 2026-12-18 -> `H1`: >= 2026-12-19).
- Verifikasi *read-only* `rules/e0b1_local_rules.xml` (`97f5ad18…c560`) terhadap temuan `exec_detection` dan `/usr/bin/bash` / `/usr/bin/dash` sebelum memasang ke `local_rules.xml`.
- Pastikan kedua VM di-*shutdown* penuh (`sudo shutdown -h now`, bukan *Save State*) saat jeda antar-checkpoint.
