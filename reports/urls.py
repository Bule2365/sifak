from django.urls import path

from . import views

app_name = 'reports'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('tickets/', views.my_tickets, name='my_tickets'),
    path('tickets/create/', views.create_ticket, name='create_ticket'),
    path('tickets/<int:pk>/', views.ticket_detail, name='ticket_detail'),
    path('tickets/<int:pk>/update/', views.ticket_update_status, name='ticket_update_status'),
    path('tickets/export-csv/', views.export_csv, name='export_csv'),
    path('all/', views.AllTicketsList.as_view(), name='all_tickets'),
]
