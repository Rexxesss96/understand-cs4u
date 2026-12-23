# Project guide: building the HTML guide

The script `scripts/build_code_guide.py` turns a short JSON description
of a project into one HTML page: the repository tree on the left, and for
each file its explanation with real code excerpts on the right. The
excerpts are copied from the files by the script, so they cannot be
mistyped or invented.

Requirements: Python 3, no extra packages. The page loads syntax
highlighting from a CDN; without internet it still works, in plain text.

## Steps

1. List the files of the project and choose which ones matter. Put
   config files for git or the editor in the tree with `"ignore": true`.
   Leave out dependencies and generated folders (node_modules, .venv,
   build output) entirely.
2. Decide the reading order: usually README, entry point, shared
   configuration, then the main flow, then infrastructure.
3. For each important file, choose 2 to 6 sections: the parts that
   carry the logic. Each section is cut out of the file with a start
   marker and an end marker (text found in the first and in the first
   line after the section). Use several parts to skip boring lines; the
   page shows `...` between them.
4. Write the explanations in plain words, in the user's language.
5. Run:

   ```bash
   python3 scripts/build_code_guide.py guide.json path/to/project guide.html
   ```

   The script stops with a clear message if a marker is not found: fix
   the marker and run it again.
6. Open the page yourself if you can, then give it to the user.

## JSON format

```json
{
  "title": "Code guide: my-project",
  "root": "my-project/",
  "labels": {"overview": "Overview", "reading_order": "Reading order",
             "lines": "lines", "step": "step", "of": "of",
             "start": "Start", "ignore": "you can ignore it"},
  "overview_title": "How to read this project",
  "overview_text": "One paragraph on what the project does.",
  "overview_diagram": "main.py --> a.py --> b.py",
  "files": [
    {
      "path": "main.py",
      "order": 2,
      "short": "entry point: runs the three steps",
      "what": "What the file does, in two sentences.",
      "io": [["Receives", "..."], ["Produces", "..."], ["Uses", "a.py"]],
      "lang": "python",
      "note": "Optional tip shown at the end of the file.",
      "sections": [
        {
          "title": "The steps in order",
          "text": "Plain explanation of this excerpt.",
          "parts": [["STEPS = [", "if __name__"]]
        }
      ]
    },
    {"path": ".gitignore", "ignore": true, "short": "tells git which files not to save"}
  ]
}
```

- `order`: position in the reading order; files with order 0 or
  `"ignore": true` are listed but not numbered.
- `parts`: a list of `[start, end]`. `start` is text in the first line of
  the excerpt; `end` is text in the first line after it, or `null` to go
  to the end of the file. Each marker is searched from the line after the
  previous part, so the same marker can be reused further down.
- `lang`: a highlight.js language name (python, java, javascript, scala,
  sql, yaml, json, bash, dockerfile, haskell...). Leave it empty for
  plain text.
- `labels`: optional; translate them to the user's language.
- A file without `sections` only shows its description (good for README
  or files explained in one sentence).
