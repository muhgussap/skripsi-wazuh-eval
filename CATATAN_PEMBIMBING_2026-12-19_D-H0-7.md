# CATATAN_PEMBIMBING_2026-12-19_D-H0-7.md — Deviasi D-H0-7 (Fase 3 H0 18 Des 2026)

**Tanggal:** 19 Desember 2026
**Sifat:** catatan deviasi bertanggal (Pembimbing). **Bukan** perubahan `PRAREGISTRASI_H0_2026-12-18.md` (tetap beku) dan **bukan** perubahan status `LEDGER.md` (menunggu review Reviewer; `catatan/review_2026-12-19_D-H0-7.md`).
**Status:** D-H0-7 dicatat; penutupan item menunggu review. Tidak ada VM yang disentuh.

---

## 1. Fakta yang terverifikasi (dari arsip 18 Des 2026)

| Butir | Isi | Bukti |
|---|---|---|
| Ronde | H0 percobaan pertama, 18 Des 2026; Fase 2 `20:35:26–21:22:24 +08:00`, Fase 3 `21:45:43–22:24:37 +08:00` | `H0_arsip_20261218/CATATAN_DEVIASI_H0_20261219.md` |
| Sumber sub-tes Fase 3 | `[FASE] subtes_sumber=daftar_lokal_bukan_art jumlah=10` — **bukan** `art_manifest` | `H0_arsip_20261218/H0_fase3_20261218.tar.gz` → `bukti_ronde_v3.txt` |
| Perintah yang dijalankan | 10 perintah shell default skrip, mis. `f3_iter1.cmd` = `bash -c 'printf ART-T1059-004-1'` | tar yang sama → `ronde/f3_iter*.cmd`; `eval_H0_lengkap_20261219.txt` §3 |
| Konsistensi jumlah | `execve_kerja=32` (vs 490 pada B12 yang memakai manifest) | `bukti_ronde_v3.txt` / `eval_H0_lengkap_20261219.txt` |
| **Akar deviasi (terukur, bukan sebab yang ditebak)** | Invokasi Fase 3 H0 18 Des **tanpa argumen `--art-manifest`**. Rekaman audit `type=EXECVE msg=audit(1797601543.916:3624)` (`argc=14`): `a0="bash" a1="/home/targetuser/v3/ronde_v3.sh" a2="--fase" a3="3" a4="--iterasi" a5="10" a6="--jeda" a7="250" a8="--user" a9="targetuser" a10="--target-user" a11="targetuser" a12="--out" a13="/home/targetuser/hasil_eksperimen/H0_fase3_20261218"`. Serial `3614` (sudo) dan `3620` (env) juga tidak memuat `RONDE_V3_ART_MANIFEST` maupun `--art-manifest`. | `H0_arsip_20261218/audit_backup_H0_20261218T231221.tar.gz` → `audit/audit.log` |
| Perilaku skrip | Bila `--art-manifest` diberikan tetapi berkas tidak terbaca/kosong, skrip **keluar 1** (`ronde_v3.sh` baris 326–331); bila tidak diberikan, skrip memakai `SUBTES` default dan mencetak `daftar_lokal_bukan_art` (baris 862–865, 963–964). Keluaran H0 Fase 3 selesai normal → konsisten dengan argumen yang tidak diberikan, bukan berkas manifest rusak. | `skrip/ronde_v3.sh` (sha256 `8061705f…690e7`) |
| Banner | Banner `bukti_ronde_v3.txt` memang **tidak** mencetak daftar argumen/perintah (`out=`, `bukti=`, `fase=`, `iterasi=`, `jeda=`); jadi ketiadaan `--art-manifest` di banner **bukan** bukti; buktinya rekaman EXECVE di atas. Bila perlu konfirmasi tambahan, Peneliti dapat memeriksa riwayat perintah shell di target. | `bukti_ronde_v3.txt` baris 1–16 |
| Fase 2 (BENIGN) | Invokasi Fase 2 18 Des memuat `--fase 2 --iterasi 10 --jeda 250 --user targetuser --target-user targetuser --out /home/targetuser/hasil_eksperimen/H0_fase2_20261218` (`audit(1797597326.572:1949)`); Fase 2 memang tidak memerlukan manifest. | `audit/audit.log`; `H0_fase2_20261218.tar.gz` |
| Verifikasi paket `bukti/H0_18des_D-H0-7/` (19 Des 2026, read-only) | 5/5 berkas cocok dengan `SHA256SUMS.txt`; isi `05_arsip_induk_sha256.txt` cocok dengan sha256 5 arsip induk `H0_arsip_20261218/*.tar.gz`; semua `.txt`/`SHA256SUMS.txt` tanpa BOM, LF saja (CR=0). **Catatan reuse serial:** di `03_execve_3614_3620_3624.txt`, baris dari `audit.log.1`/`.3`/`.4` (epoch `1797425481`, `1797050370/439`, `1796803491`) adalah **reuse serial auditd pra-18 Des** (serial di-reset saat rotasi); hanya baris ber-epoch `1797601543.*` dari `audit.log` (3 invokasi: serial `3614`/`3620`/`3624`, 3 baris `EXECVE` di baris 3, 9, 15) yang milik H0 18 Des. Berkas bukti **tidak diubah**. | `bukti/H0_18des_D-H0-7/` (milik Peneliti) |
| Dua alert di luar jendela | `2026-12-18T18:15:44.086+0800`, rule `5503` + `5760`, `agent.id=000`, `location=journald`: gagal autentikasi SSH `wazuhadmin` dari `192.168.56.1`; `full_log` berstempel `Dec 18 10:15:42-43` = **UTC**; lokal manager (WITA +08:00) = **18:15:42–44**, 2 jam 19 mnt 42 dtk sebelum Fase 2 (20:35:26). Penyebab tidak ditebak; berada di luar jendela Fase 2 & Fase 3. | `bukti/H0_18des_D-H0-7/04_alerts_181544_dan_ossec.txt` |

