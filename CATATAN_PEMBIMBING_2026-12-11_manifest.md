# CATATAN_PEMBIMBING_2026-12-11_manifest.md — Manifest Fase 3 (Opsi A K-02): BEKU

**Sifat:** keputusan teknis **pra-ronde**, bukan pasca-data. Ditulis 11 Des 2026, diperbarui setelah pembekuan.
**Status berkas manifest:** **BEKU 2026-12-11**.
`skrip/art_manifest_fase3.txt` — `sha256 9768c9a47f37c5c36e8240a0f8acaed03e4edf591639e068fc65b7c80e2b90f1`, 6718 byte, 96 baris, **CR=0**, **1 baris perintah** (357 karakter).
Hash baris perintah: `966ba3778077f197417bfd30fc9f670fb25a2fb009d131bfacf7222d158ca0b1` (dengan LF) = `d881b4a6b27b6445c3343b4a9eff981dac2e7b31f72f36222089b4421ddb04b9` (tanpa LF). Dua konvensi berbeda, isi sama — jangan dibandingkan silang seolah konflik.
**Pemilik berkas:** Asisten Teknis. Pembimbing hanya boleh menulis `*.md` (`opencode.jsonc` baris 34-35); percobaan saya menulis `.txt` ditolak — jadi manifest tidak mungkin saya sunting sendiri.

---

## 0. Anomali provenance yang harus dicatat (fakta, bukan tuduhan)

1. Saat Teknis memulai tugas pembekuan, berkas sudah **bukan** draf yang saya lihat: mtime **23:35:13**, header sudah berbunyi "BEKU … (V1+V2 LULUS)", V3 masih `BELUM`. Artinya berkas disunting **di luar** sesi Teknis dan di luar sesi saya. Pelakunya tidak dapat diketahui dari repo (berkas untracked, tanpa riwayat).
2. Integritas bagian yang penting tetap dapat dibuktikan: baris perintah draf asli dipulihkan dari log shell sesi sebelumnya (357 karakter, `identical=True`), dan hash baris perintah **sebelum = sesudah** suntingan Teknis (`966ba377…`).
3. Konsekuensi metodologis: **header adalah metadata, bukan otoritas status.** Label "BEKU" di header tidak sah dengan sendirinya; yang mengesahkan adalah catatan ini + commit. Karena itu status di header baru sah setelah berkas ini diperbarui dan di-commit bersamaan.

## 1. Apa yang direplikasi

Sumber: `backup/scripts/skrip_t1059_004_command_execution_v2_fixed.sh` baris 66-83 (`run_attack_once`), `MODE=art`, `ITER=10`, `ART_TEST_NUM="1,5,9,11"`.
Setiap iterasi = **satu** panggilan `pwsh -NoProfile -Command` yang berisi **empat pernyataan** (satu `Import-Module` + tiga `Invoke-AtomicTest`; sebelumnya catatan ini salah menulis "tiga perintah"):

1. `Import-Module /home/targetuser/AtomicRedTeam/invoke-atomicredteam/Invoke-AtomicRedTeam.psd1`
2. `Invoke-AtomicTest T1059.004 -TestNumbers 1 -InputArgs @{'host'='127.0.0.1'} -Confirm:$false`
3. `Invoke-AtomicTest T1059.004 -TestNumbers 5,9,11 -Confirm:$false`
4. `Invoke-AtomicTest T1059.004 -TestNumbers 1,5,9,11 -Cleanup -Confirm:$false`

**Sub-tes (terkonfirmasi `-ShowDetails`, 11 Des):**

| # | GUID | Nama | Catatan |
|---|---|---|---|
| 1 | `7e7ac3ed-f795-4fa5-b711-09d6fbe9b873` | Create and Execute Bash Shell Script | butuh `host=127.0.0.1` |
| 5 | `8cd1947b-4a54-41fb-b5ea-07d0ace04f81` | New script file in the tmp directory | |
| 9 | `5bec4cc8-f41e-437b-b417-33ff60acf9af` | Obfuscated command line scripts | |
| 11 | `bdaebd56-368b-4970-a523-f905ff4a8a51` | Environment variable scripts | |

Konsisten dengan durasi marker 26 Nov (START→END 13-16 dtk, 10/10 iterasi; `data/markers.txt` 17:17:25-17:20:39).

## 2. Empat kendala teknis di `ronde_v3.sh`

