from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from almirah.views import home

urlpatterns = [
    path("", home, name="home"),
    path("accounts/", include("almirah.accounts.urls")),
    path("accounts/", include("django.contrib.auth.urls")),
    path("", include("almirah.wardrobe.urls")),
    path("admin/", admin.site.urls),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
