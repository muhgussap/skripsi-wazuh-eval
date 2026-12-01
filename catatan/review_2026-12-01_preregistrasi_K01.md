# review_2026-12-01_preregistrasi_K01.md

**Reviewer:** Reviewer (`AGENTS_REVIEWER.md`). **Tanggal:** 1 Desember 2026.
**Objek:** `PRAREGISTRASI_K01.md` versi 2 (296 baris, 21.253 byte, mtime 01/12/2026 12.17), commit `e7f2063` (1 Des 2026 12:17:52 +0800).
**Sifat review:** berbasis berkas di repo saja. Tidak ada akses VM. Tidak ada keluaran K-01 mentah yang saya lihat — dan memang belum ada (lihat §7).
**Saya tidak menilai status K-01.** Catatan ini hanya menilai *alat ukur* yang dipraregistrasi, bukan hasilnya.

---

## 1. Verdict ringkas

**Dokumen ini adalah pra-registrasi yang jauh di atas rata-rata dalam niat dan disiplin, tetapi belum layak dieksekusi apa adanya.**

| Aspek | Nilai | Alasan singkat |
|---|---|---|
| Kejelasan batas & ambang | **Cukup** | Semua ambang numerik (600 dtk, ≥40 baris, serial 20227). Ini jarang dan patut dipertahankan. |
| Keterukuran dengan instrumen yang ada | **Kurang** | P1 **tidak dapat diukur** oleh kedua skrip (serial & sub-detik dibuang); P4 **tidak diukur** oleh skrip mana pun. |
| Kebenaran aritmetika | **Salah satu galat pasti** | Batas atas P2 salah **tepat 8 jam** (lihat §4.1). |
| Ketahanan terhadap tafsir ulang pasca-data | **Lemah di satu titik** | Tidak ada tabel keputusan; "kriteria 1–6" tidak pernah didefinisikan; A-2 dapat dipakai menghindari `GAGAL`. |
| Dukungan gambar terhadap O-1…O-6 | **Sebagian** | O-3, O-6 kuat; O-1/O-2 lemah (pemetaan perintah→keluaran rusak); O-4 ambigu (sudah diakui). |
| Pemisahan "klaim terukur" vs "penyebab" | **Kuat, konsisten dengan Canon §4** | §3.2/§3.3/§3.4 benar dan berdisiplin. Tidak ada pelanggaran. |

**Keputusan operasional: eksekusi verifikasi K-01 harus DITUNDA** sampai tujuh koreksi pra-data di §6 dan §8 diterapkan. Semua koreksi masih boleh dilakukan hari ini karena belum ada keluaran K-01 (syarat dokumen sendiri, §0.2 dan §10 catatan penutup).

**Sign-off A-2: `SETUJU DENGAN SYARAT`** — empat syarat, lihat §3.4. Tanpa syarat 1 dan 2, posisi saya berubah menjadi `TIDAK SETUJU`.

---

## 2. Butir 1 — validitas pra-registrasi

### 2.1 Yang sudah benar (dan jangan diubah)

1. **Kerangka "titik pengamatan, bukan saat transisi" (§1.1) benar secara metodologis** dan justru merupakan pembeda utama dokumen ini. Arah galat untuk `b` (transisi sebenarnya bisa lebih awal → celah sebenarnya lebih panjang → klaim "nol record" makin kuat) juga benar dan **konservatif**.
2. **Pemisahan §3.2 (pengukuran) vs §3.3 (penyebab) konsisten dengan `PROJECT_CANON.md` §4 butir 1–3.** Dokumen tidak memakai `enabled 0` sebagai sebab; ia hanya memakai "tidak ada EXECVE" sebagai hasil ukur. Ini persis yang diminta Canon. Tidak ada koreksi yang saya usulkan di sini.
3. **§9 menghormati aturan dua jalur `LEDGER.md` baris 5** (bukti mentah + usulan reviewer). Dokumen tidak mengklaim hak menutup item.
4. **§10 mencatat amendemen, bukan menimpa.** Ketentuan lama tetap terbaca.
5. **§1.2 memisahkan "konsistensi aritmetika" dari "keberadaan record".** Itu pembedaan yang tepat dan sering dilupakan.

### 2.2 Cacat yang membuat penilaian objektif tidak mungkin dilakukan sekarang

**(a) Batas atas P2 salah 8 jam (§4.1 di bawah).** Ini galat pasti, bukan selera.

**(b) Batas awal `b` tidak punya artefak apa pun di repo, tetapi dilabeli "didukung BUKTI-KONTEMPORER".**
Baris 24 menyatakan `2026-11-26 16:20:31` + `type=AVC` + `serial=20227` berstatus **`KETERANGAN PENELITI` + didukung `BUKTI-KONTEMPORER` Bagian 2**. Saya sudah membaca gambar itu: isinya hanya aktivitas **23:34 dan 23:35**. Tidak ada `16:20:31`, tidak ada `serial 20227`, tidak ada `type=AVC` di gambar mana pun. Jadi klaim "didukung BUKTI-KONTEMPORER" **tidak benar untuk `b`**; Bagian 2 hanya mendukung `c` (23:34) dan status `enabled`.
Akibatnya: satu-satunya instrumen yang bisa menetapkan `b` adalah **P1** — yang menurut §4.2 di bawah tidak dapat diukur oleh skrip mana pun. Batas `b` saat ini **tidak bereviden** di repo.

**(c) P1 menuntut resolusi sub-detik dan `serial`, yang dibuang kedua skrip.**
P1 (`:149`) berbunyi: cocok persis tipe+epoch+**serial**, dan *"tidak ada record lain dengan epoch > 1795681231 dan < 1795681232"*. Kedua skrip hanya mengambil detik utuh:
`sed -n 's/^\(node=...\)\{0,1\}type=\([^ ]\{1,\}\) msg=audit(\([0-9]\{1,\}\)\..*/…'` (`skrip/verifikasi_k01_audit.sh:56`, `skrip/tambalan_k01_audit.sh:94`) — pecahan `.msec` **dan** `serial` hilang. Konsekuensi: syarat "tidak ada record lain di antara detik yang sama" **tidak dapat dievaluasi** dari keluaran skrip; evaluator harus membaca `audit.log*` manual setelah data terlihat. Itu celah tafsir yang persis ingin ditutup pra-registrasi.

