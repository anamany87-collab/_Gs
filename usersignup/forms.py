from django import forms
from .models import Gs_User_Signup
from django.contrib.auth.forms import AuthenticationForm


# SignUp Form
class Gs_User_SignupForm(forms.ModelForm):
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': 'Create password'})
    )
    password_confirm = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': 'Confirm password'})
    )

    date_of_birth = forms.DateField(
        required=False,
        widget=forms.DateInput(
            attrs={
                'type': 'date',
                'class': 'date-picker'
            }
        )
    )

    class Meta:
        model = Gs_User_Signup
        fields = [
            "username",
            "first_name",
            "last_name",
            "phone_number",
            "email",
            "gender",
            "date_of_birth",
            "password",
            "password_confirm",
        ]
        
        help_texts = {
            'username': '',
            'email': '',
        }

    def clean(self):
        cleaned_data = super().clean()

        password = cleaned_data.get("password")
        password_confirm = cleaned_data.get("password_confirm")

        if password and password_confirm and password != password_confirm:
            raise forms.ValidationError("Passwords do not match")

        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password"])

        if commit:
            user.save()

        return user


# User login form
class Gs_CustomAuthenticationForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Username / Email / Phone field
        self.fields['username'].label = "Username, Email, or Phone"
        self.fields['username'].widget.attrs.update({
            "placeholder": "Username, Email, or Phone",
            "class": "login-input",
            "autocomplete": "username"
        })
        
        # Password field
        self.fields['password'].label = "Password"
        self.fields['password'].widget.attrs.update({
            "placeholder": "Password",
            "class": "login-input",
            "autocomplete": "current-password"
        })
        
        
class LogoutForm(forms.Form):
    pass