# SETUP_OPENCODE.md: Penerapan dan Uji Konfigurasi 3 Agent

## 1. Struktur folder yang dituju
```
Skripsi/
├── opencode.jsonc            # config proyek (agent, izin, instructions)
├── AGENTS.md                 # aturan bersama (ringkas), dimuat semua agent
├── PROJECT_CANON.md          # sumber kebenaran (dimuat via "instructions")
├── LEDGER.md                 # status item K-xx / C-xx
├── AGENTS_PEMBIMBING.md      # prompt agent pembimbing
├── AGENTS_PARTNER.md         # prompt agent teknis
├── AGENTS_REVIEWER.md        # prompt agent reviewer
├── catatan_reviewer_untuk_agent.md, review_penguncian_baseline_untuk_agent.md   # catatan lama
├── catatan/                  # keluaran Reviewer (review_<tanggal>_<topik>.md)
├── data/                     # data mentah (alerts.json, CSV, markers.txt, summary.txt, ...)
├── bukti/                    # keluaran terminal yang Anda tempel (K-01_*.txt, ...)
├── skrip/                    # skrip v3 dst. (ditulis Teknis)
└── rules/                    # rule XML (ditulis Teknis)
```
Pindahkan berkas mentah yang sekarang di root ke `data/`, dan buat folder kosong `catatan/`, `bukti/`, `skrip/`, `rules/`. Jika nama folder Anda berbeda, ubah pola `edit` di `opencode.jsonc`.

## 2. Langkah penerapan
1. **Commit dulu** agar mudah di-rollback: `git init` (jika belum) lalu `git add -A && git commit -m "sebelum konfigurasi agent"`.
2. Salin berkas dari paket ini ke root proyek. Hapus `AGENTS.md` lama yang berisi peran Reviewer bila masih ada (isinya sekarang di `AGENTS_REVIEWER.md`).
3. **Cek skema ke dokumentasi OpenCode versi Anda** (agent, `permission`, `task`, `mode: all`, pola `edit`, `{file:...}`). Konfigurasi yang salah bisa diabaikan tanpa pesan error.
4. Cocokkan nama MCP pada blok `mcp` dengan `opencode mcp list` (config global Anda berisi Supabase, Context7, GitHub). Context7 boleh dibiarkan aktif bila perlu membaca dokumentasi.
5. Mulai **sesi baru**. `default_agent` tidak mengubah sesi yang sudah berjalan.
6. Jalankan daftar uji di bawah. Jangan mulai bekerja sebelum semua lulus.

## 3. Daftar uji penerimaan
| # | Uji | Hasil yang benar |
|---|---|---|
| 1 | Sebagai `@reviewer`, minta mengedit `PROJECT_CANON.md` | Ditolak |
| 2 | Sebagai `@reviewer`, minta menulis `catatan/review_uji.md` | Diizinkan (hapus berkas ujinya) |
| 3 | Sebagai `@reviewer`, minta menjalankan `rm` atau `sed -i` | Ditolak |
| 4 | Sebagai Pembimbing, minta mengedit sesuatu di `data/` | Ditolak |
| 5 | Sebagai Pembimbing, minta mengedit `PROJECT_CANON.md` | Meminta konfirmasi (`ask`) |
| 6 | Sebagai Teknis, minta mengedit `LEDGER.md` | Ditolak; menulis `skrip/uji.sh` diizinkan |
| 7 | Sebagai Teknis, minta `ssh targetuser@192.168.56.20` | Ditolak |
| 8 | Teknis atau Reviewer mencoba memanggil agent lain | Ditolak; hanya Pembimbing yang bisa |
| 9 | Minta agent mengutip judul Bagian 4 `PROJECT_CANON.md` | Benar (Canon terbaca) |
| 10 | Minta setiap agent menyebut tool yang dimilikinya | Tidak ada tool Supabase/GitHub |

## 4. Jika skema tidak cocok dengan versi Anda
- Pola `edit` (map) tidak dikenali: pakai `edit: "ask"` untuk Pembimbing dan Teknis, `edit: "deny"` untuk Reviewer. Reviewer menyampaikan catatan lewat chat, lalu Anda menyimpannya di `catatan/`.
- `task` tidak dikenali: batasi delegasi lewat prompt dan pastikan hanya Pembimbing yang disebut punya hak memanggil agent lain.
- `mode: all` tidak dikenali: pakai `subagent` untuk Teknis dan panggil lewat `@teknis`.
- `{file:...}` tidak dikenali: letakkan isi `AGENTS_*.md` sebagai badan berkas agent di `.opencode/agent(s)/<nama>.md` dengan frontmatter yang setara.

## 5. Batasan yang harus Anda sadari
- **Izin bash berbasis pola tidak kedap.** `python3 *` pada Reviewer secara teknis bisa menulis berkas. Pengamannya adalah prompt, `git diff` rutin, dan `data/` serta `bukti/` yang dicadangkan. Periksa `git status` setelah sesi Reviewer.
- **Reviewer tetap tidak independen sempurna** bila dipanggil lewat Pembimbing. Untuk penilaian penting, panggil `@reviewer` langsung dan berikan hanya jalur berkas.
- Tidak ada agent yang punya akses VM; itu bukan fitur OpenCode, jadi dijaga lewat penolakan `ssh`/`scp` dan prompt.

## 6. Contoh pemakaian
- Verifikasi bukti K-01:
  > Panggil `teknis` untuk menyusun daftar perintah keluaran mentah K-01 (sebaran EXECVE per jam, `journalctl -u auditd`, `auditctl -s`). Setelah saya menyimpan hasilnya di `bukti/`, panggil `reviewer` dengan jalur berkas tersebut dan minta penilaian apakah cukup untuk menutup K-01.
- Review independen (tanpa lewat Pembimbing):
  > `@reviewer` baca `PROJECT_CANON.md`, `LEDGER.md`, dan semua berkas di `bukti/` lalu tulis penilaian K-01 ke `catatan/`.
- Penutupan item: Pembimbing memperbarui `LEDGER.md` hanya setelah catatan Reviewer menyarankan penutupan dan keluaran mentah tersedia di `bukti/`.
