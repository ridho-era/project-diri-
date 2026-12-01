from django.contrib.admin.apps import AdminConfig


class DIRIAdminConfig(AdminConfig):
    """Gunakan Django Admin hanya untuk superuser sebagai jalur darurat."""

    default_site = "config.admin.DIRISuperuserAdminSite"
