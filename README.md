# 👗 Aurelia Fashion

**Aurelia Fashion** adalah website e-commerce fashion berbasis **Python Framework Django** dengan **MySQL** sebagai database.

Website ini dibuat untuk menyediakan platform belanja fashion secara online dengan tampilan yang modern, sederhana, dan mudah digunakan.

---

## ✨ Tentang Aurelia Fashion

Aurelia Fashion menyediakan berbagai produk fashion seperti pakaian wanita, pakaian pria, sepatu, dan tas.

Pengguna dapat melakukan proses belanja mulai dari membuat akun, login, melihat produk, mencari produk, memilih kategori, memasukkan produk ke keranjang, memilih produk yang ingin dibeli, hingga melakukan checkout.

Selain untuk pengguna, Aurelia Fashion juga memiliki halaman **Administrator** untuk membantu mengelola data yang terdapat pada sistem.

---

## 🛍️ Fitur Pengguna

- 👤 Registrasi akun
- 🔐 Login dan logout
- 🏠 Halaman beranda
- 🖼️ Banner/promosi produk
- 📂 Kategori produk
- 🔎 Pencarian produk
- 👗 Menampilkan produk fashion
- ❤️ Produk favorit
- 📄 Detail produk
- 🛒 Keranjang belanja
- ☑️ Memilih produk yang ingin di-checkout
- ➕ Menambah jumlah produk
- ➖ Mengurangi jumlah produk
- 🗑️ Menghapus produk dari keranjang
- 💰 Perhitungan total harga
- 💳 Pilihan metode pembayaran
- 📦 Checkout

---

## 🖥️ Fitur Administrator

Administrator dapat mengelola data pada sistem melalui halaman admin Django.

Beberapa pengelolaan yang tersedia antara lain:

- 👤 Mengelola akun pengguna
- 📦 Mengelola produk
- 📂 Mengelola kategori
- 🛒 Mengelola data keranjang
- 🧾 Mengelola data pesanan
- 📊 Melihat dan mengelola data yang terdapat pada sistem

Tampilan halaman administrator juga telah disesuaikan agar lebih modern dan menyesuaikan dengan tampilan website Aurelia Fashion.

---

## 🛠️ Teknologi yang Digunakan

| Teknologi | Keterangan |
|---|---|
| 🐍 Python | Bahasa pemrograman |
| 🌐 Django | Python Web Framework |
| 🗄️ MySQL | Database |
| 🎨 HTML | Struktur halaman |
| 🎨 CSS | Styling dan tampilan |
| ⚡ JavaScript | Interaksi halaman |
| 🅱️ Bootstrap | Komponen dan responsive design |
| 🔧 Git | Version control |
| 🐙 GitHub | Repository project |

---

## 📁 Struktur Project

```text
Aurelia-Fashion/
│
├── accounts/          # Sistem akun pengguna
├── carts/             # Sistem keranjang belanja
├── category/          # Pengelolaan kategori
├── ecommerce/         # Konfigurasi utama Django
├── media/             # Gambar produk
├── orders/            # Sistem pesanan
├── static/            # File CSS, JavaScript, dan aset
├── store/             # Produk dan halaman toko
├── templates/         # Template HTML
│
├── manage.py
├── requirements.txt
├── README.md
└── .gitignore