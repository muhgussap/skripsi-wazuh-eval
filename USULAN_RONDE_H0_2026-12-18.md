# USULAN_RONDE_H0_2026-12-18.md

**Status:** **USULAN — BELUM DISETUJUI, JANGAN DIJALANKAN.** Belum ada izin ronde; tidak ada VM yang disentuh.
**Pembaruan 19 Des 2026:** Ronde H0 18 Des **cacat** pada Fase 3 (tanpa `--art-manifest`; deviasi **D-H0-7**, `CATATAN_PEMBIMBING_2026-12-19_D-H0-7.md`). Keputusan Peneliti 19 Des: **Opsi B — ulang H0 penuh** (Fase 2 lalu Fase 3, satu hari kalender, manifest dipakai) memakai paket ini; **ditambahkan §5a gate manual manifest** (berlaku H0 ulang dan H1). `PRAREGISTRASI_H0_2026-12-18.md` tetap beku.
**Tanggal:** 18 Desember 2026
**Dasar:** keputusan Peneliti 18 Des 2026 (H0 = Fase 3 + BENIGN); `PRAREGISTRASI_H0_2026-12-18.md`; `USULAN_PREFLIGHT_H0_2026-12-18.md`; `PROJECT_CANON.md` §4.4 amandemen 17 Des 2026 dan §7.
**Sifat:** paket perintah untuk diperiksa Supervisor/Peneliti. `skrip/ronde_v3.sh` **beku** — tidak diubah.
**Amandemen bertanggal 20 Des 2026 (arahan Supervisor; GO penjadwalan H0', sebelum ronde):** (1) **§5a.1** — `exit 1` diganti fungsi `gate_f3()` dengan `return 1` (`exit` menutup shell/tmux), dan ditambah `sudo -v && sudo -n true` tepat sebelum `sudo ... &` (mencegah sudo meminta kata sandi dan menggantung di latar); (2) *placeholder* tanggal `YYYYMMDD` (berkurung sudut) di blok perintah diganti `HARI=$(TZ=Asia/Makassar date +%Y%m%d)` + `$HARI` (hindari redirection `<`/`>` dan beda tanggal bila VM berzona UTC); nama arsip historis `20261218` **tidak** diubah; (3) awalan `--out` diseragamkan menjadi **`H0U_`** (`H0U_fase2_$HARI`, `H0U_fase3_$HARI`) agar tidak rancu dengan `H0_fase*_20261218`; (4) **§4** — kanari pra-Fase 3 wajib ID unik BARU (berbeda dari kanari Fase 2), ID sama tercetak di `kanari_H0_target.txt` & `kanari_H0_manager.txt` (dibandingkan sebelum marker START), dan `KANARI_ID` diisi tanpa kurung sudut (lihat `USULAN_PREFLIGHT_H0_2026-12-18.md` §5 K1); (5) **§7** — perkiraan durasi 2,5–3 jam. `ronde_v3.sh`, manifest, rule, `PRAREGISTRASI_H0` tetap beku; status tetap **USULAN — BELUM DISETUJUI, JANGAN DIJALANKAN**.

---

## 1. Prasyarat (wajib lulus sebelum ronde dimulai)

1. Semua gate pre-flight lulus: M1–M11 manager, T1–T4/T7 target, dan **kanari K1** (`USULAN_PREFLIGHT_H0_2026-12-18.md`).
2. **M7** (restart manager setelah `logall_json` diubah) sudah mendapat **izin tertulis Peneliti (setelah tinjauan Supervisor) pada hari pelaksanaan**, **setelah hasil M1–M6 ditempelkan**. Izin itu **belum diberikan sekarang**; tanpa izin tertulis hari-H → STOP sebelum M7, lalu **pulihkan `ossec.conf`** dari cadangan dan catat hash kembali `b1ec87f4…8b36` sebelum menutup sesi (`USULAN_PREFLIGHT_H0_2026-12-18.md` §2).
3. Hash skrip dan manifest di target diperiksa (read-only):

```bash
sha256sum /home/targetuser/v3/ronde_v3.sh /home/targetuser/v3/art_manifest_fase3.txt
```

| Berkas | Sha256 yang harus cocok |
|---|---|
| `/home/targetuser/v3/ronde_v3.sh` | `8061705f9139aafc4542dba77e9575c9a48bd0bf07da92ae6897a8064c8690e7` (v3.1, sama dengan `skrip/ronde_v3.sh`) |
| `/home/targetuser/v3/art_manifest_fase3.txt` | `9768c9a47f37c5c36e8240a0f8acaed03e4edf591639e068fc65b7c80e2b90f1` (sama dengan `skrip/art_manifest_fase3.txt`) |

Hash berbeda → **STOP** (jangan ronde).

4. `--out` **baru** (belum ada) untuk tiap fase. Jangan memakai ulang direktori B12 (label lama "r2") dan jangan memakai `--tambahkan`.

---

## 2. Urutan dan cakupan (dipra-registrasi 18 Des, sebelum H0)

- **Fase 2 (BENIGN) lebih dulu**, lalu **Fase 3 (T1059.004)**, dalam **satu hari kalender**.
- Masing-masing `--iterasi 10 --jeda 250`; selisih jam manager–target < 2 dtk (gate `jam_manager` skrip).
- T1110.001 (Fase 1) dan T1046 (Fase 4) **tidak dijalankan**; statusnya `TIDAK DIUKUR` (bukan 0).
- `logall_json` aktif identik selama H0 (dari pre-flight; tidak diubah-ubah di tengah).
- **JANGAN rollback `logall_json` di antara H0 ulang dan H1** (Canon §4.4 amandemen 17 Des 2026): aktifkan sebelum H0 ulang, pertahankan `yes` sampai H1 selesai; rollback hanya setelah H1 dan dicatat sebagai deviasi bertanggal.
- **Flush+restart sebelum tiap fase:** sebelum Fase 2 (= **M7** setelah `logall_json` diubah) dan sebelum Fase 3 (§4). Tanpa flush/restart yang sah, fase tidak dijalankan.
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
HARI=$(TZ=Asia/Makassar date +%Y%m%d)
sudo env RONDE_V3_HARAP_RULES_SHA=TIDAK_ADA bash /home/targetuser/v3/ronde_v3.sh \
  --fase 2 --iterasi 10 --jeda 250 \
  --user targetuser --target-user targetuser \
  --out /home/targetuser/hasil_eksperimen/H0U_fase2_$HARI
```

Kriteria selesai:
- Kode keluar **0**; log memuat `[FASE-SELESAI] fase=2 ...` dengan `[AMBANG-V3] ... hasil=LULUS`.
- `fase_ringkas.tsv`, `jendela.tsv`, `markers_v3.tsv`, `SHA256SUMS.txt` ada di `--out`.
- Bila kode keluar **bukan 0** → H0 **batal**; jangan lanjut ke Fase 3; laporkan.

---

## 4. Flush state sebelum Fase 3 (dan sebelum Fase 2 = M7) — Canon §3

Canon §3: *flush state* (`restart wazuh-manager` + 60 dtk) sebelum tiap fase. **Sebelum Fase 2**, flush ini adalah **M7** (restart setelah `logall_json` diubah). **Sebelum Fase 3**, ini restart manager kedua. Keduanya **hanya boleh dijalankan setelah izin tertulis Peneliti (setelah tinjauan Supervisor) pada hari-H**, yang diberikan **setelah hasil M1–M6 ditempelkan** — **belum diberikan sekarang**. Bila tidak disetujui, Fase 3 tidak dijalankan dan H0 tidak lengkap; jangan mengganti diam-diam dengan jeda lebih pendek. Bila disetujui, jalankan di MANAGER:

```bash
sudo systemctl restart wazuh-manager
sleep 60
systemctl is-active wazuh-manager
sudo /var/ossec/bin/agent_control -l
pgrep -af wazuh-analysisd
```

- Ulangi gate M9–M11; agent `001` harus **Active**.
- **Ulangi kanari K1** (logger `kanari_H0` + satu perintah shell; SYSCALL `exec_detection` dan baris logger di `archives.json` manager dalam ≤ 60 dtk) sebelum marker START Fase 3; **ID unik BARU** yang berbeda dari kanari Fase 2 (dibuat target, diisi ke perintah manager tanpa kurung sudut, dicek tidak kosong + berpola `KANARI_*`), dan ID sama wajib tercetak di `kanari_H0_target.txt` & `kanari_H0_manager.txt` lalu dibandingkan sebelum marker START; simpan bukti terpisah.
- Bila ada gate gagal → STOP; H0 batal.

---

## 5. Fase 3 (T1059.004) — dijalankan di TARGET

> **Jalankan lewat §5a** (mode latar + gate manifest) — blok di bawah adalah isi perintah yang sama; **wajib** memuat `--art-manifest`.

```bash
HARI=$(TZ=Asia/Makassar date +%Y%m%d)
sudo env RONDE_V3_HARAP_RULES_SHA=TIDAK_ADA bash /home/targetuser/v3/ronde_v3.sh \
  --fase 3 --iterasi 10 --jeda 250 \
  --art-manifest /home/targetuser/v3/art_manifest_fase3.txt \
  --user targetuser --target-user targetuser \
  --out /home/targetuser/hasil_eksperimen/H0U_fase3_$HARI
```

Kriteria selesai:
- Kode keluar **0**; log `[FASE-SELESAI] fase=3 ...` dengan `[AMBANG-V3] ... hasil=LULUS`; `[FASE] subtes_sumber=art_manifest` dengan sha256 manifest = `9768c9a4…b90f1`.
- Artefak + `SHA256SUMS.txt` ada di `--out`.
- Kode keluar **bukan 0** → H0 **batal**; jangan lanjut; laporkan.

---

## 5a. Gate manual manifest Fase 3 — dua tahap (berlaku H0 ulang dan H1)

**Latar:** 18 Des 2026 Fase 3 H0 berjalan **tanpa `--art-manifest`** (rekaman `audit(...:3624)` `argc=14`; `bukti_ronde_v3.txt`: `[FASE] subtes_sumber=daftar_lokal_bukan_art`; `f3_iter1.cmd` = `bash -c 'printf ART-T1059-004-1'`) → **D-H0-7**. Skrip `ronde_v3.sh` **beku** (tidak diubah): bila argumen tidak diberikan, skrip diam-diam memakai 10 perintah default.

**Dua tahap yang dipisah tegas:** **(a) cek awal** — segera setelah Fase 3 mulai, menentukan lanjut/henti; **(b) cek akhir fase** — setelah fase selesai, menentukan sah/tidak berdasarkan beban kerja. **Keduanya wajib**; (a) tidak menggantikan (b).

### 5a.1 Cek awal — segera setelah Fase 3 dimulai

```bash
HARI=$(TZ=Asia/Makassar date +%Y%m%d)
OUT=/home/targetuser/hasil_eksperimen/H0U_fase3_$HARI
CONSOLE=/tmp/H0U_fase3_console_$HARI.txt

# Penghentian aman & spesifik: hanya PID proses ronde_v3.sh yang memakai --out "$OUT" ini.
# JANGAN pakai `pkill -f` berpola luas.
stop_ronde() {
  local pola="bash /home/targetuser/v3/ronde_v3\\.sh .*--out ${OUT}( |\$)" pids
  pids=$(sudo pgrep -f "$pola" || true)
  echo "GATE_STOP_PIDS=${pids:-tidak_ada}"
  [ -n "$pids" ] && sudo kill -INT $pids
  sleep 2
  pids=$(sudo pgrep -f "$pola" || true)
  if [ -n "$pids" ]; then
    echo "GATE_STOP_PIDS_KEDUA=$pids"
    sudo kill -TERM $pids
    sleep 2
  fi
  sudo pgrep -af "ronde_v3\\.sh" || echo "proses_ronde_sudah_berhenti"
}

# Gate fase = FUNGSI dengan `return 1` (bukan `exit 1`: exit menutup shell/tmux interaktif).
gate_f3() {
  L=""
  for k in $(seq 1 120); do
    L=$(sudo grep -a -m1 -E '^\[FASE\] subtes_sumber=' "$OUT/bukti_ronde_v3.txt" 2>/dev/null)
    [ -n "$L" ] && break
    sleep 1
  done
  EXP="[FASE] subtes_sumber=art_manifest berkas=/home/targetuser/v3/art_manifest_fase3.txt sha256=9768c9a47f37c5c36e8240a0f8acaed03e4edf591639e068fc65b7c80e2b90f1"
  echo "GATE_FASE3_LINE=$L"
  if [ "$L" != "$EXP" ]; then
    echo "GATE-MANIFEST FAIL — hentikan fase sekarang"
    stop_ronde
    return 1
  fi

  # f3_iter1.cmd ditulis skrip (ronde_v3.sh:869) tepat SEBELUM iterasi 1 dieksekusi
  # (jalankan di baris 870), yaitu segera setelah marker START iter=1 (baris 979 → kerja baris 981).
  # Jadi berkas .cmd sudah ada walau iterasi 1 belum selesai; tunggu maks 120 dtk.
  C1=""
  for k in $(seq 1 120); do
    C1=$(sudo head -n 1 "$OUT/ronde/f3_iter1.cmd" 2>/dev/null)
    [ -n "$C1" ] && break
    sleep 1
  done
  echo "GATE_FASE3_ITER1=$C1"
  case "$C1" in
    *Invoke-AtomicTest*) echo "GATE-ITER1 OK"; return 0 ;;
    *) echo "GATE-ITER1 FAIL — hentikan fase sekarang"
       stop_ronde
       return 1 ;;
  esac
}

