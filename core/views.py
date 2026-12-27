import random
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect, render
from django.core.mail import send_mail
from django.core.cache import cache
from django.http import HttpResponse
from .forms import MemberKDBForm, ProdukForm, MetodePembayaranForm, KopdarForm
from .models import GaleriItem, MemberKDB, PesanChat, Produk, Transaksi, MetodePembayaran, PasswordResetOTP, Kopdar


def index(request):
  foto_list = GaleriItem.objects.filter(kategori='foto').order_by('-id')
  video_list = GaleriItem.objects.filter(kategori='video').order_by('-id')
  member_list = MemberKDB.objects.all().order_by('-id')
  kopdar_list = Kopdar.objects.all().order_by('-tanggal')

  context = {
      'foto_list': foto_list,
      'video_list': video_list,
      'member_list': member_list,
      'kopdar_list': kopdar_list,
  }
  return render(request, 'core/index.html', context)


def index_view(request):
  foto_list = GaleriItem.objects.filter(kategori='foto').order_by('-id')
  video_list = GaleriItem.objects.filter(kategori='video').order_by('-id')
  context = {
      'foto_list': foto_list,
      'video_list': video_list,
  }
  return render(request, 'index.html', context)


def galeri(request):
  foto_list = GaleriItem.objects.filter(kategori='foto').order_by('-tanggal_upload')
  video_list = GaleriItem.objects.filter(kategori='video').order_by('-tanggal_upload')

  context = {
      'foto_list': foto_list,
      'video_list': video_list,
  }
  return render(request, 'core/galeri.html', context)


@login_required(login_url='/login/')
def jualan(request):
  semua_produk = Produk.objects.all().order_by('-id')
  metode_pembayaran_list = MetodePembayaran.objects.filter(is_aktif=True)
  return render(request, 'core/jualan.html', {
      'semua_produk': semua_produk,
      'metode_pembayaran_list': metode_pembayaran_list,
  })


def halaman_jualan(request):
  semua_produk = Produk.objects.all().order_by('-id')
  return render(request, 'jualan.html', {'semua_produk': semua_produk})


def login_view(request):
  if request.session.get('is_locked_out'):
    messages.error(request, 'Akun Anda dikunci karena salah memasukkan sandi 3 kali. Silakan reset sandi.')
    return redirect('password_reset')

  if request.method == 'POST':
    form = AuthenticationForm(request, data=request.POST)
    fails = request.session.get('login_fails', 0)

    if form.is_valid():
      request.session['login_fails'] = 0
      request.session.pop('is_locked_out', None)
      request.session.modified = True

      user = form.get_user()
      login(request, user)

      if user.is_superuser or user.is_staff:
        messages.success(request, f'Selamat datang kembali, Admin {user.username}!')
        return redirect('dashboard_penjual')
      else:
        messages.success(request, f'Selamat datang, {user.username}!')
        return redirect('profil')
    else:
      fails += 1
      request.session['login_fails'] = fails
      request.session.modified = True

      sisa_kesempatan = 3 - fails
      if fails >= 3:
        request.session['is_locked_out'] = True
        request.session.modified = True
        messages.error(request, 'Anda telah salah memasukkan sandi sebanyak 3 kali. Akun dikunci, silakan reset sandi.')
        return redirect('password_reset')
      else:
        messages.error(request, f'Username atau sandi salah. Sisa kesempatan: {sisa_kesempatan} kali.')
  else:
    form = AuthenticationForm(request)

  return render(request, 'core/login.html', {'form': form})


def register_view(request):
  if request.method == 'POST':
    form = UserCreationForm(request.POST)
    if form.is_valid():
      email = request.POST.get('email', '').strip()
      user = form.save(commit=False)
      if email:
        user.email = email
      user.save()

      messages.success(
          request, f'Akun untuk {user.username} berhasil dibuat! Silakan login.'
      )
      return redirect('login')
  else:
    form = UserCreationForm()

  return render(request, 'core/register.html', {'form': form})


def logout_view(request):
  logout(request)
  return redirect('index')