**(d) P4 tidak punya instrumen sama sekali, dan ambangnya `≥40` tidak dijelaskan asalnya.**
`skrip/verifikasi_k01_audit.sh` bagian I (`:174-190`) hanya `grep 'auditctl'` di `auth.log`; `tambalan_k01_audit.sh` tidak menyentuh `auth.log` sama sekali. Jadi P4 akan dieksekusi dengan perintah ad-hoc yang tidak dipraregistrasi → bentuk perintahnya (pola `Failed password`, `sshd` vs PAM, `zgrep`) akan ditentukan **setelah** data terlihat.
Asal jendela `17:05:59–17:08:25` juga tidak dicantumkan. Padahal asalnya ada dan bersih: `data/markers.txt` baris 21 (`TEST-T1110.001-iter1-START` = `Nov 26 17:05:59`) sampai baris 40 (`iter10-END` = `17:08:20`). Dokumen wajib mengutipnya; kalau tidak, jendela itu tampak dipilih bebas.

**(e) "Kriteria 1–6" tidak pernah didefinisikan; tidak ada tabel keputusan.**
§9 baris 279: *"paket K-01 (kriteria 1–6) plus P1–P4"*. "Kriteria 1–6" tidak ada di dokumen ini maupun di `LEDGER.md`. Dan tidak ada satu baris pun yang menetapkan **kombinasi hasil P1–P4 mana yang berarti "naik", "tetap", atau "bantah"**. Ini cacat terpenting untuk butir 1: predikatnya tajam, tetapi **aturan keputusannya kosong**. Setelah data terlihat, pembaca bebas merangkai P1–P4 menjadi kesimpulan apa pun. Pra-registrasi yang tidak memuat tabel keputusan tidak mengunci apa pun yang penting. (Perhatikan juga: tidak ada satu pun P1–P4 yang, bila GAGAL, otomatis membantah klaim §3.2 — jadi P1–P4 saat ini adalah **penguat**, bukan **penguji**.)

**(f) §9 memakai instrumen yang ia sendiri tolak.** Kriteria berhenti memakai `E(00:00–16:20:31)=0` yang dihitung `cnt()` v1 (batas tertutup, §9 baris 282 menyebutnya bukan otoritatif), sedangkan angka otoritatif dinyatakan `tambalan`. Definisi berhenti dan definisi angka harus memakai konvensi yang sama.

### 2.3 Ringkas butir 1
Batas dan ambang **spesifik**, tetapi tiga dari empat predikat **tidak dapat dievaluasi dengan instrumen yang ada**, satu batas **tidak bereviden**, satu angka **salah**, dan **aturan keputusan tidak ada**. Pra-registrasi ini mengunci *pengukuran* dengan cukup baik, tetapi tidak mengunci *keputusan*.

---

## 3. Butir 2 — Amendemen A-2 dan SIGN-OFF

### 3.1 Apakah A-2 sah sebagai pra-registrasi?

**Ya, sah — dengan satu catatan yang wajib diungkap di Bab IV.**

Fakta yang mendukung:
- `bukti/` hanya berisi `.gitkeep`, `uji_izin_2026-11-30.txt`, `uji_izin_tui_ask_2026-11-30.png`, dan `K-01_kontemporer_26nov_2334.png` (+ sidecar). **Tidak ada `bukti/K-01_2026-12-01.txt`** dan tidak ada keluaran verifikasi apa pun (saya cek `ls bukti`, 1 Des 2026).
- Commit `e7f2063` pukul **1 Des 2026 12:17:52 +0800** (dikonfirmasi dari `.git/logs/HEAD`), dan mtime `PRAREGISTRASI_K01.md` = 01/12/2026 12.17 → tidak ada tanda penyuntingan pasca-commit.
- Kedua skrip yang dirujuk sudah ada sebelum commit (mtime `tambalan_k01_audit.sh` 09.18, `verifikasi_k01_audit.sh` 08.16).

Jadi **teks A-2 mendahului seluruh data K-01**. Secara formal ia pra-registrasi.

Catatan yang harus diungkap (bukan pembatal): A-2 **tidak buta terhadap sebagian bukti**. Menurut A-3, O-6 dan isi screenshot 26 Nov sudah dibaca sebelum A-2 ditulis, dan screenshot itu memuat `"No rules"`. Artinya syarat escape A-2 dirancang **setelah** diketahui bahwa pemicunya plausible. Itu masih sah (bukti tersebut bukan data hasil P1–P4), tetapi di sidang ini akan ditanya; tulis apa adanya di Bab IV: *"syarat evaluabilitas P3 ditetapkan setelah pembacaan screenshot 26 Nov, sebelum eksekusi verifikasi"*.
Catatan kedua: seluruh v2 masuk dalam **satu commit pertama** untuk berkas ini, sehingga git **tidak dapat** membuktikan A-1/A-2/A-3 ditulis belakangan daripada v1. Riwayat amendemen di §10 adalah klaim, bukan bukti. Jangan menulis "terbukti berurutan".

### 3.2 Apakah A-2 memperbaiki atau melemahkan daya uji P3?

**Ia memperbaiki satu hal dan melemahkan dua hal. Secara neto, sebagaimana tertulis sekarang: melemahkan.**

**Yang diperbaiki (nyata dan penting):** tanpa A-2, `GAGAL` akan terbaca sebagai "pemulihan telemetri 23:34 gagal", padahal absennya EXECVE bisa berarti ruleset tidak memuat `execve` sama sekali. Itu kesalahan atribusi, dan A-2 menutupnya. Konsisten dengan Canon §4 butir 4 dan dengan §3.4 dokumen (yang sudah benar).

**Yang melemahkan #1 — pemicu diukur dengan bukti hari lain.**
A-2 (`:163`) memakai `auditctl -l` **"saat verifikasi"** (1 Des) untuk memutuskan apakah keadaan **26 Nov 23:34** dapat dinilai. Itu dua waktu berbeda. Dokumen sendiri sudah menulis di §6 bahwa `systemctl status`/`auditctl -s`/`/proc/cmdline` hanya menggambarkan **sekarang**, dan §7.3 menjadikan `auditctl -l` syarat **pre-flight ronde berikutnya**, bukan bukti keadaan 26 Nov. A-2 memakai alat yang sama untuk pekerjaan yang dokumen sendiri tolak di tempat lain. Bila seseorang memperbaiki ruleset pada 29 Nov, A-2 akan berbunyi "tidak dapat dinilai" untuk alasan yang tidak berlaku pada 26 Nov — dan sebaliknya.

