# CATATAN_PEMBIMBING_2026-12-13_verifikasi_K02a.md

**Tanggal:** 13 Desember 2026
**Objek:** commit `a737ad4` (tiga bukti pemantauan agen) dan `8a47c00` (penutupan K-02a).
**Sifat:** verifikasi data oleh Pembimbing. **Ini bukan review independen** — Pembimbing adalah pihak yang menutup K-02a. Review independen sudah dilakukan Reviewer 13 Des (`catatan/review_2026-12-13_k02a.md`; ringkasan bagian 7).

---

## 1. Verdict

1. **Status `CLOSED` pada K-02a dipertahankan** untuk lingkup **pengukuran Opsi A**: 490 EXECVE kerja, 0 alert level >= 5 di jendela fase, 0/10 strict-mitre T1059.004, **0 alert level >= 5 tak teratribusi** (21 level 3: 20 di jendela + 1 di buffer +8 dtk). Reviewer independen sampai pada kesimpulan yang sama (bagian 7).
2. **Selisih 60 vs 49 tetap `DUGAAN-KUAT`**, bukan TERKUNCI. Rincian 52/49 iterasi 1 menjelaskan **49 core**, bukan **11 proses tambahan** di jendela uji manifest; 11 proses itulah selisihnya (bagian 4).
3. **Perbaikan redaksi diperlukan dan sudah diterapkan** (bagian 5): (a) penegasan bahwa 21 alert PAM berasal dari `journald`, bukan `audit.log`; (b) lampiran komposisi 52/49 dengan penanda `[VERIFIKASI]` untuk pembagian 23/24; (c) caveat “syarat ii/iii belum penuh” di baris LEDGER.
4. `K-02b` tetap `OPEN`; tidak ada perubahan status lain.
5. **Reviewer independen (13 Des) mempertahankan `CLOSED`** dengan empat koreksi redaksi wajib: “rantai” → “prasyarat rantai”, kualifikasi “0 tak teratribusi”, erratum baris “No entries”, dan catatan self-hash `bukti_ronde_v3.txt` (bagian 7).
6. **Koreksi label:** tiga execve yang gagal bukan “`runuser` tanpa `EXECVE`” karena UID, melainkan `success=no exit=-2` (ENOENT) dan justru ber-`uid=1001` (bagian 4.1).

---

## 2. Verifikasi tiga berkas `a737ad4`

Dihitung ulang di host; **cocok** dengan sidecar `.sha256` masing-masing:

| berkas | sha256 (host = sidecar) | status |
|---|---|---|
| `bukti/ossec_log_agent_20261212.txt` | `fb85230a…b672` | cocok |
| `bukti/ossec_log_agent_20261212_b.txt` | `1a49f9e3…7679` | cocok |
| `bukti/ossec_log_agent_20261212_c.txt` | `01db5dd4…abd8` | cocok |

Isi yang relevan:

- `_b`: `localfile` audit di `ossec.conf` baris 205–208 (`log_format=audit`, `location=/var/log/audit/audit.log`).
- `_c`: hanya **dua** baris `1950` untuk `audit.log` di seluruh `ossec.log` — 12 Des 08:52:22 (pid 1005) dan 13 Des 06:45:43 (pid 979). Jendela r2 (14:24:40–15:05:05) berada di antara keduanya → tidak ada restart `logcollector` selama r2.
- `_b`: `agentd` gagal konek 14:22:16–14:22:46 (manager restart), pulih 14:22:56 — **sebelum** fase mulai.

---

## 3. Pemeriksaan klaim pada `8a47c00`

