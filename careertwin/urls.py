from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from rest_framework import permissions

from drf_yasg.views import get_schema_view
from drf_yasg import openapi

from django.views.generic import RedirectView


schema_view = get_schema_view(

    openapi.Info(

        title="Career Twin API",

        default_version='v1',

        description="AI-Powered Career Guidance & Placement Readiness System",

    ),

    public=True,

    permission_classes=[permissions.AllowAny],
)


urlpatterns = [

    path('admin/', admin.site.urls),

    path('api/', include('career.urls')),

    path(
        '',
        RedirectView.as_view(url='/swagger/', permanent=False)
    ),

    path(
        'swagger/',
        schema_view.with_ui('swagger', cache_timeout=0),
        name='schema-swagger-ui'
    ),
]

urlpatterns += static(
    settings.MEDIA_URL,
    document_root=settings.MEDIA_ROOT
)