**Yang melemahkan #2 — hasil yang informatif dibuang menjadi "netral".**
Perhatikan kombinasinya: 26 Nov 23:34 `-e 1` menyala (O-2) tetapi `-D` di `mitre-attack.rules` berpotensi menghapus rule `execve` (O-6/H-F), dan `augenrules` dijalankan pada **setiap boot**. Bila mekanisme itu benar, maka **setiap** boot akan menghasilkan keadaan "enabled 1 + ruleset tanpa execve" — persis kondisi pemicu A-2. Akibatnya **cabang `GAGAL` menjadi tidak dapat dicapai**, dan `LULUS` juga tidak (tidak akan ada EXECVE), sehingga P3 **selalu** `TIDAK DAPAT DINILAI`. Uji yang tidak dapat gagal bukan uji.
Padahal informasi itu justru yang paling berharga: "`-e 1` tidak memulihkan apa pun karena ruleset kehilangan `execve`" adalah **dukungan kuat bagi P-b/H-D/H-F**, dan langsung mengubah isi §7.3 (pre-flight v3). A-2 membuangnya menjadi "tidak ada informasi".
Perbaikan redaksional yang saya tuntut: hasilnya harus **`TIDAK DAPAT DINILAI (A-2; mendukung P-b/H-D)`** — bukan `TIDAK DAPAT DINILAI` telanjang.

**Yang melemahkan #3 — konjungsi "dan" ambigu.**
`:163` berbunyi "Bila `auditctl -l` … **dan** isi `/etc/audit/rules.d/*` menunjukkan tidak ada rule `execve`". Ada tiga tafsir: (i) keduanya, (ii) salah satu, (iii) hanya `auditctl -l`. Ketiganya memberi hasil berbeda untuk kasus yang sangat mungkin terjadi (berkas memuat `execve`, tetapi `-D` membuatnya **tidak termuat** — di situ tafsir (i) akan memaksa `GAGAL`, padahal P-b jelas menjelaskannya). Selain itu A-2 tidak menyebut bentuk `-a always,exit … -S execveat`, padahal §7.3 sudah menyebut varian `-S execve`.
**Siapa pun yang membaca hasil lebih dulu dapat memilih tafsir yang menguntungkan.** Itu definisi ambiguitas yang harus ditutup sebelum data.

**Yang melemahkan #4 — A-2 tidak diimplementasikan.**
`tambalan_k01_audit.sh` §6 (`:218-229`) menghitung `fe2`, `delta`, lalu mencetak `hasil=LULUS|GAGAL|TIDAK_DAPAT_DINILAI` **tanpa** memeriksa A-2. Skrip itu bahkan menyatakan di kepala berkas (`:10-11`) *"tidak memanggil auditctl sama sekali"* — jadi A-2 **tidak mungkin** dievaluasi olehnya. Yang akan terjadi di lapangan: skrip mencetak `GAGAL`, lalu manusia mengoreksinya menjadi `TIDAK DAPAT DINILAI` setelah melihat angkanya. Itu **persis** mekanisme penafsiran ulang pasca-data yang ingin dicegah, dan itu terjadi karena desain, bukan karena kelalaian.

### 3.3 Kesimpulan butir 2
A-2 sah secara formal, benar secara niat, dan **berbahaya secara operasional sebagaimana tertulis**. Ia bukan upaya curang yang disengaja — tetapi ia **dapat dipakai** untuk menghindari `GAGAL`, dan mekanismenya sudah terbuka lebar tanpa perlu niat buruk.

### 3.4 SIGN-OFF A-2 — `SETUJU DENGAN SYARAT`

Saya **menyetujui A-2 sebagai amendemen pra-data**, dengan empat syarat yang **wajib tertulis di dokumen sebelum eksekusi** (masih boleh, karena belum ada data):

**Syarat 1 — urutan buta (anti-escape).**
Kondisi A-2 harus diputuskan **sebelum** `delta` P3 dihitung dan sebelum nilai `fe2` terlihat. Implementasi: skrip evaluator mencetak blok `[A2]` lebih dulu (berisi `auditctl -l` versi ringkas, daftar rule `execve` yang termuat, hasil uji asap), **baru** blok `[AMBANG4B]`. Urutan ini terlihat di berkas bukti sehingga dapat diaudit.

**Syarat 2 — gerbang kontrol positif (inti).**
A-2 hanya boleh diaktifkan bila **uji asap `type=EXECVE` hari verifikasi juga gagal**. Bila uji asap hari ini **menghasilkan** EXECVE baru, maka ruleset hari ini terbukti mampu merekam `execve`; dalam hal itu P3 **wajib** dinilai mekanis (`LULUS`/`GAGAL`) dan A-2 **tidak berlaku**.
Alasan: uji asap adalah satu-satunya bukti yang membedakan "ruleset memang tidak punya execve" dari "ruleset punya execve tapi tidak termuat karena `-D`". Tanpa gerbang ini, A-2 tetap menjadi pintu keluar.

**Syarat 3 — hasil tidak boleh netral.**
`TIDAK DAPAT DINILAI` karena A-2 **wajib** diberi ekor `(A-2; mendukung P-b/H-D/H-F)` dan dicatat di §3.3/§5 sebagai bukti yang **memperkuat** hipotesis ruleset-kosong. Dilarang ditulis sebagai "tidak ada informasi".

**Syarat 4 — tabel kebenaran, bukan "dan".**
Ganti kalimat A-2 dengan tabel eksplisit:

| `auditctl -l` hari ini | Isi `rules.d/*` | Uji asap EXECVE hari ini | Hasil P3 |
|---|---|---|---|
| ada `-S execve` (atau `execveat`) | ada | berhasil | **nilai mekanis** (`LULUS`/`GAGAL`) |
| tidak ada | tidak ada | gagal | `TIDAK DAPAT DINILAI (A-2; mendukung P-b)` |
| tidak ada | **ada** (tidak termuat, mis. terhapus `-D`) | gagal | `TIDAK DAPAT DINILAI (A-2; mendukung H-F)` |
| ada | tidak ada | gagal | `TIDAK DAPAT DINILAI (A-2; keadaan tidak konsisten — laporkan)` |

Bila syarat 1 atau 2 ditolak, posisi saya: **`TIDAK SETUJU`**.

---

## 4. Butir 3 — konsistensi P1–P4 dengan kriteria dan dengan kode skrip

Saya membaca kodenya, bukan tabelnya. Ringkasan:

