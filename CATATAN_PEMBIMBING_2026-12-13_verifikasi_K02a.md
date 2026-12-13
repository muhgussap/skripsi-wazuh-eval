# CATATAN_PEMBIMBING_2026-12-13_verifikasi_K02a.md

**Tanggal:** 13 Desember 2026
**Objek:** commit `a737ad4` (tiga bukti pemantauan agen) dan `8a47c00` (penutupan K-02a).
**Sifat:** verifikasi data oleh Pembimbing. **Ini bukan review independen** — Pembimbing adalah pihak yang menutup K-02a. Validitas independen tetap memerlukan `@reviewer` (lihat bagian 6).

---

## 1. Verdict

1. **Status `CLOSED` pada K-02a dipertahankan** untuk lingkup **pengukuran Opsi A**: 490 EXECVE kerja, 0 alert level >= 5 di jendela fase, 0/10 strict-mitre T1059.004, 0 alert tak teratribusi.
2. **Selisih 60 vs 49 tetap `DUGAAN-KUAT`**, bukan TERKUNCI. Rincian 52/49 iterasi 1 menjelaskan **49 core**, bukan **11 proses tambahan** di jendela uji manifest; 11 proses itulah selisihnya (bagian 4).
3. **Perbaikan redaksi diperlukan dan sudah diterapkan** (bagian 5): (a) penegasan bahwa 21 alert PAM berasal dari `journald`, bukan `audit.log`; (b) lampiran komposisi 52/49 dengan penanda `[VERIFIKASI]` untuk pembagian 23/24; (c) caveat “syarat ii/iii belum penuh” di baris LEDGER.
4. `K-02b` tetap `OPEN`; tidak ada perubahan status lain.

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
| `runuser` tanpa `EXECVE` | **3** (serial 5553–5555) |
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

---

## 6. Rekomendasi

1. **Pertahankan `CLOSED`** untuk K-02a pada lingkup pengukuran; jangan naikkan klaim menjadi “pengiriman per-baris terbukti”.
2. **Pertahankan `DUGAAN-KUAT`** untuk 60 vs 49. Untuk mengunci, perlukan salah satu: (a) command line/script pid 3903; (b) keluaran `uji_manifest` yang mencantumkan 11 perintah; (c) rekonsiliasi serial-level seluruh 60 proses dengan kategori.
3. Minta `@reviewer` meninjau `a737ad4` + `8a47c00` secara independen. Bila Reviewer menolak penutupan, buka kembali K-02a dan catat sebagai deviasi.
4. Jangan menulis “23 discovery / 24 sub-tes” di Bab IV sebelum lampiran serial-level tersedia; gunakan angka yang TERKUNCI (52/49/3; 2 launcher; 11 tambahan).
