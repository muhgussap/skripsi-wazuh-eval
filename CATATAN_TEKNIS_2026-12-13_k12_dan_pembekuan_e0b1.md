# CATATAN_TEKNIS_2026-12-13_k12_dan_pembekuan_e0b1.md

**Tanggal:** 13 Desember 2026
**Penyusun:** Asisten Teknis (`AGENTS_PARTNER.md`); disimpan di root oleh Pembimbing karena `teknis` hanya berwenang menulis `skrip/**` dan `rules/**`.
**Objek:** verifikasi K-12(a)(b)(c), pembekuan modul E0b-1 (Checkpoint E), dan spesifikasi gate kanari K-02b.
**Batas:** **kedua VM mati.** Semua angka berasal dari berkas repo (arsip r2 + bukti Langkah B), bukan eksekusi VM. Tidak ada klaim kinerja deteksi (recall/FPR) di sini.

---

## 0. Verdict ringkas

| Item | Isi | Status bukti |
|---|---|---|
| K-12(a) mekanisme `ignore=60` di **analysisd live** | 1 alert 100311 per iterasi, state pulih sebelum iterasi berikutnya | **`[VERIFIKASI]`** — hipotesis Supervisor, **belum terukur** |
| K-12(a) `ignore` di **wazuh-logtest** | tidak dihormati (2 tembakan berjarak 2,060 dtk) | **TERUKUR**, dapat diulang |
| K-12(b) hash input deterministik | tanpa potong `249ddbf8…c99d`; dengan potong `7f5f4c9b…15e39`; identik byte-per-byte dengan input logtest | **TERBUKTI** (gate skrip, exit 0) |
| K-12(c) `firedtimes` 100310 berhenti di 14 | 16 blok, 14×100310 + 2×100311, `firedtimes` 100310 pada serial `5582` = **8** | **TERUKUR**; mekanisme "promosi" `[VERIFIKASI]` |
| Pembekuan E0b-1 | `rules/e0b1_local_rules.xml` 1217 byte, sha256 `97f5ad18…c560` + sidecar | **SELESAI** (`7b35c9a`) |
| Gate kanari K-02b | (i) uji `logall_json` 5 menit; (ii) `RONDE_V3_HARAP_RULES_SHA`; (iii) cacat self-hash | **SPESIFIKASI** — uji (i) **BELUM dijalankan** |

---

## 1. K-12(a) — mekanisme `ignore="60"` pada rule 100311

**Mekanisme yang diajukan Supervisor** *(status `[VERIFIKASI]`, bukan fakta terbukti)*: di `wazuh-logtest` atribut `ignore` dilewati, sehingga 100311 menyala setiap 8 kecocokan (2× pada 16 baris); di `wazuh-analysisd` live, `ignore` membungkam rule itu **secara global 60 dtk** setelah tembakan pertama, sehingga satu iterasi serangan (~9–13 dtk) menghasilkan **1 alert**, dan state pulih penuh sebelum iterasi berikutnya (jeda ≥ 250 dtk). Bila benar, volume alert 100311 menjadi **independen** dari panjang burst.

**Bukti yang menantang (terukur, `bukti/e0b1_logtest_20261213.txt`):**
- 100311 menyala pada blok ke-8 (serial `5577`, `1797056691.572`) dan ke-16 (serial `5604`, `1797056693.632`); jarak **2,060 dtk**, jauh di bawah `ignore=60`.
- `firedtimes` 100311 = `1` lalu `2` → pencacah `frequency` di-reset sesudah tembakan, dan `ignore` **tidak aktif di logtest**.
- Konsekuensi: bukti ini **tidak** membuktikan apa pun tentang `analysisd` live; ia membuktikan bahwa **logtest bukan alat sah untuk menguji `ignore`**.

