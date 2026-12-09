from django.conf import settings
from django.db import models
from django.utils import timezone


class Interview(models.Model):
    class Role(models.TextChoices):
        PYTHON = "python", "Python Developer"
        JAVA = "java", "Java Developer"
        CPP = "cpp", "C / C++"
        JAVASCRIPT = "javascript", "JavaScript / Frontend"
        WEB = "web", "Web Developer (Django/React)"
        DATA = "data", "Data Analyst"
        SQL = "sql", "SQL & Databases"
        HR = "hr", "HR / Behavioral"

    class Level(models.TextChoices):
        FRESHER = "fresher", "Fresher"
        JUNIOR = "junior", "1-2 years"

    class Style(models.TextChoices):
        MIXED = "mixed", "Mixed (theory + code)"
        THEORY = "theory", "Theory only"
        CODING = "coding", "Coding focus"

    class Status(models.TextChoices):
        IN_PROGRESS = "in_progress", "In progress"
        COMPLETED = "completed", "Completed"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="interviews")
    role = models.CharField(max_length=20, choices=Role.choices)
    level = models.CharField(max_length=20, choices=Level.choices)
    num_questions = models.PositiveSmallIntegerField(default=5)
    style = models.CharField(max_length=10, choices=Style.choices, default=Style.MIXED)
    focus_topic = models.CharField(max_length=80, blank=True)  # empty = normal interview
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.IN_PROGRESS)

    # Filled in when the interview is finished.
    overall_score = models.FloatField(null=True, blank=True)
    summary = models.TextField(blank=True)
    strengths = models.JSONField(default=list, blank=True)
    improvements = models.JSONField(default=list, blank=True)
    weak_topics = models.JSONField(default=list, blank=True)

    created_at = models.DateTimeField(default=timezone.now)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.get_role_display()} ({self.get_level_display()}) - {self.user}"

    @property
    def is_completed(self):
        return self.status == self.Status.COMPLETED

    def answered_turns(self):
        return self.turns.exclude(answer="")

    def planned_kind(self, number):
        """Which kind of question number `number` should be. Decided by code, not the AI."""
        if self.role == self.Role.HR or self.style == self.Style.THEORY:
            return Turn.Kind.CONCEPT
        if self.style == self.Style.CODING:
            pattern = [Turn.Kind.OUTPUT, Turn.Kind.CODING, Turn.Kind.CONCEPT]
        else:  # mixed
            pattern = [Turn.Kind.CONCEPT, Turn.Kind.OUTPUT, Turn.Kind.CONCEPT, Turn.Kind.CODING]
        return pattern[(number - 1) % len(pattern)]

    def current_turn(self):
        """The question waiting for an answer, or None."""
        return self.turns.filter(answer="").order_by("number").first()


class Turn(models.Model):
    """One question and the user's answer to it."""

    class Difficulty(models.TextChoices):
        EASY = "easy", "Easy"
        MEDIUM = "medium", "Medium"
        HARD = "hard", "Hard"

    class Kind(models.TextChoices):
        CONCEPT = "concept", "Theory"
        OUTPUT = "output", "Predict the output"
        CODING = "coding", "Write code"

    interview = models.ForeignKey(Interview, on_delete=models.CASCADE, related_name="turns")
    number = models.PositiveSmallIntegerField()
    kind = models.CharField(max_length=10, choices=Kind.choices, default=Kind.CONCEPT)
    question = models.TextField()
    code = models.TextField(blank=True)  # code snippet shown with the question
    topic = models.CharField(max_length=80, blank=True)
    difficulty = models.CharField(max_length=10, choices=Difficulty.choices, default=Difficulty.MEDIUM)

    answer = models.TextField(blank=True)
    score = models.PositiveSmallIntegerField(null=True, blank=True)  # 0-10
    good_points = models.TextField(blank=True)
    missing_points = models.TextField(blank=True)
    ideal_answer = models.TextField(blank=True)

    class Meta:
        ordering = ["number"]
        constraints = [
            models.UniqueConstraint(fields=["interview", "number"], name="unique_turn_number"),
        ]

    def __str__(self):
        return f"Q{self.number}: {self.question[:50]}"
