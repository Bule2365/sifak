from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .forms import AdminUserCreateForm, LoginForm, MahasiswaRegistrationForm, ProfileForm

User = get_user_model()


def login_view(request):
    if request.user.is_authenticated:
        return redirect('reports:dashboard')

    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            from django.contrib.auth import authenticate
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('reports:dashboard')
    else:
        form = LoginForm()

    return render(request, 'accounts/login.html', {'form': form})


@login_required
def logout_view(request):
    logout(request)
    return redirect('accounts:login')


def register(request):
    if request.user.is_authenticated:
        return redirect('reports:dashboard')

    if request.method == 'POST':
        form = MahasiswaRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('accounts:login')
    else:
        form = MahasiswaRegistrationForm()

    return render(request, 'accounts/register.html', {'form': form})


@login_required
def profile(request):
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profil berhasil diperbarui.')
            return redirect('accounts:profile')
    else:
        form = ProfileForm(instance=request.user)

    return render(request, 'accounts/profile.html', {'form': form})


# --- Admin user management ---

@login_required
def admin_users(request):
    if not request.user.is_superuser:
        raise PermissionDenied

    users = User.objects.all().order_by('-date_joined')
    form = AdminUserCreateForm()

    if request.method == 'POST':
        action = request.POST.get('action', 'update_role')

        if action == 'create':
            form = AdminUserCreateForm(request.POST)
            if form.is_valid():
                new_user = form.save()
                messages.success(request, f'Pengguna {new_user.username} berhasil dibuat.')
                return redirect('accounts:admin_users')
        else:
            user_id = request.POST.get('user_id')
            new_role = request.POST.get('role')
            target_user = get_object_or_404(User, pk=user_id)

            if target_user == request.user:
                messages.error(request, 'Tidak dapat mengubah role diri sendiri.')
            elif target_user.is_superuser:
                messages.error(request, 'Tidak dapat mengubah role superuser.')
            elif new_role in [User.ROLE_MAHASISWA, User.ROLE_PETUGAS]:
                target_user.role = new_role
                target_user.save()
                messages.success(request, f'Role {target_user.username} berhasil diubah menjadi {target_user.get_role_display()}.')
            else:
                messages.error(request, 'Role tidak valid.')

            return redirect('accounts:admin_users')

    return render(request, 'accounts/admin_users.html', {
        'users': users,
        'form': form,
    })


@login_required
def admin_user_delete(request, pk):
    if not request.user.is_superuser:
        raise PermissionDenied

    target_user = get_object_or_404(User, pk=pk)

    if target_user == request.user:
        messages.error(request, 'Tidak dapat menghapus diri sendiri.')
        return redirect('accounts:admin_users')

    if target_user.is_superuser:
        messages.error(request, 'Tidak dapat menghapus superuser.')
        return redirect('accounts:admin_users')

    if request.method == 'POST':
        target_user.delete()
        messages.success(request, f'Pengguna {target_user.username} berhasil dihapus.')
        return redirect('accounts:admin_users')

    return render(request, 'accounts/admin_user_delete.html', {
        'target_user': target_user,
    })
