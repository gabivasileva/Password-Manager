
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    # коренът на сайта сочи към urls.py на приложението
    path("", include("APPNAME.urls")),
]

# В DEV режим да обслужваме media файловете от /media/
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)