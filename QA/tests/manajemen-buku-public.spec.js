const { test, expect } = require('../lib/fixtures');

test('TC001 Pengunjung melihat halaman utama Ruang Baca', async ({ page, tc, evidence }) => {
  tc({
    module: 'M01', feature: 'F01', featureName: 'LANDING_PAGE', requirement: 'REQ-PUB-01',
    role: 'PUBLIC', type: 'Positive', priority: 'High',
    expected: 'Halaman utama tampil dengan pengantar Ruang Baca dan tautan Masuk serta Buat akun.',
  });

  const response = await page.goto('/');
  expect(response.status()).toBe(200);
  await expect(page).toHaveTitle(/Ruang Baca/);
  await expect(page.getByRole('heading', { level: 1 })).toContainText('Manajemen buku');
  await expect(page.getByRole('link', { name: 'Masuk', exact: true })).toBeVisible();
  await expect(page.getByRole('link', { name: /Buat akun/ })).toBeVisible();
  await evidence.snap('Halaman utama dan navigasi publik');
});

test('TC002 Tamu diarahkan ke login saat membuka dashboard', async ({ page, tc, evidence }) => {
  tc({
    module: 'M02', feature: 'F02', featureName: 'AUTHORIZATION', requirement: 'REQ-AUTH-01',
    role: 'PUBLIC', type: 'Access', priority: 'Critical',
    expected: 'Tamu tidak dapat membuka dashboard dan diarahkan ke halaman login.',
  });

  const response = await page.goto('/dashboard');
  expect(response.status()).toBe(200);
  await expect(page).toHaveURL(/\/login$/);
  await expect(page.getByRole('heading', { name: 'Selamat datang kembali' })).toBeVisible();
  await evidence.snap('Redirect dashboard ke halaman login');
});

test('TC003 Tamu diarahkan ke login saat membuka katalog buku', async ({ page, tc, evidence }) => {
  tc({
    module: 'M03', feature: 'F03', featureName: 'BOOK_CATALOG_ACCESS', requirement: 'REQ-AUTH-02',
    role: 'PUBLIC', type: 'Access', priority: 'Critical',
    expected: 'Tamu tidak dapat membuka katalog buku dan diarahkan ke halaman login.',
  });

  const response = await page.goto('/buku');
  expect(response.status()).toBe(200);
  await expect(page).toHaveURL(/\/login$/);
  await expect(page.getByRole('heading', { name: 'Selamat datang kembali' })).toBeVisible();
  await evidence.snap('Redirect katalog buku ke halaman login');
});

test('TC004 Form login menampilkan field email dan password', async ({ page, tc, evidence }) => {
  tc({
    module: 'M02', feature: 'F04', featureName: 'LOGIN_FORM', requirement: 'REQ-AUTH-03',
    role: 'PUBLIC', type: 'Positive', priority: 'High',
    expected: 'Form login memuat field Alamat email, Password, dan tombol masuk.',
  });

  await page.goto('/login');
  await expect(page.getByLabel('Alamat email')).toBeVisible();
  await expect(page.getByLabel('Password')).toBeVisible();
  await expect(page.getByRole('button', { name: /Masuk ke workspace/ })).toBeVisible();
  await evidence.snap('Form login tanpa memasukkan kredensial');
});

test('TC005 Pengunjung dapat melihat form permintaan reset password', async ({ page, tc, evidence }) => {
  tc({
    module: 'M02', feature: 'F05', featureName: 'PASSWORD_RESET_REQUEST', requirement: 'REQ-AUTH-04',
    role: 'PUBLIC', type: 'Positive', priority: 'Medium',
    expected: 'Halaman reset password menyediakan field email dan tombol permintaan reset.',
  });

  await page.goto('/forgot-password');
  await expect(page.getByRole('heading', { name: 'Reset password' })).toBeVisible();
  await expect(page.locator('form').first().getByLabel('Alamat email')).toBeVisible();
  await expect(page.getByRole('button', { name: /Kirim permintaan reset/ })).toBeVisible();
  await evidence.snap('Form permintaan reset password tanpa mengirim data');
});
