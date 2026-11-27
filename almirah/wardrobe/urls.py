from django.urls import path

from . import views

app_name = "wardrobe"

urlpatterns = [
    path("closet/", views.closet, name="closet"),
    path("closet/add/", views.item_create, name="item_create"),
    path("closet/<int:pk>/", views.item_detail, name="item_detail"),
    path("closet/<int:pk>/edit/", views.item_edit, name="item_edit"),
    path("closet/<int:pk>/retire/", views.item_retire, name="item_retire"),
    path("closet/<int:pk>/delete/", views.item_delete, name="item_delete"),
]
