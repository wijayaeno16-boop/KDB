from django.contrib import admin
from .models import Produk, Transaksi, GaleriItem, MemberKDB

# Daftarkan model-model Anda ke Django Admin di sini
admin.site.register(Produk)
admin.site.register(Transaksi)
admin.site.register(GaleriItem)
admin.site.register(MemberKDB)