| Predikat | Diukur oleh | Vonis | Bukti baris |
|---|---|---|---|
| **P1** (tipe+epoch+serial, tanpa record lain di detik yang sama) | **tidak ada** | **Tidak terukur.** Skrip membuang `.msec` dan `serial`; tidak ada blok yang mencetak tipe/serial di batas. | `:149`; `verifikasi:56`; `tambalan:94` |
| **P2** (0 record aktivitas 16:20:32–23:33:59) | tambalan (hitung), v1 §F (tipe per jendela) | **Terukur, tetapi (i) angka epoch salah 8 jam, (ii) jendelanya ≠ jendela GAP skrip, (iii) daftar "record transisi" tidak diimplementasikan.** | `:150`, `:156`; `tambalan:116`; `verifikasi:142` |
| **P3** (EXECVE pertama ≤ 600 dtk) | tambalan §6 | **Terukur dan konsisten** dengan §4.2 (600 dtk ↔ 23:44:00). **Tetapi** A-2 tidak diimplementasikan. | `:151`, `:160-163`; `tambalan:29-30, 218-229` |
| **P4** (≥40 `Failed password`, 17:05:59–17:08:25) | **tidak ada** | **Tidak terukur oleh skrip mana pun.** Jendela punya asal yang sah (`data/markers.txt:21-40`) tetapi tidak dikutip. | `:152`, `:170`; `verifikasi:174-190` |

### 4.1 Galat pasti: batas atas P2 salah tepat 8 jam

Dokumen sendiri sudah memverifikasi (`:36-37`) bahwa `1795681231` = **2026-11-26 08:20:31 UTC** = **16:20:31 lokal (+08)**. Maka:

```
23:33:59 lokal (+08) = 15:33:59 UTC
selisih dari 08:20:31 UTC = 7 j 13 m 28 s = 26.008 detik
1795681231 + 26008 = 1795707239   ← seharusnya
```

Dokumen menulis **`1795736039`** (`:150`).
`1795736039 − 1795681231 = 54.808 dtk = 15 j 13 m 28 s` → itu **2026-11-27 07:33:59 lokal**.
Selisihnya **28.800 dtk = tepat 8 jam**.

Diagnosis penyebabnya (penting untuk §6): jika `date -d '2026-11-26 16:20:31' +%s` menghasilkan `1795707231` (yaitu selisih 8 jam yang dilaporkan di §1.2), maka **invokasi itu berjalan dengan TZ=UTC**. Angka `1795707231` itulah yang tampaknya dipakai sebagai basis lalu ditambah 26.008 → `1795736039`. Jadi batas bawah P2 dan batas atas P2 dihitung dari **dua basis berbeda**. Ini bukan salah ketik; ini galat sistematis yang **dapat terulang di skrip**.

**Akibat praktis bila tidak diperbaiki:** evaluator yang memakai angka epoch dari dokumen akan menghitung "celah" sepanjang **15,2 jam**, bukan 7,2 jam, dan menarik seluruh record 23:34:00–27 Nov 07:33:59 ke dalam celah → P2 **gagal palsu**. Arahnya memang mencelakakan klaim (bukan menguntungkan), tetapi tetap membatalkan seluruh pra-registrasi karena angkanya tidak lagi dapat dipertahankan.

**Perbaikan wajib:** `1795736039` → **`1795707239`**, dan tambahkan baris verifikasi aritmetika seperti §1.2.

### 4.2 Ketidakcocokan jendela GAP: skrip vs P2

`tambalan_k01_audit.sh:116`: `else if (t>=b && t<=c) gap[f]++` → **GAP = [16:20:31, 23:34:00], kedua ujung inklusif** (dinyatakan eksplisit di `:65-67`).
P2 (`:150`): **16:20:32–23:33:59, kedua ujung eksklusif** terhadap detik batas.

Konsekuensi yang tidak boleh dibiarkan: **menurut P1**, record terakhir sebelum celah berada di epoch `1795681231` = `16:20:31` dan berjenis `AVC`. Record itu **jatuh di dalam** jendela GAP skrip. Jadi:

> Begitu P1 benar, `[TOTAL] gap` dari skrip tambalan **pasti ≥ 1**, sedangkan P2 **lulus**.

Dua angka untuk klaim yang sama, keduanya "otoritatif" menurut §9. Uji fungsional sendiri sudah mengunci perilaku ini: fixture `audit.log.3` menaruh satu record di tiap batas dan mengharapkan `gap = 2` (`uji_tambalan_k01.sh:52-53, 124-127`), padahal P2 versi dokumen akan menghitung **0**. Ini bukan bug skrip — skrip benar sesuai desainnya — tetapi **dokumen wajib menyatakan pemetaan** agar tidak ada yang menuduh angka bertentangan.
**Tindakan:** laporkan **dua** angka berdampingan — `gap_inclusive` (skrip, [16:20:31, 23:34:00]) dan `gap_P2` (16:20:32–23:33:59) — dan tetapkan `gap_P2` sebagai angka untuk predikat P2.

### 4.3 Daftar "record transisi" tidak diimplementasikan dan terlalu sempit

§4.1 (`:156`) memberi daftar tertutup 10 tipe, lalu menyatakan *"semua tipe lain … membatalkan P2"*. Tidak ada skrip yang menerapkan penyaringan ini: `tambalan` menghitung semua tipe di gap; `verifikasi:142` mencetak hitungan per tipe tetapi dengan **jendela tertutup 16:20:31–23:34:00** (bukan jendela P2).
Masalah kedua: daftar itu tidak memuat tipe PAM yang normal (`USER_LOGIN`, `USER_ACCT`, `CRED_ACQ`, `USER_AUTH`). Fixture uji sendiri memakai `type=USER_LOGIN` (`uji:47`) — tipe yang, menurut aturan §4.1, akan **membatalkan P2**.
**Tindakan:** perluas daftar atau — lebih baik — tambahkan aturan: *tipe di luar kedua daftar → status `TIDAK DIKLASIFIKASIKAN`, evaluasi ditahan sampai Reviewer memutuskan, dan keputusan itu dicatat sebelum skor P2 dihitung.*

### 4.4 P3: konsisten, tetapi bergantung pada TZ mesin

`tambalan:103` menghitung `EP_GAP_B=$(date -d '2026-11-26 23:34:00' +%s)`, `:225` `delta=$(( fe2 - EP_GAP_B ))`, `:226` `<= 600 → LULUS`. Itu **persis** §4.2 dokumen. Baik.
**Tetapi** `date -d` menafsirkan string dalam zona waktu mesin **saat itu**. Bila `date +%z` ≠ `+0800` ketika verifikasi dijalankan, **setiap** batas bergeser — dan §4.1 di atas menunjukkan bahwa kekeliruan semacam ini sudah sekali terjadi dalam dokumen ini. Lihat §6 butir 2.

### 4.5 P4: ambang tanpa margin yang diketahui

