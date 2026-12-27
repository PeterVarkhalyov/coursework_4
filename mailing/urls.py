from django.urls import include, path

from mailing import views

app_name = "mailing"

recipient_urlpatterns = [
    path("", views.RecipientListView.as_view(), name="recipient_list"),
    path("add/", views.RecipientCreateView.as_view(), name="recipient_create"),
    path("<int:pk>/", views.RecipientDetailView.as_view(), name="recipient_detail"),
    path("<int:pk>/edit/", views.RecipientUpdateView.as_view(), name="recipient_update"),
    path("<int:pk>/delete/", views.RecipientDeleteView.as_view(), name="recipient_delete"),
]

message_urlpatterns = [
    path("", views.MessageListView.as_view(), name="message_list"),
    path("add/", views.MessageCreateView.as_view(), name="message_create"),
    path("<int:pk>/", views.MessageDetailView.as_view(), name="message_detail"),
    path("<int:pk>/edit/", views.MessageUpdateView.as_view(), name="message_update"),
    path("<int:pk>/delete/", views.MessageDeleteView.as_view(), name="message_delete"),
]

urlpatterns = [
    path("recipients/", include(recipient_urlpatterns)),
    path("messages/", include(message_urlpatterns)),
]
