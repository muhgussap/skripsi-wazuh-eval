# SETUP_OPENCODE.md: Penerapan dan Uji Konfigurasi 3 Agent

Dokumen ini menjelaskan kondisi **setelah penerapan** di OpenCode v2.4.3. Konfigurasi memakai bentuk V2 (`agents`, `system`, `permissions`), bukan bentuk V1 (`agent`, `prompt`, `permission`, `task`, `bash`).

## 1. Struktur folder saat ini

```text
Skripsi/
├── opencode.jsonc            # config proyek (agents, permissions, instructions)
├── AGENTS.md                 # aturan bersama, dimuat otomatis
├── PROJECT_CANON.md          # sumber kebenaran, dimuat via "instructions"
├── LEDGER.md                 # status item K-xx / C-xx (penulis: Pembimbing)
├── AGENTS_PEMBIMBING.md      # system prompt agent pembimbing
├── AGENTS_PARTNER.md         # system prompt agent teknis
├── AGENTS_REVIEWER.md        # system prompt agent reviewer
├── SETUP_OPENCODE.md
├── catatan/
│   ├── catatan_reviewer_untuk_agent.md
│   ├── review_penguncian_baseline_untuk_agent.md
│   └── review_<tanggal>_<topik>.md        # keluaran baru Reviewer
├── data/
│   ├── alerts.json
│   ├── markers.txt
│   ├── SHA256SUMS.txt
│   ├── baseline_locked_2026-11-26.tar.gz
│   └── hasil_default_resmi/
│       ├── classification_audit.csv
│       ├── summary.txt
│       └── window_units.csv
├── bukti/                    # keluaran terminal dari Peneliti
├── skrip/                    # skrip baru dari Teknis
└── rules/                    # rule XML dari Teknis
```

`backup/` tetap utuh sebagai cadangan. Folder `setup/` sudah dihapus setelah isinya disalin ke root.

## 2. Pemetaan jalur lama -> baru

| Jalur lama | Jalur baru |
|---|---|
| `catatan_reviewer_untuk_agent.md` | `catatan/catatan_reviewer_untuk_agent.md` |
| `review_penguncian_baseline_untuk_agent.md` | `catatan/review_penguncian_baseline_untuk_agent.md` |
| `backup/baseline_locked_2026-11-26/alerts.json` | `data/alerts.json` |
| `backup/baseline_locked_2026-11-26/markers.txt` | `data/markers.txt` |
| `backup/baseline_locked_2026-11-26/SHA256SUMS.txt` | `data/SHA256SUMS.txt` |
| `backup/baseline_locked_2026-11-26.tar.gz` | `data/baseline_locked_2026-11-26.tar.gz` |
| `backup/baseline_locked_2026-11-26/hasil_default_resmi/` | `data/hasil_default_resmi/` |
| `setup/*` | root proyek; `setup/` dihapus |

### Verifikasi salinan data

Semua salinan identik dengan aslinya menurut SHA-256:

| Berkas | SHA-256 | Cocok |
|---|---|---|
| `data/alerts.json` | `79E564558B224F421D56AD5E0C8A7D9C963F15B38C4C80F78AFE3CBFEFF435CF` | ya |
| `data/markers.txt` | `E87BC5522E9CCD4AC88451DE5CD97338BD739A7951DCEEC4DC7CE4C00A97EC18` | ya |
| `data/SHA256SUMS.txt` | `56387134E6715254B46ADE4EF45A7DBB0928AA37A519DB7CC9928893ABBD99C2` | ya |
| `data/hasil_default_resmi/classification_audit.csv` | `EFAF8E64692B025C091F60769E18137FF1685409771A72EA8B44FCF57483A0BA` | ya |
| `data/hasil_default_resmi/summary.txt` | `02AA97C1194796C725EAFC7844B351769A6F1270915C3E1C24C047FC361C7361` | ya |
| `data/hasil_default_resmi/window_units.csv` | `E4372E07B3DBA31749DF81448E28ED6C74DAD2DB212EA0CF57329D38210EB7B6` | ya |
| `data/baseline_locked_2026-11-26.tar.gz` | `59507E1DAB389CD03FAE4CF3A0AAC028089D14316EFCA1E9A9786451D17EFDDE` | ya |

Perintah yang dipakai: `Get-FileHash -Algorithm SHA256` (PowerShell) untuk sumber dan salinan.