`data/markers.txt` memberi 10 iterasi T1110 masing-masing ~10 detik (baris 21–40), total jendela 17:05:59–17:08:25 ✔. Tetapi `PROJECT_CANON.md` §3 mencatat 5760 = 48 alert untuk 10 iterasi (≈ 4,8/iterasi) dan roadmap v3 merencanakan wordlist ≥ 12 entri. Artinya jumlah baris `Failed password` yang plausibel berada di kisaran **~48–90**, dan ambang **40** hanya berjarak ~17% dari batas bawah perkiraan itu. Bila `auth.log` sudah terotasi sebagian, atau sshd mencatat ke berkas lain, atau satu baris `Failed password` per percobaan tidak berlaku (mis. `pam_unix`), maka P4 < 40 → §4.3 memetakannya ke **`TIDAK DAPAT DINILAI`**, bukan `GAGAL`. Jadi P4 punya **kemungkinan besar menguap tanpa jejak**.
**Tindakan:** turunkan jendela dari `markers.txt` (kutip barisnya), dan turunkan ambang dari data yang sudah ada (mis. jumlah alert 5760 pada jendela T1110 di `data/alerts.json`), bukan angka bulat 40. Selain itu, tambahkan kontrol liveness yang jauh lebih kuat dan sudah tersedia: **keberadaan baris marker itu sendiri di `syslog`/`journalctl` target selama celah** (`markers.txt` membuktikan syslog hidup 16:53–17:20, yaitu **di dalam** celah). Itu membuktikan "host hidup, audit mati" jauh lebih langsung daripada `auth.log`.

---

## 5. Butir 4 — apakah O-1…O-6 didukung gambar

Saya membaca `bukti/K-01_kontemporer_26nov_2334.png` (960×1024) dan memverifikasi: ukuran **126.234 byte** ✔ (cocok `:47`), sha256 **`a47e610e187d181fae0dd2b52558a9a3746fd0f574dd892f38118b2120dd47fb`** ✔ (saya hitung ulang dengan `sha256sum`; cocok dengan sidecar dan `:48`).

| ID | Didukung? | Catatan |
|---|---|---|
| **O-1** `enabled 0`, `pid 631` sebelum aktivasi | **Sebagian** | Blok `enabled 0 … pid 631` memang ada. Tetapi lihat anomali di bawah: ada **4 blok** `auditctl -s` (0, 0, 1, 1 ≈ 38 baris) padahal perintah tertulis `sudo auditctl -s \| head -n 5` (`:70`). `head -n 5` tidak mungkin mengeluarkan 9 baris. Jadi **pemetaan perintah→keluaran di screenshot ini rusak**; yang terbukti hanyalah "di suatu titik malam itu status mencetak 0, lalu kemudian 1". |
| **O-2** setelah `augenrules --load` muncul `enabled 1` | **Lemah** | `enabled 1` ada, tetapi muncul setelah **dua** blok `enabled 0`. Transisi 0→1 terjadi **antara cetakan ke-2 dan ke-3**, dan **tidak dapat diatribusikan** kepada `augenrules --load` (bisa jadi `auditctl -e 1` yang tidak terlihat). Pernyataan "aktivasi 23:34 berhasil menyalakan flag" overclaim; harus turun ke `[VERIFIKASI]`. |
| **O-3** `"No rules"` sumbernya tak dapat ditentukan; tafsir "seluruh ruleset kosong" tidak didukung | **Didukung penuh** | `ls` menunjukkan `audit.rules` 1013 B dan `mitre-attack.rules` 460 B sejak 24 Okt, dan `99-enable.rules` belum ada saat `ls` itu. Pembacaan yang hati-hati ini benar. |
| **O-4** `grep key="T1059_bash"` kosong | **Ambigu (sudah diakui)** | Urutan tampilan aneh: baris `sudo grep …` muncul **sebelum** keluaran `test_audit_live`. Dua tafsir sama kuat: (a) grep dijalankan dan kosong; (b) keluaran perintah pertama tertunda sehingga yang terlihat bukan keluaran grep. Dokumen sudah memberi label `[VERIFIKASI]` dan §8 butir 2 sudah membatasi bobotnya — **itu tepat**. Tidak perlu diubah. |
| **O-5** wildcard tidak mengembang | **Pengamatan didukung; sebabnya inferensi** | `tail: cannot open '…/*.rules'` memang ada. Tetapi `ls` menunjukkan direktori `drwxr-xr-x root root` (world-readable) dan kedua berkas ada, sehingga glob **seharusnya** mengembang di bash biasa. Penjelasan "glob tidak aktif" adalah dugaan yang wajar (`set -f`/noglob), bukan pengamatan, dan alternatif "pola terkirim literal" tidak dipertimbangkan. Label `[VERIFIKASI]` belum dipasang — melanggar aturan label dokumen sendiri (§0.3). |
| **O-6** `-D` di `mitre-attack.rules` | **Didukung** | Gambar menampilkan `# Hapus aturan sebelumnya`, `-D`, `# Atur ukuran buffer`. Kesimpulan "berpotensi menghapus rule dari `audit.rules`" benar: `augenrules` menggabungkan berkas **urut nama** (`audit.rules` < `mitre-attack.rules`), dan `-D` menghapus seluruh rule yang sudah termuat. **Tetapi alat verifikasinya salah** — lihat temuan R-K01-11. |

**Tambahan yang dokumen lewatkan (memperkuat, bukan melemahkan):** gambar juga memuat `lost 0`, `backlog 0`, `backlog_wait_time_actual 0`, `rate_limit 0`. Ini bukti kontemporer yang **melemahkan P-d** (buffer penuh / rate limit) dan seharusnya masuk kolom "bukti yang melemahkan" di §3.3 untuk P-d. Saat ini P-d dibiarkan tanpa bukti lawan padahal ada.

**Tambahan kedua (penting untuk A-2):** kombinasi yang paling menjelaskan gambar adalah **`enabled 1` + ruleset kosong**, karena `-D` **tidak** mengubah flag `enabled` — ia hanya menghapus rule. Dokumen menyebut ini terpisah-pisah (O-2, O-6, H-F) tetapi tidak pernah menyatakannya. Justru kombinasi inilah yang membuat A-2 berbahaya (§3.2): bila `augenrules` dijalankan tiap boot, keadaan "enabled 1 tanpa execve" akan **berulang setiap boot**.

---

## 6. Butir 5 — ancaman validitas yang belum tertangani, dan yang harus dilakukan sebelum eksekusi

Urut menurut risiko.