@login_required(login_url='/login/')
def profil_view(request):
  transaksis = Transaksi.objects.filter(user=request.user).order_by(
      '-tanggal_pesan'
  )

  if request.method == 'POST':
    email_baru = request.POST.get('email')
    if email_baru:
      request.user.email = email_baru
      request.user.save()
      messages.success(request, 'Email berhasil diperbarui!')
    return redirect('profil')

  total_poin_didapat = 0
  if not (request.user.is_superuser or request.user.is_staff):
    for t in transaksis:
      if not getattr(t, 'pakai_poin', False):
        poin_transaksi = int(t.harga / 10000)
        total_poin_didapat += poin_transaksi

  poin_terpakai_session = request.session.get('poin_terpakai_session', 0)
  total_poin = max(0, total_poin_didapat - poin_terpakai_session)
  nilai_rupiah_poin = total_poin * 100

  chats = PesanChat.objects.filter(pengirim=request.user) | PesanChat.objects.filter(
      penerima=request.user
  )
  chats = chats.order_by('waktu_kirim')

  context = {
      'transaksis': transaksis,
      'chats': chats,
      'total_poin': total_poin,
      'nilai_rupiah_poin': nilai_rupiah_poin,
  }
  return render(request, 'core/user.html', context)


@login_required(login_url='/login/')
def checkout_view(request, pk):
  if request.user.is_superuser or request.user.is_staff:
    messages.error(
        request, 'Akun Admin/Penjual tidak dapat melakukan checkout pesanan.'
    )
    return redirect('dashboard_penjual')

  produk = get_object_or_404(Produk, pk=pk)
  metode_pembayaran_list = MetodePembayaran.objects.filter(is_aktif=True)

  user_transaksis = Transaksi.objects.filter(user=request.user)

  total_poin_didapat = sum(int(t.harga / 10000) for t in user_transaksis if not getattr(t, 'pakai_poin', False))
  poin_terpakai_session = request.session.get('poin_terpakai_session', 0)
  total_poin_user = max(0, total_poin_didapat - poin_terpakai_session)

  nilai_maks_potongan = total_poin_user * 100

  if request.method == 'POST':
    nama_lengkap = request.POST.get('nama_lengkap')
    wilayah = request.POST.get('wilayah')
    alamat = request.POST.get('alamat')
    metode_pembayaran = request.POST.get('metode_pembayaran')
    bukti_pembayaran = request.FILES.get('bukti_pembayaran')
    pakai_poin = request.POST.get('pakai_poin')

    harga_final = produk.harga
    potongan_diterapkan = 0
    is_pakai_poin = False

    if pakai_poin and total_poin_user > 0:
      is_pakai_poin = True
      potongan_diterapkan = nilai_maks_potongan
      harga_final = max(0, produk.harga - potongan_diterapkan)

      request.session['poin_terpakai_session'] = (
          poin_terpakai_session + total_poin_user
      )

    Transaksi.objects.create(
        user=request.user,
        produk_nama=produk.nama_produk,
        harga=harga_final,
        nama_lengkap=nama_lengkap,
        wilayah=wilayah,
        alamat=alamat,
        metode_pembayaran=metode_pembayaran,
        bukti_pembayaran=bukti_pembayaran,
        pakai_poin=is_pakai_poin,
    )
    messages.success(
        request, 'Pesanan berhasil dibuat!'
    )
    return redirect('riwayat_transaksi')

  context = {
      'produk': produk,
      'total_poin_user': total_poin_user,
      'nilai_maks_potongan': nilai_maks_potongan,
      'metode_pembayaran_list': metode_pembayaran_list,
  }
  return render(request, 'core/checkout.html', context)


@login_required(login_url='/login/')
def riwayat_transaksi_view(request):
  transaksis = Transaksi.objects.filter(user=request.user).order_by(
      '-tanggal_pesan'
  )
  context = {
      'transaksis': transaksis,
  }
  return render(request, 'core/riwayat_transaksi.html', context)


@login_required(login_url='/login/')
def konfirmasi_diterima(request, pk):
  if request.user.is_superuser or request.user.is_staff:
    transaksi = get_object_or_404(Transaksi, pk=pk)
  else:
    transaksi = get_object_or_404(Transaksi, pk=pk, user=request.user)

  transaksi.status = 'Selesai'
  transaksi.save()
  messages.success(request, 'Pesanan berhasil dikonfirmasi sebagai selesai.')
  return redirect(request.META.get('HTTP_REFERER', 'dashboard_penjual'))


