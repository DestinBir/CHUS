from django.contrib import admin
from django.urls import path, include

from django.conf.urls.static import static
from main import settings
from manager.views import home

urlpatterns = [
    path('admin/', admin.site.urls),
    path('user/', include('user.urls')),
    path('manager/', include('manager.urls')),
    path('', home, name='home'),
] 

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)


