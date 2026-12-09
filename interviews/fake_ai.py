"""
Fake AI used when FAKE_AI=True. Costs nothing and needs no API key.

It follows the same adaptive rules as the real AI:
  - score 0-4  -> easier question on the same topic
  - score 5-7  -> new topic, same difficulty
  - score 8-10 -> harder question
The "score" is based on how long the answer is, so you can test both paths:
a one-line answer scores low, a detailed paragraph scores high.

Question kinds: "concept" (theory), "output" (what does this code print?) and
"coding" (write a function or query). The kind of each question is decided by
Interview.planned_kind(), not by the AI.

Each topic is: (topic name, easy, medium, hard).
Each level is either "question text" or ("question text", "code snippet").
"""

LEVELS = ["easy", "medium", "hard"]

CONCEPT = {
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

OUTPUT = {
    "python": [
        ("List references",
         ("What does this code print?", "nums = [1, 2, 3]\nprint(nums[-1])"),
         ("What does this code print, and why?", "a = [1, 2]\nb = a\nb.append(3)\nprint(a)"),
         ("What does this code print, and why?", "def add(item, bucket=[]):\n    bucket.append(item)\n    return bucket\n\nprint(add(1))\nprint(add(2))")),
        ("Strings and slicing",
         ("What does this code print?", "word = \"python\"\nprint(word[0:3])"),
         ("What does this code print, and why?", "s = \"hello\"\nprint(s[::-1])\nprint(s * 2)"),
         ("What does this code print, and why?", "x = 10\ndef show():\n    print(x)\n    x = 5\nshow()")),
    ],
    "web": [
        ("JavaScript types",
         ("What does this JavaScript print?", "console.log(typeof \"5\");"),
         ("What does this JavaScript print, and why?", "console.log(\"5\" + 3);\nconsole.log(\"5\" - 3);"),
         ("What does this JavaScript print, and why?", "for (var i = 0; i < 3; i++) {\n  setTimeout(() => console.log(i), 0);\n}")),
        ("Equality",
         ("What does this JavaScript print?", "console.log(2 === 2);"),
         ("What does this JavaScript print, and why?", "console.log(0 == \"0\");\nconsole.log(0 === \"0\");"),
         ("What does this JavaScript print, and why?", "console.log(0.1 + 0.2 === 0.3);")),
    ],
    "data": [
        ("Pandas output",
         ("What does this code print?", "import pandas as pd\ns = pd.Series([4, 5, 6])\nprint(s.sum())"),
         ("What does this code print, and why?", "import pandas as pd\ndf = pd.DataFrame({\"a\": [1, 2, None]})\nprint(df[\"a\"].mean())"),
         ("What does this code print, and why?", "import pandas as pd\ndf = pd.DataFrame({\"city\": [\"Delhi\", \"Pune\", \"Delhi\"], \"sales\": [10, 20, 30]})\nprint(df.groupby(\"city\")[\"sales\"].sum())")),
        ("Python for data",
         ("What does this code print?", "marks = [70, 80, 90]\nprint(len(marks))"),
         ("What does this code print, and why?", "marks = [70, 80, 90]\nprint(sum(marks) / len(marks))"),
         ("What does this code print, and why?", "data = {\"a\": 1, \"b\": 2}\nprint({v: k for k, v in data.items()})")),
    ],
    "sql": [
        ("Query output",
         ("Table students(name, marks) has rows: ('Asha', 80), ('Ravi', 60). What does this query return?", "SELECT name FROM students WHERE marks > 70;"),
         ("Table orders(id, city) has rows: (1,'Delhi'), (2,'Pune'), (3,'Delhi'). What does this query return?", "SELECT city, COUNT(*) FROM orders\nGROUP BY city;"),
         ("Table emp(name, bonus) has rows: ('A', 100), ('B', NULL), ('C', 200). What does this query return, and why?", "SELECT COUNT(*), COUNT(bonus), AVG(bonus)\nFROM emp;")),
        ("Join output",
         ("Table a has ids 1, 2. Table b has ids 2, 3. How many rows does this return?", "SELECT * FROM a\nINNER JOIN b ON a.id = b.id;"),
         ("Table a has ids 1, 2. Table b has ids 2, 3. What does this return?", "SELECT a.id, b.id FROM a\nLEFT JOIN b ON a.id = b.id;"),
         ("Table a has ids 1, 1, 2. Table b has ids 1, 1. How many rows does this return, and why?", "SELECT * FROM a\nJOIN b ON a.id = b.id;")),
    ],
}

CODING = {
    "python": [
        ("Lists", "Write a function that returns the largest number in a list, without using max().",
         "Write a function that removes duplicates from a list but keeps the original order.",
         "Write a function that returns the first non-repeating character in a string, or None."),
        ("Strings", "Write a function that counts the vowels in a string.",
         "Write a function that checks if a string is a palindrome, ignoring spaces and case.",
         "Write a function that checks if two strings are anagrams in O(n) time."),
    ],
    "web": [
        ("JavaScript", "Write a JavaScript function that reverses a string.",
         "Write a JavaScript function that returns only the even numbers from an array, using filter().",
         "Write a debounce function in JavaScript."),
        ("React", "Write a React component that shows 'Hello, {name}' using a name prop.",
         "Write a React counter component with + and - buttons.",
         "Write a React hook useFetch(url) that returns { data, loading, error }."),
    ],
    "data": [
        ("Pandas", "Write pandas code to read 'sales.csv' and show the first 5 rows.",
         "Write pandas code to drop duplicate rows and fill missing 'age' values with the median.",
         "Given a DataFrame with 'date' and 'revenue', write pandas code to get total revenue per month."),
        ("Python logic", "Write a function that returns the average of a list of numbers.",
         "Write a function that counts how many times each word appears in a sentence.",
         "Write a function that returns the top 3 most frequent items in a list."),
    ],
    "sql": [
        ("Queries", "Table employees(id, name, salary). Write a query to show all employees with salary above 50000.",
         "Table employees(id, name, dept, salary). Write a query to find the average salary per department.",
         "Table employees(id, name, dept, salary). Write a query to find the second highest salary in each department."),
        ("Joins", "Tables customers(id, name) and orders(id, customer_id). Write a query to list customer names with their order ids.",
         "Tables customers(id, name) and orders(id, customer_id). Write a query to find customers who have never ordered.",
         "Table orders(id, customer_id, order_date). Write a query to find customers who ordered on 3 or more different days."),
    ],
}

# ---------- Java, C / C++ and JavaScript tracks ----------

CONCEPT["java"] = [
    ("OOP", "What is a class and an object in Java?", "Explain the four pillars of OOP with Java examples.", "What is the difference between an abstract class and an interface in Java 8 and later?"),
    ("Strings", "What is a String in Java?", "Why are Strings immutable in Java?", "What is the String pool, and how does intern() work?"),
    ("Collections", "What is an ArrayList?", "What is the difference between ArrayList and LinkedList?", "How does a HashMap work internally?"),
    ("Exceptions", "What is an exception?", "What is the difference between checked and unchecked exceptions?", "How does try-with-resources work?"),
    ("JVM", "What is the JVM?", "What is the difference between JDK, JRE and JVM?", "How does garbage collection work in Java?"),
    ("Keywords", "What does the static keyword mean?", "What is the difference between final, finally and finalize?", "What does volatile do, and when would you use it?"),
]
CONCEPT["cpp"] = [
    ("Pointers", "What is a pointer?", "What is the difference between a pointer and a reference in C++?", "What is a dangling pointer, and how do you avoid it?"),
    ("Memory", "What is memory in a program?", "What is the difference between malloc/free and new/delete?", "Explain stack vs heap memory, with an example of a memory leak."),
    ("OOP in C++", "What is a class in C++?", "What is a virtual function?", "Explain the rule of three (or five) in C++."),
    ("C basics", "What is the difference between C and C++?", "What does the static keyword do in C?", "What is undefined behaviour? Give two examples."),
    ("Arrays and strings", "What is an array?", "How are strings stored in C?", "Why is gets() dangerous, and what should you use instead?"),
]
CONCEPT["javascript"] = [
    ("Variables", "What is a variable in JavaScript?", "What is the difference between var, let and const?", "Explain hoisting and the temporal dead zone."),
    ("Closures", "What is a function in JavaScript?", "What is a closure? Give an example.", "How can closures cause memory leaks?"),
    ("Async", "What does asynchronous mean?", "What is a Promise?", "Explain the event loop, microtasks and macrotasks."),
    ("DOM", "What is the DOM?", "What is event bubbling?", "What is event delegation, and why is it useful?"),
    ("this keyword", "What is an object in JavaScript?", "How does 'this' work in normal vs arrow functions?", "What do call, apply and bind do?"),
]

OUTPUT["java"] = [
    ("String comparison",
     ("What does this Java code print?", "String s = \"Java\";\nSystem.out.println(s.length());"),
     ("What does this Java code print, and why?", "String a = \"hi\";\nString b = \"hi\";\nString c = new String(\"hi\");\nSystem.out.println(a == b);\nSystem.out.println(a == c);\nSystem.out.println(a.equals(c));"),
     ("What does this Java code print, and why?", "int x = 5;\nx = x++ + ++x;\nSystem.out.println(x);")),
    ("Java arithmetic",
     ("What does this Java code print?", "System.out.println(7 / 2);"),
     ("What does this Java code print, and why?", "System.out.println(1 + 2 + \"3\");\nSystem.out.println(\"1\" + 2 + 3);"),
     ("What does this Java code print, and why?", "Integer a = 127, b = 127;\nInteger c = 128, d = 128;\nSystem.out.println(a == b);\nSystem.out.println(c == d);")),
]
OUTPUT["cpp"] = [
    ("C operators",
     ("What does this C code print?", "#include <stdio.h>\nint main() {\n    int a = 10, b = 3;\n    printf(\"%d\", a % b);\n    return 0;\n}"),
     ("What does this C code print, and why?", "#include <stdio.h>\nint main() {\n    int i = 5;\n    printf(\"%d \", i++);\n    printf(\"%d\", i);\n    return 0;\n}"),
     ("What does this C code print, and why?", "#include <stdio.h>\nint main() {\n    int x = 0;\n    if (x = 5)\n        printf(\"yes\");\n    else\n        printf(\"no\");\n    return 0;\n}")),
    ("Pointers",
     ("What does this C code print?", "#include <stdio.h>\nint main() {\n    int a = 7;\n    int *p = &a;\n    printf(\"%d\", *p);\n    return 0;\n}"),
     ("What does this C code print, and why?", "#include <stdio.h>\nint main() {\n    int arr[] = {10, 20, 30};\n    int *p = arr;\n    printf(\"%d\", *(p + 2));\n    return 0;\n}"),
     ("What does this C code print, and why?", "#include <stdio.h>\nvoid change(int x) { x = 100; }\nint main() {\n    int a = 1;\n    change(a);\n    printf(\"%d\", a);\n    return 0;\n}")),
]
OUTPUT["javascript"] = [
    ("Hoisting and async",
     ("What does this JavaScript print?", "let a = [1, 2, 3];\nconsole.log(a.length);"),
     ("What does this JavaScript print, and why?", "console.log(x);\nvar x = 5;"),
     ("What does this JavaScript print, and why?", "console.log(\"A\");\nsetTimeout(() => console.log(\"B\"), 0);\nPromise.resolve().then(() => console.log(\"C\"));\nconsole.log(\"D\");")),
    ("JavaScript types",
     ("What does this JavaScript print?", "console.log(typeof 42);"),
     ("What does this JavaScript print, and why?", "console.log([1, 2] + [3]);\nconsole.log(typeof null);"),
     ("What does this JavaScript print, and why?", "const obj = { a: 1 };\nconst copy = obj;\ncopy.a = 2;\nconsole.log(obj.a);")),
]

CODING["java"] = [
    ("Arrays", "Write a Java method that returns the sum of an int array.",
     "Write a Java method that reverses an int array in place.",
     "Write a Java method that finds the second largest number in an int array."),
    ("Strings", "Write a Java method that counts the vowels in a String.",
     "Write a Java method that checks if a String is a palindrome.",
     "Write a Java method that returns the first non-repeating character in a String, using a HashMap."),
]
CODING["cpp"] = [
    ("Numbers", "Write a C function that returns the factorial of n.",
     "Write a C function that checks if a number is prime.",
     "Write a C function that swaps two integers using pointers."),
    ("Strings", "Write a C function that returns the length of a string without using strlen().",
     "Write a C function that reverses a string in place.",
     "Write a C++ function that counts how many times each character appears in a string."),
]
CODING["javascript"] = [
    ("Arrays", "Write a JavaScript function that returns the sum of an array using reduce().",
     "Write a JavaScript function that removes duplicates from an array.",
     "Write a JavaScript function that flattens a nested array like [1, [2, [3]]]."),
    ("Functions", "Write a JavaScript function that capitalizes the first letter of a string.",
     "Write a JavaScript function that returns a Promise which resolves after n milliseconds.",
     "Write a once(fn) function in JavaScript that lets fn run only one time."),
]


BANKS = {"concept": CONCEPT, "output": OUTPUT, "coding": CODING}


def _topics(interview, kind):
    bank = BANKS.get(kind, CONCEPT)
    return bank.get(interview.role) or CONCEPT.get(interview.role) or CONCEPT["python"]


FOCUS_TEMPLATES = {
    "concept": ["What is {t}? Explain it simply.", "Explain {t} with a real example.", "What are common mistakes or edge cases with {t}?"],
    "output": ["Write a tiny example that uses {t} and say what it prints.", "Show a short code example of {t} and explain its output.", "Show a tricky example of {t} and explain the surprising output."],
    "coding": ["Write a short function or query that uses {t}.", "Solve a small real problem using {t}. Write the code.", "Write code that uses {t} and handles edge cases."],
}


def _question(interview, kind, topic_index, difficulty):
    if interview.focus_topic:
        # Focus mode: every question is about the chosen topic.
        text = FOCUS_TEMPLATES.get(kind, FOCUS_TEMPLATES["concept"])[LEVELS.index(difficulty)]
        return {
            "question": text.format(t=interview.focus_topic),
            "code": "",
            "kind": kind,
            "topic": interview.focus_topic,
            "difficulty": difficulty,
        }
    if kind != "concept" and interview.role not in BANKS[kind]:
        kind = "concept"
    topics = _topics(interview, kind)
    topic = topics[topic_index % len(topics)]
    level = topic[1 + LEVELS.index(difficulty)]
    text, code = (level, "") if isinstance(level, str) else level
    return {"question": text, "code": code, "kind": kind, "topic": topic[0], "difficulty": difficulty}


def first_question(interview):
    # Start each new interview on a different topic, so practice doesn't repeat.
    earlier = interview.user.interviews.filter(role=interview.role).count() if interview.user_id else 0
    return _question(interview, interview.planned_kind(1), earlier, "medium")


def _score_answer(answer):
    words = len(answer.split())
    if words < 8:
        return 2
    if words < 25:
        return 5
    if words < 60:
        return 7
    return 9


def _topic_index(interview, kind, topic_name):
    for i, topic in enumerate(_topics(interview, kind)):
        if topic[0] == topic_name:
            return i
    return 0


def evaluate_and_next(interview, turn, is_last):
    score = _score_answer(turn.answer)
    if turn.kind == "concept":
        ideal = f"[Fake AI] A strong answer defines {turn.topic}, explains why it matters, and gives a short example."
    else:
        ideal = "[Fake AI] A strong answer gives the correct result and explains each step of the code."
    result = {
        "score": score,
        "good_points": "[Fake AI] You answered the question directly." if score >= 5 else "[Fake AI] You made an attempt.",
        "missing_points": "[Fake AI] Add a concrete example." if score < 9 else "[Fake AI] Nothing major missing.",
        "ideal_answer": ideal,
        "next_question": None,
    }
    if is_last:
        return result

    next_kind = interview.planned_kind(turn.number + 1)
    level = LEVELS.index(turn.difficulty) if turn.difficulty in LEVELS else 1
    # How many earlier questions used this kind? Used to rotate to a new topic.
    seen = interview.turns.filter(kind=next_kind).count()

    if score <= 4:
        easier = LEVELS[max(level - 1, 0)]
        if next_kind == turn.kind and level > 0:
            # Weak answer: easier follow-up on the same topic.
            index = _topic_index(interview, turn.kind, turn.topic)
            result["next_question"] = _question(interview, next_kind, index, easier)
        else:
            result["next_question"] = _question(interview, next_kind, seen, easier)
    elif score <= 7:
        result["next_question"] = _question(interview, next_kind, seen, LEVELS[level])
    else:
        result["next_question"] = _question(interview, next_kind, seen, LEVELS[min(level + 1, 2)])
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
