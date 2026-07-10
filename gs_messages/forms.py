from django import forms
from .models import Gs_Group, Gs_GroupMessage

class GroupCreateForm(forms.ModelForm):
    class Meta:
        model = Gs_Group
        fields = ['name', 'description', 'visibility', 'icon']
        widgets = {
            'description': forms.Textarea(attrs={
                'rows': 4,
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500'
            }),
            'name': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500'
            }),
        }


class GroupMessageForm(forms.ModelForm):
    class Meta:
        model = Gs_GroupMessage
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={
                'rows': 2,
                'placeholder': 'Type your message...',
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-2xl focus:outline-none focus:ring-2 focus:ring-blue-500 resize-none'
            })
        }