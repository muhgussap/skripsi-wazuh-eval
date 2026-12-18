# USULAN_RONDE_H0_2026-12-18.md

**Status:** **USULAN — BELUM DISETUJUI, JANGAN DIJALANKAN.** Belum ada izin ronde; tidak ada VM yang disentuh.
**Tanggal:** 18 Desember 2026
**Dasar:** keputusan Peneliti 18 Des 2026 (H0 = Fase 3 + BENIGN); `PRAREGISTRASI_H0_2026-12-18.md`; `USULAN_PREFLIGHT_H0_2026-12-18.md`; `PROJECT_CANON.md` §4.4 amandemen 17 Des 2026 dan §7.
**Sifat:** paket perintah untuk diperiksa Supervisor/Peneliti. `skrip/ronde_v3.sh` **beku** — tidak diubah.

---

## 1. Prasyarat (wajib lulus sebelum ronde dimulai)

1. Semua gate pre-flight lulus: M1–M11 manager, T1–T4/T7 target, dan **kanari K1** (`USULAN_PREFLIGHT_H0_2026-12-18.md`).
2. **M7** (restart manager setelah `logall_json` diubah) sudah mendapat **persetujuan tertulis Supervisor pada hari pelaksanaan**, **setelah hasil M1–M6 ditempelkan** ke Supervisor. Izin itu **belum diberikan sekarang**; tanpa izin tertulis hari-H → STOP sebelum M7, lalu **pulihkan `ossec.conf`** dari cadangan dan catat hash kembali `b1ec87f4…8b36` sebelum menutup sesi (`USULAN_PREFLIGHT_H0_2026-12-18.md` §2).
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
- **Catatan gate ruleset (18 Des 2026):** gate di `ronde_v3.sh` baris 589 membaca `/var/ossec/etc/rules/local_rules.xml` lewat ssh **tanpa sudo**; berkas `root:wazuh` mode 640 → pembacaan sebagai `wazuhadmin` dapat gagal dan mengeluarkan `TIDAK_ADA`. Untuk **H0** itu **kebetulan cocok** dengan nilai harapan, sehingga gate bisa **lulus palsu** — karena itu ketiadaan `local_rules.xml` wajib dibuktikan gate **M4** (`ls -la /var/ossec/etc/rules/`, dengan `sudo`). Untuk **H1** (hash rule terpasang), gate tanpa sudo akan **gagal palsu**; siapkan:

```bash
export RONDE_MANAGER_RULES_CMD="ssh -o BatchMode=yes -o ConnectTimeout=4 wazuhadmin@192.168.56.10 'sudo sha256sum /var/ossec/etc/rules/local_rules.xml 2>/dev/null || echo TIDAK_ADA'"
```

  (variabel ini punya prioritas di baris 589; keberhasilan `sudo` non-interaktif lewat ssh **wajib diverifikasi** sebelum H1, [VERIFIKASI]). Semua perintah skrip tetap dijalankan lewat `sudo env ...` (lihat §3/§5), karena `sudo VAR=...` tidak meneruskan variabel.

- **Uji sudo non-interaktif untuk H1 (pre-flight H1, 18 Des 2026):** sebelum H1, jalankan `ssh -o BatchMode=yes wazuhadmin@192.168.56.10 'sudo -n true; echo $?'` → harus tercetak **`0`**. Bila bukan 0 → **STOP**, jangan menjalankan H1, **jangan mengubah `/etc/sudoers` atau grup tanpa persetujuan Peneliti**; laporkan. Keluaran disimpan di `bukti/` + sidecar `.sha256`.

---

## 3. Fase 2 (BENIGN) — dijalankan di TARGET

```bash
sudo env RONDE_V3_HARAP_RULES_SHA=TIDAK_ADA bash /home/targetuser/v3/ronde_v3.sh \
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

Canon §3: *flush state* (`restart wazuh-manager` + 60 dtk) sebelum tiap fase. Karena ini restart manager **kedua** di luar M7, perintah di bawah **hanya boleh dijalankan setelah izin tertulis Supervisor pada hari-H**, yang menurut arahan 18 Des 2026 diberikan **setelah hasil M1–M6 ditempelkan** — **belum diberikan sekarang**. Bila tidak disetujui, Fase 3 tidak dijalankan dan H0 tidak lengkap; jangan mengganti diam-diam dengan jeda lebih pendek. Bila disetujui, jalankan di MANAGER:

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
sudo env RONDE_V3_HARAP_RULES_SHA=TIDAK_ADA bash /home/targetuser/v3/ronde_v3.sh \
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

---

## 7. Logistik hari-H (daftar periksa, 18 Des 2026)

**Perkiraan lama:** **1,5–2 jam** (Fase 2 ≈ 10 × 250 dtk ≈ 42 mnt + overhead; Fase 3 ≈ 10 × 250 dtk ≈ 42 mnt + overhead ART; sisa untuk pre-flight, kanari, flush/restart manager + 60 dtk, dan penyalinan bukti).

**Sebelum mulai (wajib):**
- [ ] Laptop **tercolok ke listrik** (bukan baterai).
- [ ] **Mode tidur/hibernate dimatikan** (Windows: *Sleep = Never*, tutup layar = *Do nothing*), *screensaver* tidak mengunci sesi VM.
- [ ] **Windows Update ditunda** (tunda pembaruan + jam aktif; jangan restart).
- [ ] **VM tidak di-pause/suspend**; VMware/VirtualBox tetap berjalan di latar, tidak ada *snapshot* di tengah ronde.
- [ ] Tidak ada pekerjaan berat lain di laptop (kompilasi, unduhan besar) dan tidak ada ronde/eksperimen lain di VM.
- [ ] Jam manager–target sudah dicek lewat gate `jam_manager` skrip (≤ 2000 ms).

**Bila laptop tidur/restart atau VM di-pause di tengah ronde:** ronde **dibatalkan**; dicatat sebagai **deviasi** (tanggal, fase, iterasi terakhir yang selesai); jangan dilanjutkan dari titik terakhir dan jangan diulang di hari yang sama tanpa keputusan Supervisor. Log yang sudah ada tidak di-`truncate`; simpan sebagai bukti kegagalan/deviasi.