@login_required(login_url='/login/')
def dashboard_penjual(request):
  if not (request.user.is_superuser or request.user.is_staff):
    messages.error(request, 'Anda tidak memiliki akses ke halaman penjual!')
    return redirect('profil')

  semua_chat = PesanChat.objects.all().order_by('waktu_kirim')
  chats_by_user = {}

  for chat in semua_chat:
    user_lawan = chat.pengirim
    if chat.pengirim == request.user and chat.penerima:
      user_lawan = chat.penerima

    if user_lawan and user_lawan != request.user:
      if user_lawan not in chats_by_user:
        chats_by_user[user_lawan] = []
      chats_by_user[user_lawan].append(chat)

  context = {
      'produk_list': Produk.objects.all().order_by('-id'),
      'transaksi_masuk': Transaksi.objects.all().order_by('-tanggal_pesan'),
      'transaksi_list': Transaksi.objects.all().order_by('-tanggal_pesan'),
      'galeri_list': GaleriItem.objects.all().order_by('-id'),
      'member_list': MemberKDB.objects.all().order_by('-id'),
      'metode_list': MetodePembayaran.objects.all().order_by('-id'),
      'kopdar_list': Kopdar.objects.all().order_by('-tanggal'),
      'user_list': User.objects.all().order_by('-date_joined'),
      'chats_by_user': chats_by_user,
  }
  return render(request, 'penjual/dashboard.html', context)


@login_required(login_url='login')
def kirim_chat(request):
  if request.method == 'POST':
    isi = request.POST.get('isi_pesan')
    penerima_id = request.POST.get('penerima_id')

    penerima = None
    if penerima_id:
      penerima = User.objects.filter(id=penerima_id).first()
    elif not (request.user.is_superuser or request.user.is_staff):
      penerima = User.objects.filter(is_superuser=True).first()

    if isi:
      PesanChat.objects.create(
          pengirim=request.user, penerima=penerima, isi_pesan=isi
      )
      messages.success(request, 'Pesan berhasil dikirim.')

  referer = request.META.get('HTTP_REFERER', 'index')
  if '#' not in referer:
    referer += '#chat-box'

  return redirect(referer)


@login_required(login_url='/login/')
def tambah_produk(request):
  if not (request.user.is_superuser or request.user.is_staff):
    return redirect('profil')

  if request.method == 'POST':
    form_produk = ProdukForm(request.POST, request.FILES)
    if form_produk.is_valid():
      form_produk.save()
      messages.success(request, 'Produk berhasil ditambahkan!')
      return redirect('dashboard_penjual')
  else:
    form_produk = ProdukForm()

  context = {
      'form_produk': form_produk,
  }
  return render(request, 'penjual/tambah_produk.html', context)


@login_required(login_url='/login/')
def edit_produk(request, pk):
  if not (request.user.is_superuser or request.user.is_staff):
    return redirect('profil')

  produk = get_object_or_404(Produk, pk=pk)

  if request.method == 'POST':
    form = ProdukForm(request.POST, request.FILES, instance=produk)
    if form.is_valid():
      form.save()
      return redirect('dashboard_penjual')
  else:
    form = ProdukForm(instance=produk)
  return render(request, 'penjual/edit_produk.html', {'form': form})


@login_required(login_url='/login/')
def hapus_produk(request, pk):
  if not (request.user.is_superuser or request.user.is_staff):
    return redirect('profil')

  produk = get_object_or_404(Produk, pk=pk)
  produk.delete()
  return redirect('dashboard_penjual')


@login_required(login_url='/login/')
def update_resi(request, pk):
  if not (request.user.is_superuser or request.user.is_staff):
    return redirect('profil')

  transaksi = get_object_or_404(Transaksi, pk=pk)
  if request.method == 'POST':
    transaksi.kurir = request.POST.get('kurir')
    transaksi.no_resi = request.POST.get('no_resi')
    transaksi.save()
    messages.success(request, 'Nomor resi berhasil diperbarui.')
  return redirect('dashboard_penjual')


@login_required(login_url='/login/')
def hapus_transaksi(request, pk):
  if not (request.user.is_superuser or request.user.is_staff):
    return redirect('profil')

  transaksi = get_object_or_404(Transaksi, pk=pk)
  transaksi.delete()
  messages.success(request, 'Transaksi berhasil dihapus.')
  return redirect('dashboard_penjual')


