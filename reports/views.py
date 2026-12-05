from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Count, Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.generic import ListView

from .forms import TicketForm, TicketStatusForm, CategoryForm
from .models import Category, Ticket, TicketHistory


def is_petugas_or_admin(user):
    return user.is_authenticated and (user.is_petugas() or user.is_admin_user())


def is_petugas(user):
    return user.is_authenticated and user.is_petugas()


# --- Mahasiswa views ---

@login_required
def dashboard(request):
    user = request.user
    if user.is_mahasiswa():
        tickets = Ticket.objects.filter(reporter=user)
    elif is_petugas_or_admin(user):
        tickets = Ticket.objects.all()
    else:
        tickets = Ticket.objects.none()

    stats = {
        'total': tickets.count(),
        'baru': tickets.filter(status=Ticket.STATUS_BARU).count(),
        'diverifikasi': tickets.filter(status=Ticket.STATUS_DIVERIFIKASI).count(),
        'diproses': tickets.filter(status=Ticket.STATUS_DIPROSES).count(),
        'selesai': tickets.filter(status=Ticket.STATUS_SELESAI).count(),
        'ditolak': tickets.filter(status=Ticket.STATUS_DITOLAK).count(),
        'tinggi': tickets.filter(priority=Ticket.PRIORITY_HIGH).count(),
    }

    # Notification stats for petugas/admin
    stats['pending'] = tickets.filter(
        status__in=[Ticket.STATUS_BARU, Ticket.STATUS_DIVERIFIKASI, Ticket.STATUS_DIPROSES]
    ).count()
    stats['done'] = tickets.filter(
        status__in=[Ticket.STATUS_SELESAI, Ticket.STATUS_DITOLAK]
    ).count()

    category_dist = list(
        tickets.values('category__name')
        .annotate(count=Count('id'))
        .order_by('-count')
    )
    status_dist = list(
        tickets.values('status')
        .annotate(count=Count('id'))
        .order_by('-count')
    )

    context = {
        'stats': stats,
        'category_dist': category_dist,
        'status_dist': status_dist,
        'recent_tickets': tickets[:5],
    }
    return render(request, 'dashboard/dashboard.html', context)


