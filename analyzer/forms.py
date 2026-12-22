from django import forms
from django.contrib.auth.forms import PasswordChangeForm, UserCreationForm
from django.contrib.auth.models import User


class Styled:
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        for f in self.fields.values():
            f.widget.attrs.update({"class": "form-control"})


class RegisterForm(Styled, UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")


class ProfileForm(Styled, forms.ModelForm):
    class Meta:
        model = User
        fields = ("first_name", "last_name", "email")


class PwdForm(Styled, PasswordChangeForm):
    pass
