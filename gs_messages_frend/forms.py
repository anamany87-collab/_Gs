from django import forms
from django.contrib.auth import get_user_model

User = get_user_model()

class UserSearchForm(forms.Form):
    query = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'placeholder': 'Search users by username...',
            'class': 'form-control'
        })
    )
    
class MessageForm(forms.Form):
    content = forms.CharField(
        widget=forms.TextInput(attrs={
            'placeholder': 'Type a message...',
            'class': 'form-control'
        }),
        label=''
    )