from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('testovoye_zadaniye_adskill.tasks.urls')),

]
