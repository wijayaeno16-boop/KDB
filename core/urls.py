from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views
from django.urls import path, include
from core import views

urlpatterns = [
    # --- TAMBAHAN URL UNTUK SWITCH BAHASA ---
    path('i18n/', include('django.conf.urls.i18n')),
    # ----------------------------------------

    path('', views.index, name='index'),
    path('galeri/', views.galeri, name='galeri'),

    # Rute Jualan
    path('jualan/', views.jualan, name='jualan'),

    # Autentikasi & Akun
    path('register/', views.register_view, name='register'),
    path(
        'login/',
        auth_views.LoginView.as_view(template_name='core/login.html'),
        name='login',
    ),
    path('profil/', views.profil_view, name='profil'),
    path('logout/', views.logout_view, name='logout'),

    # === Reset Password (Custom OTP 6-Digit Flow) ===
    path('password_reset/', views.custom_password_reset_view, name='password_reset'),
    path('password_reset/verify/', views.verify_otp_view, name='verify_otp'),
    path('password_reset/new/', views.set_new_password_view, name='password_reset_confirm'),
    path(
        'password_reset/done/',
        auth_views.PasswordResetDoneView.as_view(
            template_name='core/password_reset_complete.html'
        ),
        name='password_reset_complete',
    ),

    # Panel Penjual / Admin
    path('penjual/dashboard/', views.dashboard_penjual, name='dashboard_penjual'),
    path('penjual/tambah-produk/', views.tambah_produk, name='tambah_produk'),
    path('penjual/edit/<int:pk>/', views.edit_produk, name='edit_produk'),
    path('penjual/hapus/<int:pk>/', views.hapus_produk, name='hapus_produk'),
    path('checkout/<int:pk>/', views.checkout_view, name='checkout'),
    path('riwayat/', views.riwayat_transaksi_view, name='riwayat_transaksi'),
    path('upload-bukti/<int:transaksi_id>/', views.upload_bukti_pembayaran, name='upload_bukti_pembayaran'),
    path('penjual/resi/<int:pk>/', views.update_resi, name='update_resi'),
    path('transaksi/diterima/<int:pk>/', views.konfirmasi_diterima, name='konfirmasi_diterima'),
    path('penjual/transaksi/hapus/<int:pk>/', views.hapus_transaksi, name='hapus_transaksi'),
    path('penjual/galeri/tambah/', views.tambah_galeri_view, name='tambah_galeri'),
    path('penjual/galeri/edit/<int:pk>/', views.edit_galeri_view, name='edit_galeri'),
    path('penjual/galeri/hapus/<int:pk>/', views.hapus_galeri_view, name='hapus_galeri'),
    path('penjual/member/tambah/', views.tambah_member, name='tambah_member'),
    path('penjual/member/edit/<int:pk>/', views.edit_member, name='edit_member'),
    path('penjual/member/hapus/<int:pk>/', views.hapus_member, name='hapus_member'),
    path('penjual/metode/tambah/', views.tambah_metode_pembayaran, name='tambah_metode_pembayaran'),
    path('penjual/metode/edit/<int:pk>/', views.edit_metode_pembayaran, name='edit_metode_pembayaran'),
    path('penjual/metode/hapus/<int:pk>/', views.hapus_metode_pembayaran, name='hapus_metode_pembayaran'),

    path(
        "kelola-metode/edit/<int:pk>/",
        views.edit_metode_pembayaran,
        name="edit_metode_pembayaran",
    ),
    
    # Fitur Chat
    path('chat/kirim/', views.kirim_chat, name='kirim_chat'),
    path('chat/edit/<int:pk>/', views.edit_chat, name='edit_chat'),
    path('chat/hapus/<int:pk>/', views.hapus_chat, name='hapus_chat'),
    path('penjual/tambah-kopdar/', views.tambah_kopdar, name='tambah_kopdar'),
    path('penjual/edit-kopdar/<int:pk>/', views.edit_kopdar, name='edit_kopdar'),
    path('penjual/hapus-kopdar/<int:pk>/', views.hapus_kopdar, name='hapus_kopdar'),
    path('penjual/user/toggle/<int:pk>/', views.toggle_status_user, name='toggle_status_user'),
    path('penjual/user/hapus/<int:pk>/', views.hapus_user, name='hapus_user'),
    path('robots.txt', views.robots_txt, name='robots_txt'),
    path('sitemap.xml', views.sitemap_xml, name='sitemap_xml'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)