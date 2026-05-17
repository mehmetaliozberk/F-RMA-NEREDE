from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("", views.index, name="index"),
    path("firmalar/", views.business_list, name="business_list"),
    path("kategori/<str:category_slug>/", views.business_list, name="business_by_category"),
    path("ilce/<str:district_slug>/", views.business_list, name="business_by_district"),
    path("firma/<str:slug>/kapak.svg", views.business_cover, name="business_cover"),
    path("firma/<str:slug>/", views.business_detail, name="business_detail"),
]
