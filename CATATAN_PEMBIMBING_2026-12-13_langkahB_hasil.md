# CATATAN_PEMBIMBING_2026-12-13_langkahB_hasil.md

**Tanggal:** 13 Desember 2026
**Objek:** hasil **Langkah B** (pemasangan sementara E0b-1 untuk `wazuh-analysisd -t` + `wazuh-logtest`, **tanpa restart**), commit `846243c`.
**Status:** **TERLAKSANA**; seluruh angka di bawah **diverifikasi ulang oleh Pembimbing dari `bukti/`**, bukan dari ringkasan lisan. Kedua VM sudah mati; tidak ada langkah lanjutan diambil.
**Batas:** dokumen ini **tidak membuka K-02a** dan **tidak** menyatakan kinerja deteksi. Yang terbukti hanyalah **logika decoding + korelasi** rule kandidat pada 16 baris arsip r2.

---

## 1. Verifikasi hash (mandiri, dari repo)

| artefak | sha256 terukur | cocok dengan klaim yang diteruskan Peneliti (13 Des 2026) |
|---|---|---|
| `bukti/langkahB_e0b1_20261213.txt` | `05c577948bee954a3b81f1ab011b8e9971f96a9e9ee2b6bb3bd435801498ff67` | **ya** (`05c57794…8ff67`); = isi sidecar |
| `bukti/e0b1_logtest_20261213.txt` | `31168920611213b00a257694e2a40cd8b983e926b967c7e6c31ea74f4cc04402` | **ya** (`31168920…04402`); = isi sidecar |
| input 16 baris (`IN`) | `7f5f4c9b701d92b1eedc1ed9b850d8e429f8af540a82948d8ab2375bc4a15e39` | **ya** (`7f5f4c9b…15e39`) — direkonstruksi dari `full event` logtest (lihat §5) |
| `local_rules.xml` terpasang (dari `ls`: 1217 byte) | `97f5ad185c7a8cb1d657e3ea1744859df042865378ed7845c4c6b2f69349c560` | **ya**; ukuran 1217 = ukuran `skrip/kandidat_e0b_local_rules.xml` |
| backup pasca-pemulihan | `97f5ad18…c560` di `/home/wazuhadmin/k01/local_rules.xml.e0b1_20261213T144522` | **ya** (tercatat di bukti, baris 658) |
| `local_rules.xml.disabled` | `6f775df46cbfd1adc63f1cc1e57f5e5fdadf1e7d5fb274b86f977995b82230db` | **ya**, tidak berubah |
| `ossec.conf` manager | `b1ec87f407e0de7ffaa92b5d89ca1d46fd06aeb6c673e08e92523550e5b98b36` | **ya**, tidak berubah |

`systemctl`/`restart` **tidak muncul sama sekali** pada kedua berkas bukti → **0 restart** terkonfirmasi.

---

## 2. Angka terukur per baris (diurai dari `e0b1_logtest_20261213.txt`)

16 analisis, urut sesuai input:

| # | serial | `exe` | rule yang tampil | level | `firedtimes` |
|---|---|---|---|---|---|
| 1 | 5556 | `/usr/bin/bash` | 100310 | 3 | 1 |
| 2 | 5557 | `/opt/microsoft/powershell/7/pwsh` | 100310 | 3 | 2 |
| 3 | 5563 | `/usr/bin/dash` | 100310 | 3 | 3 |
| 4 | 5564 | `/usr/bin/dash` | 100310 | 3 | 4 |
| 5 | 5565 | `/usr/bin/dash` | 100310 | 3 | 5 |
| 6 | 5567 | `/usr/bin/dash` | 100310 | 3 | 6 |
| 7 | 5575 | `/usr/bin/dash` | 100310 | 3 | 7 |
| 8 | **5577** | `/usr/bin/bash` | **100311** | **8** | **1** |
| 9 | 5582 | `/usr/bin/dash` | 100310 | 3 | 8 |
| 10 | 5585 | `/usr/bin/bash` | 100310 | 3 | 9 |
| 11 | 5591 | `/usr/bin/dash` | 100310 | 3 | 10 |
| 12 | 5592 | `/usr/bin/dash` | 100310 | 3 | 11 |
| 13 | 5599 | `/usr/bin/dash` | 100310 | 3 | 12 |
| 14 | 5601 | `/usr/bin/dash` | 100310 | 3 | 13 |
| 15 | 5603 | `/usr/bin/dash` | 100310 | 3 | 14 |
| 16 | **5604** | `/usr/bin/dash` | **100311** | **8** | **2** |

Baris 100311 memuat `mitre.id: ['T1059.004']`, `mitre.tactic: ['Execution']`, `mitre.technique: ['Unix Shell']`.

---

## 3. Koreksi interpretasi: 100310 cocok **16/16**, bukan 14

