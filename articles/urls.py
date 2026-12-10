from django.urls import path
from . import views

app_name = "articles"
urlpatterns = [
    path("articles", views.index, name="list"),
    path("articles/create", views.editor, name="create"),
    path("articles/<int:pk>/edit", views.editor, name="edit"),
    path("articles/<int:pk>", views.detail, name="detail"),
    path("api/articles", views.collection, name="collection"),
    path("api/articles/<int:pk>", views.resource, name="resource"),
]
