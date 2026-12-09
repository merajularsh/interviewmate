"""Numbers shown on the dashboard."""
from collections import Counter


def dashboard_stats(user):
    completed = list(
        user.interviews.filter(status="completed").order_by("completed_at")
    )
    scores = [i.overall_score for i in completed if i.overall_score is not None]

    stats = {
        "completed_count": len(completed),
        "average": round(sum(scores) / len(scores), 1) if scores else None,
        "best": max(scores) if scores else None,
        "latest": scores[-1] if scores else None,
        "change": round(scores[-1] - scores[-2], 1) if len(scores) >= 2 else None,
    }

    # Line chart: the last 20 completed interviews, oldest first.
    recent = completed[-20:]
    stats["chart"] = {
        "labels": [i.completed_at.strftime("%d %b") for i in recent],
        "scores": [i.overall_score for i in recent],
        "roles": [i.get_role_display() for i in recent],
    }

    # Most common weak topics. "SQL joins" and "sql Joins" count as the same topic.
    counts = Counter()
    names = {}
    for interview in completed:
        for topic in set(t.strip().lower() for t in interview.weak_topics if t.strip()):
            counts[topic] += 1
    latest = {}  # topic -> most recent interview it was weak in (for role and level)
    for interview in completed:
        for t in interview.weak_topics:
            names.setdefault(t.strip().lower(), t.strip())
            latest[t.strip().lower()] = interview

    top = counts.most_common(6)
    highest = top[0][1] if top else 1
    stats["weak_topics"] = [
        {
            "name": names[key],
            "count": count,
            "percent": int(count * 100 / highest),
            "role": latest[key].role,
            "level": latest[key].level,
        }
        for key, count in top
    ]
    return stats