**Yang terukur (bukan sebab yang ditebak):** argumen `--art-manifest` **tidak ada** pada invokasi Fase 3 18 Des (EXECVE `3624`, juga `3614`/`3620`). **Siapa/apa yang menghilangkan argumen itu tidak diketahui dan tidak ditebak**; tidak ada klaim "penyebab pasti" di luar fakta rekaman EXECVE tersebut. Bukan cacat skrip (skrip akan keluar 1 bila manifest diberikan tetapi tidak terbaca), dan bukan bukti manifest hilang.
**Catatan tafsir:** mekanisme *shadowing* auditd (rule `execve` baris 1–2 mendahului rule `T1059_*`, dan path aktual `/usr/bin/bash`/`/usr/bin/dash` vs `-F exe=/bin/bash`/`/bin/sh`) tetap **[VERIFIKASI]** — bukan klaim pasti.

---

## 2. Status yang berlaku (D-H0-7)

1. **D-H0-7 (bertanggal 19 Des 2026):** Fase 3 H0 18 Des **TIDAK SAH sebagai H0** — melanggar `PRAREGISTRASI_H0_2026-12-18.md` §1 (manifest `art_manifest_fase3.txt`, sha256 `9768c9a4…b90f1`) dan `USULAN_RONDE_H0_2026-12-18.md` §5.
2. Klaim **"terbukti blindspot"** untuk T1059.004 dan klaim **"H0 SAH"** dari laporan 18 Des **ditarik**.
3. **Fase 2 H0 (BENIGN) valid sebagai pengukuran fase (bersyarat)** — cakupan dan invokasi sesuai pra-registrasi; tidak memerlukan manifest; syarat bukti tambahan (M4 dengan `sudo`, kanari K1, salinan `eval_H0_lengkap` + baris alert, `[TELEMETRI]`) dicatat di `catatan/review_2026-12-19_bukti_D-H0-7.md` §3. Ini **bukan** "ronde H0 sah".
4. Temuan **`audit.key=exec_detection`** dan **aturan `T1059_*` tertutup** (dari seluruh `archives.json`) **tetap berlaku** — tidak bergantung pada sumber sub-tes Fase 3.
5. Hasil 18 Des disimpan sebagai **"H0 percobaan pertama (cacat)"**; **tidak dipakai untuk skor H0/H1** dan angka Fase 3 18 Des **tidak dicatat sebagai hasil H0** di `SINKRON_PENULISAN.md`/`LEDGER.md`.
6. Seluruh metrik gabungan N=20 dari evaluasi 18 Des (TP/FN/FP/TN, recall, precision, FPR, akurasi, F1) hanya boleh dilaporkan sebagai **"pelengkap, post-hoc, tidak dipra-registrasi"** — dan status itu menunggu penilaian Reviewer; bukan metrik utama H0.
7. `PRAREGISTRASI_H0_2026-12-18.md` **tetap beku, tidak diubah**; `LEDGER.md` **tidak diubah** sampai review selesai.