1. **Lonjakan jam (clock step) dapat *membuat* celah yang sedang dijelaskan.** *(belum terdaftar sama sekali)*
   Dokumen punya §7 tentang "jam melenceng", tetapi hanya membahasnya sebagai peristiwa yang **menyertai** audit mati. Ia tidak mempertimbangkan kemungkinan bahwa clock target **di-step** di antara 16:20:31 dan 23:34. Bila jam melompat +7 jam, celah 7 jam itu **artefak**, bukan bukti audit mati — dan seluruh K-01 kehilangan makna. `PROJECT_CANON.md` §3 mencatat jam tidak sinkron; itu alasan cukup untuk memeriksanya.
   **Wajib sebelum eksekusi (read-only, murah):**
   `journalctl -u systemd-timesyncd --since '2026-11-26' --until '2026-11-27'`, `grep -iE 'time (has been|was) (changed|stepped)|stepped by|adjusting system clock' /var/log/syslog*`, `journalctl -k | grep -i 'clocksource\|time jump'`, `last reboot`/`uptime -s`.
   Bila ditemukan step di dalam jendela: P2 harus dilaporkan sebagai *"tidak ada record menurut jam host"*, **bukan** *"selama 7 jam"*, dan hipotesis H-G (clock step) ditambahkan ke §5.

2. **Ketergantungan buta pada zona waktu mesin.** *(belum ada gerbang)*
   Kedua skrip memakai `date -d '...' +%s`. Galat 8 jam di §4.1 adalah bukti bahwa asumsi ini sudah pernah gagal.
   **Wajib:** pre-flight `date +%z` harus `+0800` **dan** `date -d '2026-11-26 16:20:31' +%s` harus `1795681231`; bila tidak, **berhenti keras**. Satu baris pemeriksaan ini sekaligus menutup R-K01-01 dan R-K01-02.

3. **Cakupan berkas tidak lengkap dapat menyamar sebagai "celah".** *(belum ada aturan keputusan)*
   `tambalan` §3 sudah cerdas: ia menandai berkas yang melewati kedua batas (`[SPANS]`) dan memperingatkan bila tidak ada. Tetapi **aturan keputusannya tidak dipraregistrasi** — §9 hanya punya kondisi berhenti `E(00:00–16:20:31)=0`.
   **Wajib:** tetapkan lebih dulu — *"bila tidak ada satu berkas pun yang rentangnya melewati 16:20:31 dan 23:34:00, maka `gap=0` **tidak boleh** dipakai sebagai bukti; hasil K-01 ditangguhkan dan `bukti/` dilengkapi dari cadangan."* Selain itu tetapkan mana yang otoritatif: `/var/log/audit` live, atau cadangan. Saat ini `tambalan` §4 hanya membandingkan hash tanpa aturan pemakaian.

4. **P2 tidak dapat membedakan "audit mati" dari "audit hidup tapi tidak ada aktivitas".** *(sebagian tertangani)*
   `markers.txt` membuktikan host aktif 16:53–17:20, dan §2 mencatat fase "persiapan" berlangsung di dalam celah. Tetapi tidak ada predikat yang menyatakan *"jika audit hidup, seharusnya ada record aktivitas pada X"*. Tanpa itu, `gap=0` tetap kompatibel dengan "audit hidup, tapi kebetulan tidak ada syscall yang diaudit" — meskipun sangat tidak mungkin.
   **Wajib:** tambahkan kalimat falsifikasi: *"fase persiapan (16:20–16:53) menghasilkan EXECVE/sudo; bila audit hidup, `gap` harus > 0"*, dan buktikan lewat `audit.log` sisi pra-celah (`pre > 0`) + `sudo`/`logger` di `syslog`.

5. **Observer effect hari verifikasi.** v1 §L sengaja menjalankan `sh -c 'id'` (`:225`) dan §6 diagnostik menghasilkan EXECVE hari ini. Selama P3 berjendela **tak terbatas ke atas** ("EXECVE pertama setelah 23:34"), record hari ini **tidak** merusak (tanggalnya lebih besar), jadi ini **aman** — tetapi harus dinyatakan, karena mudah disalahpahami sebagai kontaminasi.

6. **Tidak ada tabel keputusan** (lihat §2.2e) dan **"kriteria 1–6" tidak terdefinisi.** Ini bukan ancaman kecil: tanpa tabel, seluruh pra-registrasi hanya mengunci angka, bukan kesimpulan.

7. **A-2 tidak diimplementasikan dan ambigu** (§3.2). Empat syarat di §3.4.

8. **P1 tidak terukur** (§2.2c) dan **P4 tidak terukur** (§2.2d).

---

## 7. Temuan

