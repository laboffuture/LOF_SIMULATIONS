# How to use Sim Insights

Sim Insights is a one-screen dashboard about every LOF simulation: what it teaches, how it is built, who worked on it, how it ranks, and what needs attention. It reads the project folder on this computer and stays up to date by itself.

There are two copies:

- **Online:** `https://laboffuture.github.io/LOF_SIMULATIONS/insights/` (the **Sim Insights** button on the gallery). GitHub Actions rebuilds it on every push to `main`. An open page checks for a new version every minute.
- **On this computer:** the steps below. It rebuilds as soon as a file changes, before you push.

The code and the notes in this folder are in git. `data.js`, the caches and the log are generated and not committed.

## Open it

Double-click **`Sim Insights.bat`** in this folder **in Windows File Explorer**.

**Quickest:** double-click the **Sim Insights** shortcut on your desktop.

**In VS Code:** press **Ctrl+Shift+P**, type **Run Task** and press Enter, then choose **Open Sim Insights**. (Double-clicking the .bat in VS Code only opens it as text.)

Your browser opens the dashboard after a moment, and no window is left open. The top bar shows a green **Live** dot.

That is all. When you are done, close the browser tab. The helper in the background stops by itself about a minute later.

> You need Python installed (any recent version). Nothing else needs to be installed.

## Opening it in other ways

| How you open it | What you see |
|---|---|
| `Sim Insights.bat` | **Live**: updates on its own while you work |
| Double-clicking `index.html`, or previewing it in VS Code | **Snapshot** with a date: the numbers from the last time it ran live |

When you see a snapshot, double-click `Sim Insights.bat` to go live again.

## The tabs

- **Overview.** The big picture: how many sims there are, how many are 3D, the strongest builds, and how many need a fix.
- **Simulations.** A list on the left and a profile on the right.
  - Find sims with the search box, which looks through names, topics, packages and people.
  - **Sort** by rank, name, recently changed or largest file.
  - **Filter** to 3D, 2D only, React, sound, works offline or needs a fix.
  - Use the **Up/Down arrow keys** in the list to move between sims.
  - Each profile has four parts:
    - **Inside the sim:** an analysis written from the sim's code. It covers how the model works with worked numbers, what each control really changes, what the sim leaves out, and ideas for teaching. In Technical mode it also shows the formulas and implementation notes. The notes are stored in the `notes` folder, one file per sim. If a sim changes after its note was written, a warning appears; after you update the note, delete its `simSha256` line and run `python build.py --stamp-notes` to clear the warning.
    - **How it's built:** languages, packages, and resources such as images, sound and 3D models.
    - **People and history:** who worked on it and when.
    - **Scores and checks:** the ranking and any issues found.
  - **Open simulation** launches that sim in a new tab.
- **Technology.** Which tools and browser features are used, and which sims use each one.
- **Team.** Everyone who has worked on the sims, when they started, and what they worked on.
- **Health.** Everything that needs attention, grouped by problem: file size, SCORM package, accessibility, and so on. Items are marked as **fix**, **look** or **note**, from most to least urgent.

## Reading level

The **Simple / Technical** switch at the top changes how things are explained.

- **Simple:** plain language for anyone.
- **Technical:** details for developers, such as library versions, file sizes and the browser features used.

Your choice is remembered.

**Terms** opens a short glossary of the words the dashboard uses, such as SCORM, CDN and 3D engine.

## How "live" works

While the dashboard is open, it updates within a few seconds when any of these changes:
- a simulation,
- a SCORM package,
- the catalog,
- git history, such as a new commit or a pull.

When a change matters (size, commits, package status or rank), a small **Updated** message lists what changed. You never need to refresh.

You can bookmark or share links to a view. For example, `…/sim-insights/#sims/aerospace/RCPlane` opens straight on RC Plane.

## If something looks wrong

| You see | Do this |
|---|---|
| **Snapshot** instead of **Live** | Double-click `Sim Insights.bat`. |
| **Not live** | The helper stopped, for example after the computer slept. Double-click `Sim Insights.bat`. The page you have open keeps its data. |
| **Reconnecting** for a few seconds | Wait. It reconnects by itself. |
| **No data yet** | Double-click `Sim Insights.bat` once. That creates the first snapshot. |
| Nothing opens at all | Check that Python is installed. Any problems are written to `server.log` in this folder. |
| The address shows a different port (for example `:8766`) | That is normal. Another program was using the usual port, so it picked the next free one. |

## Files in this folder

| File | What it is |
|---|---|
| `Sim Insights.bat` | Starts the dashboard. This is the only file you need to use. |
| `index.html` | The dashboard page. |
| `serve.py` | The small background helper that keeps the page live. |
| `build.py` | Collects all the information from the project. |
| `data.js` | The latest saved snapshot, created automatically. |
| `server.log` | Created only if something goes wrong. |
