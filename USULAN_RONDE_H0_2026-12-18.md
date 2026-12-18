# USULAN_RONDE_H0_2026-12-18.md

**Status:** **USULAN — BELUM DISETUJUI, JANGAN DIJALANKAN.** Belum ada izin ronde; tidak ada VM yang disentuh.
**Tanggal:** 18 Desember 2026
**Dasar:** keputusan Peneliti 18 Des 2026 (H0 = Fase 3 + BENIGN); `PRAREGISTRASI_H0_2026-12-18.md`; `USULAN_PREFLIGHT_H0_2026-12-18.md`; `PROJECT_CANON.md` §4.4 amandemen 17 Des 2026 dan §7.
**Sifat:** paket perintah untuk diperiksa Supervisor/Peneliti. `skrip/ronde_v3.sh` **beku** — tidak diubah.

---

## 1. Prasyarat (wajib lulus sebelum ronde dimulai)

1. Semua gate pre-flight lulus: M1–M11 manager, T1–T4/T7 target, dan **kanari K1** (`USULAN_PREFLIGHT_H0_2026-12-18.md`).
2. **M7** (restart manager setelah `logall_json` diubah) sudah mendapat **persetujuan tertulis Supervisor/Peneliti pada hari pelaksanaan**.
3. Hash skrip dan manifest di target diperiksa (read-only):

```bash
sha256sum /home/targetuser/v3/ronde_v3.sh /home/targetuser/v3/art_manifest_fase3.txt
```

| Berkas | Sha256 yang harus cocok |
|---|---|
| `/home/targetuser/v3/ronde_v3.sh` | `8061705f9139aafc4542dba77e9575c9a48bd0bf07da92ae6897a8064c8690e7` (v3.1, sama dengan `skrip/ronde_v3.sh`) |
| `/home/targetuser/v3/art_manifest_fase3.txt` | `9768c9a47f37c5c36e8240a0f8acaed03e4edf591639e068fc65b7c80e2b90f1` (sama dengan `skrip/art_manifest_fase3.txt`) |

Hash berbeda → **STOP** (jangan ronde).

4. `--out` **baru** (belum ada) untuk tiap fase. Jangan memakai ulang direktori B12/r2 dan jangan memakai `--tambahkan`.

---

## 2. Urutan dan cakupan (dipra-registrasi 18 Des, sebelum H0)

- **Fase 2 (BENIGN) lebih dulu**, lalu **Fase 3 (T1059.004)**, dalam **satu hari kalender**.
- Masing-masing `--iterasi 10 --jeda 250`; selisih jam manager–target < 2 dtk (gate `jam_manager` skrip).
- T1110.001 (Fase 1) dan T1046 (Fase 4) **tidak dijalankan**; statusnya `TIDAK DIUKUR` (bukan 0).
- `logall_json` aktif identik selama H0 (dari pre-flight; tidak diubah-ubah di tengah).
- Gate ruleset: **`RONDE_V3_HARAP_RULES_SHA=TIDAK_ADA`**; preflight skrip harus mencetak `ruleset_manager OK ... harap=TIDAK_ADA`. Bila `LEWAT`/`FAIL` → **ronde tidak sah**, jangan lanjut.

---

## 3. Fase 2 (BENIGN) — dijalankan di TARGET

```bash
sudo RONDE_V3_HARAP_RULES_SHA=TIDAK_ADA bash /home/targetuser/v3/ronde_v3.sh \
  --fase 2 --iterasi 10 --jeda 250 \
  --user targetuser --target-user targetuser \
  --out /home/targetuser/hasil_eksperimen/H0_fase2_<YYYYMMDD>
```

Kriteria selesai:
- Kode keluar **0**; log memuat `[FASE-SELESAI] fase=2 ...` dengan `[AMBANG-V3] ... hasil=LULUS`.
- `fase_ringkas.tsv`, `jendela.tsv`, `markers_v3.tsv`, `SHA256SUMS.txt` ada di `--out`.
- Bila kode keluar **bukan 0** → H0 **batal**; jangan lanjut ke Fase 3; laporkan.

---

## 4. Flush state sebelum Fase 3 (Canon §3; butuh persetujuan tertulis)

Canon §3: *flush state* (`restart wazuh-manager` + 60 dtk) sebelum tiap fase. Karena ini restart manager **kedua** di luar M7, perintah di bawah **hanya boleh dijalankan setelah persetujuan tertulis Supervisor/Peneliti pada hari pelaksanaan**. Bila tidak disetujui, Fase 3 tidak dijalankan dan H0 tidak lengkap; jangan mengganti diam-diam dengan jeda lebih pendek. Bila disetujui, jalankan di MANAGER:

```bash
sudo systemctl restart wazuh-manager
sleep 60
systemctl is-active wazuh-manager
sudo /var/ossec/bin/agent_control -l
pgrep -af wazuh-analysisd
```

- Ulangi gate M9–M11; agent `001` harus **Active**.
- **Ulangi kanari K1** (logger `kanari_H0` + satu perintah shell; SYSCALL `exec_detection` dan baris logger di `archives.json` manager dalam ≤ 60 dtk) sebelum marker START Fase 3; simpan bukti terpisah.
- Bila ada gate gagal → STOP; H0 batal.

---

## 5. Fase 3 (T1059.004) — dijalankan di TARGET

```bash
sudo RONDE_V3_HARAP_RULES_SHA=TIDAK_ADA bash /home/targetuser/v3/ronde_v3.sh \
  --fase 3 --iterasi 10 --jeda 250 \
  --art-manifest /home/targetuser/v3/art_manifest_fase3.txt \
  --user targetuser --target-user targetuser \
  --out /home/targetuser/hasil_eksperimen/H0_fase3_<YYYYMMDD>
```

Kriteria selesai:
- Kode keluar **0**; log `[FASE-SELESAI] fase=3 ...` dengan `[AMBANG-V3] ... hasil=LULUS`; `[FASE] subtes_sumber=art_manifest` dengan sha256 manifest = `9768c9a4…b90f1`.
- Artefak + `SHA256SUMS.txt` ada di `--out`.
- Kode keluar **bukan 0** → H0 **batal**; jangan lanjut; laporkan.

---

## 6. Sesudah H0 (sebelum H1)

1. Catat ukuran `archives.json` dan ruang disk persis seperti `USULAN_PREFLIGHT_H0_2026-12-18.md` §7 (`bukti/pasca_H0_<tgl>_archives.txt`).
2. Salin tarball artefak H0 ke luar VM; jangan `truncate` log.
3. Analisis di manager: `analyze_wazuh_eval.py ... --strict-mitre`; ambang `level >= 5`; atribusi via `markers_v3.tsv`; syarat `Alert tak teratribusi = 0`. Skor subset mengikuti `PRAREGISTRASI_H0_2026-12-18.md`.
4. Jangan mengubah rule/skrip/manifest dst. berdasarkan hasil H0 sebelum H1 (Canon §7.4).
