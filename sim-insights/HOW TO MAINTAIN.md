# How to maintain Sim Insights

This is for whoever adds simulations, writes notes, or changes Insights itself. For using the dashboard, see `HOW TO USE.md`.

## How it works

1. `build.py` reads the repository:
   - `sims/<category>/<Folder>/*.html`
   - `scorm file/<category>/<Folder>.zip`
   - `data/projects.js`
   - `sim-insights/notes/*.json`
   - git history
2. From these it works out the facts, scores and checks for every simulation.
3. It writes two outputs:
   - `sim-insights/data.js`, the snapshot used by the local copy
   - `insights/` at the repo root, the online copy: `index.html`, `data.json` and `version.json`
4. **Online:** the GitHub Actions workflow `.github/workflows/deploy.yml` runs `python sim-insights/build.py` on every push to `main`, then publishes the whole repo, including the fresh `insights/`, to GitHub Pages.
5. **Local:** `serve.py` runs `build.py` again whenever a watched file changes and pushes the new data to open pages.

Nothing needs to be done by hand after a push. Adding, changing or removing a simulation, zip, catalog entry or note is picked up automatically.

## Requirements

| Where | Needs |
|---|---|
| Local | Python 3, standard library only. Node.js is optional: without it the "Script errors" rule is skipped. |
| GitHub | Nothing to install. The workflow sets up Python 3.12 and Node 20. |
| GitHub Pages | **Settings → Pages → Source** must be **GitHub Actions**. With "Deploy from a branch", `insights/` is never built and the online copy returns 404. |

## Files

| File | In git | What it is |
|---|---|---|
| `index.html` | yes | The dashboard page: layout, styles and all view code. The same file is used locally and online. |
| `build.py` | yes | Reads the repo and writes the data. Holds the scores, checks, technology and practice lists, and the same-person list. |
| `serve.py` | yes | Local helper on `127.0.0.1`, port 8765 (or the next free port up to 8775). Checks for changes every 1.5 s and stops 75 s after the last page closes. |
| `syntax.mjs` | yes | Script syntax check, run by `build.py` through Node. Parses inline scripts without running them. |
| `Sim Insights.bat` | yes | Starts `serve.py` without a console window and opens the browser. |
| `notes/<Folder>.json` | yes | Hand-written "Inside the sim" notes, one per simulation. |
| `HOW TO USE.md`, `HOW TO MAINTAIN.md` | yes | These docs. |
| `.gitignore` | yes | Keeps the generated files below out of git. |
| `data.js` | no | Local snapshot, made by every build. |
| `.check-cache.json` | no | Syntax results cached by file hash, so unchanged files are not checked again. |
| `.syntax-in.json`, `.syntax-out.json`, `data.js.tmp` | no | Temporary files during a build. |
| `server.log` | no | Errors from `serve.py`. |
| `../insights/` | no | The online copy. Listed in the root `.gitignore`; GitHub Actions builds it. |

## Commands

Run these from the `sim-insights` folder:

| Command | What it does |
|---|---|
| `python build.py` | One build. Prints the number of simulations and contributors, and whether `insights/` changed. |
| `python build.py --quiet` | Same, without the output. |
| `python build.py --stamp-notes` | Adds `simSha256` and `written` to every note that has no `simSha256` yet, then builds. |
| `python serve.py` | Local live copy; opens the browser. |
| `python serve.py --no-browser` | Local live copy, without opening a browser. |

## Adding a simulation

1. Put the file at `sims/<category>/<Folder>/<file>.html`. The category is `aerospace`, `robotics` or `space-astronomy`, and each folder holds one HTML file.
2. Add its card to `data/projects.js` with `url: "../sims/<category>/<Folder>/<file>.html"`. Insights takes the title, description and status from that entry. Without it the simulation shows the "Not in the gallery" improvement.
3. Add its SCORM package as `scorm file/<category>/<Folder>.zip`. Without it the simulation shows the "SCORM package out of date" critical check.
4. Write its note (see below).
5. Push. Insights updates on its own.

Folders under `sims/testing-dummies(do-not-commit/push to git)/` are always skipped.

## Removing a simulation

1. Delete the simulation folder.
2. Delete its card in `data/projects.js`. If you leave the card, the "Gallery link to a missing simulation" check fails.
3. Delete its zip.
4. Delete its note: a note with no matching simulation is ignored, but leaving it is untidy.

## Notes ("Inside the sim")

Each note is `notes/<Folder>.json`. It is matched to its simulation by the `sim` field, so the file name is only a convention.

```json
{
  "sim": "aerospace/Anemometer",
  "summary": "2-3 sentences: what the simulation models and what the learner does.",
  "model": [
    {"plain": "One step of the model in plain words.", "tech": "The formula or code behind it, e.g. v = u + a*t"}
  ],
  "controls": [
    ["Control name", "What it changes in the model, with units or range."]
  ],
  "leavesOut": ["Real-world effect the model ignores or simplifies."],
  "teaching": ["Point a teacher can make with this simulation."],
  "tech": ["Rendering, libraries or techniques used in the code."]
}
```