| ID | Fakta | Bukti (jalur/baris) | Dampak | Tindakan | Pemilik | Status |
|---|---|---|---|---|---|---|
| R-K01-01 | Batas atas P2 ditulis epoch `1795736039`; menurut anchor dokumen sendiri (`1795681231` = 16:20:31 lokal) nilai itu = **27 Nov 07:33:59 lokal** → galat **tepat 8 jam**. Batas bawah dan atas dihitung dari dua basis berbeda. | `PRAREGISTRASI_K01.md:150` vs `:36-37`; `skrip/tambalan_k01_audit.sh:103` | Jendela P2 melebar 15,2 jam; P2 gagal palsu; pra-registrasi tidak dapat dipertahankan di sidang | Ganti ke `1795707239`; tambahkan verifikasi aritmetika | Pembimbing | OPEN |
| R-K01-02 | `b` (16:20:31, `type=AVC`, `serial 20227`) dilabeli "didukung BUKTI-KONTEMPORER Bagian 2", tetapi gambar hanya memuat 23:34/23:35 | `:24` vs gambar `bukti/K-01_kontemporer_26nov_2334.png` (`:57-91`) | Batas awal tidak bereviden; label status overclaim | Turunkan ke `KETERANGAN PENELITI`; wajibkan P1 | Pembimbing | OPEN |
| R-K01-03 | P1 menuntut `serial` dan "tidak ada record lain di detik yang sama", tetapi kedua skrip membuang pecahan `.msec` dan `serial` | `:149`; `skrip/verifikasi_k01_audit.sh:56`; `skrip/tambalan_k01_audit.sh:94` | P1 tidak dapat dievaluasi → evaluasi manual pasca-data | Tambah blok read-only pencetak tipe/epoch/serial di sekitar `1795681231` | Teknis | OPEN |
| R-K01-04 | Jendela GAP skrip = [16:20:31, 23:34:00] (tertutup), P2 = 16:20:32–23:33:59; bila P1 benar, `gap` skrip **pasti ≥1** | `tambalan:65-67,116`; `uji_tambalan_k01.sh:52-53,124-127`; `:150` | Dua angka "otoritatif" untuk klaim yang sama; mudah dijadikan tuduhan inkonsistensi | Laporkan `gap_inclusive` dan `gap_P2` terpisah; tetapkan `gap_P2` untuk P2 | Teknis | OPEN |
| R-K01-05 | P4 tidak diukur skrip mana pun; asal jendela & ambang `≥40` tidak dikutip; kegagalan → `TIDAK DAPAT DINILAI` | `:152,170`; `verifikasi:174-190`; `data/markers.txt:21-40` | Kontrol liveness dapat menguap tanpa jejak | Kutip `markers.txt`; turunkan ambang dari `alerts.json`; tambah perintah `grep -c` + `zgrep` | Teknis+Pembimbing | OPEN |
| R-K01-06 | A-2 tidak diimplementasikan; `tambalan` justru tidak memanggil `auditctl` sama sekali, sehingga A-2 mustahil dievaluasi oleh instrumen P3 | `:163`; `tambalan:10-11,218-229` | Skrip mencetak `GAGAL`, manusia mengoreksi jadi `TIDAK DAPAT DINILAI` **setelah** melihat angka | Tabel keputusan + skrip evaluator `[A2]` yang dicetak **sebelum** `[AMBANG4B]` | Teknis | OPEN |
| R-K01-07 | A-2 memakai `auditctl -l` "saat verifikasi" (1 Des) untuk memutuskan evaluabilitas keadaan 26 Nov 23:34 | `:163`; bandingkan `:225-226,251-252` | Pintu keluar dapat aktif karena keadaan hari ini, bukan keadaan saat kejadian | Terapkan Syarat 2 (gerbang uji asap) | Pembimbing | OPEN |
| R-K01-08 | §9 merujuk "kriteria 1–6" yang tidak didefinisikan di repo; tidak ada tabel kombinasi P1–P4 → naik/tetap/bantah | `:279`; `LEDGER.md:9` | Keputusan tidak terpraregistrasi → tafsir bebas setelah data | Tulis tabel keputusan eksplisit | Pembimbing | OPEN |
| R-K01-09 | Gambar memuat **4 blok** `auditctl -s` (0,0,1,1 ≈ 38 baris) padahal perintah tertulis `\| head -n 5` | gambar; `:70` | Pemetaan perintah→keluaran rusak; transisi 0→1 tak dapat diatribusikan ke `augenrules --load` | Turunkan O-2 ke `[VERIFIKASI]`; jangan pakai urutan tampilan sebagai bukti urutan waktu | Pembimbing | OPEN |
| R-K01-10 | O-5 menyatakan "glob tidak aktif" sebagai pengamatan; sebenarnya inferensi, dan alternatif "pola terkirim literal" tidak dipertimbangkan; label `[VERIFIKASI]` tidak dipasang | `:99` vs `:15` (aturan label) | Melanggar disiplin label dokumen sendiri | Beri label `[VERIFIKASI]` + sebut alternatif | Pembimbing | OPEN |
| R-K01-11 | O-6/H-F menyarankan `augenrules --check` untuk membuktikan **urutan muat**; `--check` hanya membandingkan `rules.d` vs `audit.rules` | `:100,187,209` | Klaim H-F bisa "dibuktikan" dengan alat yang tidak mengukurnya | Bukti urutan = isi `/etc/audit/audit.rules` (langkah 5) + `ls` urut nama | Teknis | OPEN |
| R-K01-12 | "kelima hipotesis" padahal ada 6 (H-A…H-F); §6 menyebut tujuan diagnostik "H-A…H-E" | `:189`; `:195` | H-F (mekanisme paling konkret) tidak masuk lingkup diagnostik | Perbaiki redaksi; masukkan H-F | Pembimbing | OPEN |
| R-K01-13 | Header menyatakan "belum di-commit", padahal sudah commit `e7f2063` (1 Des 12:17:52 +0800) | `:3`; `.git/logs/HEAD` (entri terakhir) | Kontradiksi diri; melemahkan nilai bukti "commit mendahului data" | Amendemen A-4 (pra-data) memperbaiki header | Pembimbing | OPEN |
| R-K01-14 | Daftar "record transisi" tertutup tetapi tidak memuat tipe PAM (`USER_LOGIN`, `CRED_ACQ`, `USER_ACCT`); fixture uji memakai `USER_LOGIN` | `:156`; `uji_tambalan_k01.sh:47` | P2 dapat gagal palsu; klasifikasi ditentukan setelah tipe terlihat | Perluas daftar atau tambah aturan `TIDAK DIKLASIFIKASIKAN` → tahan sebelum skor | Pembimbing | OPEN |
| R-K01-15 | P4 hanya membuktikan liveness 17:05–17:08, tidak sepanjang celah; `syslog`/`markers.txt` (bukti lebih kuat, sudah tersedia) tidak dipakai | `:152,168-170`; `data/markers.txt:21-40` | Tafsir "audit mati" masih dapat dibantah dengan "host mati/suspend 17:21–23:33" | Tambah pita liveness per jam dari `syslog` untuk 16:20–23:34 | Teknis | OPEN |
| R-K01-16 | Hipotesis **clock step** tidak ada di H-A…H-F maupun di daftar ancaman validitas, padahal §7 sendiri menyinggung jam melenceng | `:180-188,233-242`; `PROJECT_CANON.md:3` | Celah 7 jam bisa jadi artefak jam, bukan bukti audit mati | Tambah pemeriksaan `timesyncd`/`syslog` "clock was stepped"; siapkan H-G | Teknis | DUGAAN-KUAT |
| R-K01-17 | Gambar memuat `lost 0`, `backlog 0`, `rate_limit 0` — bukti kontemporer yang **melemahkan P-d**, tetapi tidak dipakai | gambar; `:132` (P-d tanpa bukti lawan) | P-d dibiarkan tanpa bukti lawan padahal ada | Tambahkan ke kolom "bukti yang melemahkan" P-d | Pembimbing | OPEN |
| R-K01-18 | P1–P4 tidak pernah dinyatakan sebagai penguji: tidak ada hasil P1–P4 yang otomatis membantah §3.2 | `:145-174` | Pra-registrasi hanya mengunci penguatan, bukan falsifikasi | Tambah tabel keputusan (sama dengan R-K01-08) | Pembimbing | OPEN |

