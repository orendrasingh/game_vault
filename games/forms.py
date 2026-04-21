from django import forms
from django.utils.html import strip_tags

from .models import GameComment


class GameCommentForm(forms.ModelForm):
    class Meta:
        model = GameComment
        fields = ['author_name', 'comment']
        widgets = {
            'author_name': forms.TextInput(attrs={'placeholder': 'Your name'}),
            'comment': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Write your comment'}),
        }

    def clean_author_name(self):
        clean_name = strip_tags(self.cleaned_data['author_name']).strip()
        if len(clean_name) < 2:
            raise forms.ValidationError('Name must be at least 2 characters long.')
        return clean_name

    def clean_comment(self):
        clean_comment = strip_tags(self.cleaned_data['comment']).strip()
        if len(clean_comment) < 3:
            raise forms.ValidationError('Comment must be at least 3 characters long.')
        return clean_comment
