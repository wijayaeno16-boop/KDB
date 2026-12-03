import random
import datetime
from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone

class PasswordResetOTP(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    otp_code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    is_used = models.BooleanField(default=False)

    def is_expired(self):
        # OTP berlaku selama 10 menit
        return timezone.now() > self.created_at + datetime.timedelta(minutes=10)

class Produk(models.Model):
    id = models.BigAutoField(primary_key=True)
    nama_produk = models.CharField(max_length=200)
    harga = models.DecimalField(max_digits=10, decimal_places=2)
    deskripsi = models.TextField(blank=True, null=True)
    stok = models.PositiveIntegerField(default=0)
    gambar = models.ImageField(upload_to='produk_img/', blank=True, null=True)

    def __str__(self):
        return self.nama_produk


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
    media_url = models.URLField(blank=True, null=True)  # URL untuk YouTube
    tanggal_upload = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.judul} ({self.kategori})"


# Disesuaikan agar mencakup field yang dipanggil di MemberKDBForm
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
    pemilik = models.CharField(max_length=100, default='Admin', help_text="Nama pemilik rekening / merchant QRIS")
    is_aktif = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.nama_metode} - {self.pemilik}"