# Gate sudo SEBELUM latar: `sudo -v` menyegarkan kredensial di foreground, lalu `sudo -n true`
# memastikan sudo siap tanpa kata sandi; tanpa ini `sudo ... &` bisa menggantung di latar.
if ! (sudo -v && sudo -n true); then
  echo "GATE-SUDO FAIL — sudo belum siap; fase TIDAK dijalankan (jangan lanjut)"
else
  sudo env RONDE_V3_HARAP_RULES_SHA=TIDAK_ADA bash /home/targetuser/v3/ronde_v3.sh \
    --fase 3 --iterasi 10 --jeda 250 \
    --art-manifest /home/targetuser/v3/art_manifest_fase3.txt \
    --user targetuser --target-user targetuser \
    --out "$OUT" > "$CONSOLE" 2>&1 &
  BG=$!

  if gate_f3; then
    wait "$BG"
  else
    echo "GATE_FASE3 GAGAL — gate (a) tidak lulus; fase dihentikan; catat deviasi, jangan skor"
    # stop_ronde sudah mengirim SIGINT/SIGTERM ke PID spesifik; tidak memakai `wait` di sini.
  fi
fi
```

> **Batas waktu tunggu diseragamkan 19 Des 2026: SATU angka — 120 dtk** untuk kedua loop §5a.1 (`[FASE] subtes_sumber=` dan `f3_iter1.cmd`), menggantikan 300 dtk pada loop pertama (revisi 19 Des sebelumnya). **Alasan teknis:** (i) `ronde_v3.sh` menjalankan `preflight` (baris 951) dan `buat_wordlist` (952) **sebelum** `mulai` (955) dicatat di baris 956; baris `[FASE] subtes_sumber=` dicetak oleh `case` baris 963–968, hanya 4 panggilan `log` (957–960) sesudahnya, dan **sebelum** loop iterasi (976). (ii) Pada run 18 Des, invokasi `EXECVE 3624` epoch `1797601543.892` → `[FASE] fase=3 mulai=2026-12-18T21:45:53+08:00` epoch `1797601553` = **≈9 dtk** untuk preflight+wordlist, lalu baris sumber muncul ≤1 dtk sesudahnya. (iii) `f3_iter1.cmd` ditulis baris **869** segera setelah `marker START` baris 979 → `kerja` baris 981 → `kerja_t1059`; **tidak ada `sleep`** sebelum iterasi 1; eksekusi baru mulai baris 870 (`jalankan` → 798–800). Maka 120 dtk (polling 1 dtk) memberi margin >10× atas ≈10 dtk terukur, sedangkan 300 dtk tidak menambah keamanan dan hanya memperpanjang fase salah sebelum dihentikan. **Konsekuensi:** loop kedua (`.cmd`, maks 120 dtk) tetap; loop pertama kini juga **120 dtk**.

> **Catatan eksekusi (19 Des 2026, read-only `skrip/ronde_v3.sh` sha256 `8061705f…690e7`):** baris `[FASE] subtes_sumber=` dicetak **sebelum** loop iterasi (baris 963–968); `f3_iter1.cmd` ditulis di `kerja_t1059` baris **869** lalu perintah dijalankan `jalankan` baris **870** (eksekusi `timeout 200 … bash -c "$cmd"` baris 798–800), dipanggil dari `kerja` baris 981 setelah `marker START` baris 979. **Konsekuensi:** cek `f3_iter1.cmd` dilakukan **sebelum** iterasi 1 selesai (dalam detik pertama fase, jauh sebelum jeda 250 dtk). **Alternatif aman:** jalankan perintah tanpa `&` di foreground lalu tekan **Ctrl+C** (SIGINT) di terminal yang sama saat gate gagal.

**Aturan 5a.1:**
1. Baris `[FASE] subtes_sumber=` harus **tepat** `$EXP` (sumber `art_manifest`, path persis `/home/targetuser/v3/art_manifest_fase3.txt`, sha256 `9768c9a4…b90f1`; jangan menambal `EXP`). Bila `daftar_lokal_bukan_art`, path lain, sha lain, atau baris tidak muncul dalam **120 dtk** → **hentikan fase saat itu juga** dengan `stop_ronde` (SIGINT ke PID `ronde_v3.sh` yang memakai `--out "$OUT"`; **bukan** `pkill -f` berpola luas), catat **deviasi** (tanggal, iterasi terakhir, berkas), simpan bukti, jangan skor.
2. `f3_iter1.cmd` **wajib** memuat `Invoke-AtomicTest` (bukan `bash -c 'printf ART-T1059-004-1'`); bila tidak → hentikan fase (aturan 1). Bila setelah `stop_ronde` masih ada anak `timeout 200`/`pwsh` dari PID yang sama, biarkan selesai (maks 200 dtk) atau `sudo kill -TERM <pid anak spesifik>`; jangan pakai pola luas.
3. **Bedakan waktu gagal (review 19 Des):** bila gagal **sebelum** marker `START iter=1` (belum ada pengukuran) → fase belum mengukur; pengulangan di hari yang sama hanya dengan **izin tertulis Peneliti (setelah tinjauan Supervisor)**. Bila **sesudah** iterasi berjalan → deviasi; **jangan** ulang di hari yang sama dan jangan skor.
4. **Khusus H1:** selain gate manifest, gate `ruleset_manager` wajib `OK` dengan `RONDE_V3_HARAP_RULES_SHA` = sha256 rule tuned yang dibekukan dan `ssh ... 'sudo -n true; echo $?'` = `0`; `LEWAT`/`FAIL` → jangan jalankan H1.
5. Simpan keluaran konsol (`/tmp/H0U_fase3_console_$HARI.txt`), `f3_iter1.cmd`, dan `bukti_ronde_v3.txt` + sidecar `.sha256` ke `bukti/` (oleh Peneliti). Gate ini kontrol manual operator — bila tidak dijalankan, catat sebagai **deviasi prosedur**.
6. **Bukti tambahan (opsional):** `sudo grep -a 'ronde_v3.sh' /var/log/audit/audit.log | grep -F 'H0U_fase3' | tail -n 5` (rekaman EXECVE invokasi yang memuat `--art-manifest`).

### 5a.2 Cek akhir fase — setelah `[FASE-SELESAI]`, sebelum fase dinyatakan sah

```bash
sudo grep -a -E '^\[AMBANG-V3\] fase=3' "$OUT/bukti_ronde_v3.txt"
sudo grep -L 'Invoke-AtomicTest' "$OUT"/ronde/f3_iter*.cmd   # harus KOSONG (semua 10 .cmd memuat Invoke-AtomicTest)
```

**Aturan 5a.2:**
1. `[AMBANG-V3] ... execve_kerja_serial` harus **≈ 490** (pembanding **B12** = 490; delta ≈ 49/iterasi), **bukan** sekadar `hasil=LULUS` — skrip hanya menuntut `execve_kerja >= 10`, sehingga 32 pun `LULUS` (kasus D-H0-7). Bila ≈32 atau jauh di bawah 490 → fase **tidak sah**, catat deviasi.
2. `grep -L` di atas harus **kosong**; bila ada `.cmd` tanpa `Invoke-AtomicTest` → fase **tidak sah**.
3. Simpan kedua keluaran ke `bukti/` (oleh Peneliti) + sidecar `.sha256`.

---

## 6. Sesudah H0 (sebelum H1)

1. Catat ukuran `archives.json` dan ruang disk persis seperti `USULAN_PREFLIGHT_H0_2026-12-18.md` §7 (`bukti/pasca_H0_<tgl>_archives.txt`).
2. Salin tarball artefak H0 ke luar VM; jangan `truncate` log.
3. Analisis di manager: `analyze_wazuh_eval.py ... --strict-mitre`; ambang `level >= 5`; atribusi via `markers_v3.tsv`; syarat `Alert tak teratribusi = 0`. Skor subset mengikuti `PRAREGISTRASI_H0_2026-12-18.md`.
4. Jangan mengubah rule/skrip/manifest dst. berdasarkan hasil H0 sebelum H1 (Canon §7.4).

---

## 7. Logistik hari-H (daftar periksa, 18 Des 2026)

**Perkiraan (revisi 20 Des 2026):** **2,5–3 jam** — pengukuran 18 Des: Fase 2 ≈ 46 mnt dan Fase 3 ≈ 39 mnt; H0' dapat sedikit lebih lama karena manifest penuh (≈ 490 EXECVE) ditambah pre-flight, restart manager + 60 dtk, kanari, dan pengarsipan. Perkiraan lama 1,5–2 jam tidak dipakai lagi.

**Sebelum mulai (wajib):**
- [ ] Laptop **tercolok ke listrik** (bukan baterai).
- [ ] **Mode tidur/hibernate dimatikan** (Windows: *Sleep = Never*, tutup layar = *Do nothing*), *screensaver* tidak mengunci sesi VM.
- [ ] **Windows Update ditunda** (tunda pembaruan + jam aktif; jangan restart).
- [ ] **VM tidak di-pause/suspend**; VMware/VirtualBox tetap berjalan di latar, tidak ada *snapshot* di tengah ronde.
- [ ] Tidak ada pekerjaan berat lain di laptop (kompilasi, unduhan besar) dan tidak ada ronde/eksperimen lain di VM.
- [ ] Jam manager–target sudah dicek lewat gate `jam_manager` skrip (≤ 2000 ms).

**Bila laptop tidur/restart atau VM di-pause di tengah ronde:** ronde **dibatalkan**; dicatat sebagai **deviasi** (tanggal, fase, iterasi terakhir yang selesai); jangan dilanjutkan dari titik terakhir dan jangan diulang di hari yang sama tanpa keputusan Supervisor. Log yang sudah ada tidak di-`truncate`; simpan sebagai bukti kegagalan/deviasi.