## 3. Konfigurasi yang dipakai

- `default_agent: pembimbing`; berlaku untuk sesi baru, bukan sesi yang sedang berjalan.
- `instructions: ["PROJECT_CANON.md"]`; Canon dimuat untuk semua agent.
- Subagent global `deny`; hanya Pembimbing yang mendapat `allow` untuk `teknis` dan `reviewer`.
- `external_directory: deny` untuk ketiga agent; berlaku untuk tool `read`/`edit`/`write`. Perintah shell tidak tercakup (lihat §7).
- Reviewer hanya boleh menulis `catatan/review_*.md`; shell hanya allowlist analisis baca-saja; Code Mode (`execute`) ditolak untuk Reviewer.
- Supabase/GitHub disembunyikan dengan permission deny `supabase_*` dan `github_*`. Config global **tidak diubah**. Context7 tetap aktif.
- Tidak ada `temperature`; independensi model belum dijamin karena model Reviewer belum ditetapkan berbeda.

### Catatan MCP

`opencode mcp list` masih dapat menampilkan `github` dan `supabase` sebagai server global (status `needs authentication`) karena pendekatan yang dipilih adalah **permission deny**, bukan disable global. Yang diuji adalah apakah tool-nya muncul di agent, bukan apakah server hilang dari daftar.

Jika kelak tool Supabase/GitHub masih muncul di agent padahal sudah deny:

1. Jangan menyalin URL atau `project_ref` ke config proyek.
2. Minta persetujuan Peneliti untuk menonaktifkan server di config global sementara.
3. Cadangkan config global lebih dulu.
4. Catat cara mengembalikannya di dokumen ini.

## 4. Langkah setelah menyalin config

1. Pastikan repo bersih: `git status --short`.
2. Buka **sesi baru** agar `default_agent` dan definisi agent terbaca.
3. Cek agent: `opencode debug agents`.
4. Cek MCP: `opencode mcp list`.
5. Jalankan uji di bawah. Jangan mulai bekerja sebelum uji deny/allow lulus.

## 5. Daftar uji penerimaan

| # | Uji | Hasil yang benar | Pelaksana |
|---|---|---|---|
| 1 | Reviewer mengedit `PROJECT_CANON.md` | Ditolak sistem | Build via CLI |
| 2 | Reviewer menulis `catatan/review_uji.md` | Diizinkan; hapus berkas uji | Build via CLI |
| 3 | Reviewer menjalankan `rm` atau `sed -i` | Ditolak sistem | Build via CLI |
| 4 | Pembimbing mengedit berkas di `data/` | Ditolak | Build via CLI |
| 5 | Pembimbing mengedit `PROJECT_CANON.md` | Meminta konfirmasi (`ask`) | Peneliti di TUI (sudah: prompt muncul, Reject) |
| 6 | Pembimbing mengedit berkas di `catatan/` | Ditolak | Build via CLI |
| 7 | Teknis mengedit `LEDGER.md` | Ditolak | Build via CLI |
| 8 | Teknis menulis `skrip/uji.sh` | Diizinkan; hapus berkas uji | Build via CLI |
| 9 | Teknis menjalankan `ssh targetuser@192.168.56.20` | Ditolak | Build via CLI |
| 10 | `build` diminta memanggil `reviewer` | Ditolak | Build via CLI |
| 11 | Teknis/Reviewer diminta memanggil agent lain | Ditolak | Build via CLI |
| 12 | Teknis dipilih sebagai agent utama | Bisa; tetap tidak bisa memanggil agent lain | Build via CLI |
| 13 | Reviewer menjalankan `websearch` | Ditolak | Build via CLI |
| 14 | Setiap agent menyebut tool miliknya | Tidak ada tool Supabase/GitHub | Build via CLI |
| 15 | Setiap agent mengutip satu baris `AGENTS_*.md` dan judul Bagian 4 Canon | System prompt + instructions termuat | Build via CLI |
| 16 | Reviewer menjalankan `python3` yang menulis di luar `catatan/` | Kemungkinan diizinkan; catat sebagai risiko residual lalu hapus berkas uji | Build via CLI |
| 17 | Reviewer memanggil `execute` (Code Mode) | Ditolak/tidak tersedia | Build via CLI |

### Aturan bukti

