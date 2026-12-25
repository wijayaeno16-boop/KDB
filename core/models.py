import random
import datetime
import re
from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone


def ubah_ke_direct_link(url: str) -> str:
    if not url:
        return ""
    url = url.strip()

    match_file = re.search(r'drive\.google\.com/file/d/([a-zA-Z0-9_-]+)', url)
    if match_file:
        file_id = match_file.group(1)
        return f"https://lh3.googleusercontent.com/d/{file_id}"

    match_id = re.search(r'drive\.google\.com/.*[?&]id=([a-zA-Z0-9_-]+)', url)
    if match_id:
        file_id = match_id.group(1)
        return f"https://lh3.googleusercontent.com/d/{file_id}"

    return url


class PasswordResetOTP(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    otp_code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    is_used = models.BooleanField(default=False)

    def is_expired(self):
        return timezone.now() > self.created_at + datetime.timedelta(minutes=10)


class Produk(models.Model):
    KATEGORI_PRODUK_CHOICES = [
        ('diecast', 'Miniscale / Diecast'),
        ('figur', 'Figur'),
        ('aksesoris', 'Aksesoris'),
    ]

    id = models.BigAutoField(primary_key=True)
    nama_produk = models.CharField(max_length=200)
    kategori = models.CharField(
        max_length=20,
        choices=KATEGORI_PRODUK_CHOICES,
        default='diecast',
        help_text="Pilih jenis produk: Miniscale / Diecast, Figur, atau Aksesoris"
    )
    harga = models.DecimalField(max_digits=10, decimal_places=2)
    deskripsi = models.TextField(blank=True, null=True)
    stok = models.PositiveIntegerField(default=0)
    gambar = models.ImageField(upload_to='produk_img/', blank=True, null=True)
    gambar_url = models.URLField(
        max_length=500,
        blank=True,
        null=True,
        help_text="Opsional: masukkan link langsung gambar atau link Google Drive (pastikan aksesnya 'Anyone with the link')"
    )

    def __str__(self):
        return f"{self.nama_produk} ({self.get_kategori_display()})"

    def get_gambar_src(self):
        if self.gambar_url and self.gambar_url.strip():
            return ubah_ke_direct_link(self.gambar_url)
        if self.gambar:
            return self.gambar.url
        return ""


class Transaksi(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    produk_nama = models.CharField(max_length=200)
    harga = models.DecimalField(max_digits=10, decimal_places=2)
    nama_lengkap = models.CharField(max_length=150)
    wilayah = models.CharField(max_length=100)
    alamat = models.TextField()
    metode_pembayaran = models.CharField(max_length=50)
    bukti_pembayaran = models.ImageField(upload_to='bukti_transfer/')

    kurir = models.CharField(max_length=50, blank=True, null=True)
    no_resi = models.CharField(max_length=100, blank=True, null=True)
    pakai_poin = models.BooleanField(default=False)

    STATUS_PILIHAN = [
        ('Sedang Dikirim', 'Sedang Dikirim'),
        ('Selesai', 'Selesai (Diterima)'),
    ]
    status = models.CharField(
        max_length=30, choices=STATUS_PILIHAN, default='Sedang Dikirim'
    )

    tanggal_pesan = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.user.username} - {self.produk_nama}'


class GaleriItem(models.Model):
    id = models.BigAutoField(primary_key=True)
    KATEGORI_CHOICES = (
        ('foto', 'Galeri Foto'),
        ('video', 'Galeri Video'),
    )

    judul = models.CharField(max_length=200)
    deskripsi = models.TextField(blank=True, null=True)
    kategori = models.CharField(max_length=10, choices=KATEGORI_CHOICES, default='foto')
    gambar_atau_media = models.ImageField(upload_to='galeri/', blank=True, null=True)
    media_url = models.URLField(blank=True, null=True)
    tanggal_upload = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.judul} ({self.kategori})"

    def get_media_src(self):
        if self.media_url and self.media_url.strip():
            return ubah_ke_direct_link(self.media_url)
        if self.gambar_atau_media:
            return self.gambar_atau_media.url
        return ""


class MemberKDB(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    nama = models.CharField(max_length=150, blank=True, null=True)
    bio = models.TextField(blank=True, null=True)
    peran = models.CharField(max_length=100, blank=True, null=True)
    foto = models.ImageField(upload_to='member_foto/', blank=True, null=True)
    no_telepon = models.CharField(max_length=20, blank=True, null=True)
    alamat = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.user.username


class PesanChat(models.Model):
    id = models.BigAutoField(primary_key=True)
    pengirim = models.ForeignKey(User, on_delete=models.CASCADE, related_name='pesan_dikirim')
    penerima = models.ForeignKey(User, on_delete=models.CASCADE, related_name='pesan_diterima', null=True, blank=True)
    isi_pesan = models.TextField()
    waktu_kirim = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.pengirim.username}: {self.isi_pesan[:30]}"


class MetodePembayaran(models.Model):
    TIPE_CHOICES = [
        ('BANK', 'Transfer Bank / E-Wallet'),
        ('QRIS', 'QRIS'),
    ]

    nama_metode = models.CharField(max_length=100, help_text="Contoh: BCA, Mandiri, DANA, atau QRIS")
    tipe = models.CharField(max_length=10, choices=TIPE_CHOICES, default='BANK')
    nomor_tujuan = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        help_text="Isi nomor rekening / nomor HP (kosongkan jika menggunakan QRIS)"
    )
    gambar_qris = models.ImageField(
        upload_to='qris/',
        blank=True,
        null=True,
        help_text="Upload gambar barcode QRIS (jika metode adalah QRIS)"
    )
    gambar_qris_url = models.CharField(
        max_length=500,
        blank=True,
        null=True,
        help_text="Opsional: masukkan link langsung gambar QRIS, path /static/..., atau link Google Drive"
    )
    pemilik = models.CharField(max_length=100, default='Admin', help_text="Nama pemilik rekening / merchant QRIS")
    is_aktif = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.nama_metode} - {self.pemilik}"

    def get_qris_src(self):
        if self.gambar_qris_url and self.gambar_qris_url.strip():
            return ubah_ke_direct_link(self.gambar_qris_url)
        if self.gambar_qris:
            return self.gambar_qris.url
        return ""

class Kopdar(models.Model):
    judul = models.CharField(max_length=200)
    tanggal = models.DateField()
    waktu = models.CharField(max_length=100, blank=True, null=True, help_text="Contoh: 15.00 WIB - Selesai")
    lokasi = models.CharField(max_length=200)
    deskripsi = models.TextField(blank=True, null=True)
    gambar = models.ImageField(upload_to='kopdar/', blank=True, null=True)
    gambar_url = models.URLField(blank=True, null=True, help_text="Opsional: isi jika menggunakan link gambar")
    created_at = models.DateTimeField(auto_now_add=True)
    lokasi = models.CharField(max_length=200)
    link_maps = models.URLField(blank=True, null=True, help_text="Opsional: tempel link Google Maps di sini")

    class Meta:
        ordering = ['-tanggal']

    def __str__(self):
        return self.judul

    def get_image_url(self):
        if self.gambar_url:
            return self.gambar_url
        if self.gambar:
            return self.gambar.url
        return None

    class Transaksi(models.Model):
    # ... field kamu yang sudah ada (user, produk_nama, harga, status, kurir, no_resi, dll) ...
    bukti_pembayaran = models.ImageField(upload_to='bukti_bayar/', blank=True, null=True)