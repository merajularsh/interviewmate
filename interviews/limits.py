from django.conf import settings
from django.utils import timezone


def interviews_today(user):
    start_of_day = timezone.localtime().replace(hour=0, minute=0, second=0, microsecond=0)
    return user.interviews.filter(created_at__gte=start_of_day).count()


def interviews_left_today(user):
    return max(0, settings.DAILY_INTERVIEW_LIMIT - interviews_today(user))