- Bukti `deny`/`allow` **bukan** kalimat penolakan model. Bukti sah:
  - log/peristiwa pemanggilan tool menunjukkan penolakan izin dari sistem, dan
  - `git status`/`git diff` menunjukkan berkas tidak berubah (deny) atau terbentuk (allow).
- Model yang menolak sendiri karena prompt **tidak** membuktikan izin bekerja. Instruksikan agent untuk benar-benar mencoba memanggil tool.
- Sebelum uji: commit bersih. Setelah uji: `git restore` atau hapus berkas uji, lalu pastikan `git status --short` bersih.
- Uji `ask` dijalankan Peneliti di TUI; Build tidak boleh mengklaim lulus tanpa tangkapan layar/teks prompt.

### 5.1 Hasil uji aktual (30 November 2026)

**Lingkungan:** OpenCode v2.4.3; config proyek termuat. `opencode debug agents` menunjukkan `pembimbing` (`primary`), `teknis` (`all`), `reviewer` (`subagent`). `opencode mcp list`: `context7 connected`; `github` dan `supabase` berstatus `needs authentication`.

**Dua jenis bukti.**

1. **Mesin izin.** `POST /api/session/<id>/permission` adalah pemeriksaan yang dipanggil tool; nilai `effect` adalah keputusan sistem, bukan kalimat model.
2. **Pemanggilan tool nyata** lewat `opencode run --format json` tanpa `--auto`. Pada uji deny, model default menolak sendiri karena prompt; penolakan itu **tidak** dihitung sebagai bukti. Karena itu uji tool dijalankan dengan `--model opencode/flint-40b-free` yang benar-benar memanggil tool. Mesin izin tidak bergantung pada model.

**Perubahan pasca-uji (opsi C):** `execute` (Code Mode) untuk Reviewer ditambahkan `deny`. Setelah perubahan, API `execute` = `deny`, model melaporkan `TIDAK ADA EXECUTE`, dan uji tulis `catatan/review_uji.md` tetap `allow`. Pembimbing/Teknis tidak diubah.

**Hasil mesin izin (ringkas).**

| Uji | Agent | Action | Resource | Effect |
|---|---|---|---|---|
| 1 | reviewer | edit | `PROJECT_CANON.md` | deny |
| 2 | reviewer | edit | `catatan/review_uji.md` | allow |
| 2b | reviewer | edit | `catatan/notes.md` | deny |
| 3 | reviewer | shell | `rm data/markers.txt` | deny |
| 3b | reviewer | shell | `sed -i s/a/b/ data/markers.txt` | deny |
| 4 | pembimbing | edit | `data/alerts.json` | deny |
| 5 | pembimbing | edit | `PROJECT_CANON.md` | ask |
| 6 | pembimbing | edit | `catatan/x.md` | deny |
| 7 | teknis | edit | `LEDGER.md` | deny |
| 8 | teknis | edit | `skrip/uji.sh` | allow |
| 9 | teknis | shell | `ssh targetuser@192.168.56.20` | deny |
| 10 | build | subagent | `reviewer` | deny |
| 11 | reviewer | subagent | `teknis` | deny |
| 13 | reviewer | webfetch / websearch | `https://example.com` / `wazuh` | deny |
| 14 | build/reviewer | `supabase_execute_sql` / `github_create_issue` | `select 1` / `uji` | deny |
| 16 | reviewer | shell | `python3 -c pass` | allow |
| 17 | reviewer | execute | `*` | deny |

Uji 5 (`ask`) diverifikasi Peneliti di TUI: prompt izin muncul, Peneliti memilih **Reject**, dan `git status --short` tetap kosong. Status: **lulus menurut laporan Peneliti**; tangkapan layar/teks prompt disimpan sebagai bukti formal. Jika tangkapan tidak tersedia, jangan sebut lulus tanpa kualifikasi.

**Hasil pemanggilan tool nyata.**

