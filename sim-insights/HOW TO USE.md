# How to use Sim Insights

Sim Insights is a dashboard for all LOF simulations. For each simulation it shows:
- what the simulation models
- how it is built
- who worked on it
- how it ranks
- what needs fixing

All of this is read from the simulation files, the SCORM zips, `data/projects.js` and git history.

To change or extend Insights, see `HOW TO MAINTAIN.md`.

## Two copies

| Copy | Address | When it updates |
|---|---|---|
| **Online** | `https://laboffuture.github.io/LOF_SIMULATIONS/insights/`, or the **Sim Insights** button on the gallery | GitHub Actions rebuilds it on every push to `main`. The new data is live a few minutes after the push. An open page checks for a new version every minute and reloads its data by itself. |
| **Local** | `Sim Insights.bat` in this folder | Rebuilds a few seconds after a file changes, before anything is pushed. |

Both copies show the same thing. Use the local copy to see the effect of a change before you push it.

## Open the online copy

- Open the gallery and click **Sim Insights** at the top right. It opens in the same tab.
- **Live pages** at the top right of Insights goes back to the gallery.

Nothing needs to be installed.

## Open the local copy

You need Python 3, any recent version. Node.js is optional; it is only used for the script syntax check.

- **File Explorer:** double-click `Sim Insights.bat` in this folder.
- **VS Code:** press Ctrl+Shift+P, choose **Run Task**, then **Open Sim Insights**. This only works where `.vscode/tasks.json` has been set up. That folder is not in git, so each computer needs its own copy. Double-clicking the `.bat` file inside VS Code only opens it as text.
- **Desktop shortcut:** use it where one has been made. Shortcuts are not part of the repo.

The browser opens the dashboard after a moment, and no console window stays open. The status in the top bar reads **Live** with a green dot.

When you close the browser tab, the background helper stops by itself about 75 seconds later.

## Status in the top bar

| Status | Meaning |
|---|---|
| **Updated 2026-12-15 11:22** | Online copy. The date and time are when GitHub last rebuilt it, in IST. |
| **Live** (green) | Local copy through `Sim Insights.bat`. Updates by itself. |
| **Reconnecting** | The local copy lost its helper for a moment. Wait a few seconds. |
| **Not live** / **Server stopped** | The local helper has stopped, for example after the computer slept. Double-click `Sim Insights.bat` again. The open page keeps its data. |
| **Snapshot 2026-12-15 11:22** | `index.html` was opened directly, or through another web server such as a VS Code preview. It shows the data from the last build and does not update. |
| **No data yet** | No build has run on this computer yet. Double-click `Sim Insights.bat` once. |
| **Offline** / **Could not load** | The online copy could not reach the site. Check the internet connection and reload. |

## Top bar controls

| Control | What it does |
|---|---|
| **Overview, Simulations, Technology, Team, Checks** | Switch views. |
| **Simple / Technical** | Changes how things are explained. **Simple** uses plain language. **Technical** adds formulas, library versions, byte counts and code evidence. It is hidden on Overview and Team, where it changes nothing. The browser remembers your choice. |
| **Terms** | A short glossary of words used in the dashboard, such as WebGL, three.js, CDN, SCORM and commit. |
| **Live pages** | Back to the simulation gallery. |
| **Sun/moon button** | Switches light and dark theme. The gallery uses the same setting, so changing it in one place changes both. Light is the default. |

## Views

### Overview

- **Totals:** number of simulations, the count per area (aerospace · robotics · space), total file size, lines of code, commits and contributors.
- **Strongest builds:** the top 6 simulations by overall score.
- **Needs attention:** check results grouped by problem. Click one to open Checks.
- **Heaviest files:** the 6 largest simulations. Each bar is split into code, images, fonts, sound and 3D models.
- **Latest changes:** the 6 most recent commits that touched a simulation. Click one to open that simulation's history.

### Simulations