Angka `100310=14` adalah **jumlah blok keluaran yang menampilkan 100310**, bukan jumlah kecocokan.

- Ke-16 baris memenuhi **seluruh** kriteria 100310 secara identik (`audit.type=SYSCALL`, `audit.key=exec_detection`, `audit.success=yes`, `audit.exe` ∈ daftar, `audit.uid=1001`, `audit.auid=1001`) — terlihat di Phase 2 setiap analisis.
- Pada serial **5577** dan **5604**, keluaran menampilkan rule **100311** (level 8) alih-alih 100310 (level 3); 100310 tetap cocok, tetapi alert-nya tersubstitusi oleh rule anak yang levelnya lebih tinggi.
- Bukti pendukung: `firedtimes` 100310 pada serial **5582 = 8** (bukan 9) — pencacah 100310 tidak bertambah pada 5577. Dengan demikian 14 tampil + 2 tersubstitusi = **16 kecocokan**.
- Semantik pencacah `firedtimes` yang "tersubstitusi" ini saya tandai **[VERIFIKASI]** (didukung pola di atas, belum diuji terpisah).

**Konsekuensi:** gate saya di dokumen paket (menghitung kemunculan `id: '100310'` dan mengharapkan 16) **salah spesifikasi** — metrik itu secara sistematis **kurang 1 setiap kali 100311 menyala**. Ini kesalahan saya, bukan kegagalan rule. Gate yang benar: `100310_matches = jumlah analisis − jumlah 100311`.

---

## 4. Koreksi dugaan saya: `100311` **menyala** di logtest

Di `CATATAN_PEMBIMBING_2026-12-13_e0b1_rancangan.md` §6 butir 1 saya menulis bahwa state `frequency` **mungkin** tidak dimodelkan `wazuh-logtest`. **Dugaan itu salah** untuk kasus ini: 100311 menyala **2 kali** (serial 5577 dan 5604) dengan `frequency=8` pada 16 baris berurutan — yaitu tepat pada kecocokan ke-8 dan ke-16. Ambang **tidak** diubah.

Yang **belum** terjawab: `ignore=60` **tidak** menahan tembakan kedua, padahal jarak antar-tembakan hanya **2,06 dtk** (`1797056691.572` → `1797056693.632`). Mekanismenya `[VERIFIKASI]` (lihat K-12): bisa jadi `ignore` tidak berlaku untuk `same_field`, atau perilakunya berbeda di logtest. **Jangan** menyimpulkan `ignore=60` bekerja atau tidak bekerja sebelum diuji.

---

## 5. Deviasi D-01 — pemulihan otomatis terlewat (kesalahan dokumen Pembimbing)

**Fakta (bukti, baris 646–656):** pukul `14:42:30`, `restore()` mencetak `PERINGATAN: isi rules != 1` dan `PERINGATAN: local_rules.xml masih ada`; `mv` **tidak** dijalankan.

**Akar masalah (dari dokumen saya):** guard `if [ "$INSTALLED" -eq 1 ] && [ -e "$LIVE" ]`. `[ -e ]` dijalankan sebagai `wazuhadmin`, sedangkan `/var/ossec/etc/rules` adalah `drwxrwx--- root:wazuh` (0770) sehingga `stat` gagal → kondisi bernilai **salah** → seluruh blok `mv` dilewati. Saya sudah menambahkan `sudo` pada `ls`, `sha256sum`, `find`, dan `test` di bagian PRE, tetapi **lupa** pada guard `[ -e ]` di dalam `restore()`. Ini **cacat dokumen saya**, bukan kelalaian pelaksana.

**Pemulihan manual (14:45:22+08:00):** `sudo mv` ke `/home/wazuhadmin/k01/local_rules.xml.e0b1_20261213T144522`; hash backup `97f5ad18…c560`; `.disabled` tetap `6f775df4…30db`; `ossec.conf` tetap `b1ec87f4…8b36`; `analysisd -t` **OK**; direktori `rules/` akhir: **1 berkas** (`.disabled`); `local_rules.xml` **TIDAK ADA** (dua baris `VERIFIED`).

**Perbaikan untuk versi berikutnya (v2, belum diuji):**

```bash
restore() {
  if [ "$INSTALLED" -eq 1 ] && sudo test -e "$LIVE"; then   # <- sudo WAJIB
    sudo mkdir -p /home/wazuhadmin/k01
    sudo mv "$LIVE" "$BAK"
    ...
```

**Dampak pada hasil:** tidak ada. Logtest selesai **sebelum** `restore()` (`14:42:30`), dan `analysisd -t` pasca-pemulihan lulus. Tidak ada restart, tidak ada aturan uji yang dimuat daemon.

---

## 6. Deviasi D-02 — hash input tidak sama dengan blok Host yang didokumentasikan