@login_required(login_url='/login/')
def tambah_galeri_view(request):
  if not (request.user.is_superuser or request.user.is_staff):
    return redirect('profil')

  if request.method == 'POST':
    judul = request.POST.get('judul')
    kategori = request.POST.get('kategori')
    deskripsi = request.POST.get('deskripsi')
    media_file = request.FILES.get('gambar_atau_media')
    media_url = request.POST.get('media_url')

    GaleriItem.objects.create(
        judul=judul,
        kategori=kategori,
        deskripsi=deskripsi,
        gambar_atau_media=media_file,
        media_url=media_url
    )
    messages.success(request, 'Galeri berhasil ditambahkan.')
    return redirect('dashboard_penjual')

  return render(request, 'penjual/tambah_galeri.html')


@login_required(login_url='/login/')
def edit_galeri_view(request, pk):
  if not (request.user.is_superuser or request.user.is_staff):
    return redirect('profil')

  item = get_object_or_404(GaleriItem, pk=pk)
  if request.method == 'POST':
    item.judul = request.POST.get('judul')
    item.kategori = request.POST.get('kategori')
    item.deskripsi = request.POST.get('deskripsi')
    if request.FILES.get('gambar_atau_media'):
      item.gambar_atau_media = request.FILES.get('gambar_atau_media')

    media_url = request.POST.get('media_url')
    if media_url:
      item.media_url = media_url.strip() if media_url else ''

    item.save()
    messages.success(request, 'Konten galeri berhasil diperbarui.')
    return redirect('dashboard_penjual')

  return render(request, 'penjual/edit_galeri.html', {'item': item})


@login_required(login_url='/login/')
def hapus_galeri_view(request, pk):
  if not (request.user.is_superuser or request.user.is_staff):
    return redirect('profil')

  item = get_object_or_404(GaleriItem, pk=pk)
  item.delete()
  messages.success(request, 'Galeri berhasil dihapus.')
  return redirect('dashboard_penjual')


@login_required(login_url='/login/')
def tambah_metode_pembayaran(request):
  if not (request.user.is_superuser or request.user.is_staff):
    return redirect('profil')

  if request.method == 'POST':
    form = MetodePembayaranForm(request.POST, request.FILES)
    if form.is_valid():
      form.save()
      messages.success(request, 'Metode pembayaran berhasil ditambahkan.')
      return redirect('dashboard_penjual')
  else:
    form = MetodePembayaranForm()
  return render(request, 'penjual/tambah_metode.html', {'form': form})


@login_required(login_url='/login/')
def edit_metode_pembayaran(request, pk):
  if not (request.user.is_superuser or request.user.is_staff):
    return redirect('profil')

  metode = get_object_or_404(MetodePembayaran, pk=pk)
  if request.method == 'POST':
    form = MetodePembayaranForm(request.POST, request.FILES, instance=metode)
    if form.is_valid():
      form.save()
      messages.success(request, 'Metode pembayaran berhasil diperbarui.')
      return redirect('dashboard_penjual')
  else:
    form = MetodePembayaranForm(instance=metode)
  return render(request, 'penjual/edit_metode.html', {'form': form, 'metode': metode})


@login_required(login_url='/login/')
def hapus_metode_pembayaran(request, pk):
  if not (request.user.is_superuser or request.user.is_staff):
    return redirect('profil')

  metode = get_object_or_404(MetodePembayaran, pk=pk)
  metode.delete()
  messages.success(request, 'Metode pembayaran berhasil dihapus.')
  return redirect('dashboard_penjual')


@login_required(login_url='/login/')
def tambah_kopdar(request):
  if not (request.user.is_superuser or request.user.is_staff):
    return redirect('profil')

  if request.method == 'POST':
    form = KopdarForm(request.POST, request.FILES)
    if form.is_valid():
      form.save()
      messages.success(request, 'Info Kopdar berhasil ditambahkan!')
      return redirect('dashboard_penjual')
  else:
    form = KopdarForm()
  return render(request, 'penjual/tambah_kopdar.html', {'form': form})


@login_required(login_url='/login/')
def edit_kopdar(request, pk):
  if not (request.user.is_superuser or request.user.is_staff):
    return redirect('profil')

  kopdar = get_object_or_404(Kopdar, pk=pk)
  if request.method == 'POST':
    form = KopdarForm(request.POST, request.FILES, instance=kopdar)
    if form.is_valid():
      form.save()
      messages.success(request, 'Info Kopdar berhasil diperbarui!')
      return redirect('dashboard_penjual')
  else:
    form = KopdarForm(instance=kopdar)
  return render(request, 'penjual/edit_kopdar.html', {'form': form, 'kopdar': kopdar})