**Cara menguji di H1 (tanpa mengubah rule setelah melihat hasil):** hitung jumlah alert rule `100311` **per iterasi** dari `alerts.json` H1.
- 1 alert/iterasi → konsisten dengan mekanisme di atas (tetap bukan bukti mekanisme).
- 2 alert/iterasi → **`ignore` tidak efektif** saat dipasangkan dengan `same_field` pada `analysisd`; itu **temuan yang dilaporkan apa adanya**, bukan alasan menaikkan `ignore`/`frequency` setelah hold-out (Canon §7 butir 4).

---

## 2. K-12(b) — pemotongan ekor 0x1D dan hash deterministik

Arsip `bukti/fase3_20261212_r2/audit_backup_fase3_20261212_r2.tar.gz` berformat auditd **ENRICHED**: tiap baris diakhiri `\x1dARCH=x86_64 SYSCALL=execve AUID="targetuser" …`. Input logtest 13 Des memakai baris **tanpa** segmen itu, dan langkah pemotongan tidak tercatat di blok Host (deviasi D-02).

Bakukan: potong baris pada **byte 0x1D pertama**, lalu ambil 16 baris jendela Iterasi 1 r2 (epoch `1797056680`–`1797056697`, `key="exec_detection"`, `success=yes`, `uid=1001`, `auid=1001`, `exe` ∈ {`/usr/bin/dash`,`/usr/bin/bash`,`/bin/sh`,`/bin/bash`,`/opt/microsoft/powershell/7/pwsh`}).

| Varian | baris | sha256 |
|---|---|---|
| apa adanya (masih + `\x1d…`) | 16 | `249ddbf8c477cd3515b151d80c3456c93804945f9ab43959b4930af154c0b99d` |
| setelah potong 0x1D (0 sisa `\x1d`) | 16 | `7f5f4c9b701d92b1eedc1ed9b850d8e429f8af540a82948d8ab2375bc4a15e39` |
| `full event` pada `bukti/e0b1_logtest_20261213.txt` | 16 | `7f5f4c9b701d92b1eedc1ed9b850d8e429f8af540a82948d8ab2375bc4a15e39` |

Ketiganya konsisten → hash `7f5f4c9b…15e39` kini **dapat direproduksi** dari arsip repo dengan satu perintah, dan hasil potong **identik byte-per-byte** (`cmp`) dengan input yang dipakai logtest.

**Skrip beku:** `skrip/ekstrak_16syscall_e0b1.sh` (6425 byte, sha256 `09c3a32236d5e167872ec335037f9f39d60b3938612d64955f94884f3a9b6051`). Gate gagal-keras: G1 jumlah = 16; G2 sha256 hasil potong = `7f5f4c9b…15e39`; G3 sisa 0x1D = 0; G4 (bila bukti logtest ada) `cmp` identik + hash sama. Idempoten; menulis hanya ke `${TMPDIR:-/tmp}/e0b1_16syscall/`, **tidak** ke `bukti/`/`data/`. Uji jalur gagal dilakukan pada salinan `/tmp` dengan `EXPECTED_SHA` dirusak → exit non-nol (repo tidak diubah).

---

## 3. K-12(c) — semantik `firedtimes` 100310

Diurai dari `bukti/e0b1_logtest_20261213.txt`: **16 blok `Phase 1`**, sebaran **14×100310** (level 3) + **2×100311** (level 8).

| blok | serial | rule | `firedtimes` |
|---|---|---|---|
| 1–7 | 5556, 5557, 5563, 5564, 5565, 5567, 5575 | 100310 | 1,2,3,4,5,6,7 |
| **8** | **5577** | **100311** | **1** |
| 9–15 | 5582, 5585, 5591, 5592, 5599, 5601, 5603 | 100310 | **8**,9,10,11,12,13,14 |
| **16** | **5604** | **100311** | **2** |