The list is on the left and the selected simulation is on the right.

**Search** matches these, and every word you type must match:
- the name, description and area
- the note summary
- library names and contributor names
- build tags (React, 3D, 2D, sound)

**Area chips:** All, Aerospace, Robotics, Space.

**Sort by:**
- **Rank** (overall score)
- **Name**
- **Largest file**
- **Recently changed** (last commit date)

**Filter:**
- **3D** (uses three.js)
- **2D only**
- **React**
- **Sound** (Web Audio or recorded sound)
- **Works offline** (no CDN)
- **Critical mistakes**

Use the **Up/Down arrow keys** in the list to move between simulations.

**Open simulation** opens the simulation in a new tab.

Each simulation has four tabs:

**Inside the sim** is a hand-written note, made by reading the simulation's code. It has:
- a summary
- the model, step by step. Technical mode adds the formula or code behind each step.
- what each control changes
- what the model leaves out
- teaching points
- implementation notes

Two kinds of message can appear here instead of, or above, the note:
- **The simulation has changed since this analysis was written.** The simulation file changed after the note was last stamped. Some numbers in the note may be wrong. `HOW TO MAINTAIN.md` explains how to fix it.
- **Note needs to be created.** No note exists for this simulation yet. The box shows the file to create, the format (with a **Copy** button) and the command to run. It disappears once the note is added and the build has run.

**How it's built:**
- a summary in plain words (Simple) or the build details (Technical)
- languages and libraries with versions
- file size by type: code, images, fonts, sound, 3D models
- feature tags such as 3D, shaders, sound, touch and keyboard

**People and history:**
- first added (date and person), last changed, number of commits
- SCORM package status and size
- contributors, by number of commits
- the 6 most recent commit messages

Git records who saved a change. That is not always the person who designed it.

**Scores and checks:** the five scores, the overall score, and the check results for this simulation (see Scores and Checks below).

### Technology

The left side lists groups. Click a row to see which simulations use it:

- **Summary:**
  - languages (HTML, CSS, JavaScript, GLSL) with byte counts and shares
  - libraries with versions and how they are loaded
  - project tooling
  - practices found across all simulations
- **Languages:** the simulations with the most code in each language.
- **How they draw:** three.js/WebGL, Canvas 2D, GLSL shaders, inline SVG.
- **How they are written:** plain JavaScript or React.
- **What they use:** sound, saved settings, touch, keyboard, reduced motion.
- **What they carry:** Google Fonts, embedded fonts, images and 3D models, CDN dependency.
- **Browser features:** browser APIs found in the code.
- **Practices found:** coding practices detected in the code. Technical mode shows the matching line of code for each simulation as evidence.

### Team

- One entry per person, with commit count, active dates and number of simulations.
- Click a person to see:
  - the simulations they first added
  - the simulations they also worked on
  - the number of name variants merged into this entry
- The bar chart shows commits per month for the whole project.

People who committed under different names or emails are merged into one entry. `HOW TO MAINTAIN.md` explains how to add someone.

### Checks

- The top line shows when the automatic checks last ran, and the count of **critical** mistakes and **improvements**.
- **Critical mistakes:** things that are broken for learners now.
- **Improvements you can make:** things worth fixing that do not break the simulation.
- In both lists, each problem is shown with the simulations it affects. Click a simulation to open its Scores and checks tab.
- **Check results** is a table of every rule with pass/fail and where the result came from:
  - **Build:** the automatic run when Insights was rebuilt
  - **Browser:** a manual run from this browser

**Run checks now** downloads every simulation file from the site this page is served from and re-checks it in your browser. It takes a few seconds and needs internet access when used online. It is disabled when the page is opened as a file.

This manual run adds two rules the build cannot check:
- **Does not open:** the file did not load.
- **Changed since the last build:** the file on the site differs from the file the build read.

Its results replace the build results for the rules it covers until you reload the page.

