from django import forms
from common.models import Lesson


class LessonForm(forms.ModelForm):
    class Meta:
        model = Lesson
        exclude = ['teacher']
        widgets = {
            'lesson_date': forms.DateInput(
                attrs={'type': 'date'},
                format='%Y-%m-%d'
            )
        }
