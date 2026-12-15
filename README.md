<img src=".github/readme/header.svg" alt="LOF Simulations" width="100%">

Interactive single-file HTML simulations for robotics, aerospace and space & astronomy, with SCORM packages for LMS use.

| | |
|---|---|
| **Live site** | https://laboffuture.github.io/LOF_SIMULATIONS/ |
| **Sim Insights** | https://laboffuture.github.io/LOF_SIMULATIONS/insights/ — model, build, history, scores and checks for every sim |
| **Insights docs** | [How to use](sim-insights/HOW%20TO%20USE.md) · [How to maintain](sim-insights/HOW%20TO%20MAINTAIN.md) |

<img src=".github/readme/divider.svg" width="100%" alt="">

## Repo layout

| Path | Contents |
|---|---|
| `index.html` | Gallery home page: category tiles and an A–Z list of all live sims. |
| `categories/` | One page per category: `aerospace.html`, `robotics.html`, `space-astronomy.html`. |
| `assets/` | Gallery styles, scripts and logo. |
| `data/projects.js` | Every sim card: title, category, status, link, description. **Shared by everyone.** |
| `sims/<category>/<SimName>/` | One folder per simulation, holding one self-contained HTML file. |
| `scorm file/<category>/<SimName>.zip` | SCORM 1.2 package of each sim, for Moodle and other LMSs. |
| `sim-insights/` | Sim Insights source: builder, page, and one note per sim in `notes/`. |
| `.github/workflows/deploy.yml` | Builds Sim Insights and publishes the site on every push to `main`. |

<img src=".github/readme/divider.svg" width="100%" alt="">

## Languages

| Part | Languages |
|---|---|
| Simulations | HTML, CSS, JavaScript (plain or compiled React), GLSL in 3D sims. 3D sims use three.js r128. |
| Gallery | HTML, CSS, JavaScript |
| SCORM packages | XML manifest + zip |
| Sim Insights | Python 3 (standard library), Node.js for syntax checks, HTML/CSS/JS page |
| Deployment | GitHub Actions (YAML) |

> [!NOTE]
> GitHub's language bar shows almost 100% HTML. Each sim is one HTML file with its JavaScript, CSS, shaders and media inside it, so GitHub counts all of it as HTML. The split per language and per sim is on the **Technology** tab in Sim Insights.

<img src=".github/readme/divider.svg" width="100%" alt="">

## Setup

Once per person, per computer:

```bash
git clone https://github.com/laboffuture/LOF_SIMULATIONS.git
cd LOF_SIMULATIONS
git config user.name "Your Name"
git config user.email "you@example.com"
```

Set your name and email so your commits show under your own name in Sim Insights.

Every time before you start editing:

```bash
git pull
```

This pulls in everyone's latest changes and avoids conflicts, especially in `data/projects.js`.

<img src=".github/readme/divider.svg" width="100%" alt="">

## Adding a simulation

1. **Pick a category:** `robotics`, `aerospace` or `space-astronomy`.
2. **Create the folder** `sims/<category>/<SimName>/`. Capitalise each word, no spaces or dashes, e.g. `sims/robotics/LineFollowerBot/`.
3. **Add the HTML file** to that folder, e.g. `index.html`. One HTML file per folder.
4. **Add the card** to `data/projects.js`, in the category's section, above the `...Array.from({ length: N }, …)` block that generates the "Coming soon" cards. Then lower that `length` by 1, so the total number of cards stays the same.

   ```js
   { id: "line-follower-bot", title: "Line Follower Bot", category: "robotics", status: "live", url: "../sims/robotics/LineFollowerBot/index.html", description: "One-sentence description of what it does." },
   ```

   | Field | Rule |
   |---|---|
   | `id` | Lowercase words joined with dashes, unique. |
   | `url` | Starts with `../sims/`. |
   | `status` | `"live"` |