| Rule | Type | Fails when |
|---|---|---|
| Does not open | Critical | The file could not be loaded (manual run only). |
| Script errors | Critical | An inline script does not parse. |
| Missing files | Critical | A relative `src`/`href` points to a file that does not exist. |
| Gallery link to a missing simulation | Critical | A `data/projects.js` card links to a file that does not exist. |
| Blocked insecure links | Critical | Something is loaded over `http://`. |
| Left-over debugger | Critical | A `debugger` statement is in the code. |
| SCORM package out of date | Critical | The zip is missing, cannot be opened, is missing files, or its `index.html` differs from the simulation. |
| LMS package needs the internet | Critical | three.js loads from a CDN and the zip has no copy of it. |
| Changed since the last build | Improvement | The file on the site differs from the build (manual run only). |
| Large files | Improvement | The file is over 1.5 MB. |
| Needs the internet to start | Improvement | three.js loads from a CDN when the file is opened on its own. The zip carries a copy. |
| Hard for some learners to use | Improvement | The accessibility score is under 3. |
| Ignores reduce-motion | Improvement | There is no `prefers-reduced-motion` rule. |
| Images without descriptions | Improvement | An `<img>` has no `alt`. |
| Repeated element ids | Improvement | The same `id` is used twice. |
| Missing page basics | Improvement | `<html lang>`, the viewport tag or `<title>` is missing. |
| Debug messages left in | Improvement | There are more than 3 `console.log` calls. |
| Not in the gallery | Improvement | `data/projects.js` does not link to the simulation. |
| Inside-the-sim note out of date | Improvement | The simulation changed after its note was stamped. |
| Missing help steps | Improvement | No How to Use steps were found in the help panel. |
| Barely revised | Improvement | One or two commits touch the simulation or its zip. |

## Scores

Each simulation gets five scores out of 10. They are combined into an overall score, and rank comes from the overall score.

| Score | Weight | Based on |
|---|---|---|
| Depth | 30% | Lines of code on a log scale, plus three.js, shaders and Web Audio. |
| Interaction | 20% | Pointer, touch and keyboard input, 3D camera or canvas, sound, saved settings. |
| Accessibility | 20% | ARIA attributes, reduced-motion support, `@media` rules, touch, shared mobile rules, help. |
| Lightness | 15% | Half download size: the zipped SCORM package (smaller is better), −1 if the package needs the internet, +0.5 for embedded fonts. Half running cost: for 3D sims, a pixel budget, a 60 fps cap, graphics-reset recovery and a capped pixel ratio; 2D sims are cheap to draw and score high. |
| Maturity | 15% | Commits to the simulation or its zip, plus use of the shared LOF help and theme. |

The scores compare simulations with each other. They are not a grade of teaching quality.

## Links to a view

The address changes as you move around, so you can bookmark or share a view:

| View | Add to the end of the Insights address |
|---|---|
| Overview | `#overview` |
| One simulation | `#sims/aerospace/RCPlane` (category folder / simulation folder) |
| Technology | `#tech` |
| Team | `#team` |
| Checks | `#checks` |

## If something looks wrong

| You see | Do this |
|---|---|
| The online copy does not show your latest push | Wait a few minutes. Then check the **Actions** tab on GitHub: the "Deploy to GitHub Pages" run must succeed. |
| The local copy shows **Snapshot** instead of **Live** | Double-click `Sim Insights.bat`. |
| **Not live** | Double-click `Sim Insights.bat`. |
| Nothing opens | Check that Python is installed (`python --version`). Errors are written to `server.log` in this folder. |
| The address shows `:8766` or a higher port | Normal. Port 8765 was in use, so the next free port (up to 8775) was used. |
| The Checks line says "syntax check skipped: Node.js not found" | Install Node.js to get the Script errors rule in the local copy. The online copy always has it. |
| A person appears twice on Team | Add them to the same-person list (see `HOW TO MAINTAIN.md`). |
