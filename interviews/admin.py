from django.contrib import admin

from .models import Interview, Turn


class TurnInline(admin.TabularInline):
    model = Turn
    extra = 0
    fields = ("number", "topic", "difficulty", "question", "score")
    readonly_fields = fields


@admin.register(Interview)
class InterviewAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "level", "num_questions", "status", "overall_score", "created_at")
    list_filter = ("role", "level", "status")
    inlines = [TurnInline]
