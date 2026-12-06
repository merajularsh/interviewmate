from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from interviews.limits import interviews_left_today
from interviews.stats import dashboard_stats


def home(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    return render(request, "core/home.html")


@login_required
def dashboard(request):
    return render(request, "core/dashboard.html", {
        "interviews": request.user.interviews.all()[:20],
        "left": interviews_left_today(request.user),
        "limit": settings.DAILY_INTERVIEW_LIMIT,
        "stats": dashboard_stats(request.user),
    })
