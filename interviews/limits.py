from django.conf import settings
from django.utils import timezone


def _start_of_day():
    return timezone.localtime().replace(hour=0, minute=0, second=0, microsecond=0)


def interviews_today(user):
    return user.interviews.filter(created_at__gte=_start_of_day()).count()


def site_interviews_today():
    from .models import Interview

    return Interview.objects.filter(created_at__gte=_start_of_day()).count()


def site_limit_reached():
    """Safety cap for the whole app, so many accounts can't run up a big API bill."""
    return site_interviews_today() >= settings.SITE_DAILY_INTERVIEW_LIMIT


def interviews_left_today(user):
    return max(0, settings.DAILY_INTERVIEW_LIMIT - interviews_today(user))