---

## 3. Keputusan Peneliti (19 Des 2026): Opsi B — ulang H0 penuh

- **H0 diulang penuh:** Fase 2 (BENIGN) lalu Fase 3 (T1059.004), **satu hari kalender**, **memakai `--art-manifest /home/targetuser/v3/art_manifest_fase3.txt`** pada Fase 3, `--out` baru; gate pre-flight dan izin M7/flush mengikuti `USULAN_PREFLIGHT_H0_2026-12-18.md` dan `USULAN_RONDE_H0_2026-12-18.md` (izin tertulis hari-H setelah M1–M6 ditempelkan).
- Hasil 18 Des **tidak** digabung/dibandingkan sebagai H0; dicatat sebagai percobaan cacat (deviasi).
- **Gate manual baru (berlaku H0 ulang dan H1):** dua tahap — **(a) cek awal** segera setelah Fase 3 dimulai (`[FASE] subtes_sumber=art_manifest` + sha256 `9768c9a47f37c5c36e8240a0f8acaed03e4edf591639e068fc65b7c80e2b90f1`, dan `f3_iter1.cmd` memuat `Invoke-AtomicTest`), dan **(b) cek akhir fase** (`[AMBANG-V3] execve_kerja_serial` ≈ 490, pembanding B12; `grep -L 'Invoke-AtomicTest'` pada 10 `.cmd` harus kosong). Bila bukan → **hentikan fase saat itu juga** dan catat deviasi. Prosedur perintah ada di `USULAN_RONDE_H0_2026-12-18.md` §5a.1/§5a.2.
- **Pengingat H0 ulang (Canon §4.4 amandemen 17 Des 2026):** **jangan rollback `logall_json` di antara H0 ulang dan H1** — aktifkan sebelum H0 ulang, pertahankan `yes` sampai H1 selesai. **Flush+restart sebelum tiap fase:** sebelum Fase 2 (= M7) dan sebelum Fase 3; izin tertulis **Peneliti** (setelah tinjauan Supervisor) pada hari-H.
- **Izin ronde/restart:** kewenangan memberi izin ada pada **Peneliti** (Canon §2); Supervisor meninjau, bukan memberi izin. Pengulangan fase yang dihentikan sebelum `START iter=1` hanya dengan **izin tertulis Peneliti**.

---

## 4. Belum selesai

- Penilaian Reviewer (`catatan/review_2026-12-19_D-H0-7.md`) — diminta 19 Des 2026.
- Penutupan D-H0-7 di `LEDGER.md` (oleh Pembimbing) setelah review; status ledger saat ini tidak diubah.
- Ronde H0 ulang belum dijadwalkan dan belum diizinkan.
- Pemeriksaan riwayat perintah shell target (opsional; bukti audit sudah cukup).
