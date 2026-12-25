from django import forms
from .models import Produk, Transaksi, MemberKDB, MetodePembayaran, Kopdar


class ProdukForm(forms.ModelForm):
    class Meta:
        model = Produk
        fields = ['nama_produk', 'kategori', 'harga', 'stok', 'deskripsi', 'gambar', 'gambar_url']


class TransaksiForm(forms.ModelForm):
    class Meta:
        model = Transaksi
        fields = [
            'produk_nama', 'harga', 'nama_lengkap',
            'wilayah', 'alamat', 'metode_pembayaran', 'bukti_pembayaran'
        ]


class MemberKDBForm(forms.ModelForm):
    class Meta:
        model = MemberKDB
        fields = ['nama', 'peran', 'foto', 'bio']
        widgets = {
            'nama': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nama Anggota'}),
            'peran': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Contoh: Kolektor Senior / Builder'}),
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Bio singkat...'}),
        }


class MetodePembayaranForm(forms.ModelForm):
    class Meta:
        model = MetodePembayaran
        fields = [
            'nama_metode',
            'tipe',
            'nomor_tujuan',
            'gambar_qris',
            'gambar_qris_url',
            'pemilik',
            'is_aktif',
        ]

class KopdarForm(forms.ModelForm):
    class Meta:
        model = Kopdar
        fields = ['judul', 'tanggal', 'waktu', 'lokasi', 'link_maps', 'deskripsi', 'gambar', 'gambar_url']
        widgets = {
            'tanggal': forms.DateInput(attrs={'type': 'date'}),
        }