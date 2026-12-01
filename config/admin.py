from django.contrib.admin import AdminSite


class DIRISuperuserAdminSite(AdminSite):
    site_header = "DIRI+ | Panel Pengelola Darurat"
    site_title = "DIRI+ Admin"
    index_title = "Pengelolaan Website DIRI+"

    def has_permission(self, request):
        user = request.user
        return bool(user.is_active and user.is_staff and user.is_superuser)
