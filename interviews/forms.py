from django import forms
from django.conf import settings

from .models import Interview


class StartInterviewForm(forms.Form):
    role = forms.ChoiceField(choices=Interview.Role.choices, widget=forms.RadioSelect)
    level = forms.ChoiceField(choices=Interview.Level.choices, widget=forms.RadioSelect, initial="fresher")
    style = forms.ChoiceField(
        choices=Interview.Style.choices,
        widget=forms.RadioSelect,
        initial="mixed",
        label="Question style",
        help_text="HR / Behavioral is always theory.",
    )
    num_questions = forms.TypedChoiceField(
        choices=[(5, "5 questions (~10 min)"), (10, "10 questions (~20 min)")],
        coerce=int,
        widget=forms.RadioSelect,
        initial=5,
        label="Length",
    )


class AnswerForm(forms.Form):
    answer = forms.CharField(
        max_length=settings.MAX_ANSWER_CHARS,
        strip=True,
        widget=forms.Textarea(attrs={
            "rows": 8,
            "placeholder": "Type your answer like you would say it in the interview...",
            "maxlength": settings.MAX_ANSWER_CHARS,
        }),
        error_messages={"required": "Please type an answer. If you don't know, say so and explain what you do know."},
    )