| # | Temuan | Bukti | Akibat pada manifest |
|---|---|---|---|
| M-1 | Runner memakai `runuser -u "$EKSEK_USER"` / `su -s /bin/bash`, yang **tidak** me-reset `HOME` | `jalankan()` | `$HOME` bisa = `/root`; manifest **wajib path absolut** `/home/targetuser/...` |
| M-2 | `timeout 200 bash -c "$cmd"` → `$cmd` diekspansi, lalu **bash dalam** memproses ulang isinya | idem | `-Confirm:$false` harus ditulis `-Confirm:\$false` di berkas (4 kemunculan, terverifikasi) |
| M-3 | Daftar alat Fase 3 hanya `butuh=(bash sh timeout logger)`; **`pwsh` tidak diperiksa** | blok `3)` pre-flight | Bila `pwsh` hilang, tidak ada FAIL eksplisit; keselamatan hanya dari `MAKS_KOSONG=1`. Celah usability, bukan celah validitas — skrip **tidak** diubah |
| M-4 | `--art-manifest` menerima 1..n baris; `idx = (i-1) mod n` | `kerja_t1059()` | n=1 → semua iterasi identik; n=4 → rotasi per sub-tes |

## 3. Keputusan: satu baris (n=1), bukan rotasi

- **Alasan:** Opsi A K-02 adalah pengukuran ulang Fase 3 pada ruleset default. Unit analisis baseline adalah *iterasi = 4 sub-tes*; memecahnya jadi 1 sub-tes/iterasi mengubah 40 eksekusi menjadi 10 eksekusi dengan sub-tes tak seimbang.
- **Konsekuensi Bab IV:** (i) iterasi makin tidak independen; (ii) ini **deviasi** dari `PROJECT_CANON.md` §6 butir 1 ("sub-tes ART berbeda"), dengan alasan komparabilitas.
- **Ruang lingkup:** hanya Opsi A / H0 / H1. R1/R2 (design-set) boleh memakai manifest lain yang merotasi sub-tes, sebagai berkas terpisah — jangan menimpa berkas ini.

## 4. Verifikasi V1-V3: status dan batasnya

| Kode | Isi | Bukti | Status |
|---|---|---|---|
| V1 | 26 Nov `eksekusi.log` iter 1-10 `mode=art` `rc=0`, 13-16 dtk/iterasi; `iter*.out` 2077 byte identik, 40 "Exit code: 0", nol error | `~/k01/verifikasi_v1_lengkap_2026-12-11.txt`, sha256 dilaporkan `38c5b4b6…c97779` (**potongan**) | **SELESAI** (laporan Peneliti) |
| V2 | Path modul ada; 4 sub-tes + GUID | `~/k01/verifikasi_manifest_2026-12-11.txt`, sha256 dilaporkan `96dc3ee1…ab92bcd` (**potongan**) | **SELESAI** (laporan Peneliti) |
| V3 | Skrip sumber dibaca penuh, cocok dengan manifest | tidak ada berkas bukti baru | **SELESAI** (kecocokan teks saja) |

**Batas yang tidak boleh dikaburkan:** "V3 SELESAI" **bukan** berarti "sudah diuji di VM". Definisi V3 dalam draf awal adalah "uji sekali di luar ronde". Uji asap EXECVE tetap **wajib** dan kini ditegakkan pre-flight `P3-P5` (gagal-keras): `auditctl -s enabled=1 & lost=0`, rule `-S execve` ada, dan record EXECVE baru muncul ≤20 dtk.

**Sebelum ronde (sisa satu langkah):** `sha256sum` dua berkas V1/V2 di VM dan cocokkan dengan potongan di atas, supaya provenance naik dari "dilaporkan" ke "terverifikasi". Tanpa itu, V1/V2 tetap berlabel **laporan**, bukan bukti terverifikasi.

## 5. Yang tidak boleh dilakukan

- Jangan menambah baris perintah kedua "supaya lebih kaya" — itu mengubah jumlah eksekusi per iterasi.
- Jangan menyunting manifest setelah dipakai ronde; perubahan = berkas baru + hash baru + catatan deviasi.
- Jangan mengutip `38c5b4b6…` / `96dc3ee1…` sebagai hash penuh yang sudah diverifikasi di Host.
- Jangan menyunting `skrip/ronde_v3.sh` (hash beku `8061705f…690e7`); temuan M-3 dicatat, bukan diperbaiki diam-diam.
