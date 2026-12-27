from django.urls import path

from mailing import views

app_name = "mailing"

urlpatterns = [
    path("", views.RecipientListView.as_view(), name="recipient_list"),
    path("add/", views.RecipientCreateView.as_view(), name="recipient_create"),
    path("<int:pk>/", views.RecipientDetailView.as_view(), name="recipient_detail"),
    path("<int:pk>/edit/", views.RecipientUpdateView.as_view(), name="recipient_update"),
    path("<int:pk>/delete/", views.RecipientDeleteView.as_view(), name="recipient_delete"),
]
