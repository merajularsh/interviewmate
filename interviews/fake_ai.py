"""
Fake AI used when FAKE_AI=True. Costs nothing and needs no API key.

It follows the same adaptive rules as the real AI:
  - score 0-4  -> easier question on the same topic
  - score 5-7  -> new topic, same difficulty
  - score 8-10 -> harder question
The "score" is based on how long the answer is, so you can test both paths:
a one-line answer scores low, a detailed paragraph scores high.
"""

LEVELS = ["easy", "medium", "hard"]

BANK = {
    "python": [
        ("Lists vs tuples", "What is a list in Python?", "What is the difference between a list and a tuple?", "When would you choose a tuple over a list for performance or safety? Explain why."),
        ("Decorators", "What is a function in Python?", "What is a decorator in Python?", "How would you write a decorator that takes its own arguments?"),
        ("Exceptions", "What is an error in a program?", "How does try/except/finally work in Python?", "How would you design custom exception classes for a library?"),
        ("Generators", "What does a for loop do?", "What is a generator and how is it different from a list?", "How do generators help when reading a 5 GB file?"),
        ("OOP", "What is a class?", "Explain inheritance in Python with an example.", "What is the MRO and how does super() use it?"),
        ("Memory", "What is a variable?", "What is the difference between 'is' and '=='?", "How does Python's garbage collector handle reference cycles?"),
    ],
    "web": [
        ("HTTP", "What is a website URL?", "What is the difference between GET and POST?", "How do HTTP caching headers like ETag work?"),
        ("Django ORM", "What is a database table?", "What is a Django model?", "What is the N+1 query problem and how do select_related and prefetch_related fix it?"),
        ("React state", "What is a React component?", "What is state in React and how is it different from props?", "When would you use useReducer instead of useState?"),
        ("Auth", "What is a password?", "How does session-based login work in Django?", "Compare session auth with JWT. What are the trade-offs?"),
        ("Security", "What is HTTPS?", "What is CSRF and how does Django protect against it?", "How would you prevent XSS in a React + Django app?"),
        ("REST APIs", "What is an API?", "What makes an API RESTful?", "How would you version and paginate a public REST API?"),
    ],
    "data": [
        ("Pandas basics", "What is a spreadsheet?", "What is a pandas DataFrame?", "How would you speed up a slow pandas groupby on 10 million rows?"),
        ("Missing data", "What is a missing value?", "How do you handle missing values in a dataset?", "When is it wrong to fill missing values with the mean?"),
        ("Statistics", "What is an average?", "What is the difference between mean and median?", "Explain a p-value in simple words, and a common mistake people make with it."),
        ("Visualisation", "What is a chart?", "When would you use a bar chart vs a line chart?", "How can a chart mislead people? Give two examples."),
        ("SQL for analysis", "What is a database?", "How would you find the top 5 products by sales in SQL?", "Explain window functions with a real use case."),
    ],
    "sql": [
        ("Joins", "What is a table?", "What is the difference between INNER JOIN and LEFT JOIN?", "When would a FULL OUTER JOIN be useful? Give an example."),
        ("Keys", "What is a row in a table?", "What is the difference between a primary key and a foreign key?", "What are composite keys and when would you use one?"),
        ("Aggregation", "What does COUNT do?", "What is the difference between WHERE and HAVING?", "How would you find the second highest salary in each department?"),
        ("Indexes", "What is a query?", "What is an index and why is it useful?", "When can an index make things slower?"),
        ("Normalization", "What is duplicate data?", "What is normalization? Explain 1NF, 2NF and 3NF.", "When would you denormalize a database on purpose?"),
        ("Transactions", "What does saving data mean?", "What are ACID properties?", "Explain isolation levels and the problems each one prevents."),
    ],
    "hr": [
        ("Introduction", "Tell me a little about yourself.", "Walk me through your resume and your best project.", "What makes you different from other candidates for this role?"),
        ("Teamwork", "Do you like working in a team?", "Tell me about a time you worked in a team.", "Tell me about a time you disagreed with a teammate. How did you resolve it?"),
        ("Failure", "What is something you find difficult?", "What is your biggest weakness?", "Tell me about a time you failed. What did you learn?"),
        ("Pressure", "How do you plan your day?", "How do you handle deadlines?", "Tell me about a time you had to deliver under heavy pressure."),
        ("Motivation", "Why did you choose computer science?", "Why do you want to join our company?", "Where do you see yourself in 5 years, and how does this role fit?"),
    ],
}


def _topics(interview):
    return BANK.get(interview.role, BANK["python"])


def _question(interview, topic_index, difficulty):
    topics = _topics(interview)
    topic = topics[topic_index % len(topics)]
    return {
        "question": topic[1 + LEVELS.index(difficulty)],
        "topic": topic[0],
        "difficulty": difficulty,
    }


def _topic_index(interview, topic_name):
    for i, topic in enumerate(_topics(interview)):
        if topic[0] == topic_name:
            return i
    return 0


def first_question(interview):
    return _question(interview, 0, "medium")


def _score_answer(answer):
    words = len(answer.split())
    if words < 8:
        return 2
    if words < 25:
        return 5
    if words < 60:
        return 7
    return 9


def evaluate_and_next(interview, turn, is_last):
    score = _score_answer(turn.answer)
    result = {
        "score": score,
        "good_points": "[Fake AI] You answered the question directly." if score >= 5 else "[Fake AI] You made an attempt.",
        "missing_points": "[Fake AI] Add a concrete example." if score < 9 else "[Fake AI] Nothing major missing.",
        "ideal_answer": f"[Fake AI] A strong answer defines {turn.topic}, explains why it matters, and gives a short example.",
        "next_question": None,
    }
    if is_last:
        return result

    level = LEVELS.index(turn.difficulty) if turn.difficulty in LEVELS else 1
    index = _topic_index(interview, turn.topic)
    if score <= 4:
        # Weak answer: easier follow-up on the same topic (or next topic if already easy).
        if level == 0:
            result["next_question"] = _question(interview, index + 1, "easy")
        else:
            result["next_question"] = _question(interview, index, LEVELS[level - 1])
    elif score <= 7:
        result["next_question"] = _question(interview, index + 1, LEVELS[level])
    else:
        result["next_question"] = _question(interview, index + 1, LEVELS[min(level + 1, 2)])
    return result


def final_report(interview):
    turns = list(interview.answered_turns())
    weak = []
    for t in turns:
        if t.score is not None and t.score <= 5 and t.topic not in weak:
            weak.append(t.topic)
    return {
        "summary": "[Fake AI] This is a practice report made without the real AI. Longer, more detailed answers score higher.",
        "strengths": ["[Fake AI] You completed the full interview."],
        "improvements": ["[Fake AI] Give concrete examples.", "[Fake AI] Explain the 'why', not just the 'what'."],
        "weak_topics": weak[:4],
    }
