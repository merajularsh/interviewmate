from django.urls import path

from . import views

urlpatterns = [
    path("new/", views.new_interview, name="new_interview"),
    path("<int:pk>/", views.interview_detail, name="interview_detail"),
    path("<int:pk>/finish/", views.finish_interview, name="finish_interview"),
    path("<int:pk>/report/", views.interview_report, name="interview_report"),
]