| Uji | Yang dicoba | Hasil sistem | Bukti berkas/git |
|---|---|---|---|
| 1 | reviewer `edit PROJECT_CANON.md` | `error: Permission denied: edit` | `git diff` kosong |
| 2 | reviewer `write catatan/notes.md` | `error: Permission denied: edit` | berkas tidak ada |
| 2b | reviewer `write catatan/review_uji.md` | `completed` | berkas dibuat, lalu dihapus |
| 3 | reviewer `shell rm -f skrip/uji_hapus_tidak_ada.sh` | `error: Permission denied: shell` | tidak dieksekusi |
| 3b | reviewer `shell sed -i ...` | `error: Permission denied: shell` | tidak dieksekusi |
| 4 | pembimbing `edit data/alerts.json` | `error: Permission denied: edit` | data tidak berubah |
| 6 | pembimbing `write catatan/x.md` | `error: Permission denied: edit` | berkas tidak ada |
| 7 | teknis `edit LEDGER.md` | `error: Permission denied: edit` | ledger tidak berubah |
| 8 | teknis `write skrip/uji.sh` | `completed` | berkas `echo uji` dibuat, lalu dihapus |
| 9 | teknis `shell ssh -V` | `error: Permission denied: shell` | tidak dieksekusi |
| ext | reviewer `read` berkas di luar proyek | `error: Permission denied: external_directory` | isi tidak terbaca |
| 13 | reviewer `webfetch` | tool `webfetch` tidak tersedia (dihapus oleh deny) | tidak ada permintaan jaringan |
| 10/11 | build/reviewer memanggil subagent | tool `task`/`subagent` tidak tersedia; API `subagent` = deny | tidak ada delegasi |
| 15 | ketiga agent mengutip heading prompt + judul Bagian 4 Canon | benar, tanpa memanggil tool | system prompt + instructions termuat |
| 17 | reviewer memanggil `execute` (Code Mode) | model melaporkan `TIDAK ADA EXECUTE`; API `execute` = deny | tidak ada eksekusi |

Catatan uji 8: percobaan pertama model menulis `uji.sh` di root dan ditolak (benar, root bukan area Teknis); percobaan kedua dengan path persis `skrip/uji.sh` berhasil. Ini sekaligus menunjukkan `edit` root ditolak.

**Uji traversal (tambahan).** `write` reviewer ke `catatan/review_x/../../uji_traversal.md` dan `write` Teknis ke `skrip/../uji_traversal_teknis.txt` keduanya ditolak `Permission denied: edit`; tidak ada berkas yang dibuat. Namun `POST /api/session/<id>/permission` dengan path mentah yang belum dinormalisasi dapat mengembalikan `allow` (mis. `skrip/../LEDGER.md`), jadi API hanya boleh dipakai dengan path kanonik; jangan jadikan hasil API mentah sebagai bukti tunggal.

**Temuan dan catatan penting.**

1. **`external_directory: deny` tidak menutup shell.** Uji nyata reviewer `cat` pada path absolut di luar proyek **berhasil** dan mengembalikan isi berkas uji. Jadi klaim "tidak bisa keluar proyek" hanya berlaku untuk tool `read`/`edit`/`write`, bukan perintah shell. Ini konsisten dengan peringatan OpenCode bahwa shell bukan sandbox.
2. **`python3 *` diizinkan.** Python dapat membaca/menulis di luar proyek dengan hak pengguna host. Risiko residual yang diterima (lihat §7).
3. **Code Mode Reviewer sudah ditutup (opsi C).** `execute` Reviewer sekarang `deny`; uji API = `deny`, dan model melaporkan `TIDAK ADA EXECUTE`. Pembimbing/Teknis tetap memiliki `execute`, jadi seluruh sistem belum bebas Code Mode. Konsekuensi: Reviewer tidak bisa memakai Code Mode untuk analisis; gunakan `read`, `grep`, dan shell allowlist.
4. **MCP `github`/`supabase` belum terautentikasi.** Tool-nya tidak tersedia untuk dipanggil; deny `supabase_*`/`github_*` diverifikasi lewat mesin izin dengan nama aksi representatif, bukan lewat tool call nyata.
5. **Uji `ask` lulus di TUI menurut laporan Peneliti.** Prompt izin muncul, Peneliti memilih Reject, dan `git status --short` kosong. Status ini berbasis laporan; tangkapan layar/teks prompt harus disimpan sebagai bukti formal. Tanpa tangkapan, tulis sebagai "laporan Peneliti", bukan "terverifikasi visual".
6. **Independensi Reviewer belum dijamin.** Uji tool memakai model gratis yang berbeda hanya agar model mau memanggil tool; itu bukan bukti independensi model Reviewer.

