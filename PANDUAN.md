# Panduan pemakaian ig-poster

Panduan ini untuk pemilik usaha yang memakai skill ini lewat Claude Code. Anda cukup menulis permintaan dalam bahasa biasa. Claude yang menulis `feed.json`, merender gambar, dan memeriksa hasilnya. Upload ke Instagram tetap Anda lakukan sendiri.

Daftar isi:
1. [Persiapan sekali saja](#1-persiapan-sekali-saja)
2. [Mau bikin apa? Pilih resepnya](#2-mau-bikin-apa-pilih-resepnya)
3. [Cara menulis permintaan yang bagus](#3-cara-menulis-permintaan-yang-bagus)
4. [Membaca dan mengedit feed.json sendiri](#4-membaca-dan-mengedit-feedjson-sendiri)
5. [Aturan isi yang dijaga skill ini](#5-aturan-isi-yang-dijaga-skill-ini)
6. [Masalah yang sering muncul](#6-masalah-yang-sering-muncul)

---

## 1. Persiapan sekali saja

**Yang perlu terpasang:** Python 3.9 ke atas, Microsoft Edge atau Google Chrome, dan koneksi internet untuk memuat Google Fonts. Tidak ada paket Python tambahan.

**Susunan folder yang disarankan untuk tiap usaha:**

```
marketing/
├── assets/            brand.json, logo, foto, screenshot
├── referensi/         contoh gaya, draft, eksperimen
└── postingan/
    └── 2027/
        └── 01-januari/
            ├── kalender.md     jadwal + caption
            ├── feed.json       isi semua poster bulan ini
            ├── grid.png        pratinjau profil
            └── 04-5-tanda/01.png ...
```

**Buat profil brand.** Minta ke Claude:

> pakai skill ig-poster, buatkan brand.json untuk usaha saya. Websitenya namausaha.com, IG @namausaha. Logo ada di marketing/assets/logo.png.

Claude akan mengambil warna, font, dan isi dari website Anda, atau menanyakannya kalau tidak ketemu. Isi `brand.json`:

| Kolom | Isi |
|---|---|
| `name`, `handle`, `site` | Nama usaha, akun IG, alamat website (tampil di header dan footer poster) |
| `logo`, `logo_dot` | File logo (sebaiknya ikon terang, PNG/SVG) dan apakah ada titik setelah nama |
| `colors.primary` | **Satu** warna utama yang kuat, plus versi `primary_light` dan `primary_dark` |
| `colors.paper`, `ink`, `dark` | Latar terang (off-white), warna teks, latar gelap |
| `colors.glow` | Warna aksen yang hanya dipakai di latar gelap |
| `fonts` | Font Google: `display` untuk judul poster, `head`, `body`, `mono` untuk label kecil |

Kalau brand tidak punya font condensed, pakai `Archivo` dengan `display_stretch: "66%"`.

**Gambar referensi hanya untuk tata letak.** Kalau Anda mengirim contoh poster dari akun lain, Claude meniru susunan dan suasananya saja. Warna dan logo selalu dari brand Anda.

---

## 2. Mau bikin apa? Pilih resepnya

Setiap resep berisi contoh permintaan, template yang dipakai, dan yang perlu Anda siapkan.

### A. Kalender konten 1 bulan

> pakai skill ig-poster, buatkan kalender Instagram dan Threads bulan Februari 2027 untuk usaha saya, lengkap dengan visualnya.

Hasilnya: `kalender.md` (tanggal, jam upload, caption, ide Story, teks Threads), `feed.json`, semua gambar, dan `grid.png`.

Campuran yang dipakai:
- sekitar 70–80% poster 1 gambar
- paling banyak 1 carousel per minggu
- 1 post interaktif per minggu
- promosi paling banyak 10–15%

Siapkan: harga dan paket yang masih berlaku, foto atau screenshot portofolio, dan tanggal penting (promo, libur).

### B. Poster berita (dari link artikel)

> pakai skill ig-poster, buatkan poster foto-berita dari link ini: https://... lengkap dengan foto yang berkaitan.

Template: **`foto-berita`**. Isinya foto besar, label miring, judul di pita warna, ringkasan, dan baris sumber.

Yang dilakukan Claude:
1. Membaca artikelnya dan mencatat angka, tanggal, dan sumber data aslinya.
2. Memeriksa setiap angka. Kalau ada angka yang tidak cocok dengan sumber, Claude memberi tahu Anda dan tidak memakainya.
3. Mencari foto bebas lisensi (Unsplash/Pexels). Foto dari artikel berita **tidak boleh** dipakai karena berhak cipta. Kalau Anda belum meminta foto, Claude bertanya dulu sebelum mengunduh.
4. Menulis ringkasan yang menghubungkan berita dengan usaha Anda, misalnya "pelajaran untuk usaha: ...".
5. Menulis caption berisi link sumber lengkap dan kredit fotografer.

Kalau Anda tidak punya link, tulis topiknya saja, misalnya "berita terbaru soal penipuan online di Indonesia". Claude akan mencari dulu dan menunjukkan sumbernya.

Tanpa foto, ada template **`berita`** (gaya koran dengan banner BREAKING NEWS). Cocok untuk tren dan fakta umum.

### C. Kuis atau post interaktif

> buatkan post tebak kata untuk minggu ini, kata DOMAIN.
> buatkan kuis mitos atau fakta: "bikin website harus bisa coding".
> buatkan kuis pilihan ganda A/B/C soal berapa lama bikin website.

| Format | Template | Catatan |
|---|---|---|
| Tebak kata | `tebak` | Huruf yang dikosongkan ditulis `_`, misalnya `D_M_IN` |
| Mitos/fakta, A vs B | `pilih` dengan 2 opsi | Dua kartu berdampingan |
| Pilihan ganda | `pilih` dengan 3+ opsi | Semua kartu putih supaya jawabannya tidak ketahuan |

Jawaban kuis dibuka besok harinya lewat komentar yang disematkan atau Story. Claude menuliskannya di kalender.

### D. Promosi atau ajakan pesan

> buatkan poster promo: website mulai Rp649rb, bayar sekali, ajak DM "WEBSITE".

Template: **`kertas`** (kertas sobek dan selotip), atau **`harga`** untuk daftar paket. Claude akan meminta Anda memastikan harga masih berlaku sebelum dimasukkan ke gambar.

### E. Portofolio atau testimoni klien

> buatkan post portofolio untuk website klien Orbicom, screenshot ada di assets/orbicom-desktop.webp dan orbicom-mobile.webp.

Template: **`spotlight`** (mockup laptop dan HP, plus maksimal 3 label). Untuk kutipan klien atau tokoh, pakai **`quote`**. Kutipan hanya boleh dari orang sungguhan, dengan nama yang benar.

### F. Tips atau checklist

> buatkan 1 poster checklist: 4 hal wajib ada di website usaha.

Template: **`daftar`** (3–6 poin dalam 1 gambar). Pilih ini dulu sebelum carousel. Kalau isinya memang langkah demi langkah dan panjang, minta carousel:

> buatkan carousel 5 slide: cara menyiapkan bahan website.

Carousel memakai `teks` untuk slide pembuka dan penutup, dan `poin` untuk slide isi.

### G. Pengumuman, ucapan, atau pembuka bulan

> buatkan post pembuka Januari dengan kata "Rumah baru" diulang dan mockup website.
> buatkan ucapan Natal yang tetap sesuai brand.

Template: **`ulang`** (kata besar diulang dengan mockup) atau **`teks`** (satu kalimat besar).

### H. Memakai gambar yang sudah jadi

Kalau Anda sudah punya gambar dari Canva atau desainer, masukkan dengan `"type": "file"` supaya tetap muncul di pratinjau grid. Untuk post yang sudah selesai dan tidak boleh dirender ulang, pakai `"keep": true`.

### I. Poster bergaya foto (supaya feed tidak monoton)

Ada 5 gaya foto. Sebut nama gayanya, atau ceritakan suasananya dan biarkan Claude memilih:

| Gaya | Contoh permintaan | Foto yang cocok |
|---|---|---|
| `vintage` | "buatkan post cerita pelanggan gaya vintage, foto Pak Budi di toko" | Orang atau tempat usaha, suasana hangat |
| `agency` | "buatkan post penawaran jasa dengan foto saya, sebutkan 4 layanan" | Foto diri/tim, orangnya di sisi kanan |
| `pop` | "buatkan post kampanye yang berani dan ramai: Mulai hari ini" | Orang dengan pose jelas |
| `split` | "buatkan iklan sederhana: Go online, tombol Pesan sekarang" | Orang atau produk, latar tidak ramai |
| `promo` | "buatkan post diskon 20% akhir tahun dengan foto produk" | Produk/makanan, terang dan jelas |

Foto terbaik adalah foto milik Anda sendiri. Kirim lokasi filenya, misalnya `marketing/assets/foto-saya.jpg`. Kalau belum punya, Claude bisa mencarikan foto bebas lisensi dan akan bertanya dulu sebelum mengunduh.

Mau gaya baru dari Pinterest atau akun lain? Kirim gambarnya dan minta *"tambahkan gaya ini ke skill"*. Claude hanya meniru susunannya, tidak menyalin warna, logo, atau fotonya. Panduan memilih gaya ada di [`references/gaya-visual.md`](references/gaya-visual.md).

---

## 3. Cara menulis permintaan yang bagus

Sebutkan empat hal ini, dan hasilnya hampir selalu langsung jadi:

1. **Apa** yang dibuat: poster berita, kuis, kalender, carousel.
2. **Bahan**: link artikel, harga, nama klien, lokasi file foto/screenshot.
3. **Untuk kapan**: tanggal posting, supaya masuk ke folder bulan yang benar.
4. **Batasan**: misalnya "jangan sebut harga", "latar gelap", "tanpa carousel".

Contoh lengkap:

> pakai skill ig-poster, buatkan foto-berita untuk tanggal 20 Januari 2027 dari link https://..., latar biru, simpan di postingan/2027/01-januari.

Untuk revisi, sebutkan post dan bagiannya:

> post 08-google-maps: judulnya terlalu panjang, ganti jadi "Pelanggan cari di Google", lalu render ulang post itu saja.

---

## 4. Membaca dan mengedit feed.json sendiri

Anda boleh mengedit teks langsung, lalu merender ulang.

```json
{
  "assets": "../../../assets",
  "out": ".",
  "grid": "grid.png",
  "posts": [
    {"id": "20-berita-ai", "type": "foto-berita", "bg": "dark",
     "image": "foto-bandara.jpg", "banner": "Breaking news",
     "headline": "Cloud down,\n*287 penerbangan* batal",
     "sub": "Ringkasan 1–2 kalimat.",
     "sources": ["Kompas.com, 12 Nov 2026"],
     "credit": "Foto: Nama / Unsplash"}
  ]
}
```

| Bagian | Arti |
|---|---|
| `assets` | Folder tempat logo dan foto, relatif terhadap `feed.json` |
| `out` | Tempat folder hasil (`<id>/01.png`) |
| `id` | Nama folder hasil. Disarankan `TT-nama-pendek`, misalnya `20-berita-ai` |
| `type` | Template. Daftar lengkap ada di [`references/templates.md`](references/templates.md) |
| `bg` | `paper` (terang), `primary` (warna utama), atau `dark` |
| `*kata*` | Kata itu diberi warna aksen atau blok sorotan |
| `\n` | Pindah baris. Pecah judul jadi 2–3 baris pendek |

Render semua post:

```bash
python ~/.claude/skills/ig-poster/scripts/render.py ../../../assets/brand.json feed.json
```

Render satu post saja (lebih cepat):

```bash
python ~/.claude/skills/ig-poster/scripts/render.py ../../../assets/brand.json feed.json --only 20-berita
```

Hasilnya:
- `<id>/01.png` (carousel: `02.png`, `03.png`, dan seterusnya), ukuran 1080×1350
- `grid.png`: pratinjau profil, post terbaru di kiri atas
- `grid-semua.png`: semua gambar sekaligus, untuk pemeriksaan

---

## 5. Aturan isi yang dijaga skill ini

- **Fakta harus ada sumbernya.** Angka di poster berita dicek ke sumber terpercaya, dan sumbernya ditulis di poster dan caption.
- **Harga dicek dulu** ke website atau ke Anda sebelum masuk ke gambar.
- **Foto harus bebas lisensi** atau milik Anda sendiri. Kredit fotografer ditulis di poster dan caption.
- **Caption tanpa gaya robot:** tanpa tanda pisah panjang (em dash), tanpa pancingan kosong seperti "Setuju?", dan tanpa kalimat klise. Baris pertama harus jadi hook.
- **Ajakan berbagi** ("Kirim ke teman yang...") dipakai sesekali, karena share termasuk sinyal kuat di algoritma Instagram.
- **Latar diselang-seling** (terang, biru, gelap) supaya grid profil enak dilihat.
- **Tidak ada posting otomatis.** Claude hanya menyiapkan file. Anda yang meng-upload.

---

## 6. Masalah yang sering muncul

| Masalah | Penyebab dan solusi |
|---|---|
| Gambar tidak muncul setelah render | Edge/Chrome tidak ditemukan, atau drive jaringan lambat. Renderer menyimpan ke folder sementara dulu lalu menyalinnya, jadi tunggu beberapa detik dan cek lagi. |
| Font terlihat biasa (bukan font brand) | Tidak ada internet saat render, sehingga Google Fonts gagal dimuat. Render ulang saat online. |
| Judul terlalu kecil | Judulnya terlalu panjang. Persingkat, atau pecah dengan `\n`. |
| Foto terpotong di bagian penting | Atur `pos`, misalnya `"center 30%"` (geser ke atas) atau `"center 70%"` (geser ke bawah). |
| Logo tidak muncul | Path `logo` di `brand.json` salah. Renderer menampilkan peringatan dan melanjutkan tanpa logo. |
| Kredit foto susah dibaca | Fotonya terlalu terang di bagian kanan. Pakai `bg` gelap, atau minta Claude mengganti posisinya. |