Fakta terukur: `firedtimes` 100310 berurutan `1…14` (bukan `1…16`), dan pada serial **`5582` nilainya `8`**, bukan `9` → pencacah 100310 **tidak bertambah** pada kecocokan ke-8 dan ke-16, sehingga total kecocokan 100310 = 14 tampil + 2 tersubstitusi = **16/16**.
Penjelasan kausal "alert dipromosikan ke rule anak berlevel lebih tinggi" adalah inferensi konsisten; statusnya **`[VERIFIKASI]`**. Yang **terukur** hanyalah pola angka di atas.

---

## 4. Artefak beku E0b-1 (Checkpoint E)

| Artefak | Ukuran | sha256 |
|---|---|---|
| `skrip/kandidat_e0b_local_rules.xml` (sumber, **tidak disentuh**) | 1217 | `97f5ad185c7a8cb1d657e3ea1744859df042865378ed7845c4c6b2f69349c560` |
| `rules/e0b1_local_rules.xml` (`cp`, `cmp` → identik byte-per-byte) | 1217 | `97f5ad185c7a8cb1d657e3ea1744859df042865378ed7845c4c6b2f69349c560` |
| `rules/e0b1_local_rules.xml.sha256` (dua spasi + basename, CRLF) | 88 | `fc93df7b54666b963f9bd776427020b9c6f45db21d06d40615c6b7192a19fbd5` |
| `skrip/ekstrak_16syscall_e0b1.sh` | 6425 | `09c3a32236d5e167872ec335037f9f39d60b3938612d64955f94884f3a9b6051` |

Isi sidecar: `97f5ad18…c560  e0b1_local_rules.xml` → `sha256sum -c` **OK**. Commit: `7b35c9a`.

**Caveat integritas — SELESAI 13 Des 2026 (`b5ceb38`).** Sebelumnya `git` menyimpan XML ini sebagai blob **LF** (`6509a066…05e0`) sementara berkas kerja ber-EOL campuran, sehingga `git checkout` berpotensi mengubah hash kerja. Supervisor menyetujui proteksi: `.gitattributes` di root kini memuat `rules/*.xml -text` dan `skrip/kandidat_e0b_local_rules.xml -text` (baris lama `skrip/art_manifest_fase3.txt -text` dipertahankan). Berkas di-`git add` ulang **tanpa** `--renormalize`, dan hasilnya diverifikasi: `git cat-file -p HEAD:rules/e0b1_local_rules.xml` maupun `HEAD:skrip/kandidat_e0b_local_rules.xml` ber-sha256 **`97f5ad18…c560`**, `cmp` identik dengan berkas kerja.

**Checkpoint E — DITUTUP 13 Des 2026.** Modul E0b-1 beku dan byte-identik baik di berkas kerja **maupun** di dalam git: `rules/e0b1_local_rules.xml` = `97f5ad18…c560` (1217 byte) + sidecar `fc93df7b…fbd5`; sumber `skrip/kandidat_e0b_local_rules.xml` tidak diubah (`97f5ad18…c560`). Commit: `7b35c9a` (pembekuan), `b5ceb38` (proteksi EOL).

---

## 5. Spesifikasi gate kanari K-02b

