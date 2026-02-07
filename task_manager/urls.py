from django.contrib import admin
from django.urls import include, path
from users.views import LoginView, LogoutView
from .views import IndexView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("users/", include("users.urls")),
    path("login/", LoginView.as_view(), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("", IndexView.as_view(), name="main_page"),
    
]
