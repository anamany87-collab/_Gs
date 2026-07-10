from django import forms
from .models import Gs_PostComment

class CommentForm(forms.ModelForm):
    class Meta:
        model = Gs_PostComment
        fields = ['comment']
        widgets = {
            'comment': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Write a comment...',
                'class': 'w-full p-3 border border-gray-300 rounded-2xl focus:outline-none focus:ring-2 focus:ring-blue-500'
            })
        }