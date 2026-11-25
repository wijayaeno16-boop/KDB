import os
import django
from django.contrib.auth.hashers import make_password
import MySQLdb

# Setup Django hanya untuk mengambil konfigurasi database & fungsi password hashing
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Ecomer_KDB.settings')
django.setup()

from django.conf import settings

# Ambil data konfigurasi dari settings.py
db_config = settings.DATABASES['default']

username = "Admin_penjual_kdb"
email = "KDB@gmail.com"
password = "password12345"
hashed_password = make_password(password)

try:
    # Koneksi langsung menggunakan driver MySQL (Bukan lewat Django ORM/Backend)
    conn = MySQLdb.connect(
        host=db_config.get('HOST', 'localhost'),
        user=db_config.get('USER', 'root'),
        passwd=db_config.get('PASSWORD', ''),
        db=db_config.get('NAME'),
        port=int(db_config.get('PORT', 3306))
    )
    cursor = conn.cursor()

    # Cek apakah user sudah ada
    cursor.execute("SELECT COUNT(*) FROM auth_user WHERE username = %s", [username])
    count = cursor.fetchone()[0]

    if count == 0:
        # Eksekusi SQL murni tanpa campur tangan Django
        cursor.execute("""
            INSERT INTO auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
            VALUES (%s, 1, %s, '', '', %s, 1, 1, NOW())
        """, (hashed_password, username, email))
        conn.commit()
        print(f"Berhasil! Akun superuser '{username}' berhasil dibuat.")
    else:
        print(f"Akun dengan username '{username}' sudah ada di database.")

    cursor.close()
    conn.close()

except Exception as e:
    print(f"Terjadi error koneksi/eksekusi: {e}")