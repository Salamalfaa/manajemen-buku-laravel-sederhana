# Catatan Eksekusi QA — Manajemen Buku Laravel

Tanggal: 28 November 2026 (WIB)  
Target lokal: `http://127.0.0.1:8000`  
Jenis environment: lokal; semua aksi Playwright read-only.

## Perintah dan hasil

| Perintah | Hasil |
|---|---|
| `php artisan test` | 68 lulus, 1 gagal dari 69 test. Kegagalan reset password perlu klarifikasi spesifikasi (`DIFF-001`). |
| `npm run build` | Vite production build berhasil. |
| `cd QA; npm install` | Dependensi Playwright dipasang. |
| `cd QA; npx playwright install chromium` | Chromium tersedia untuk Playwright. |
| `npm run test:env` dengan `BASE_URL=http://127.0.0.1:8000` | TC000 lulus. |
| `npm run discover` dengan target Laravel tersebut | Empat halaman publik ditemukan; crawler tidak mengirim form. |
| `npm test` dengan target Laravel tersebut | TC000–TC005: 6 lulus, 0 gagal. |
| `php artisan test --filter="admin_can_approve_a_password_reset_request_and_send_the_reset_link"` | Gagal berulang; output ada di `../results/laravel-targeted-test.txt`. |
| `python scripts/build_project_qa_docs.py` | DOCX, XLSX, data discovery, diagram, dan temuan dibuat; file dibuka ulang untuk pemeriksaan integritas. |

## Bukti

- Hasil Playwright: `../results/test-results.json`
- Metadata screenshot: `../results/evidence.jsonl`
- Log console/request: `../results/logs.jsonl`
- Screenshot: `../screenshots/`
- Discovery publik: `../discovery/data/discovery-public.json` dan `discovery-public.md`
- Perbedaan spesifikasi: `../results/discrepancies.json`
- Test case browser: `../tests/manajemen-buku-public.spec.js`

Run browser tidak mengisi kredensial atau mengirim form. Suite PHPUnit memakai konfigurasi SQLite memory dari `phpunit.xml`, jadi datanya terisolasi dari database aplikasi.