| klaim | status | catatan |
|---|---|---|
| `localfile` audit terpasang | **TERKUNCI** | `_b` baris 205–208 |
| `logcollector` memantau tanpa restart | **TERKUNCI** | hanya 2 baris `1950`; 08:52:22 → 06:45:43 |
| 21 alert PAM agen 001 14:24:41–15:05:13 | **TERKUNCI** | 10× `5501` + 11× `5502`; level 3; **`location=journald`** |
| PAM membuktikan pembacaan `audit.log` per baris | **TIDAK** | PAM berasal dari `journald`, bukan `audit.log`; ini hanya membuktikan kanal agen |
| `archives.json`/`logall_json` nonaktif | **rujukan Canon** | Canon §3; **tidak dicek ulang** di manager pada sesi ini — bila aktif, batas klaim per-baris berubah |
| “hash `ossec.conf` tidak berubah” | **`[VERIFIKASI]`** | berkas `_b` menyatakan demikian, tetapi **tidak mencetak nilai hash** |
| hash ruleset default | **post-hoc** | daftar 168 hash di berkas logtest 12 Des; bukan gate pra-ronde |
| K-02a ditutup sebelum review Reviewer | **fakta tata kelola** | sudah dinyatakan di catatan §0.6/§3; bukan klaim bahwa syarat Reviewer terpenuhi |

**Kesimpulan bagian 3:** batas klaim “rantai operasional, bukan per-baris” **memadai** setelah penegasan `journald` ditambahkan. Penandaan `[VERIFIKASI]` pada klaim hash `_b` **sudah tepat**; tidak dinaikkan menjadi TERKUNCI.

---

## 4. Rincian 52/49 dan selisih 60 vs 49

### 4.1 Yang terverifikasi (iterasi 1, `1797056680–1797056696`)

| metrik | hasil |
|---|---|
| `SYSCALL` execve `uid=1001` | **52** |
| `EXECVE` beririsan | **49** |
| execve `runuser` gagal (`success=no exit=-2`, ENOENT; `uid=1001`) | **3** (serial 5553–5555) |
| launcher `bash` + `pwsh` | **2** (serial 5556–5557; PID 3942 sama) |
| proses uji/cleanup | **47** |
| `comm` 47 | `sh` 12, `hostname` 5, `id` 5, `cut` 4, `ip` 4, `sed` 4, `bash` 2, `whoami` 3, `base64` 2, `rm` 2, `chmod` 1, `mktemp` 1, `ping` 1, `uname` 1 |

### 4.2 Pembagian 23/24 — belum dapat direproduksi

Pembagian “23 discovery ART + 24 sub-tes & cleanup” **tidak dapat diverifikasi** dari artefak yang dikomit: klasifikasi discovery vs sub-tes membutuhkan pemetaan serial-per-serial ke sumber atomics (tidak ada di repo). Pengelompokan alternatif:

- berbasis blok (sebelum payload tiap sub-tes): **20 discovery + 27 payload/cleanup** (interpretasi Pembimbing);
- berbasis `comm`: **25 discovery-like + 22 lainnya** (interpretasi Pembimbing).

Karena itu angka 23/24 berstatus **`[VERIFIKASI]`**; yang TERKUNCI hanya total 52/49/3 dan 2 launcher.

### 4.3 Mengapa 60 vs 49 tidak tertutup oleh rincian 52/49

Jendela uji manifest 12 Des 12:39:07–12:39:20:

- 63 `SYSCALL` `uid=1001`; 68 `EXECVE` unik; irisan = **60**.
- 60 = **49 core** (sama dengan komposisi iterasi) + **11 proses tambahan** (serial 3505–3509, 3562–3566, 3574): `awk` 1, `sed` 1 (satu dari 5), `date` 4, `timeout` 1, `sleep` 1, `head` 1, `sudo` 2.
- Struktur induk: **semua 11** ber-`ppid` 3903 atau 3936; **49 core** berada di bawah `timeout` 3941 (anak 3903). Ini konsisten dengan “bookkeeping harness/operator”, tetapi **execve pid 3903 tidak ditemukan** di lima berkas audit yang tersimpan (yang ada hanya pid 3903 dari 26 Nov, kemungkinan daur ulang PID). Tanpa identitas 3903, “bookkeeping” tetap **DUGAAN-KUAT**.

