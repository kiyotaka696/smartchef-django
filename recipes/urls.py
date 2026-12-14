from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("save/", views.save, name="save"),
    path("saved/", views.saved, name="saved"),
    path("products/", views.products, name="products"),
    path("products/toggle/", views.toggle, name="toggle"),
    path("products/clear/", views.clear_picked, name="clear_picked"),
    path("cook/<int:pk>/", views.cook, name="cook"),
    path("saved/<int:pk>/modify/", views.modify, name="modify"),
    path("saved/<int:pk>/undo/", views.undo, name="undo"),
]
