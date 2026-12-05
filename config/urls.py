from django.contrib import admin
from django.http import JsonResponse
from django.urls import path, include


def health(request):
    return JsonResponse({'status': 'ok'})


urlpatterns = [
    path('admin/', admin.site.urls),
    path('health', health, name='health'),
    path('', include('reports.urls')),
    path('accounts/', include('accounts.urls')),
]