@login_required
def my_tickets(request):
    if not request.user.is_mahasiswa():
        raise PermissionDenied

    tickets = Ticket.objects.filter(reporter=request.user)

    # Search
    q = request.GET.get('q', '')
    if q:
        tickets = tickets.filter(Q(ticket_number__icontains=q) | Q(title__icontains=q))

    # Filter
    status_filter = request.GET.get('status', '')
    if status_filter:
        tickets = tickets.filter(status=status_filter)

    category_filter = request.GET.get('category', '')
    if category_filter:
        tickets = tickets.filter(category_id=category_filter)

    priority_filter = request.GET.get('priority', '')
    if priority_filter:
        tickets = tickets.filter(priority=priority_filter)

    # Pagination
    from django.core.paginator import Paginator
    paginator = Paginator(tickets, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    categories = Category.objects.filter(is_active=True)

    context = {
        'page_obj': page_obj,
        'categories': categories,
        'q': q,
        'status_filter': status_filter,
        'category_filter': category_filter,
        'priority_filter': priority_filter,
        'status_choices': Ticket.STATUS_CHOICES,
        'priority_choices': Ticket.PRIORITY_CHOICES,
    }
    return render(request, 'reports/my_tickets.html', context)


@login_required
def create_ticket(request):
    if not request.user.is_mahasiswa():
        raise PermissionDenied

    if request.method == 'POST':
        form = TicketForm(request.POST)
        if form.is_valid():
            ticket = form.save(commit=False)
            ticket.reporter = request.user
            ticket.save()
            TicketHistory.objects.create(
                ticket=ticket,
                updated_by=request.user,
                old_status='',
                new_status=ticket.status,
                note='Tiket dibuat oleh pelapor.',
            )
            return redirect('reports:ticket_detail', pk=ticket.pk)
    else:
        form = TicketForm()

    return render(request, 'reports/create_ticket.html', {'form': form})


@login_required
def edit_ticket(request, pk):
    if not request.user.is_mahasiswa():
        raise PermissionDenied

    ticket = get_object_or_404(Ticket, pk=pk, reporter=request.user)

    if ticket.status != Ticket.STATUS_BARU:
        from django.contrib import messages
        messages.error(request, 'Tiket hanya dapat diedit saat status masih BARU.')
        return redirect('reports:ticket_detail', pk=ticket.pk)

    if request.method == 'POST':
        form = TicketForm(request.POST, instance=ticket)
        if form.is_valid():
            form.save()
            from django.contrib import messages
            messages.success(request, 'Tiket berhasil diperbarui.')
            return redirect('reports:ticket_detail', pk=ticket.pk)
    else:
        form = TicketForm(instance=ticket)

    return render(request, 'reports/edit_ticket.html', {'form': form, 'ticket': ticket})


@login_required
def delete_ticket(request, pk):
    if not request.user.is_mahasiswa():
        raise PermissionDenied

    ticket = get_object_or_404(Ticket, pk=pk, reporter=request.user)

    if ticket.status != Ticket.STATUS_BARU:
        from django.contrib import messages
        messages.error(request, 'Tiket hanya dapat dihapus saat status masih BARU.')
        return redirect('reports:ticket_detail', pk=ticket.pk)

    if request.method == 'POST':
        ticket.delete()
        from django.contrib import messages
        messages.success(request, 'Tiket berhasil dihapus.')
        return redirect('reports:my_tickets')

    return render(request, 'reports/delete_ticket.html', {'ticket': ticket})


@login_required
def ticket_detail(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)

    if request.user.is_mahasiswa() and ticket.reporter != request.user:
        raise PermissionDenied

    if is_petugas_or_admin(request.user):
        pass
    elif not request.user.is_mahasiswa():
        raise PermissionDenied

    histories = ticket.histories.all()

    context = {
        'ticket': ticket,
        'histories': histories,
    }
    return render(request, 'reports/ticket_detail.html', context)


@login_required
def export_csv(request):
    if request.user.is_mahasiswa():
        tickets = Ticket.objects.filter(reporter=request.user)
    elif is_petugas_or_admin(request.user):
        tickets = Ticket.objects.all()
    else:
        raise PermissionDenied

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="laporan_sifak.csv"'

    import csv
    writer = csv.writer(response)
    writer.writerow([
        'Nomor Tiket', 'Judul', 'Kategori', 'Lokasi', 'Pelapor',
        'Ditugaskan Kepada', 'Prioritas', 'Status', 'Dibuat Pada', 'Diperbarui Pada',
    ])
    for t in tickets:
        writer.writerow([
            t.ticket_number,
            t.title,
            t.category.name,
            t.location,
            t.reporter.username,
            t.assigned_to.username if t.assigned_to else '',
            t.get_priority_display(),
            t.get_status_display(),
            t.created_at.strftime('%Y-%m-%d %H:%M'),
            t.updated_at.strftime('%Y-%m-%d %H:%M'),
        ])

    return response


# --- Petugas / Admin views ---

class PetugasRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return is_petugas_or_admin(self.request.user)

    def handle_no_permission(self):
        raise PermissionDenied


class AllTicketsList(LoginRequiredMixin, PetugasRequiredMixin, ListView):
    model = Ticket
    template_name = 'reports/all_tickets.html'
    context_object_name = 'tickets'
    paginate_by = 10

    def get_queryset(self):
        queryset = Ticket.objects.all().select_related('category', 'reporter', 'assigned_to')

        q = self.request.GET.get('q', '')
        if q:
            queryset = queryset.filter(Q(ticket_number__icontains=q) | Q(title__icontains=q))

        status_filter = self.request.GET.get('status', '')
        if status_filter:
            queryset = queryset.filter(status=status_filter)

        category_filter = self.request.GET.get('category', '')
        if category_filter:
            queryset = queryset.filter(category_id=category_filter)

        priority_filter = self.request.GET.get('priority', '')
        if priority_filter:
            queryset = queryset.filter(priority=priority_filter)

        date_from = self.request.GET.get('date_from', '')
        if date_from:
            queryset = queryset.filter(created_at__date__gte=date_from)

        date_to = self.request.GET.get('date_to', '')
        if date_to:
            queryset = queryset.filter(created_at__date__lte=date_to)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.filter(is_active=True)
        context['q'] = self.request.GET.get('q', '')
        context['status_filter'] = self.request.GET.get('status', '')
        context['category_filter'] = self.request.GET.get('category', '')
        context['priority_filter'] = self.request.GET.get('priority', '')
        context['date_from'] = self.request.GET.get('date_from', '')
        context['date_to'] = self.request.GET.get('date_to', '')
        context['status_choices'] = Ticket.STATUS_CHOICES
        context['priority_choices'] = Ticket.PRIORITY_CHOICES
        return context


@login_required
def ticket_update_status(request, pk):
    if not is_petugas_or_admin(request.user):
        raise PermissionDenied

    ticket = get_object_or_404(Ticket, pk=pk)

    if request.method == 'POST':
        # Capture old status BEFORE form validation modifies the instance
        old_status = ticket.status
        form = TicketStatusForm(request.POST, instance=ticket, user=request.user)
        if form.is_valid():
            # Validate status transition
            new_status = form.cleaned_data['status']
            note = form.cleaned_data.get('note', '')
            assigned_to = form.cleaned_data.get('assigned_to')
            priority = form.cleaned_data.get('priority')

            valid_transitions = {
                Ticket.STATUS_BARU: [Ticket.STATUS_DIVERIFIKASI, Ticket.STATUS_DITOLAK],
                Ticket.STATUS_DIVERIFIKASI: [Ticket.STATUS_DIPROSES, Ticket.STATUS_DITOLAK],
                Ticket.STATUS_DIPROSES: [Ticket.STATUS_SELESAI],
            }

            if old_status in [Ticket.STATUS_SELESAI, Ticket.STATUS_DITOLAK]:
                form.add_error('status', 'Tiket dengan status akhir tidak dapat diubah.')
            elif new_status not in valid_transitions.get(old_status, []):
                form.add_error('status', f'Perubahan status dari {old_status} ke {new_status} tidak diizinkan.')
            else:
                with transaction.atomic():
                    # Simpan status baru ke tiket
                    ticket.status = new_status
                    ticket.priority = priority
                    ticket.assigned_to = assigned_to
                    ticket.save()

                    # Buat TicketHistory dengan old_status yang benar (ditangkap di atas)
                    TicketHistory.objects.create(
                        ticket=ticket,
                        updated_by=request.user,
                        old_status=old_status,
                        new_status=new_status,
                        note=note,
                    )
                return redirect('reports:ticket_detail', pk=ticket.pk)
    else:
        form = TicketStatusForm(instance=ticket, user=request.user)

    return render(request, 'reports/ticket_update_status.html', {
        'form': form,
        'ticket': ticket,
    })


# --- Admin CRUD views ---

def is_admin(user):
    return user.is_authenticated and user.is_superuser


@login_required
def admin_categories(request):
    if not is_admin(request.user):
        raise PermissionDenied

    categories = Category.objects.all()

    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Kategori berhasil ditambahkan.')
            return redirect('reports:admin_categories')
    else:
        form = CategoryForm()

    return render(request, 'reports/admin_categories.html', {
        'categories': categories,
        'form': form,
    })


@login_required
def admin_category_edit(request, pk):
    if not is_admin(request.user):
        raise PermissionDenied

    category = get_object_or_404(Category, pk=pk)

    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, 'Kategori berhasil diperbarui.')
            return redirect('reports:admin_categories')
    else:
        form = CategoryForm(instance=category)

    return render(request, 'reports/admin_category_edit.html', {
        'form': form,
        'category': category,
    })


@login_required
def admin_category_delete(request, pk):
    if not is_admin(request.user):
        raise PermissionDenied

    category = get_object_or_404(Category, pk=pk)

    if request.method == 'POST':
        category.delete()
        messages.success(request, 'Kategori berhasil dihapus.')
        return redirect('reports:admin_categories')

    return render(request, 'reports/admin_category_delete.html', {
        'category': category,
    })


@login_required
def admin_delete_ticket(request, pk):
    if not is_admin(request.user):
        raise PermissionDenied

    ticket = get_object_or_404(Ticket, pk=pk)

    if request.method == 'POST':
        ticket.delete()
        messages.success(request, 'Tiket berhasil dihapus.')
        return redirect('reports:all_tickets')

    return render(request, 'reports/admin_delete_ticket.html', {
        'ticket': ticket,
    })
