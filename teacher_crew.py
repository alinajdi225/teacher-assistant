"""Teacher Assistant Crew.

Reads a teacher's notes (from a .txt file or typed directly) and runs a crew of
three agents, one after the other:

  1. Lesson Planner      -> a structured lesson plan
  2. Quiz Designer       -> quizzes with an answer key, based on the plan
  3. Teaching Coach      -> practical suggestions on how to teach it

Each result is saved as a Markdown file in the outputs/ folder.
"""

from crewai import LLM, Agent, Crew, Process, Task

# Claude Opus 5.5 via CrewAI's native Anthropic provider.
# Note: no temperature here, the model rejects sampling parameters.
llm = LLM(model="anthropic/claude-opus-5-5", max_tokens=16000)


def build_crew(output_dir: str = "outputs") -> Crew:
    # ---------- Agents ----------
    lesson_planner = Agent(
        role="Lesson Planner",
        goal=(
            "Turn a teacher's raw notes into a clear, well-paced lesson plan "
            "that fits the subject and the students' level."
        ),
        backstory=(
            "You are an experienced curriculum designer who has written lesson "
            "plans for every subject: maths, languages, music, science, art and "
            "more. You think in learning objectives, time blocks and activities, "
            "and you never invent facts the notes don't support."
        ),
        llm=llm,
        verbose=True,
    )

    quiz_designer = Agent(
        role="Quiz Designer",
        goal=(
            "Write quizzes that check whether students reached the lesson's "
            "learning objectives, from easy recall to deeper understanding."
        ),
        backstory=(
            "You are an assessment specialist. You write fair, unambiguous "
            "questions in mixed formats and always include a correct, "
            "explained answer key. For maths you show worked solutions; for "
            "languages you test usage, not just definitions; for music you "
            "mix theory with listening or performance tasks."
        ),
        llm=llm,
        verbose=True,
    )

    teaching_coach = Agent(
        role="Teaching Coach",
        goal=(
            "Give the teacher concrete, practical advice on how to deliver this "
            "lesson so that every student can follow it."
        ),
        backstory=(
            "You are a veteran teacher and mentor. You know the misconceptions "
            "students typically have, how to keep a class engaged, and how to "
            "adapt a lesson for students who struggle or who finish early."
        ),
        llm=llm,
        verbose=True,
    )

    # ---------- Tasks ----------
    lesson_plan_task = Task(
        description=(
            "Here are the teacher's notes:\n\n"
            "---\n{notes}\n---\n\n"
            "Work out the subject, topic and likely student level from the notes "
            "(if the level isn't stated, say what you assumed). Then write a "
            "lesson plan for one lesson of about {duration}."
        ),
        expected_output=(
            "A Markdown lesson plan with these sections: Title; Subject, level "
            "and assumptions; Learning objectives (3-5, measurable); Materials; "
            "Lesson timeline (a table of time block, activity, what the teacher "
            "does, what students do); Key vocabulary or concepts; Homework or "
            "follow-up."
        ),
        agent=lesson_planner,
        output_file=f"{output_dir}/1_lesson_plan.md",
    )

    quiz_task = Task(
        description=(
            "Using the lesson plan and the original notes below, write two "
            "quizzes:\n"
            "  - A quick 5-question warm-up/exit quiz.\n"
            "  - A 10-question main quiz mixing formats (multiple choice, short "
            "answer, and at least one applied or creative question that fits "
            "the subject).\n"
            "Every question must map to one of the lesson's learning objectives.\n\n"
            "Original notes:\n---\n{notes}\n---"
        ),
        expected_output=(
            "Markdown with: Quiz 1 (exit quiz), Quiz 2 (main quiz), each "
            "question labelled with the objective it tests, and a separate "
            "Answer Key at the end with short explanations (worked solutions "
            "for any calculations)."
        ),
        agent=quiz_designer,
        context=[lesson_plan_task],
        output_file=f"{output_dir}/2_quizzes.md",
    )

    suggestions_task = Task(
        description=(
            "Read the lesson plan and the quizzes, and the original notes below. "
            "Advise the teacher on how to teach this lesson well.\n\n"
            "Original notes:\n---\n{notes}\n---"
        ),
        expected_output=(
            "Markdown with these sections: A strong opening hook; Common student "
            "misconceptions and how to address each; Engagement ideas (games, "
            "group work, real-life links); Differentiation (support for "
            "struggling students, extension for advanced ones); How to use the "
            "quizzes (when and how to give feedback); Pitfalls to avoid."
        ),
        agent=teaching_coach,
        context=[lesson_plan_task, quiz_task],
        output_file=f"{output_dir}/3_teaching_suggestions.md",
    )

    return Crew(
        agents=[lesson_planner, quiz_designer, teaching_coach],
        tasks=[lesson_plan_task, quiz_task, suggestions_task],
        process=Process.sequential,
        verbose=True,
    )
