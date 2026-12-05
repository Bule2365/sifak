from django import forms
from django.utils import timezone

from .models import Ticket, Category, TicketHistory


class TicketForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ('title', 'category', 'location', 'description')
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['category'].queryset = Category.objects.filter(is_active=True)
        self.fields['category'].empty_label = 'Pilih kategori'


class TicketStatusForm(forms.ModelForm):
    note = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        required=True,
        label='Catatan Penanganan',
    )

    class Meta:
        model = Ticket
        fields = ('status', 'priority', 'assigned_to')
        widgets = {
            'status': forms.Select(attrs={'class': 'form-control'}),
            'priority': forms.Select(attrs={'class': 'form-control'}),
            'assigned_to': forms.Select(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        from django.contrib.auth import get_user_model
        User = get_user_model()
        self.fields['assigned_to'].queryset = User.objects.filter(role=User.ROLE_PETUGAS, is_active=True)

    def clean_status(self):
        new_status = self.cleaned_data.get('status')
        if not new_status:
            raise forms.ValidationError('Status wajib diisi.')
        return new_status

    def clean_note(self):
        note = self.cleaned_data.get('note')
        if not note or not note.strip():
            raise forms.ValidationError('Catatan penanganan wajib diisi.')
        return note

    def save(self, commit=True):
        ticket = super().save(commit=False)
        old_status = ticket.status
        new_status = self.cleaned_data.get('status')
        note = self.cleaned_data.get('note')

        if commit:
            ticket.save()
            TicketHistory.objects.create(
                ticket=ticket,
                updated_by=self.user,
                old_status=old_status,
                new_status=new_status,
                note=note,
            )
        return ticket
