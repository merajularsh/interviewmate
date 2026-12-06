from django import template

register = template.Library()


@register.filter
def score_class(score):
    """CSS class for a score out of 10: good / ok / weak."""
    if score is None:
        return ""
    if score >= 7:
        return "score-good"
    if score >= 5:
        return "score-ok"
    return "score-weak"