| Field | Shown as | Notes |
|---|---|---|
| `sim` | — | `<category>/<Folder>`, exactly as in the `sims` path. |
| `summary` | Lead paragraph | Plain text. |
| `model` | "How it works inside" / "The model" | `plain` is always shown. `tech` is shown only in Technical mode. Steps are numbered in order. |
| `controls` | "What the controls change" | Pairs of `[name, effect]`. Use the control's label as the simulation shows it. |
| `leavesOut` | What the simulation leaves out | One limitation per item. |
| `teaching` | Teaching ideas | One idea per item. |
| `tech` | Implementation notes | One fact per item. |
| `simSha256`, `written` | Out-of-date warning, date | Added by `--stamp-notes`. Do not type them by hand. |

Rules for writing a note:
- Take every fact from the simulation's code: constants, formulas, ranges, what each handler does.
- Do not copy the simulation's own help text.
- Check every number against the code, with units.
- Short, plain sentences. No marketing words.
- Keep the file UTF-8. Symbols such as `−`, `×` and `°` are fine.

**New note:**
1. When a simulation has no note, the dashboard shows "Note needs to be created" with this template and a **Copy** button.
2. Save the file in `notes/`.
3. Run `python build.py --stamp-notes`.
4. Commit the note.

**Updating a note after the simulation changed:**
1. The out-of-date warning appears on the simulation, and the "Inside-the-sim note out of date" check fails.
2. Re-read the code and correct the note.
3. Delete the `simSha256` line and run `python build.py --stamp-notes`. This records the new file hash and today's date.

The hash ignores line endings, so a Windows checkout and the Linux build on GitHub give the same result.

## Team names

Contributors come from `git log`. They are merged into one person in two ways:

1. **By full name.** Before comparing, brackets, anything after " - ", digits, dots and case are removed. For example, `Lochan S` and `Lochan S. (System Administrator …)` become one person.
2. **By the same-person list.** `SAME_PERSON` at the top of `build.py`:

```python
SAME_PERSON = [
    dict(names=("Lochan S", "Lochan Lalithya"), emails=("lochan@laboffuture.com",), machine=("trglof183160", "2026-09-16")),
    dict(names=("Shifana Mahaboob", "Shifana")),
    dict(names=("Gnanateja Katepalli", "Gnanateja")),
]
```

| Key | Meaning |
|---|---|
| `names` | Names for the same person. The **first** is the name shown in the dashboard. |
| `emails` | Commit emails that always mean this person. Optional. |
| `machine` | A shared computer login: the part of the email before `@` with only letters and digits, and the first date (`YYYY-MM-DD`) from which commits from it are this person's. Optional. |

To add someone, add one line and push.

Do not merge only by email. Some computers are shared, and the same email appears under different people.

## Changing the dashboard

| To change | Edit |
|---|---|
| Layout, colours, fonts, wording on screen | `index.html`. Light and dark colours are CSS variables at the top. Fonts: Orbitron (headings), Segoe UI (body), Consolas (code). |
| Score formulas | `score()` in `build.py`. Also update the descriptions in `FACTORS` in `index.html`. |
| Build checks | `checks()` in `build.py`. Each check has a level (`critical` or `improve`) and an area key. Add the area to `CHECK` in `index.html` with its title and its plain and technical descriptions. |
| Browser checks ("Run checks now") | `runChecks()` in `index.html`. The `BROWSER` list names the rules that a manual run replaces. |
| Browser features and practices | The `APIS` and `PRACTICES` lists in `build.py`: each is an id, a name, descriptions and a regex over the code. |
| Technology rows | `TECH` and `LANGS` in `index.html`. |
| Glossary | `GLOSS` in `index.html`. |
| Files that trigger a local rebuild | `signature()` in `build.py`. |
| Build time zone | `TZ: Asia/Kolkata` in `.github/workflows/deploy.yml`. Local builds use the computer's time zone. |

Write all on-screen text in short, plain words.

After any change:
1. Run `python build.py` and check the page locally with `Sim Insights.bat`.
2. Push.

`serve.py` reloads `build.py` by itself when it changes. Reload the browser tab after editing `index.html`.

## When the online copy is wrong

| Symptom | Cause and fix |
|---|---|
| `insights/` returns 404 | Pages source is not "GitHub Actions", or the last deploy failed. Check **Settings → Pages** and the **Actions** tab. |
| The time shown is old | The last workflow run failed or is still running. Open the Actions run and look at the "Build Sim Insights" step. |
| The simulations deployed but Insights did not update | "Build Sim Insights" has `continue-on-error: true`, so a build error does not block the site. Read that step's log, fix `build.py`, and push. |
| History or Team looks short | The checkout needs `fetch-depth: 0` (full history). It is set in `deploy.yml`; keep it. |
| Notes show as out of date online but not locally | The note was not stamped, or the simulation changed. Restamp it as described above. |
| The local copy differs from the online copy | The local copy includes changes that are not pushed. That is expected. |
