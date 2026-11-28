# Project Understanding — Manajemen Buku Laravel

- Nama tampilan: Ruang Baca.
- Jenis: aplikasi web full-stack untuk manajemen koleksi buku dan akses pengguna.
- Teknologi yang ditemukan: Laravel 12, PHP, Blade, Vite, database relasional; testing memakai PHPUnit dan Playwright.
- Aktor: Pengunjung, Admin, Dosen, Mahasiswa.
- Halaman publik yang ditemukan browser: landing, login, registrasi, dan permintaan reset password.
- Fitur terverifikasi lewat PHPUnit: ringkasan, pencarian/filter katalog, CRUD buku sesuai role, pengelolaan role/akun, profil, autentikasi, dan sebagian alur reset password.
- Batas akses utama: pengunjung diarahkan ke login; permission mutation diterapkan pada route Laravel.
- Generated: 2026-11-28 11:59 WIB.

## Tingkat bukti

- **Observed:** crawler Playwright melihat empat halaman publik dan menyimpan screenshot.
- **Verified:** test Playwright dan PHPUnit menyelesaikan assertion untuk perilaku yang tercantum.
- **Documented:** README memuat deskripsi fitur dan aturan reset email.
- **Needs Review:** README, `UserManagementTest`, `PasswordResetTest`, dan controller berbeda mengenai cara pengiriman reset password.

## Batas discovery

Browser discovery dilakukan sebagai pengunjung publik. Dashboard dan halaman setelah login belum dicrawl via browser. PHPUnit memverifikasi sebagian perilaku backend. Mobile, aksesibilitas, performa, dan email SMTP aktual belum diuji.

Lihat `discovery-public.json`, `discovery-public.md`, screenshot di `screenshots/`, inventaris XLSX, dan laporan QA untuk detail sumber.
