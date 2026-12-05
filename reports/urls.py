from django.urls import path

from . import views

app_name = 'reports'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('tickets/', views.my_tickets, name='my_tickets'),
    path('tickets/create/', views.create_ticket, name='create_ticket'),
    path('tickets/<int:pk>/', views.ticket_detail, name='ticket_detail'),
    path('tickets/<int:pk>/update/', views.ticket_update_status, name='ticket_update_status'),
    path('tickets/<int:pk>/edit/', views.edit_ticket, name='edit_ticket'),
    path('tickets/<int:pk>/delete/', views.delete_ticket, name='delete_ticket'),
    path('tickets/export-csv/', views.export_csv, name='export_csv'),
    path('all/', views.AllTicketsList.as_view(), name='all_tickets'),
    path('manage/categories/', views.admin_categories, name='admin_categories'),
    path('manage/categories/<int:pk>/edit/', views.admin_category_edit, name='admin_category_edit'),
    path('manage/categories/<int:pk>/delete/', views.admin_category_delete, name='admin_category_delete'),
    path('manage/tickets/<int:pk>/delete/', views.admin_delete_ticket, name='admin_delete_ticket'),
]
