from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


PROJECT_ROOT = Path(__file__).resolve().parents[2]
QA_ROOT = Path(__file__).resolve().parents[1]
DISCOVERY = QA_ROOT / "discovery"
RESULTS = QA_ROOT / "results"
REPORTS = QA_ROOT / "reports"
DOCS = DISCOVERY / "documents"
DIAGRAMS = DISCOVERY / "diagrams"


FEATURES = [
    ["F01", "Landing page", "Halaman publik, pengantar aplikasi, navigasi Masuk/Buat akun", "Pengunjung", "Observed + Playwright TC001", "Verified di browser", "Tinggi"],
    ["F02", "Autentikasi", "Form login dan proteksi route dashboard/katalog", "Semua role", "Playwright TC002-TC004; AuthenticationTest", "Verified sebagian: UI publik dan route guest", "Kritis"],
    ["F03", "Registrasi", "Pendaftaran akun; role registrasi baru dipaksa menjadi Mahasiswa", "Pengunjung", "RegistrationTest; BukuPermissionsTest", "Verified melalui PHPUnit", "Tinggi"],
    ["F04", "Reset password", "Pengajuan reset, tinjauan Admin, status, dan formulir password baru", "Pengunjung/Admin", "PasswordResetTest; UserManagementTest; README", "Perlu konfirmasi: sumber berbeda pendapat", "Tinggi"],
    ["F05", "Katalog buku", "Daftar buku dengan pencarian, filter tahun, pengurutan, dan paginasi", "Admin/Dosen/Mahasiswa", "BukuController; BukuPermissionsTest", "Search dan filter tahun teruji; UI role belum dicrawl", "Tinggi"],
    ["F06", "Kelola buku", "Tambah dan ubah buku oleh Admin/Dosen; hapus oleh Admin", "Admin/Dosen", "Routes; BukuController; BukuPermissionsTest", "Verified melalui PHPUnit", "Tinggi"],
    ["F07", "Ringkasan", "Dashboard dengan ringkasan data koleksi dan akun", "Admin/Dosen/Mahasiswa", "DashboardController; BukuPermissionsTest", "Verified melalui PHPUnit", "Sedang"],
    ["F08", "Pengguna & role", "Kelola akun, role, status aktif, serta permintaan reset", "Admin", "Routes; UserManagementTest; BukuPermissionsTest", "Verified melalui PHPUnit; reset approval perlu review", "Tinggi"],
    ["F09", "Profil", "Ubah informasi profil, foto, password, dan hapus akun", "Pengguna terautentikasi", "ProfileTest; PasswordUpdateTest", "Verified melalui PHPUnit", "Sedang"],
    ["F10", "Preferensi tampilan", "Tema, warna aksen, font, skala UI, dan widget jam WIB", "Pengguna terautentikasi", "README dan tampilan aplikasi", "Documented; belum diuji dalam run ini", "Rendah"],
]

ACCESS = [
    ["Lihat dashboard", "Diarahkan ke login", "Diizinkan", "Diizinkan", "Diizinkan", "TC002; BukuPermissionsTest"],
    ["Lihat katalog", "Diarahkan ke login", "Diizinkan", "Diizinkan", "Diizinkan", "TC003; BukuPermissionsTest"],
    ["Tambah buku", "Diarahkan ke login", "Diizinkan", "Diizinkan", "Ditolak", "BukuPermissionsTest"],
    ["Ubah buku", "Diarahkan ke login", "Diizinkan", "Diizinkan", "Ditolak", "BukuPermissionsTest"],
    ["Hapus buku", "Diarahkan ke login", "Diizinkan", "Ditolak", "Ditolak", "BukuPermissionsTest"],
    ["Kelola role pengguna", "Diarahkan ke login", "Diizinkan", "Ditolak", "Ditolak", "BukuPermissionsTest"],
    ["Buat akun melalui registrasi", "Tersedia", "Role tidak dipilih pengguna", "Role tidak dipilih pengguna", "Role Mahasiswa", "RegistrationTest; BukuPermissionsTest"],
]

