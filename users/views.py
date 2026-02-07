from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import View
from .forms import UserRegistrationForm, UserUpdateForm
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from django.contrib.auth import login, logout
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied


class UsersDisplayView(View):

    def get(self, request, *args, **kwargs):
        users = User.objects.all()
        return render(request, "users/users.html", {"users": users})


class RegistrationView(View):
    def get(self, request, *args, **kwargs):
        form = UserRegistrationForm()
        return render(request, "users/create.html", {"form": form})

    def post(self, request, *args, **kwargs):
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            return redirect("login")
        return render(request, "users/create.html", {"form": form})


class LoginView(View):

    def get(self, request, *args, **kwargs):
        form = AuthenticationForm()
        return render(request, "login.html", {"form": form})

    def post(self, request, *args, **kwargs):
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect("main_page")
        return render(request, "login.html", {"form": form})


class LogoutView(LoginRequiredMixin, View):

    def post(self, request, *args, **kwargs):
        logout(request)
        return redirect("login")


class UserUpdateView(LoginRequiredMixin, View):

    def get_user(self):
        user = get_object_or_404(User, pk=self.kwargs["pk"])
        if user != self.request.user:
            raise PermissionDenied
        return user

    def get(self, request, *args, **kwargs):
        user = self.get_user()
        form = UserUpdateForm(instance=user)
        return render(request, "users/update.html", {"form": form})

    def post(self, request, *args, **kwargs):
        user = self.get_user()
        form = UserUpdateForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            return redirect("update_user", pk=user.pk)
        return render(request, "users/update.html", {"form": form})


class UserDeleteView(LoginRequiredMixin, View):

    def get_user(self):
        user = get_object_or_404(User, pk=self.kwargs["pk"])
        if user != self.request.user:
            raise PermissionDenied
        return user

    def post(self, request, *args, **kwargs):
        user = self.get_user()
        user.delete()
        logout(request)
        return redirect("main_page")