**(i) DISETUJUI 17 Des 2026 (usulan v2 bertanggal 17 Des 2026; label "14 Des 2026" keliru) - `logall_json` dihidupkan SEKALI untuk seluruh pasangan H0+H1, tanpa toggling.** *Menggantikan usulan v1 "uji 5 menit lalu dimatikan" yang rawan beda-perlakuan antar-ronde.* **Status:** diamandemen di `PROJECT_CANON.md` §4.4 sebagai entri bertanggal 17 Des 2026 (syarat: `df -h` manager lebih dulu; hash `ossec.conf` sebelum/sesudah dicatat sebagai pembanding baru).
- **Prosedur:** aktifkan `logall_json` **satu kali** sebelum H0, biarkan **identik** selama H0 dan H1, matikan setelah H1 selesai. Tidak ada aktivasi/penonaktifan di tengah, tidak ada perbedaan setting antara H0 dan H1. Setiap aktivasi/penonaktifan dicatat sebagai **deviasi bertanggal** (waktu, hash `ossec.conf` sebelum/sesudah, restart manager bila dilakukan, `agent_control -l`).
- **Alasan:** menghapus variabel pengganggu "kanari hanya di satu ronde"; sekaligus menutup celah bukti per-baris yang membuat K-02a tidak dapat membuktikan pengiriman `audit.log` (`archives.json` nonaktif saat itu). Dengan `logall_json` aktif di kedua ronde, H1 dapat membuktikan baris `audit.log` benar-benar sampai ke manager.
- **Biaya/risiko yang harus dicatat:** `archives.json` tumbuh cepat (seluruh log, bukan hanya alert) → siapkan ruang disk dan rotasi; beban `wazuh-analysisd` naik; dan **keadaan ini berbeda dari baseline 26 Nov** (saat itu `logall_json` nonaktif). Karena itu **H0 vs H1** tetap sah dibandingkan (perlakuan identik), sedangkan **baseline vs H0/H1** harus menyebut perbedaan ini sebagai keterbatasan.
- **Pertentangan Canon (diselesaikan 17 Des 2026):** §3 masih menulis `logall_json` **nonaktif** untuk baseline 26 Nov. Perubahan ini **disetujui** dan ditulis sebagai amandemen Canon bertanggal **17 Des 2026** (`PROJECT_CANON.md` §4.4): `logall_json` aktif selama H0+H1; baseline 26 Nov tetap `nonaktif`.
- **Gate tambahan (wajib, setelah setiap restart manager):** `sudo /var/ossec/bin/agent_control -l` → agent `001` harus berstatus **Active**. Bila `Disconnected`/`Never connected`, ronde **tidak boleh dimulai**. Karena `skrip/ronde_v3.sh` **beku**, gate ini dijalankan sebagai langkah pre-flight manual yang keluarannya disimpan (mis. `bukti/preflight_agent_control_<tanggal>.txt`) dan dicatat di `preflight_ringkas.tsv` oleh pelaksana.

**(ii) `RONDE_V3_HARAP_RULES_SHA` — sudah didukung `skrip/ronde_v3.sh` baris 581–596.** Untuk **H0** isi `TIDAK_ADA`; untuk **H1** isi sha256 `local_rules.xml` yang terpasang (`97f5ad18…c560` bila memakai modul beku ini). Bila variabel tidak diset, gate P5b mencetak `ruleset_manager LEWAT TIDAK_DIVERIFIKASI` — itu **bukan lulus**; ronde H0/H1 tanpa variabel ini tidak sah sebagai bukti ruleset.

**(iii) Cacat self-hash — didokumentasikan, skrip beku TIDAK diubah.** `skrip/ronde_v3.sh` baris 1088 mencatat sha256 skrip ke dalam berkas keluarannya sendiri; hash itu hanya berlaku untuk baris **sebelum** baris tersebut. Terukur pada r2: `bukti_ronde_v3.txt` 194 baris, tercatat `b83e1c30…0aff` (= sha256 **154 baris pertama**), sedangkan berkas final ber-hash `746b3f3638352af5508d71e6115e355dfbaf77d33d8c3ddbcaa63834de9367e6`. Perbaikan untuk v4 (dokumentasi saja): hash dihitung atas berkas **tanpa** baris self-hash, atau ditulis ke sidecar terpisah sesudah ringkasan selesai; di sisi evaluasi, verifikasi memakai **hash sidecar 154 baris** dan menyebutkannya eksplisit.

---

## 6. Batas klaim

Semua di atas adalah uji unit/offline pada arsip r2 + bukti Langkah B. Tidak ada angka recall/FPR T1059.004 yang boleh diambil dari dokumen ini; K-02b belum dijalankan. K-12(a) mekanisme `analysisd` tetap `[VERIFIKASI]`.
