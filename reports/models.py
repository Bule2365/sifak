from django.db import models
from django.conf import settings
from django.utils import timezone


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Kategori'
        verbose_name_plural = 'Kategori'

    def __str__(self):
        return self.name


class Ticket(models.Model):
    PRIORITY_LOW = 'RENDAH'
    PRIORITY_MEDIUM = 'SEDANG'
    PRIORITY_HIGH = 'TINGGI'

    PRIORITY_CHOICES = [
        (PRIORITY_LOW, 'Rendah'),
        (PRIORITY_MEDIUM, 'Sedang'),
        (PRIORITY_HIGH, 'Tinggi'),
    ]

    STATUS_BARU = 'BARU'
    STATUS_DIVERIFIKASI = 'DIVERIFIKASI'
    STATUS_DIPROSES = 'DIPROSES'
    STATUS_SELESAI = 'SELESAI'
    STATUS_DITOLAK = 'DITOLAK'

    STATUS_CHOICES = [
        (STATUS_BARU, 'Baru'),
        (STATUS_DIVERIFIKASI, 'Diverifikasi'),
        (STATUS_DIPROSES, 'Diproses'),
        (STATUS_SELESAI, 'Selesai'),
        (STATUS_DITOLAK, 'Ditolak'),
    ]

    ticket_number = models.CharField(max_length=20, unique=True, blank=True)
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name='tickets',
    )
    location = models.CharField(max_length=200)
    reporter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reported_tickets',
        limit_choices_to={'role': 'MAHASISWA'},
    )
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_tickets',
        limit_choices_to={'role__in': ['PETUGAS']},
    )
    priority = models.CharField(
        max_length=20,
        choices=PRIORITY_CHOICES,
        default=PRIORITY_MEDIUM,
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_BARU,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Tiket'
        verbose_name_plural = 'Tiket'
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['priority']),
            models.Index(fields=['category']),
            models.Index(fields=['reporter']),
            models.Index(fields=['created_at']),
        ]

    def save(self, *args, **kwargs):
        if not self.ticket_number:
            year = timezone.now().year
            last_ticket = Ticket.objects.filter(
                ticket_number__startswith=f'SIFAK-{year}-'
            ).order_by('-ticket_number').first()
            if last_ticket:
                try:
                    last_num = int(last_ticket.ticket_number.split('-')[-1])
                except (ValueError, IndexError):
                    last_num = 0
            else:
                last_num = 0
            self.ticket_number = f'SIFAK-{year}-{last_num + 1:05d}'
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.ticket_number} - {self.title}'


class TicketHistory(models.Model):
    ticket = models.ForeignKey(
        Ticket,
        on_delete=models.CASCADE,
        related_name='histories',
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='ticket_histories',
    )
    old_status = models.CharField(max_length=20, blank=True)
    new_status = models.CharField(max_length=20)
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Riwayat Tiket'
        verbose_name_plural = 'Riwayat Tiket'
        indexes = [
            models.Index(fields=['ticket']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f'{self.ticket.ticket_number}: {self.old_status} -> {self.new_status}'
