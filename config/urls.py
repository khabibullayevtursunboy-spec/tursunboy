# config/urls.py
from django.contrib import admin
from django.urls import path, include  # <-- 'include' ni qo'shing

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('main.urls')),  # <-- 'main' ilovangiz urls.py faylini ulaymiz
]