# Teacher Assistant Crew

A CrewAI crew of three Claude-powered agents that turns a teacher's notes into
ready-to-use class material.

| Agent | Output file |
|---|---|
| Lesson Planner | `outputs/1_lesson_plan.md` |
| Quiz Designer | `outputs/2_quizzes.md` (exit quiz, main quiz, answer key) |
| Teaching Coach | `outputs/3_teaching_suggestions.md` |

The agents run one after another. Each one sees the work of the agents before it.

## Setup

```powershell
py -3.13 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env    # then put your Anthropic API key in .env
```

## Run

```powershell
# notes from a txt file
python main.py notes\math_fractions.txt
python main.py notes\english_present_perfect.txt --duration "60 minutes"
python main.py notes\music_major_scale.txt --out outputs\music

# notes typed directly
python main.py --text "Grade 8 science: photosynthesis. Light + water + CO2 -> glucose + oxygen..."
```

Put your own notes in a `.txt` file in any format. Bullet points are fine.
