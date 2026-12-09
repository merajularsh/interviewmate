from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from . import ai
from .forms import AnswerForm, StartInterviewForm
from .limits import interviews_left_today, site_limit_reached
from .models import Interview, Turn


@login_required
def new_interview(request):
    left = interviews_left_today(request.user)

    if request.method == "POST":
        form = StartInterviewForm(request.POST)
        if left <= 0:
            messages.warning(request, "You've used all your interviews for today. Come back tomorrow!")
            return redirect("dashboard")
        if site_limit_reached():
            messages.warning(request, "InterviewMate is very busy today and has reached its daily limit. Please try again tomorrow!")
            return redirect("dashboard")
        if form.is_valid():
            interview = Interview(
                user=request.user,
                role=form.cleaned_data["role"],
                level=form.cleaned_data["level"],
                num_questions=form.cleaned_data["num_questions"],
                style=form.cleaned_data["style"],
                focus_topic=form.cleaned_data["focus_topic"],
            )
            try:
                first = ai.first_question(interview)
            except ai.AIError as exc:
                messages.error(request, str(exc))
            else:
                with transaction.atomic():
                    interview.save()
                    Turn.objects.create(interview=interview, number=1, **first)
                return redirect("interview_detail", pk=interview.pk)
    else:
        # "Practise this topic" links pass ?topic=...&role=...&level=... to pre-fill the form.
        initial = {}
        topic = request.GET.get("topic", "").strip()[:80]
        if topic:
            initial["focus_topic"] = topic
        if request.GET.get("role") in Interview.Role.values:
            initial["role"] = request.GET["role"]
        if request.GET.get("level") in Interview.Level.values:
            initial["level"] = request.GET["level"]
        form = StartInterviewForm(initial=initial)

    return render(request, "interviews/new.html", {"form": form, "left": left})


def _finish(interview):
    """Write the final report. Raises ai.AIError if the AI call fails."""
    report = ai.final_report(interview)
    scores = [t.score for t in interview.answered_turns() if t.score is not None]
    interview.overall_score = round(sum(scores) / len(scores), 1) if scores else 0
    interview.summary = report["summary"]
    interview.strengths = report["strengths"]
    interview.improvements = report["improvements"]
    interview.weak_topics = report["weak_topics"]
    interview.status = Interview.Status.COMPLETED
    interview.completed_at = timezone.now()
    interview.save()


@login_required
def interview_detail(request, pk):
    interview = get_object_or_404(Interview, pk=pk, user=request.user)
    if interview.is_completed:
        return redirect("interview_report", pk=interview.pk)

    turn = interview.current_turn()
    form = AnswerForm()

    if request.method == "POST" and turn is not None:
        form = AnswerForm(request.POST)
        if form.is_valid():
            turn.answer = form.cleaned_data["answer"]
            is_last = turn.number >= interview.num_questions
            try:
                result = ai.evaluate_and_next(interview, turn, is_last)
            except ai.AIError as exc:
                messages.error(request, f"{exc} Your answer is still in the box below.")
            else:
                try:
                    with transaction.atomic():
                        # Only save if this question is still unanswered (protects against double-clicks).
                        updated = Turn.objects.filter(pk=turn.pk, answer="").update(
                            answer=turn.answer,
                            score=result["score"],
                            good_points=result["good_points"],
                            missing_points=result["missing_points"],
                            ideal_answer=result["ideal_answer"],
                        )
                        if updated and result["next_question"]:
                            Turn.objects.create(interview=interview, number=turn.number + 1, **result["next_question"])
                except IntegrityError:
                    pass  # A double-click already created the next question.

                if is_last:
                    try:
                        _finish(interview)
                    except ai.AIError as exc:
                        messages.error(request, str(exc))
                        return redirect("interview_detail", pk=interview.pk)
                    return redirect("interview_report", pk=interview.pk)
                return redirect("interview_detail", pk=interview.pk)

    if turn is not None and turn.kind != "concept":
        # Code-style answer box: monospace font, Tab key adds spaces.
        attrs = form.fields["answer"].widget.attrs
        attrs["class"] = "code-input"
        attrs["spellcheck"] = "false"
        attrs["placeholder"] = (
            "Write your code here..." if turn.kind == "coding" else "Write the exact output, then explain why..."
        )

    answered = interview.answered_turns().count()
    return render(request, "interviews/interview.html", {
        "interview": interview,
        "turn": turn,
        "form": form,
        "answered": answered,
        "progress": int(answered * 100 / interview.num_questions),
    })


@login_required
@require_POST
def finish_interview(request, pk):
    """Retry button, used only if the final report failed the first time."""
    interview = get_object_or_404(Interview, pk=pk, user=request.user)
    if not interview.is_completed and interview.current_turn() is None:
        try:
            _finish(interview)
        except ai.AIError as exc:
            messages.error(request, str(exc))
            return redirect("interview_detail", pk=interview.pk)
    return redirect("interview_report", pk=interview.pk)


@login_required
def interview_report(request, pk):
    interview = get_object_or_404(Interview, pk=pk, user=request.user)
    if not interview.is_completed:
        return redirect("interview_detail", pk=interview.pk)
    return render(request, "interviews/report.html", {
        "interview": interview,
        "turns": interview.turns.all(),
    })
