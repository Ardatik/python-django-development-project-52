from django import forms
from django.utils.translation import gettext_lazy as _
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.forms import EmailInput


class UserRegistrationForm(UserCreationForm):
    first_name = forms.CharField(max_length=30, required=True, label=_("Имя"))
    last_name = forms.CharField(max_length=30, required=True, label=_("Фамилия"))
    email = forms.EmailField(required=True, widget=EmailInput(), label=_("Email"))

    class Meta:
        model = User
        fields = (
            "username",
            "first_name",
            "last_name",
            "email",
            "password1",
            "password2",
        )

    def clean_email(self):
        email = self.cleaned_data["email"]
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError(_("A user with that email already exists."))
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.first_name = self.cleaned_data.get("first_name")
        user.last_name = self.cleaned_data.get("last_name")
        user.email = self.cleaned_data.get("email")
        if commit:
            user.save()
        return user


class UserUpdateForm(forms.ModelForm):
    password1 = forms.CharField(
        label=_("New password"),
        widget=forms.PasswordInput(),
        required=False,
        help_text=_("Leave blank to keep current password."),
    )
    password2 = forms.CharField(
        label=_("Confirm new password"), widget=forms.PasswordInput(), required=False
    )

    class Meta:
        model = User
        fields = ("first_name", "last_name", "username", "email")
        widgets = {
            "email": EmailInput(),
        }

    def clean_email(self):
        email = self.cleaned_data.get("email")
        if (
            User.objects.filter(email__iexact=email)
            .exclude(pk=self.instance.pk)
            .exists()
        ):
            raise ValidationError(_("User with that email already exists"))
        return email

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get("password1")
        password2 = cleaned_data.get("password2")

        if password1 or password2:
            if not password1 or not password2:
                raise forms.ValidationError(
                    _(
                        "Both new password fields must be filled if you want to change your password."
                    )
                )
            if password1 != password2:
                raise forms.ValidationError(_("The passwords don't match."))
            try:
                validate_password(password1, self.instance)
            except ValidationError as e:
                self.add_error("password1", e)
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        password = self.cleaned_data.get("password1")
        if password:
            user.set_password(password)
        if commit:
            user.save()
        return user