**Catatan status:** tidak ada satu pun temuan di atas yang saya usulkan `CLOSED` — semuanya belum punya keluaran mentah, dan item R-K01-01/03/04/09/13 saya verifikasi sendiri dari berkas (bukan dari ringkasan), tetapi verifikasi saya bukan bukti lab.

---

## 8. Keputusan: boleh dilanjutkan atau ditunda?

### **TUNDA eksekusi verifikasi K-01.**

**Alasan utama:** pra-registrasi hanya bernilai bila **tidak ada** koreksi setelah data dilihat. Saat ini ada **satu galat angka pasti** (R-K01-01), **dua predikat tanpa instrumen** (R-K01-03, R-K01-05), **satu syarat escape yang tidak diimplementasikan** (R-K01-06/07), dan **tidak ada tabel keputusan** (R-K01-08). Menjalankan verifikasi sekarang akan menghasilkan keluaran mentah yang **tidak dapat dipetakan ke predikat mana pun secara objektif** — dan `bukti/K-01_2026-12-01.txt` yang sudah ada tidak dapat "dibatalkan".

**Syarat minimum sebelum eksekusi (semua masih boleh dilakukan hari ini, belum ada data):**

1. **Perbaiki `1795736039` → `1795707239`** dan tambahkan verifikasi aritmetika (R-K01-01).
2. **Tambahkan gerbang TZ** di pre-flight: `date +%z = +0800` **dan** `date -d '2026-11-26 16:20:31' +%s = 1795681231`, gagal keras bila tidak (R-K01-01/02).
3. **Tambahkan blok ukur P1** (tipe/epoch/`serial` di sekitar batas) ke skrip v2 (R-K01-03).
4. **Tambahkan blok ukur P4** + kutip `data/markers.txt` + `syslog` liveness band (R-K01-05/15).
5. **Terapkan Syarat 1–4 untuk A-2** (tabel keputusan + `[A2]` sebelum `[AMBANG4B]`) (R-K01-06/07).
6. **Tulis tabel keputusan** naik/tetap/bantah, dan definisikan "kriteria 1–6" (R-K01-08/18).
7. **Turunkan label** O-2/O-5 dan `b` ke `[VERIFIKASI]`/`KETERANGAN PENELITI`; perbaiki `augenrules --check`; perbaiki "kelima hipotesis"; perbaiki header (R-K01-02/09/10/11/12/13).

Setelah 1–7 dikomit (commit baru, pesan menyebut "koreksi pra-data K-01"), eksekusi **boleh dilanjutkan** dan saya akan menandatangani ulang tanpa syarat tambahan, kecuali bila implementasinya menyimpang dari syarat di atas.

**Bila Peneliti memutuskan tetap menjalankan sekarang:** tidak ada yang dapat saya lakukan untuk menghentikannya, tetapi konsekuensinya harus dicatat lebih dulu di `LEDGER.md`/Bab IV: *"pra-registrasi v2 dijalankan dengan empat cacat yang diketahui (R-K01-01/03/05/08); keluaran K-01 hanya sah untuk pertanyaan 'apakah ada record di jendela', bukan untuk predikat P1/P2/P4 sebagaimana dirumuskan."* Tanpa catatan itu, K-01 tidak dapat ditutup secara sah menurut `LEDGER.md` baris 5.

---

## 9. Berkas yang saya baca

- `PRAREGISTRASI_K01.md` (seluruh 296 baris).
- `PROJECT_CANON.md` (Bagian 3, 4, 6, 8).
- `LEDGER.md` (seluruhnya, termasuk aturan penutupan baris 5).
- `AGENTS_REVIEWER.md`.
- `skrip/verifikasi_k01_audit.sh` (247 baris, dibaca penuh — khususnya parser baris 56, `cnt()` 104, §F 136-142, §I 174-190, §L 220-232).
- `skrip/tambalan_k01_audit.sh` (240 baris, dibaca penuh — khususnya partisi 109-119, §4 hash 181-203, §6 ambang 218-229).
- `skrip/uji_tambalan_k01.sh` (179 baris, dibaca penuh).
- `bukti/K-01_kontemporer_26nov_2334.png` — **dibaca langsung sebagai gambar**.
- `bukti/K-01_kontemporer_26nov_2334.png.sha256`.
- `data/markers.txt` (baris 1-60).
- `.git/logs/HEAD` (untuk memastikan commit `e7f2063` dan urutan commit).

Verifikasi yang saya lakukan sendiri (bukan dari ringkasan):
- `ls bukti` → ukuran PNG **126.234 byte** (cocok `:47`); **tidak ada** `bukti/K-01_*.txt`.
- `sha256sum bukti/K-01_kontemporer_26nov_2334.png` → `a47e610e187d181fae0dd2b52558a9a3746fd0f574dd892f38118b2120dd47fb` (cocok sidecar dan `:48`).
- `ls` root → mtime `PRAREGISTRASI_K01.md` = 01/12/2026 12.17, konsisten dengan commit 12:17:52 (tidak ada tanda sunting pasca-commit).
- Aritmetika epoch P2 (lihat §4.1), dihitung manual dari anchor dokumen sendiri dan disilang dengan epoch commit di `.git/logs/HEAD`.
- `ls skrip`, `ls rules` → `skrip/diagnostik_k01_penyebab.sh` **belum ada** (sesuai `:229`); `rules/` kosong.

## 10. Yang tidak saya lihat

- **Keluaran K-01 mentah** — belum ada; saya tidak menilai status K-01.
- `data/alerts.json`, `data/hasil_default_resmi/*`, `data/SHA256SUMS.txt`, `data/baseline_locked_2026-11-26.tar.gz` — tidak saya buka (di luar lingkup review dokumen ini), sehingga angka 48 alert 5760 / 90 TP yang saya pakai sebagai pembanding berasal dari `PROJECT_CANON.md` §3, **bukan** hitungan saya sendiri.
- `audit.log*` di VM, `/etc/audit/rules.d/*` isi sebenarnya, keluaran `auditctl -l`/`-s` hari ini — tidak ada akses.
- Keluaran `verifikasi_post_review_*.sh` dan bukti uji izin agent (`bukti/uji_izin_2026-11-30.txt`) — tidak saya baca.
- `git status`/`git diff` — perintah tidak tersedia di lingkungan saya; integritas "isi kerja = isi commit" hanya saya simpulkan dari mtime, bukan dari perbandingan isi.
- Riwayat commit lebih awal untuk `PRAREGISTRASI_K01.md` — hanya ada satu commit untuk berkas ini, sehingga A-1/A-2/A-3 tidak dapat dibuktikan berurutan lewat git.