Saya mereproduksi blok Host §2 dari `bukti/fase3_20261212_r2/audit_backup_fase3_20261212_r2.tar.gz` apa adanya:

- hasil: **16 baris** (jumlah benar), sha256 `249ddbf8c477cd3515b151d80c3456c93804945f9ab43959b4930af154c0b99d`;
- sedangkan input yang benar-benar dipakai: `7f5f4c9b…15e39`.

**Sebab:** setiap baris `audit.log` berformat *enriched* memuat segmen ekor `\x1dARCH=x86_64 SYSCALL=execve AUID="targetuser" …`. Baris yang dipakai logtest **tanpa** segmen itu (panjang 341–362 vs 530–551 karakter); prefiks sampai `key="exec_detection"` **identik byte-per-byte** dengan arsip. Pada langkah 12 Des (`bukti/logtest_input_r2_5563_20261212.txt`) segmen itu **masih ada** dan logtest menampilkannya di `full event` — jadi `wazuh-logtest` **tidak** membuangnya; pemotongan terjadi pada langkah penyiapan input 13 Des yang tidak tercatat di blok Host.

**Dampak:** tidak ada pada hasil decoding — himpunan field Phase 2 identik (termasuk `audit.success`, `audit.key`, `audit.auid`), dan prefiks record asli. Yang perlu diperbaiki adalah **dokumentasi**: blok Host harus mencantumkan langkah pemotongan segmen `\x1d…` secara eksplisit (mis. `sed 's/\x1d.*$//'`) agar hash gate dapat direproduksi.

---

## 7. Risiko yang lahir dari hasil ini (untuk H1)

**RF-01 — `ignore=60` belum terbukti menahan pengulangan.** Dua tembakan 100311 hanya berjarak 2,06 dtk. Bila ini juga terjadi pada ronde nyata, satu burst panjang dapat menghasilkan **alert berulang setiap 8 kecocokan**, bukan satu per 60 dtk. Volume alert per iterasi harus diukur di H1 dan dilaporkan per subkelas; **jangan** menaikkan `frequency`/`ignore` setelah melihat H1.

**RF-02 — 100310 level 3 tetap menyala untuk setiap shell pengguna.** Terukur 16/16 pada satu iterasi r2 (termasuk 5 `bash`/`pwsh` harness, bukan hanya substrat ART). Volume ini harus dihitung di H1; level 3 tidak masuk ambang `≥ 5`, jadi tidak mengubah TP/FP tetapi menambah derau.

---

## 8. Batas klaim (wajib dipakai di Bab IV)

1. Yang terbukti: **logika decoding dan korelasi E0b-1 bekerja** pada 16 record r2 asli — 100310 cocok 16/16, 100311 menyala 2× pada `frequency=8` tanpa mengubah ambang.
2. Yang **tidak** terbukti: **recall, FPR, presisi** untuk T1059.004. `audit.log` r2 tidak pernah sampai ke manager (K-02a), dan H0/H1 belum dijalankan (K-02b).
3. Hasil ini **bukan** H0 dan **bukan** H1; ia adalah uji unit rule di `wazuh-logtest` dengan masukan arsip.
4. Angka “10/10 design-set” tetap **kecocokan design-set** (lihat `CATATAN_PEMBIMBING_2026-12-13_e0b1_rancangan.md` §1); angka logtest ini juga **tidak boleh** masuk tabel recall.
5. K-02a **tidak dibuka**; status baris 26 Nov tetap `TIDAK TERUKUR/TERCEMAR-TELEMETRI`.
6. **Deviasi prosedural (koreksi 14 Des 2026 — koreksi bertanggal 17 Des 2026: label "14 Des" keliru, kedua peristiwa bertanggal 17 Des 2026):** izin Langkah B dicatat sebagai pemberian **Peneliti** (13 Des, kanal sesi agen); atribusi "Supervisor" **dibantah** pada 14 Des (tanggal sebenarnya 17 Des 2026). Hasil tetap diterima dan tidak diulang, tetapi Bab IV/keterbatasan wajib menyebut bahwa prosedur dijalankan atas izin yang salah diatribusikan.

---

## 9. Keadaan akhir dan langkah berikutnya (belum dieksekusi)

- Manager: default ruleset, `local_rules.xml` tidak ada, `.disabled` utuh, `analysisd -t` OK, VM **shutdown penuh**.
- Kandidat XML **tidak diubah** (`97f5ad18…c560`); skrip/manifest beku tidak disentuh.
- **Checkpoint C:** tidak ada definisi formalnya di repo; saya berhenti setelah dokumen ini + pembaruan ledger + commit. Pekerjaan berikutnya (H0/H1) memerlukan persetujuan terpisah dan pengisian K-02b, bukan lanjutan otomatis dari Langkah B.