CASE_ROWS = [
    ["TC000", "Validasi target dapat dibuka dan berjudul", "Environment", "PUBLIC", "Playwright Chromium", "HTTP < 400 dan title ada", "PASS", "results/evidence.jsonl"],
    ["TC001", "Landing page menampilkan pengantar dan navigasi publik", "Black-box UI", "PUBLIC", "Playwright Chromium", "Judul dan link Masuk/Buat akun tampil", "PASS", "screenshots/TC001_PUBLIC_LANDING_PAGE_STEP01_PASS.png"],
    ["TC002", "Guest membuka dashboard", "Akses negatif", "PUBLIC", "Playwright Chromium", "Redirect ke /login", "PASS", "screenshots/TC002_PUBLIC_AUTHORIZATION_STEP01_PASS.png"],
    ["TC003", "Guest membuka katalog buku", "Akses negatif", "PUBLIC", "Playwright Chromium", "Redirect ke /login", "PASS", "screenshots/TC003_PUBLIC_BOOK_CATALOG_ACCESS_STEP01_PASS.png"],
    ["TC004", "Form login menampilkan email dan password", "Black-box UI", "PUBLIC", "Playwright Chromium", "Field dan tombol masuk tampil", "PASS", "screenshots/TC004_PUBLIC_LOGIN_FORM_STEP01_PASS.png"],
    ["TC005", "Form permintaan reset password tampil tanpa submit", "Black-box UI", "PUBLIC", "Playwright Chromium", "Field email dan tombol tampil", "PASS", "screenshots/TC005_PUBLIC_PASSWORD_RESET_REQUEST_STEP01_PASS.png"],
]