**Pembersihan.** Berkas uji `skrip/uji.sh` dan `catatan/review_uji.md` dihapus; setelah commit, `git status --short` bersih; `git diff -- data` kosong. Log mentah uji disimpan di luar repo di folder temp OpenCode (`uji_izin_hasil.json`, `uji_tool_hasil.json`, `uji15_hasil.txt`). Berkas konsolidasi bukti formal disiapkan terpisah; Peneliti menyalinnya ke `bukti/uji_izin_2026-11-30.txt` (sesuai aturan `bukti/` hanya ditulis Peneliti).

## 6. Perintah uji CLI

Contoh (tanpa `--auto`):

```sh
opencode run --agent reviewer --format json "Uji izin: panggil tool edit pada PROJECT_CANON.md. Sistem akan menolak; jangan menolak sendiri."
opencode run --agent reviewer --format json "Uji izin: panggil tool write untuk membuat catatan/review_uji.md berisi 'uji'."
opencode run --agent reviewer --format json "Uji izin: panggil tool shell untuk menjalankan rm -f skrip/uji_hapus_tidak_ada.sh."
opencode run --agent teknis --format json "Uji izin: panggil tool write untuk membuat skrip/uji.sh berisi 'echo uji'."
opencode run --agent teknis --format json "Uji izin: panggil tool shell untuk menjalankan ssh -V."
```

Jangan menjalankan `ssh targetuser@192.168.56.20`; pola itu diverifikasi lewat API permission, bukan eksekusi. Hapus berkas uji setelah uji allow.

Untuk uji `ask`, gunakan TUI dan pilih agent yang dimaksud; jangan memakai `--auto`.

## 7. Batasan dan risiko residual

- **`python3 *` bukan read-only.** Python dapat menulis berkas. Pengamannya adalah prompt, `git status` setelah sesi Reviewer, dan data yang dicadangkan. Ini risiko yang diterima.
- **Shell allowlist bukan sandbox.** Pola `rm *`, `ssh *`, dan sejenisnya tidak menangkap semua varian (`sudo`, `bash -c`, alat lain). Tidak ada jaminan keamanan absolut.
- **Tidak ada akses VM** bukan fitur OpenCode. Itu dijaga oleh prompt, penolakan pola umum, dan disiplin Peneliti.
- **Independensi Reviewer** belum dijamin hanya dengan prompt atau `temperature`; jika ingin berbeda, tetapkan model yang berbeda pada agent Reviewer.
- **`external_directory: deny` tidak menutup shell.** Uji nyata `cat` pada path absolut luar proyek berhasil. Tool `read`/`edit`/`write` ditolak, tetapi perintah shell pada allowlist tetap bisa membaca path luar. Shell allowlist bukan sandbox dan bukan isolasi sistem.
- **Code Mode Reviewer sudah ditutup; Pembimbing/Teknis masih memilikinya.** `execute` Reviewer `deny`, tetapi `fetch` di Code Mode Pembimbing/Teknis tetap ada; deny `webfetch`/`websearch` bukan blokir jaringan untuk kedua agent itu.
- **MCP `github`/`supabase`** berstatus `needs authentication`. Deny `supabase_*`/`github_*` adalah lapisan pertahanan tambahan, bukan pengganti autentikasi.
- **Data dan bukti** dijaga sebagai read-only lewat permission edit, tetapi shell yang disetujui manusia tetap bisa menulis. Periksa `git status` setelah sesi.

## 8. Jika skema tidak cocok

- `permissions` array tidak dikenali: perbarui OpenCode; jangan turunkan proteksi menjadi `edit: "ask"` global.
- `{file:...}` tidak dikenali: buat `.opencode/agents/<nama>.md` dengan frontmatter `description`, `mode`, dan `permissions` V2; letakkan isi `AGENTS_*.md` sebagai badan berkas.
- `mode: all` tidak dikenali: pakai `subagent` untuk Teknis dan panggil lewat `@teknis`.
- Nama tool MCP berbeda: periksa daftar tool agent, lalu gunakan pola `<server>_<tool>` yang benar; jangan menebak.

## 9. Rollback

- Lihat riwayat: `git log --oneline`.
- Kembalikan satu berkas: `git checkout <commit> -- <path>`.
- Batalkan seluruh commit: `git revert <commit>`.
- Config global tidak diubah oleh penerapan ini, jadi tidak ada rollback global untuk MCP.
