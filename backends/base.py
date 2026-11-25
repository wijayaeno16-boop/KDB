from django.db.backends.mysql.base import DatabaseWrapper as MySQLDatabaseWrapper
from django.db.backends.mysql.features import DatabaseFeatures as MySQLDatabaseFeatures

class DatabaseFeatures(MySQLDatabaseFeatures):
    # Menonaktifkan fitur RETURNING yang tidak didukung MariaDB 10.4
    can_return_rows_from_bulk_insert = False
    can_return_columns_from_insert = False
    uses_autoincrement_id = True

class DatabaseWrapper(MySQLDatabaseWrapper):
    features_class = DatabaseFeatures