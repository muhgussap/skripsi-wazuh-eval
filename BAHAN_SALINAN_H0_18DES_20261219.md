# BAHAN_SALINAN_H0_18DES_20261219.md — baris mentah (read-only) untuk disalin Peneliti ke `bukti/`

**Tanggal:** 19 Desember 2026
**Sumber (read-only, tidak diubah):** `H0_arsip_20261218/audit_backup_H0_20261218T231221.tar.gz` → `audit/audit.log`; `H0_arsip_20261218/H0_mgr_evidence_20261218T231353.tar.gz` → `H0_mgr_snapshot_20261218T231353/alerts.json`.
**Tujuan:** bahan salinan Peneliti ke `bukti/H0_18des_D-H0-7/` + sidecar `.sha256` (hak tulis `bukti/` ada pada Peneliti; berkas ini tidak menyentuh `bukti/` atau `data/`).
**Catatan:** baris di bawah disalin apa adanya dari arsip; tidak ada penyuntingan isi.

## 1. EXECVE invokasi Fase 3 H0 18 Des (3 baris persis)

```text
type=EXECVE msg=audit(1797601543.892:3614): argc=17 a0="sudo" a1="env" a2="RONDE_V3_HARAP_RULES_SHA=TIDAK_ADA" a3="bash" a4="/home/targetuser/v3/ronde_v3.sh" a5="--fase" a6="3" a7="--iterasi" a8="10" a9="--jeda" a10="250" a11="--user" a12="targetuser" a13="--target-user" a14="targetuser" a15="--out" a16="/home/targetuser/hasil_eksperimen/H0_fase3_20261218"
type=EXECVE msg=audit(1797601543.908:3620): argc=16 a0="env" a1="RONDE_V3_HARAP_RULES_SHA=TIDAK_ADA" a2="bash" a3="/home/targetuser/v3/ronde_v3.sh" a4="--fase" a5="3" a6="--iterasi" a7="10" a8="--jeda" a9="250" a10="--user" a11="targetuser" a12="--target-user" a13="targetuser" a14="--out" a15="/home/targetuser/hasil_eksperimen/H0_fase3_20261218"
type=EXECVE msg=audit(1797601543.916:3624): argc=14 a0="bash" a1="/home/targetuser/v3/ronde_v3.sh" a2="--fase" a3="3" a4="--iterasi" a5="10" a6="--jeda" a7="250" a8="--user" a9="targetuser" a10="--target-user" a11="targetuser" a12="--out" a13="/home/targetuser/hasil_eksperimen/H0_fase3_20261218"
```

## 2. Dua alert level ≥ 5 di luar jendela Fase 2/Fase 3 (2026-12-18T18:15:44, 2 baris persis)

```json
{"timestamp":"2026-12-18T18:15:44.086+0800","rule":{"level":5,"description":"PAM: User login failed.","id":"5503","mitre":{"id":["T1110.001"],"tactic":["Credential Access"],"technique":["Password Guessing"]},"firedtimes":1,"mail":false,"groups":["pam","syslog","authentication_failed"],"pci_dss":["10.2.4","10.2.5"],"gpg13":["7.8"],"gdpr":["IV_35.7.d","IV_32.2"],"hipaa":["164.312.b"],"nist_800_53":["AU.14","AC.7"],"tsc":["CC6.1","CC6.8","CC7.2","CC7.3"]},"agent":{"id":"000","name":"wazuh-manager"},"manager":{"name":"wazuh-manager"},"id":"1797588944.1138","full_log":"Dec 18 10:15:42 wazuh-manager sshd[2953]: pam_unix(sshd:auth): authentication failure; logname= uid=0 euid=0 tty=ssh ruser= rhost=192.168.56.1  user=wazuhadmin","predecoder":{"program_name":"sshd","timestamp":"Dec 18 10:15:42","hostname":"wazuh-manager"},"decoder":{"name":"pam"},"data":{"srcip":"192.168.56.1","dstuser":"wazuhadmin","uid":"0","euid":"0","tty":"ssh"},"location":"journald"}
{"timestamp":"2026-12-18T18:15:44.086+0800","rule":{"level":5,"description":"sshd: authentication failed.","id":"5760","mitre":{"id":["T1110.001","T1021.004"],"tactic":["Credential Access","Lateral Movement"],"technique":["Password Guessing","SSH"]},"firedtimes":1,"mail":false,"groups":["syslog","sshd","authentication_failed"],"gdpr":["IV_35.7.d","IV_32.2"],"gpg13":["7.1"],"hipaa":["164.312.b"],"nist_800_53":["AU.14","AC.7"],"pci_dss":["10.2.4","10.2.5"],"tsc":["CC6.1","CC6.8","CC7.2","CC7.3"]},"agent":{"id":"000","name":"wazuh-manager"},"manager":{"name":"wazuh-manager"},"id":"1797588944.1677","full_log":"Dec 18 10:15:43 wazuh-manager sshd[2953]: Failed password for wazuhadmin from 192.168.56.1 port 54712 ssh2","predecoder":{"program_name":"sshd","timestamp":"Dec 18 10:15:43","hostname":"wazuh-manager"},"decoder":{"parent":"sshd","name":"sshd"},"data":{"srcip":"192.168.56.1","srcport":"54712","dstuser":"wazuhadmin"},"location":"journald"}
```

**Fakta isi alert (bukan tafsir):** kedua alert berasal dari `agent.id=000` (manager sendiri), `location=journald`, `timestamp` `2026-12-18T18:15:44.086+0800`; isi `full_log` sshd bertanggal `Dec 18 10:15:42`/`10:15:43` yaitu **UTC** (bukan waktu lokal manager); waktu lokal manager (WITA, +08:00) adalah **18:15:42–44**, yaitu **2 jam 19 menit 42 detik sebelum Fase 2 dimulai (20:35:26)**. Deskripsi faktual: gagal autentikasi SSH untuk `wazuhadmin` dari `192.168.56.1` pada agent `000` (rule `5503` + `5760`); penyebabnya **tidak ditebak**. Keduanya **di luar** jendela Fase 2 (20:35:26–21:22:24) dan Fase 3 (21:45:43–22:24:37 +08:00).

## 3. Cara verifikasi/penyalinan (usul; dikoreksi 19 Des sesuai review)

- Verifikasi paket **dari dalam** folder (nama berkas di `SHA256SUMS.txt` relatif, tanpa prefiks direktori; `SHA256SUMS.txt` tidak memuat dirinya):
  ```bash
  cd bukti/H0_18des_D-H0-7 && sha256sum -c SHA256SUMS.txt
  ```
- Bila memperbarui `SHA256SUMS.txt`, **jangan** memakai `sha256sum *` dari folder itu (pola `*` akan memasukkan `SHA256SUMS.txt` sendiri); tulis daftar berkas eksplisit atau `find . -maxdepth 1 -type f ! -name SHA256SUMS.txt -printf '%f\n'`.
- `05_arsip_induk_sha256.txt` berformat `hash  path  (bytes)` — **transkripsi**, bukan berkas format `sha256sum -c`; pemeriksaan arsip induk memakai sidecar `.sha256` di `H0_arsip_20261218/`.
- Berkas di `bukti/H0_18des_D-H0-7/` **tidak disunting** oleh Pembimbing.
