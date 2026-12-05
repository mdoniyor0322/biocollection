from django.contrib import admin
from django.urls import path, include
from apps.core import views

strains_patterns = ([
    path("", views.strain_list, name="list"),
    path("<int:pk>/", views.strain_detail, name="detail"),
], "strains")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.dashboard, name="dashboard"),
    path("strains/", include(strains_patterns)),
    path("storage/", views.storage_list, name="storage"),
    path("stability/", views.stability_list, name="stability"),
    path("usage/", views.usage_list, name="usage"),
]

admin.site.site_header = "Коллекция тест-штаммов"
admin.site.site_title = "БиоКоллекция"
admin.site.index_title = "Администрирование коллекции"