5. **Add the SCORM package** as `scorm file/<category>/<SimName>.zip`. See [SCORM packages](#scorm-packages).
6. **Write the "Inside the sim" note** in `sim-insights/notes/<SimName>.json`. Format and rules are in [How to maintain](sim-insights/HOW%20TO%20MAINTAIN.md). Until the note exists, Sim Insights shows its template on the sim's page.

<img src=".github/readme/divider.svg" width="100%" alt="">

## Updating a simulation

1. Edit the HTML file in its folder.
2. Rebuild its SCORM zip. Until then, Sim Insights reports "SCORM package out of date".
3. If the model or controls changed, update its note and restamp it. See [How to maintain](sim-insights/HOW%20TO%20MAINTAIN.md).

<img src=".github/readme/divider.svg" width="100%" alt="">

## Removing a simulation

Delete all four:

- its folder under `sims/`
- its card in `data/projects.js`
- its zip under `scorm file/`
- its note in `sim-insights/notes/`

<img src=".github/readme/divider.svg" width="100%" alt="">

## Publishing

> [!IMPORTANT]
> Add only the files you changed. `git add -A` also picks up test files and anything else in your folder.

```bash
git add sims/robotics/LineFollowerBot
git add data/projects.js
git add "scorm file/robotics/LineFollowerBot.zip"
git add sim-insights/notes/LineFollowerBot.json
git status
git commit -m "Add Line Follower Bot simulation"
git push
```

Check `git status` before committing: only your files should be listed.

After the push, GitHub Actions rebuilds Sim Insights and publishes the site. It takes a few minutes; progress is in the **Actions** tab. If the run fails, the previous version stays live.

If `git push` is rejected because someone else pushed first, run `git pull`, then `git push` again.

<img src=".github/readme/divider.svg" width="100%" alt="">

## SCORM packages

Each zip is a SCORM 1.2 package that runs offline in an LMS.

| File | Contents |
|---|---|
| `imsmanifest.xml` | Lists every file in the zip. |
| `index.html` | The sim, with the three.js CDN address changed to `lib/three/` and Google Fonts changed to `fonts/fonts.css`. |
| `scorm.js` | LMS connection. |
| `logo.png` | Logo. |
| `lib/three/` | Copy of three.js (3D sims only). |
| `fonts/` | Copy of the fonts the sim uses. |

Sim Insights compares each zip's `index.html` with the sim; any other difference is reported as "out of date". The packaging script is not in the repo yet.

<img src=".github/readme/divider.svg" width="100%" alt="">

## Rules

- **One folder per sim** under `sims/<category>/`. Do not edit someone else's sim folder.
- **`data/projects.js` is shared.** Pull before editing it and push right after, so the next person's pull picks it up.
- **No test pages in git.** Folders named `testing-dummies…` are ignored by git; keep test files there.
- **Open sims over http.** A sim that uses `<script type="module">` or `fetch()` does not work when the file is double-clicked. The live site is always http, so only local testing is affected.
- **Keep the Pages source on GitHub Actions.** See below.

<img src=".github/readme/divider.svg" width="100%" alt="">

## GitHub Pages source

> [!CAUTION]
> Keep **Settings → Pages → Build and deployment → Source** set to **GitHub Actions**.

The site is published by `.github/workflows/deploy.yml`, not straight from the branch. On every push to `main` the workflow builds Sim Insights into `insights/`, then publishes the repo together with that folder.

`insights/` is generated and never committed. With "Deploy from a branch", GitHub publishes only committed files:

| Part | Result |
|---|---|
| Sims and gallery | Still work. |
| Sim Insights | Returns 404. |
| Insights data | Stops updating. |

**If it was changed by mistake:** set it back to **GitHub Actions**, then re-run the latest "Deploy to GitHub Pages" run in the **Actions** tab, or push any commit.

<details>
<summary><b>Running with "Deploy from a branch"</b></summary>

<br>

GitHub then no longer builds Insights, so it has to be built locally and committed. Requires Python 3; Node.js is optional and adds the script syntax check.

**Once:**

1. In the **Actions** tab, open "Deploy to GitHub Pages" and choose **Disable workflow**. In branch mode its deploy step fails on every push.
2. In the root `.gitignore`, delete the line `/insights/`.
3. Build and commit:

   ```bash
   python sim-insights/build.py
   git add .gitignore insights
   git commit -m "Commit Sim Insights for branch deploys"
   git push
   ```

**On every push** that changes a sim, a zip, `data/projects.js` or a note, rebuild and commit Insights too:

```bash
python sim-insights/build.py
git add insights
git commit -m "Rebuild Sim Insights"
git push
```

Without the rebuild the site still works, but Insights shows old data. Times in Insights come from your computer's clock.

**Back to GitHub Actions:** set the source back, enable the workflow, put `/insights/` back in `.gitignore`, then run `git rm -r --cached insights` and push.

</details>