@login_required(login_url='/login/')
def hapus_kopdar(request, pk):
  if not (request.user.is_superuser or request.user.is_staff):
    return redirect('profil')

  kopdar = get_object_or_404(Kopdar, pk=pk)
  kopdar.delete()
  messages.success(request, 'Info Kopdar berhasil dihapus!')
  return redirect('dashboard_penjual')


@login_required(login_url='/login/')
def toggle_status_user(request, pk):
  if not (request.user.is_superuser or request.user.is_staff):
    messages.error(request, 'Hanya Admin yang dapat mengubah status akun.')
    return redirect('profil')

  target_user = get_object_or_404(User, pk=pk)

  if target_user.is_superuser or target_user.is_staff:
    messages.error(request, 'Akun Admin tidak dapat dinonaktifkan.')
    return redirect('dashboard_penjual')

  target_user.is_active = not target_user.is_active
  target_user.save()

  if target_user.is_active:
    messages.success(request, f'Akun {target_user.username} berhasil diaktifkan kembali.')
  else:
    messages.success(request, f'Akun {target_user.username} berhasil dinonaktifkan.')
  return redirect('dashboard_penjual')


@login_required(login_url='/login/')
def hapus_user(request, pk):
  if not (request.user.is_superuser or request.user.is_staff):
    messages.error(request, 'Hanya Admin yang dapat menghapus akun.')
    return redirect('profil')

  target_user = get_object_or_404(User, pk=pk)

  if target_user.is_superuser or target_user.is_staff:
    messages.error(request, 'Akun Admin tidak dapat dihapus.')
    return redirect('dashboard_penjual')

  username = target_user.username
  target_user.delete()
  messages.success(request, f'Akun member {username} berhasil dihapus.')
  return redirect('dashboard_penjual')


@login_required
def tambah_member(request):
  if request.method == 'POST':
    form = MemberKDBForm(request.POST, request.FILES)
    if form.is_valid():
      member = form.save(commit=False)
      member.user = request.user
      member.save()
      messages.success(request, 'Member berhasil ditambahkan.')
      return redirect('dashboard_penjual')
  else:
    form = MemberKDBForm()

  return render(request, 'core/tambah_member.html', {'form': form})


@login_required(login_url='/login/')
def edit_member(request, pk):
  if not request.user.is_staff:
    return redirect('index')

  member = get_object_or_404(MemberKDB, pk=pk)
  if request.method == 'POST':
    member.nama = request.POST.get('nama')
    member.peran = request.POST.get('peran')
    member.bio = request.POST.get('bio')
    if request.FILES.get('foto'):
      member.foto = request.FILES.get('foto')
    member.save()
    messages.success(request, 'Data member berhasil diperbarui.')
    return redirect('dashboard_penjual')

  return render(request, 'core/edit_member.html', {'member': member})


@login_required(login_url='/login/')
def hapus_member(request, pk):
  if not request.user.is_staff:
    return redirect('index')

  member = get_object_or_404(MemberKDB, pk=pk)
  member.delete()
  messages.success(request, 'Member berhasil dihapus.')
  return redirect('dashboard_penjual')


@login_required(login_url='login')
def edit_chat(request, pk):
  chat = get_object_or_404(PesanChat, pk=pk, pengirim=request.user)
  if request.method == 'POST':
    isi_baru = request.POST.get('isi_pesan')
    if isi_baru:
      chat.isi_pesan = isi_baru
      chat.save()
      messages.success(request, 'Pesan berhasil diperbarui.')
  return redirect(request.META.get('HTTP_REFERER', 'index'))


@login_required(login_url='login')
def hapus_chat(request, pk):
  chat = get_object_or_404(PesanChat, pk=pk)
  if (
      chat.pengirim == request.user
      or request.user.is_superuser
      or request.user.is_staff
  ):
    chat.delete()
    messages.success(request, 'Pesan berhasil dihapus.')
  else:
    messages.error(request, 'Anda tidak memiliki izin menghapus pesan ini.')
  return redirect(request.META.get('HTTP_REFERER', 'index'))


