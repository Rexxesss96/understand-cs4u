# understand-cs4u

A study companion for computer science students, packaged as an
[Agent Skill](https://agentskills.io). It turns an AI assistant into a
tutor that explains step by step, checks that you understood, and guides
you through assignments without doing them for you.

It was built by a master's student in software engineering, from the
way he actually studies: plain words, one part at a time, real examples,
and exam-style questions.

## What it does

| You want to... | What the skill does |
|---|---|
| read code, a query or a notation (SQL, Cypher, MongoDB, Spark, MapReduce, UML, grammars, contracts...) | starts from what it does and a tiny sample of the data, then reads it in the order it runs, traces it by hand and shows the traps |
| understand a concept or study a lecture | maps the slides, explains each part from the problem it solves, gives examples, stops for your questions, then quizzes you |
| solve an exercise or an exam question | what is asked, what is given, a plan in words, then the solution built together one step at a time, plus a wrong approach and why it fails |
| do an assignment to hand in | reads the assignment and the starter code, makes a requirements checklist and a plan, then guides you with hints, never with the solution |
| understand a whole project | a commented repository tree with a reading order, then each file with real code excerpts (optionally as an HTML guide) |

Rules that always apply: reply in your language, define every new term
the first time, stop after each part, never invent facts, and never
write work you must hand in.

## Repository structure

```
understand-cs4u/                  the repository
├── README.md
├── ROADMAP.md
├── LICENSE                       MIT
└── understand-cs4u/              the skill (this is the folder to install)
    ├── SKILL.md                  rules and modules
    ├── references/
    │   ├── reading-guides.md     how to read each language and notation
    │   ├── templates.md          course context, course notes, assignment plan
    │   └── project-guide.md      how to build the HTML code guide
    └── scripts/
        └── build_code_guide.py   builds the HTML code guide (Python 3, no packages)
```

## Install

First get the files:

```bash
git clone https://github.com/Rexxesss96/understand-cs4u.git
```

### Claude (claude.ai and the desktop app)

Zip the inner `understand-cs4u/` folder (the one with `SKILL.md` inside)
and upload it in the Skills section of the settings. Then start a new
chat.

### Claude Code

Copy the skill folder into your personal skills folder:

```bash
mkdir -p ~/.claude/skills
cp -r understand-cs4u/understand-cs4u ~/.claude/skills/
```

### Codex (CLI, IDE extension, app)

Copy the skill folder into your personal skills folder:

```bash
mkdir -p ~/.agents/skills
cp -r understand-cs4u/understand-cs4u ~/.agents/skills/
```

To use it only inside one project, copy it to `.agents/skills/` in that
project instead. Restart Codex if the skill does not appear.

## Use

You do not need to name the skill. Ask as you would ask a tutor:

- "I don't understand this query, can you explain it?" (then paste it)
- "Let's study lecture 5, the slides are in the Slides folder."
- "Help me with this assignment: here is the text and the starter code."
- "Explain this project to me, I have an oral exam on it next week."

To call it explicitly: in Codex type `$understand-cs4u` (or run
`/skills`); in Claude, mention "use the understand-cs4u skill".

The skill works best when it can read your course files: open the chat
or the agent inside your course folder, or attach the files.

## Contributing

Issues and pull requests are welcome, especially new reading guides in
`references/reading-guides.md` for languages and notations that are
missing.

## License

MIT
