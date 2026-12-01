from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.accounts.models import User
from apps.core.models import AuditLog, SiteSetting
from apps.reflection.models import JournalEntry


class Command(BaseCommand):
    help = "Hapus jurnal melewati masa retensi dan akun siswa nonaktif lebih dari 12 bulan."

    def handle(self, *args, **options):
        setting = SiteSetting.get_solo()
        journal_cutoff = timezone.now() - timedelta(days=setting.journal_retention_days)
        inactive_cutoff = timezone.now() - timedelta(days=365)
        with transaction.atomic():
            expired_journals = JournalEntry.objects.filter(updated_at__lt=journal_cutoff)
            journal_count = expired_journals.count()
            expired_journals.delete()

            expired_students = User.objects.filter(
                role=User.ROLE_STUDENT,
                is_active=False,
                deactivated_at__isnull=False,
                deactivated_at__lt=inactive_cutoff,
            )
            student_ids = list(expired_students.values_list("pk", flat=True))
            for user_id in student_ids:
                AuditLog.objects.create(
                    actor=None,
                    action=AuditLog.ACTION_DELETE,
                    model="accounts.User",
                    object_id=str(user_id),
                )
            student_count = expired_students.count()
            expired_students.delete()

        self.stdout.write(self.style.SUCCESS(
            f"Pembersihan selesai: {journal_count} jurnal dan {student_count} akun siswa nonaktif dihapus."
        ))
