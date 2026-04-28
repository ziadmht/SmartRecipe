from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from apps.recipes import views as recipes_views

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Page d'accueil (sur home.html)
    path('', recipes_views.home, name='home'),
    path('a-propos/', recipes_views.about, name='about'),
    
    # Applications
    path('compte/', include('apps.accounts.urls')),
    path('recettes/', include('apps.recipes.urls')),
    path('communaute/', include('apps.community.urls')),
    path('premium/', include('apps.premium.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