**Jadi:** rincian 52/49 menjawab komposisi **49**, bukan **11 tambahan**. Yang menjelaskan selisih 60−49 adalah daftar 11 proses §2.2b; statusnya tetap **DUGAAN-KUAT** sampai ada bukti identitas 3903/3936, keluaran harness uji manifest, atau rekonsiliasi serial-level 60 proses.

---

## 5. Redaksi yang diterapkan (tanpa mengubah status)

1. `CATATAN_PEMBIMBING_2026-12-12_fase3_r2.md` §2.1b: ditambahkan komposisi 52/49 di atas, penanda `[VERIFIKASI]` untuk 23/24, dan pernyataan bahwa rincian ini tidak menutup 60 vs 49.
2. §2.8 butir 3: ditambahkan “PAM berasal dari `journald`, bukan `audit.log` — membuktikan kanal agen, bukan pembacaan per baris”.
3. `LEDGER.md` baris K-02a: ditambahkan “PAM berasal dari `journald`, bukan `audit.log`” dan “syarat ii/iii Reviewer belum penuh”. Status tetap `CLOSED`.
4. §0.6, §2.8, §3, §4.1: “rantai operasional” → **“prasyarat rantai operasional”**, disertai daftar yang **tidak** terbukti (pembacaan/pengiriman baris `audit.log` selama r2) dan bukti pendukung `audit.log`→manager 03:18–05:02 (sebelum restart 08:52:20).
5. “0 tak teratribusi” → **“0 alert level >= 5 tak teratribusi (21 level 3: 20 di jendela + 1 di buffer +8 dtk)”**.
6. Label “`runuser` tanpa `EXECVE`” → **“execve `runuser` gagal (`success=no exit=-2`, ENOENT; `uid=1001`)”**.
7. `LEDGER.md`: commit penutup dicatat `8a47c00` dan pembenaran `a57ad97`; hasil review Reviewer dicantumkan.

---

## 6. Rekomendasi

1. **Pertahankan `CLOSED`** untuk K-02a pada lingkup pengukuran; jangan naikkan klaim menjadi “pengiriman per-baris terbukti”.
2. **Pertahankan `DUGAAN-KUAT`** untuk 60 vs 49. Untuk mengunci, perlukan salah satu: (a) command line/script pid 3903; (b) keluaran `uji_manifest` yang mencantumkan 11 perintah; (c) rekonsiliasi serial-level seluruh 60 proses dengan kategori.
3. **Reviewer sudah meninjau** `a737ad4`/`8a47c00` secara independen 13 Des (`catatan/review_2026-12-13_k02a.md`): `CLOSED` dipertahankan untuk lingkup pengukuran, dengan 4 koreksi redaksi yang sudah diterapkan. Bila muncul dokumen yang menulis “pengiriman `audit.log` terbukti” atau “celah ruleset terbukti oleh 0/10”, K-02a wajib dibuka kembali (Reviewer §8).
4. Jangan menulis “23 discovery / 24 sub-tes” di Bab IV sebelum lampiran serial-level tersedia; gunakan angka yang TERKUNCI (52/49/3; 2 launcher; 11 tambahan).

---

## 7. Tinjauan independen Reviewer (13 Des)

Berkas: `catatan/review_2026-12-13_k02a.md`. Verdict Reviewer: **`CLOSED` dipertahankan untuk lingkup pengukuran, dengan 4 koreksi redaksi wajib.** Reviewernya menyatakan tidak dapat membuka `audit_backup_fase3_20261212_r2.tar.gz` (`tar`/`gzip` diblokir), sehingga angka serial-level 52/49/3 dan 11 proses tetap `[VERIFIKASI]`/`DUGAAN-KUAT` dari sisi Reviewer.

### 7.1 Yang saya verifikasi ulang dari temuan Reviewer (cocok)