def shade(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def add_table(doc: Document, headers: list[str], rows: list[list[str]]) -> None:
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    for idx, label in enumerate(headers):
        cell = table.rows[0].cells[idx]
        cell.text = label
        shade(cell, "24476B")
        for run in cell.paragraphs[0].runs:
            run.font.bold = True
            run.font.color.rgb = RGBColor(255, 255, 255)
    for row in rows:
        cells = table.add_row().cells
        for idx, value in enumerate(row):
            cells[idx].text = str(value)
            cells[idx].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    doc.add_paragraph()


def add_page_number(paragraph) -> None:
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    paragraph.add_run("Halaman ")
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instruction = OxmlElement("w:instrText")
    instruction.set(qn("xml:space"), "preserve")
    instruction.text = " PAGE "
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = "1"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run = OxmlElement("w:r")
    for item in (begin, instruction, separate, text, end):
        run.append(item)
    paragraph._p.append(run)


def style_doc(doc: Document) -> None:
    section = doc.sections[0]
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    section.top_margin = Inches(0.7)
    section.bottom_margin = Inches(0.7)
    section.left_margin = Inches(0.75)
    section.right_margin = Inches(0.75)
    normal = doc.styles["Normal"]
    normal.font.name = "Arial"
    normal.font.size = Pt(10)
    normal.paragraph_format.space_after = Pt(5)
    for name, size in (("Title", 22), ("Heading 1", 15), ("Heading 2", 12)):
        style = doc.styles[name]
        style.font.name = "Arial"
        style.font.size = Pt(size)
        style.font.color.rgb = RGBColor(36, 71, 107)
    header = section.header.paragraphs[0]
    header.text = "QA | Manajemen Buku Laravel · Ruang Baca"
    header.runs[0].font.name = "Arial"
    header.runs[0].font.size = Pt(8)
    footer = section.footer.paragraphs[0]
    add_page_number(footer)
    for run in footer.runs:
        run.font.name = "Arial"
        run.font.size = Pt(8)


def load_metrics() -> tuple[dict, list[dict]]:
    playwright_path = RESULTS / "test-results.json"
    evidence_path = RESULTS / "evidence.jsonl"
    playwright = json.loads(playwright_path.read_text(encoding="utf-8"))
    evidence = [json.loads(line) for line in evidence_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    return playwright.get("stats", {}), evidence


def make_report(stats: dict, evidence: list[dict], generated: str) -> None:
    REPORTS.mkdir(parents=True, exist_ok=True)
    doc = Document()
    style_doc(doc)

    title = doc.add_paragraph(style="Title")
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.add_run("Laporan Quality Assurance\nManajemen Buku Laravel")
    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.add_run(f"Ruang Baca · Dihasilkan {generated} WIB\nTarget lokal: http://127.0.0.1:8000").italic = True

    doc.add_heading("Ringkasan hasil", level=1)
    doc.add_paragraph(
        "Run browser Playwright memakai Chromium pada environment lokal dan menjalankan enam kasus read-only. "
        "Semua enam kasus lulus. Suite PHPUnit Laravel secara terpisah menghasilkan 68 lulus dan 1 gagal dari 69 kasus. "
        "Kegagalan terkait konflik spesifikasi dan test tentang pengiriman reset password; belum ditetapkan sebagai bug aplikasi."
    )
    add_table(doc, ["Pemeriksaan", "Hasil aktual", "Denominator / cakupan"], [
        ["Discovery publik", "4 halaman ditemukan; 0 console error; 0 request gagal", "Landing, login, registrasi, lupa password"],
        ["Playwright Chromium", f"{stats.get('expected', 0)} PASS; {stats.get('unexpected', 0)} FAIL; {stats.get('skipped', 0)} BLOCKED", "6 kasus browser, 6 dieksekusi; pass rate 100% untuk cakupan ini"],
        ["Laravel PHPUnit", "68 PASS; 1 FAIL", "69 kasus; pass rate 98,55%"],
        ["Build frontend", "npm run build berhasil", "Vite production build"],
    ])

    doc.add_heading("1. Pemahaman proyek", level=1)
    doc.add_paragraph(
        "Ruang Baca adalah aplikasi web manajemen buku berbasis Laravel. Halaman publik menawarkan akses Masuk dan Buat akun. "
        "Pengguna terautentikasi dapat melihat ringkasan dan katalog buku. Role aplikasi yang ditemukan pada route, seeder, "
        "dan test adalah Admin, Dosen, dan Mahasiswa. Hak akses mutasi diperiksa oleh middleware permission Laravel di server."
    )
    add_table(doc, ["Area", "Perilaku yang diketahui", "Dasar bukti"], [
        ["Katalog", "Pencarian judul/penulis/penerbit, filter tahun, pengurutan, paginasi", "BukuController; test pencarian dan filter"],
        ["Buku", "Admin dapat tambah/ubah/hapus; Dosen tambah/ubah; Mahasiswa hanya lihat", "Routes dan BukuPermissionsTest"],
        ["Pengguna", "Admin mengelola role, akun aktif, akun baru, dan permintaan reset", "Routes; UserManagementTest"],
        ["Profil", "Perubahan profil, foto, password, dan penghapusan akun", "ProfileTest; PasswordUpdateTest"],
    ])

    doc.add_heading("2. Pengertian dan peran QA Engineer", level=1)
    doc.add_paragraph(
        "Quality Assurance Engineer merencanakan dan menjalankan kegiatan yang memberi keyakinan berbasis bukti bahwa "
        "perangkat lunak memenuhi kebutuhan yang disepakati dan bekerja andal pada ruang lingkup pengujian. QA membantu "
        "mencegah cacat melalui requirement yang dapat diuji, menemukan cacat sebelum berdampak pada pengguna, serta "
        "menyampaikan risiko. QA tidak menjamin bahwa aplikasi bebas bug."
    )
    doc.add_heading("3. Tanggung jawab QA pada proyek ini", level=1)
    for item in [
        "Memetakan kebutuhan nyata: katalog, validasi form buku, autentikasi, role, dan alur permintaan reset.",
        "Menyusun kasus positif, negatif, boundary, navigasi, dan akses langsung ke route server.",
        "Memverifikasi expected behavior dari dokumentasi dan perilaku aktual; menandai konflik sebelum memutuskan bug.",
        "Mengumpulkan screenshot browser, hasil test, dan detail langkah reproduksi tanpa menyertakan kredensial.",
        "Memisahkan severity (dampak) dari priority (urgensi), lalu menjalankan retest dan regression setelah perbaikan.",
    ]:
        doc.add_paragraph(item, style="List Bullet")

    doc.add_heading("4. Metode Software Testing", level=1)
    doc.add_paragraph(
        "Software testing adalah kegiatan mengevaluasi perilaku atau struktur perangkat lunak terhadap kebutuhan, "
        "termasuk pengujian unit, integrasi/feature, dan end-to-end pada browser. Teknik pengujian memilih input dan "
        "kondisi yang efektif, misalnya partisi valid/tidak valid, nilai batas tahun terbit, serta matriks akses role."
    )
    add_table(doc, ["Metode", "Tujuan dan ciri", "Contoh pada Manajemen Buku"], [
        ["Black box", "Menguji input-output tanpa bergantung pada struktur implementasi.", "Playwright membuka landing/login dan memastikan guest diarahkan dari /dashboard serta /buku."],
        ["White box", "Menggunakan pengetahuan struktur, cabang, validasi, route, dan permission untuk memilih kasus.", "Meninjau BukuController validation dan menjalankan PHPUnit untuk role, CRUD, reset, dan registrasi."],
        ["Gabungan", "Mengaitkan hasil dari luar dengan kode/test di dalam untuk mempersempit penyebab.", "Test approval reset gagal; sumber test, controller, dan README saling bertentangan."],
    ])
    doc.add_heading("5. Black box dan white box: perbedaan serta penerapan", level=1)
    doc.add_paragraph(
        "Black box berfokus pada perilaku yang dapat diamati pengguna dan cocok untuk validasi kebutuhan fungsional, "
        "navigasi, serta alur browser. White box berfokus pada jalur internal dan cocok untuk pemeriksaan aturan validasi, "
        "authorization server-side, cabang controller, dan cakupan unit/feature. Keduanya saling melengkapi: UI yang tampak "
        "benar belum membuktikan server menolak request yang tidak berizin, sedangkan test kode tidak memastikan alur visual nyaman digunakan."
    )
    doc.add_paragraph(
        "Di proyek ini black box memverifikasi halaman publik dan redirect guest. White box memeriksa permission route "
        "dan aturan controller lewat test Laravel. Pengujian create/update/delete di browser tidak dijalankan pada run ini "
        "karena membutuhkan akun autentikasi dan data yang dapat diisolasi."
    )

    doc.add_heading("6. Hasil eksekusi dan analisis", level=1)
    add_table(doc, ["ID", "Skenario", "Hasil"], [[r[0], r[1], r[6]] for r in CASE_ROWS])
    doc.add_paragraph(
        "Suite Laravel: 68/69 kasus lulus. Kasus yang gagal adalah "
        "test_admin_can_approve_a_password_reset_request_and_send_the_reset_link. Assertion mengharapkan notifikasi "
        "Illuminate\\Auth\\Notifications\\ResetPassword tetapi notifikasi tidak dikirim. Kegagalan diulang dengan "
        "--filter dan bukti tersimpan di results/laravel-targeted-test.txt."
    )

    doc.add_heading("7. Temuan: perbedaan spesifikasi dan test reset password", level=1)
    doc.add_paragraph(
        "Status: NEEDS REVIEW · Jenis: Documentation/Test Discrepancy · ID: DIFF-001. README menyatakan tautan reset "
        "dikirim melalui email setelah Admin menyetujui permintaan. Sebaliknya, controller saat ini mengubah status menjadi "
        "approved dan menyatakan pemohon dapat membuat password baru pada halaman reset. PasswordResetTest juga memverifikasi "
        "form same-page dan assertNothingSent(), sementara UserManagementTest mengharapkan notifikasi ResetPassword."
    )
    doc.add_paragraph(
        "Dua sumber kebutuhan memberikan expected behavior yang bertentangan. Karena itu temuan ini belum dilabeli bug aplikasi. "
        "Pemilik spesifikasi perlu memilih satu perilaku: tautan via email atau form reset pada halaman yang sama. Setelah keputusan, "
        "selaraskan README, test, dan implementasi; lalu jalankan ulang test terkait serta regression autentikasi."
    )

    doc.add_heading("8. Batas cakupan", level=1)
    for item in [
        "Discovery browser hanya sebagai pengunjung publik dan menemukan empat halaman; halaman setelah login belum dicrawl.",
        "Enam test Playwright seluruhnya read-only. Tidak ada akun demo atau password yang dipakai dalam browser.",
        "PHPUnit mencakup banyak alur server, termasuk permission dan CRUD, tetapi bukan pengganti uji visual browser.",
        "Pengujian mobile/responsive, aksesibilitas, performa, dan integrasi email aktual belum masuk run ini.",
        "Pass rate 100% hanya berlaku pada enam kasus Playwright yang dijalankan, bukan seluruh fitur atau requirement aplikasi.",
    ]:
        doc.add_paragraph(item, style="List Bullet")

    doc.add_heading("9. Bukti screenshot aktual", level=1)
    for filename, caption in [
        ("TC001_PUBLIC_LANDING_PAGE_STEP01_PASS.png", "Gambar 1. TC001 — halaman publik Ruang Baca, diambil oleh Playwright."),
        ("TC004_PUBLIC_LOGIN_FORM_STEP01_PASS.png", "Gambar 2. TC004 — form login tanpa kredensial yang diisikan."),
    ]:
        image_path = QA_ROOT / "screenshots" / filename
        if image_path.exists():
            doc.add_picture(str(image_path), width=Inches(6.2))
            paragraph = doc.add_paragraph(caption)
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in paragraph.runs:
                run.italic = True
                run.font.size = Pt(9)
        else:
            doc.add_paragraph(f"Bukti tidak ditemukan: {filename}")

    doc.add_heading("10. Handover QA", level=1)
    doc.add_paragraph(
        "Kasus lanjutan yang disarankan setelah keputusan reset password: login valid/tidak valid, pencarian dan filter katalog, "
        "validasi tahun terbit minimum/maksimum, create/update/delete dengan database uji, serta request mutasi langsung untuk setiap role. "
        "Gunakan akun dan data khusus testing; retest DIFF-001 setelah expected behavior disahkan."
    )
    output = REPORTS / "Website_QA_Testing_Report.docx"
    doc.save(output)


def make_workbook(stats: dict) -> None:
    DOCS.mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    features_ws = wb.active
    features_ws.title = "Inventaris Fitur"
    headers = ["ID", "Fitur", "Ringkasan", "Aktor", "Sumber bukti", "Status bukti", "Prioritas"]
    features_ws.append(headers)
    for row in FEATURES:
        features_ws.append(row)

    access_ws = wb.create_sheet("Matriks Hak Akses")
    access_ws.append(["Aksi", "Pengunjung", "Admin", "Dosen", "Mahasiswa", "Bukti"])
    for row in ACCESS:
        access_ws.append(row)

    tests_ws = wb.create_sheet("Kasus dan Hasil")
    tests_ws.append(["Test Case ID", "Skenario", "Jenis", "Role", "Metode", "Expected", "Hasil", "Referensi bukti"])
    for row in CASE_ROWS:
        tests_ws.append(row)
    tests_ws.append(["PHPUNIT-SUITE", "Suite Laravel penuh", "White box / feature", "Beberapa role", "php artisan test", "Semua test sesuai source-of-truth", "68 PASS / 1 FAIL dari 69; DIFF-001 Needs Review", "results/laravel-targeted-test.txt; output php artisan test"])
    tests_ws.append(["DIFF-001", "Admin menyetujui reset password", "Discrepancy", "Admin/Pengunjung", "Cross-check test, controller, README", "Perlu keputusan: email link atau reset pada halaman", "NEEDS REVIEW", "README.md; UserManagementController.php; PasswordResetTest.php; UserManagementTest.php"])

    for ws in wb.worksheets:
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
        for cell in ws[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="24476B")
            cell.alignment = Alignment(wrap_text=True, vertical="center")
        for row in ws.iter_rows(min_row=2):
            for cell in row:
                cell.alignment = Alignment(wrap_text=True, vertical="top")
        for col in ws.columns:
            max_length = max(len(str(c.value or "")) for c in col)
            ws.column_dimensions[get_column_letter(col[0].column)].width = min(max(max_length + 2, 14), 48)
        ws.row_dimensions[1].height = 30
    output = DOCS / "Feature_Inventory_and_Role_Matrix.xlsx"
    wb.save(output)


def make_discovery_files(generated: str) -> None:
    DOCS.mkdir(parents=True, exist_ok=True)
    DIAGRAMS.mkdir(parents=True, exist_ok=True)
    overview = f"""# Project Understanding — Manajemen Buku Laravel

- Nama tampilan: Ruang Baca.
- Jenis: aplikasi web full-stack untuk manajemen koleksi buku dan akses pengguna.
- Teknologi yang ditemukan: Laravel 12, PHP, Blade, Vite, database relasional; testing memakai PHPUnit dan Playwright.
- Aktor: Pengunjung, Admin, Dosen, Mahasiswa.
- Halaman publik yang ditemukan browser: landing, login, registrasi, dan permintaan reset password.
- Fitur terverifikasi lewat PHPUnit: ringkasan, pencarian/filter katalog, CRUD buku sesuai role, pengelolaan role/akun, profil, autentikasi, dan sebagian alur reset password.
- Batas akses utama: pengunjung diarahkan ke login; permission mutation diterapkan pada route Laravel.
- Generated: {generated} WIB.

## Tingkat bukti

- **Observed:** crawler Playwright melihat empat halaman publik dan menyimpan screenshot.
- **Verified:** test Playwright dan PHPUnit menyelesaikan assertion untuk perilaku yang tercantum.
- **Documented:** README memuat deskripsi fitur dan aturan reset email.
- **Needs Review:** README, `UserManagementTest`, `PasswordResetTest`, dan controller berbeda mengenai cara pengiriman reset password.

## Batas discovery

Browser discovery dilakukan sebagai pengunjung publik. Dashboard dan halaman setelah login belum dicrawl via browser. PHPUnit memverifikasi sebagian perilaku backend. Mobile, aksesibilitas, performa, dan email SMTP aktual belum diuji.

Lihat `discovery-public.json`, `discovery-public.md`, screenshot di `screenshots/`, inventaris XLSX, dan laporan QA untuk detail sumber.
"""
    (DOCS / "Project_Understanding.md").write_text(overview, encoding="utf-8")

    flow = """flowchart TD
    A[Pengunjung membuka halaman reset password] --> B[Mengirim permintaan reset]
    B --> C[Permintaan masuk antrean Admin]
    C --> D{Keputusan Admin}
    D -->|Tolak| E[Status ditolak dan pemohon diberi notifikasi]
    D -->|Setujui| F[Status menjadi approved]
    F --> G[Halaman reset membaca status permintaan]
    G --> H[Form password baru tersedia pada halaman yang sama]
    H --> I[Password diperbarui]
    %% Alur ini mengikuti controller dan PasswordResetTest; README menyebut email link.
    %% Conflict dicatat sebagai DIFF-001 dan memerlukan konfirmasi.
"""
    (DIAGRAMS / "password-reset-current-flow.mmd").write_text(flow, encoding="utf-8")

    discrepancy = {
        "generated_at_wib": generated,
        "items": [
            {
                "id": "DIFF-001",
                "type": "Documentation/Test Discrepancy",
                "status": "Needs Review",
                "severity": "Belum ditetapkan",
                "priority": "Medium (usulan)",
                "title": "Expected behavior approval reset password tidak konsisten",
                "sources": [
                    "README.md:88-95 menyatakan email berisi tautan reset hanya dikirim setelah approval.",
                    "tests/Feature/UserManagementTest.php::test_admin_can_approve_a_password_reset_request_and_send_the_reset_link mengharapkan notifikasi ResetPassword; test gagal.",
                    "tests/Feature/Auth/PasswordResetTest.php::test_approved_requester_can_see_the_new_password_form mengharapkan tidak ada notifikasi dan form password baru di halaman yang sama.",
                    "app/Http/Controllers/UserManagementController.php::approve mengubah status request dan menampilkan pesan agar pemohon membuat password baru pada halaman reset.",
                ],
                "reproduction": [
                    "Jalankan php artisan test --filter=admin_can_approve_a_password_reset_request_and_send_the_reset_link.",
                    "Test membuat request pending dan menyetujui melalui route Admin.",
                    "Assertion notifikasi Illuminate\\Auth\\Notifications\\ResetPassword gagal karena notifikasi tidak dikirim.",
                ],
                "actual_behavior_evidence": "PasswordResetTest memverifikasi approval membuka formulir reset pada halaman yang sama dan tidak mengirim notifikasi.",
                "recommendation": "Minta pemilik spesifikasi memilih satu perilaku, lalu selaraskan README, implementation, dan kedua test sebelum menetapkan bug.",
                "evidence_file": "results/laravel-targeted-test.txt",
            }
        ],
    }
    (RESULTS / "discrepancies.json").write_text(json.dumps(discrepancy, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    REPORTS.mkdir(parents=True, exist_ok=True)
    now = datetime.now(ZoneInfo("Asia/Jakarta")).strftime("%Y-%m-%d %H:%M")
    stats, evidence = load_metrics()
    if len(evidence) != stats.get("expected"):
        raise ValueError(f"Jumlah evidence ({len(evidence)}) tidak sama dengan test expected ({stats.get('expected')}).")
    missing = [row["file"] for row in evidence if not (QA_ROOT / row["file"]).exists()]
    if missing:
        raise FileNotFoundError(f"Screenshot evidence hilang: {missing}")
    make_discovery_files(now)
    make_workbook(stats)
    make_report(stats, evidence, now)
    print("Generated:")
    print(REPORTS / "Website_QA_Testing_Report.docx")
    print(DOCS / "Feature_Inventory_and_Role_Matrix.xlsx")
    print(DOCS / "Project_Understanding.md")
    print(DIAGRAMS / "password-reset-current-flow.mmd")
    print(RESULTS / "discrepancies.json")

    # Reopen generated files as a basic integrity check.
    reopened_doc = Document(REPORTS / "Website_QA_Testing_Report.docx")
    reopened_wb = load_workbook(DOCS / "Feature_Inventory_and_Role_Matrix.xlsx", read_only=True)
    assert len(reopened_doc.paragraphs) > 20
    assert reopened_wb.sheetnames == ["Inventaris Fitur", "Matriks Hak Akses", "Kasus dan Hasil"]
    reopened_wb.close()
    print("DOCX/XLSX integrity: OK")


if __name__ == "__main__":
    main()
