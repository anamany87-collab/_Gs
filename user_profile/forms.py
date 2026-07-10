from django import forms
from usersignup.models import Gs_User_Signup
from .models import Gs_UserProfile


class Gs_UserUpdateForm(forms.ModelForm):
    class Meta:
        model = Gs_User_Signup
        fields = ['username', 'first_name', 'last_name', 'email']


class NoCurrentFileWidget(forms.ClearableFileInput):
    template_name = "django/forms/widgets/file.html"


class Gs_ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = Gs_UserProfile
        fields = ['profile_picture', 'bio', 'location', 'birth_date']
        widgets = {
            'profile_picture': NoCurrentFileWidget(),
            'birth_date': forms.DateInput(attrs={'type': 'date'}),
        }