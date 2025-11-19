"""
URL configuration for tourist_uz project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.conf import settings
from django.conf.urls.i18n import i18n_patterns
from django.conf.urls.static import static
from django.urls import include, path
from django.views.generic import RedirectView

admin.site.site_header = "Tourist Uz Administration"
admin.site.site_title = "Tourist Uz"
admin.site.index_title = "Analytics Overview"

urlpatterns = [
    path('', RedirectView.as_view(pattern_name='core:home', permanent=False)),
    path('i18n/', include('django.conf.urls.i18n')),
    path('api/', include('api.urls', namespace='api')),
    path('admin/', admin.site.urls),
]

urlpatterns += i18n_patterns(
    path('', include('core.urls', namespace='core')),
    path('places/', include('places.urls', namespace='places')),
    path('routes/', include('routes.urls', namespace='routes')),
    path('dashboard/', include('dashboard.urls', namespace='dashboard')),
    prefix_default_language=True,
)

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
