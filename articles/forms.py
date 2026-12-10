from django import forms
from .models import Article


class ArticleForm(forms.ModelForm):
    class Meta:
        model = Article
        fields = ["title", "content"]
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "О чём ваша статья?"}),
            "content": forms.Textarea(attrs={"rows": 10, "placeholder": "Начните писать…"}),
        }
