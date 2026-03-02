from django.contrib import admin
from django.urls import path, re_path
from django.conf import settings
from django.conf.urls.static import static
from FILES_MANAGEMENT_APP import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    # Ilagay ang protected serve sa itaas o bago ang kahit anong static helper
    path('admin/backup-full/', views.full_system_backup_view, name='admin_backup_full'),
    path('admin/restore-full/', views.restore_system_backup_view, name='admin_restore_full'),

    re_path(r'^media/(?P<path>.*)$', views.protected_serve, name='protected_serve'),
    path('', admin.site.urls), # Admin site
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),

]

# Panatilihin lang ang STATIC (para sa CSS/JS), pero TANGGALIN ang MEDIA
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    # HUWAG mag-add ng static(settings.MEDIA_URL) dito!

# from django.contrib import admin
# from django.urls import include, path, re_path
# from django.conf import settings
# from django.conf.urls.static import static
# from FILES_MANAGEMENT_APP import views


# urlpatterns = [
        
# ]

# if settings.DEBUG:
#         urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
#         urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# urlpatterns += [
#     re_path(r'^media/(?P<path>.*)$', views.protected_serve, name='protected_serve'),    
#     path('', admin.site.urls),
   
# ]

# if settings.DEBUG:
#     urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)