from django.db.backends.mysql.base import DatabaseWrapper

# Bypass pengecekan versi minimum MariaDB/MySQL oleh Django
DatabaseWrapper.check_database_version_supported = lambda self: None