@user_passes_test(lambda u: u.is_superuser or u.is_staff)
def daftar_chat_admin(request):
  chats = PesanChat.objects.all().order_by('-id')
  context = {
      'chats': chats,
  }
  return render(request, 'core/daftar_chat_admin.html', context)


# 1. View untuk meminta pengiriman OTP ke email
def custom_password_reset_view(request):
  if request.method == 'POST':
    email = request.POST.get('email')
    try:
      user = User.objects.get(email=email)
      otp = f"{random.randint(0, 999999):06d}"

      PasswordResetOTP.objects.create(user=user, otp_code=otp)

      send_mail(
          subject='Kode OTP Reset Sandi KDB',
          message=f'Halo {user.username},\n\nKode OTP 6 digit untuk reset sandi Anda adalah: {otp}\n\nKode ini berlaku selama 10 menit.',
          from_email=settings.DEFAULT_FROM_EMAIL,
          recipient_list=[email],
          fail_silently=False,
      )

      request.session['reset_email'] = email
      messages.success(request, 'Kode OTP telah dikirim ke email Anda.')
      return redirect('verify_otp')

    except User.DoesNotExist:
      messages.error(request, 'Email tidak terdaftar di sistem kami.')

  return render(request, 'core/password_reset.html')


# 2. View untuk memverifikasi kode OTP yang diinput user
def verify_otp_view(request):
  email = request.session.get('reset_email')
  if not email:
    return redirect('password_reset')

  if request.method == 'POST':
    input_otp = request.POST.get('otp_code')
    user = User.objects.get(email=email)

    valid_otp = PasswordResetOTP.objects.filter(user=user, otp_code=input_otp, is_used=False).order_by('-created_at').first()

    if valid_otp and not valid_otp.is_expired():
      valid_otp.is_used = True
      valid_otp.save()
      request.session['verified_user_id'] = user.id
      return redirect('password_reset_confirm')
    else:
      messages.error(request, 'Kode OTP salah atau sudah kedaluwarsa.')

  return render(request, 'core/verify_otp.html')


# 3. View untuk memasukkan sandi baru
def set_new_password_view(request):
  user_id = request.session.get('verified_user_id')
  if not user_id:
    return redirect('password_reset')

  user = User.objects.get(id=user_id)

  if request.method == 'POST':
    password = request.POST.get('password') or request.POST.get('new_password1')
    confirm_password = request.POST.get('confirm_password') or request.POST.get('new_password2')

    if password and confirm_password and password == confirm_password and len(password) >= 8:
      user.set_password(password)
      user.save()

      if 'reset_email' in request.session:
        del request.session['reset_email']
      if 'verified_user_id' in request.session:
        del request.session['verified_user_id']

      messages.success(request, 'Kata sandi berhasil diubah!')
      return redirect('password_reset_complete')
    else:
      messages.error(request, 'Password tidak cocok, kosong, atau kurang dari 8 karakter.')

  return render(request, 'core/password_reset_confirm.html')


@login_required
def upload_bukti_pembayaran(request, transaksi_id):
  transaksi = get_object_or_404(Transaksi, id=transaksi_id, user=request.user)
  if request.method == 'POST' and request.FILES.get('bukti_pembayaran'):
    transaksi.bukti_pembayaran = request.FILES['bukti_pembayaran']
    transaksi.save()
    messages.success(request, 'Bukti pembayaran berhasil diunggah!')
  else:
    messages.error(request, 'Gagal mengunggah bukti pembayaran. Pilih file gambar terlebih dahulu.')
  return redirect('riwayat_transaksi')

  def robots_txt(request):
    content = (
        "User-agent: *\n"
        "Allow: /\n"
        "Sitemap: https://komunitasdiecastbogor.com/sitemap.xml\n"
    )
    return HttpResponse(content, content_type="text/plain")

def sitemap_xml(request):
    content = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
    <url>
        <loc>https://komunitasdiecastbogor.com/</loc>
        <priority>1.0</priority>
    </url>
    <url>
        <loc>https://komunitasdiecastbogor.com/jualan/</loc>
        <priority>0.9</priority>
    </url>
    <url>
        <loc>https://komunitasdiecastbogor.com/galeri/</loc>
        <priority>0.8</priority>
    </url>
</urlset>"""
    return HttpResponse(content, content_type="application/xml")