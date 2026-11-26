from django import forms

from .models import Review, ProductQuestion


class ReviewForm(forms.ModelForm):

    rating = forms.TypedChoiceField(
        choices=[
            (5, '★★★★★ Excellent'),
            (4, '★★★★ Very Good'),
            (3, '★★★ Average'),
            (2, '★★ Poor'),
            (1, '★ Very Poor')
        ],
        coerce=int
    )

    class Meta:

        model = Review

        fields = [
            'rating',
            'title',
            'comment'
        ]

        widgets = {
            'title': forms.TextInput(attrs={
                'placeholder': 'Summarize your experience'
            }),
            'comment': forms.Textarea(attrs={
                'rows': 5,
                'placeholder': 'Tell us about this product'
            })
        }


class QuestionForm(forms.ModelForm):

    class Meta:

        model = ProductQuestion

        fields = ['question']

        widgets = {
            'question': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Ask a question about this product'
            })
        }