| temuan Reviewer | verifikasi Pembimbing | status |
|---|---|---|
| `bukti_ronde_v3.txt` sidecar `b83e1c30…` = hash **154 baris pertama**; berkas utuh `746b3f36…` | `head -154` termasuk LF = `b83e1c30f1a793a2551c8b8237373b7cd052b9bcd95d6ec7b85035394b80faff`; berkas 194 baris, hash utuh `746b3f36…9367e6` | **BENAR** — artefak urutan penulisan, bukan manipulasi |
| `pasca_fase3_20261212_r2.txt` “— No entries —” mustahil harfiah (21 PAM dari `journald`) | baris 10–11 berkas; perintah `journalctl` tidak tercetak; 21 PAM `location=journald` | **BENAR** — erratum; jangan dikutip sebagai “journald bersih” |
| Jalur `audit.log`→manager hidup 12 Des **sebelum** 08:52:20 | `alerts.json`: `80711` lvl 10 ×4 @03:18:56, `80705` lvl 3 @03:18:56, `80730` lvl 3 @04:12:29/04:57:41/05:02:51; semua `location=/var/log/audit/audit.log`, decoder `auditd` | **BENAR** — bukti pendukung, bukan per-baris |
| Hash pra-ronde `ossec.conf` tersedia meski `_b` tidak mencetak | `prov_ringkas.txt` (dan dry-run) = `ossec_conf_sha256=d8257be69720258fd979bd0170b98821b0986561a9cff61b78f7058598efc14b` | **BENAR** — nilai pasca-ronde tetap tidak dicetak |
| Commit penutup = `8a47c00`, bukan `a57ad97` | `git log`: `a737ad4 → 8a47c00 → a57ad97` | **BENAR** — sudah dicatat di `LEDGER.md` |

### 7.2 Koreksi atas penjelasan alternatif Reviewer

Reviewer mengusulkan bahwa tiga serial `runuser` seharusnya tidak masuk himpunan `uid=1001` karena “`runuser` berjalan sebagai root”. Data mentah tidak mendukung: ketiga `SYSCALL` (5553–5555) ber-`auid=1001 uid=1001 euid=1001`, `comm="runuser"`, `pid=6689 ppid=6688`, dan **`success=no exit=-2`** (ENOENT). Jadi sebabnya **execve gagal**, bukan UID. Angka 49 tidak berubah; hanya label yang dikoreksi.

### 7.3 Empat koreksi redaksi wajib — sudah diterapkan

1. “Rantai operasional terkonfirmasi” → **“Prasyarat rantai operasional terkonfirmasi”** + daftar yang tidak terbukti (§0.6, §2.8, §3, §4.1, `LEDGER.md`).
2. “0 tak teratribusi” → **“0 alert level >= 5 tak teratribusi (21 level 3: 20 di jendela + 1 buffer +8 dtk)”**.
3. Baris “No entries” **tidak dikutip**; dicatat sebagai erratum yang menunggu perintah `journalctl` asli.
4. Self-hash `bukti_ronde_v3.txt` dicatat di §7.1: verifikasi ulang dengan `head -154 bukti_ronde_v3.txt | sha256sum`; untuk ronde berikutnya hash induk dihitung **setelah** berkas ditutup.

### 7.4 Usul gate untuk H0/H1 (belum dilaksanakan; butuh keputusan Peneliti)

1. Uji ingest kanari 5 menit **sebelum** START: `logall_json` sementara → execve bertanda → cek `archives.json` → matikan → baru mulai ronde.
2. Gate `ruleset_manager` gagal-keras: hash direktori ruleset + `local_rules.xml` dibandingkan dengan nilai beku (mengganti `sha256_manager=TIDAK_ADA`).
3. `agent_control -l` dari manager sebagai gate status `Active`.
4. Cetak nilai hash `ossec.conf` **pra dan pasca**.
5. Hitung hash artefak induk setelah berkas ditutup.

**Catatan:** usul ini tidak mengubah status K-02a; ia menjadi syarat desain ronde H0/H1 (K-02b).
