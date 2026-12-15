<div align="center">

<img src=".github/readme/banner.svg" alt="LOF Simulations — Team Guide" width="100%">

<br>

<a href="https://laboffuture.github.io/LOF_SIMULATIONS/"><img src="https://img.shields.io/badge/Live_site-open-d72633?style=for-the-badge&labelColor=0b0f17" alt="Live site"></a>&nbsp;<a href="https://laboffuture.github.io/LOF_SIMULATIONS/insights/"><img src="https://img.shields.io/badge/Sim_Insights-dashboard-1f4fa8?style=for-the-badge&labelColor=0b0f17" alt="Sim Insights"></a>&nbsp;<img src="https://img.shields.io/badge/SCORM-1.2-a8b4c8?style=for-the-badge&labelColor=0b0f17" alt="SCORM 1.2">&nbsp;<img src="https://img.shields.io/badge/three.js-r128-eef1f6?style=for-the-badge&labelColor=0b0f17" alt="three.js r128">&nbsp;<a href="https://github.com/laboffuture/LOF_SIMULATIONS/actions/workflows/deploy.yml"><img src="https://github.com/laboffuture/LOF_SIMULATIONS/actions/workflows/deploy.yml/badge.svg" alt="Deploy to GitHub Pages"></a>

<br>

**Interactive single-file HTML simulations for robotics, aerospace and space & astronomy,<br>with SCORM packages for LMS use.**

<br>

[Layout](#repo-layout) &nbsp;·&nbsp; [Languages](#languages) &nbsp;·&nbsp; [Setup](#one-time-setup) &nbsp;·&nbsp; [Add](#adding-a-new-simulation) &nbsp;·&nbsp; [Update](#updating-a-simulation) &nbsp;·&nbsp; [Remove](#removing-a-simulation) &nbsp;·&nbsp; [Publish](#publish) &nbsp;·&nbsp; [SCORM](#scorm-packages) &nbsp;·&nbsp; [Rules](#rules-of-thumb) &nbsp;·&nbsp; [Pages source](#github-pages-source)

</div>

<br>

| Resource | Where |
|---|---|
| **Live site** | https://laboffuture.github.io/LOF_SIMULATIONS/ |
| **Sim Insights**: dashboard of every sim (model, build, history, scores, checks) | https://laboffuture.github.io/LOF_SIMULATIONS/insights/ |
| How to use Insights | [`sim-insights/HOW TO USE.md`](sim-insights/HOW%20TO%20USE.md) |
| How to maintain Insights | [`sim-insights/HOW TO MAINTAIN.md`](sim-insights/HOW%20TO%20MAINTAIN.md) |

<br>
<img src=".github/readme/divider.svg" width="100%" alt="">
<br>

## Repo layout

| Path | What it holds |
|---|---|
| `index.html` | Gallery home page: category tiles and an A–Z list of all live sims. |
| `categories/` | One page per category (`aerospace.html`, `robotics.html`, `space-astronomy.html`). |
| `assets/` | Gallery styles, scripts and logo. |
| `data/projects.js` | The list of every sim card: title, category, status, link, description. **Shared by everyone.** |
| `sims/<category>/<SimName>/` | One folder per simulation, holding one self-contained HTML file. |
| `scorm file/<category>/<SimName>.zip` | The SCORM 1.2 package of each sim, for Moodle and other LMSs. |
| `bg-previews/` | Preview images. |
| `sim-insights/` | Sim Insights source: builder, page, and one note per sim in `notes/`. |
| `.github/workflows/deploy.yml` | Builds Sim Insights and publishes the site on every push to `main`. |

<br>
<img src=".github/readme/divider.svg" width="100%" alt="">
<br>

## Languages

> [!NOTE]
> GitHub's language bar shows almost 100% HTML. That is correct for how the sims are built. Each sim is one HTML file, and its JavaScript, CSS, GLSL shaders and media (images, sound, 3D models) are all inside it, so GitHub counts all of it as HTML.
>
> The real split per language and per sim is on the **Technology** tab in Sim Insights.

| Part | Languages |
|---|---|
| Simulations | HTML, CSS, JavaScript (plain or compiled React), GLSL in 3D sims. 3D sims use three.js r128. |
| Gallery | HTML, CSS, JavaScript |
| SCORM packages | XML manifest + zip |
| Sim Insights | Python 3 (standard library), Node.js for syntax checks, HTML/CSS/JS page |
| Deployment | GitHub Actions (YAML) |

<br>
<img src=".github/readme/divider.svg" width="100%" alt="">
<br>

## One-time setup

*Each person, each computer.*

```bash
git clone https://github.com/laboffuture/LOF_SIMULATIONS.git
cd LOF_SIMULATIONS
```

Set your name and email so your commits show under your own name in Sim Insights:

```bash
git config user.name "Your Name"
git config user.email "you@example.com"
```

<br>

### Every time before you start editing

```bash
git pull
```

> [!TIP]
> This pulls in everyone's latest changes first and avoids conflicts, especially in `data/projects.js`.

<br>
<img src=".github/readme/divider.svg" width="100%" alt="">
<br>

## Adding a new simulation

**1. Pick a category:** `robotics`, `aerospace` or `space-astronomy`.

**2. Create** `sims/<category>/<SimName>/`. Write `SimName` with a capital letter at the start of each word and no spaces or dashes, e.g. `sims/robotics/LineFollowerBot/`.

**3. Put the finished HTML file** inside that folder, e.g. `index.html`. Use one HTML file per folder.

**4. Open `data/projects.js`** and add the sim's entry in its category section:
- If a `coming-soon` placeholder is left in that category, replace it.
- If none is left, add a new line in that section.

```js
// before (placeholder)
{ id: "robotics-coming-soon-5", title: "Robotics Project 05", category: "robotics", status: "coming-soon", description: "Coming soon." },

// after
{ id: "line-follower-bot", title: "Line Follower Bot", category: "robotics", status: "live", url: "../sims/robotics/LineFollowerBot/index.html", description: "One-sentence description of what it does." },
```

| Field | Rule |
|---|---|
| `id` | Lowercase words joined with dashes, unique. |
| `url` | Starts with `../sims/`. |
| `status` | `"live"` |

**5. Add the SCORM package** as `scorm file/<category>/<SimName>.zip` (see [SCORM packages](#scorm-packages)).

**6. Write the sim's "Inside the sim" note** in `sim-insights/notes/<SimName>.json`. The format and rules are in `sim-insights/HOW TO MAINTAIN.md`. Until the note exists, Sim Insights shows a template for it on the sim's page.

<br>
<img src=".github/readme/divider.svg" width="100%" alt="">
<br>

## Updating a simulation

1. Edit the HTML file in its folder.
2. Rebuild its SCORM zip. Until you do, Sim Insights reports "SCORM package out of date".
3. If the sim's model or controls changed, update its note and restamp it (see `sim-insights/HOW TO MAINTAIN.md`).

<br>

## Removing a simulation

Delete all four:

| # | Remove |
|:--:|---|
| 1 | its folder under `sims/` |
| 2 | its entry in `data/projects.js` |
| 3 | its zip under `scorm file/` |
| 4 | its note in `sim-insights/notes/` |

<br>
<img src=".github/readme/divider.svg" width="100%" alt="">
<br>

## Publish

> [!IMPORTANT]
> Add only the files you changed. Do not use `git add -A`: it also picks up test files and anything else lying in your folder.

```bash
git add sims/robotics/LineFollowerBot
git add data/projects.js
git add "scorm file/robotics/LineFollowerBot.zip"
git add sim-insights/notes/LineFollowerBot.json
git status
git commit -m "Add Line Follower Bot simulation"
git push
```

Check `git status` before committing. Only your files should be listed.

After the push, GitHub Actions rebuilds Sim Insights and publishes the site. This takes a few minutes; watch it in the **Actions** tab. If the run fails, the previous version stays live.

> [!TIP]
> If `git push` is rejected because someone else pushed first, run `git pull`, then `git push` again.

<br>
<img src=".github/readme/divider.svg" width="100%" alt="">
<br>

## SCORM packages

Each zip is a SCORM 1.2 package that runs offline in an LMS. It contains:

| File | Content |
|---|---|
| `imsmanifest.xml` | Lists every file in the zip. |
| `index.html` | The sim, with the three.js CDN address changed to `lib/three/` and Google Fonts changed to `fonts/fonts.css`. |
| `scorm.js` | LMS connection. |
| `logo.png` | Logo. |
| `lib/three/` | Copy of three.js (3D sims only). |
| `fonts/` | Copy of the fonts the sim uses. |

Sim Insights compares each zip's `index.html` with the sim. Any other difference is reported as "out of date".

> [!NOTE]
> The packaging script is not in the repo yet. Ask Lochan to build or rebuild a zip.

<br>
<img src=".github/readme/divider.svg" width="100%" alt="">
<br>

## Rules of thumb

| Rule | Detail |
|---|---|
| **Own folder** | One folder per sim under `sims/<category>/`. Do not edit someone else's sim folder. |
| **Shared file** | `data/projects.js` is the only shared file. Always `git pull` before editing it, and push right after, so the next person's pull picks it up. |
| **No test pages** | Never commit test pages. Any folder named `testing-dummies…` is ignored by git; keep test files there. |
| **Open over http** | If a sim uses `<script type="module">` or `fetch()`, it must be opened over http, not by double-clicking the file. The live site is always served over http, so only local double-click testing is affected. |
| **Pages source** | Do not change the GitHub Pages source (see [GitHub Pages source](#github-pages-source) below). |

<br>
<img src=".github/readme/divider.svg" width="100%" alt="">
<br>

## GitHub Pages source

> [!CAUTION]
> **Do not change the GitHub Pages source.** It must stay at **Settings → Pages → Build and deployment → Source: GitHub Actions**.

**Why it matters:** the site is published by the workflow `.github/workflows/deploy.yml`, not straight from the branch. On every push to `main`, the workflow:

1. builds Sim Insights into `insights/`
2. publishes the repo together with that folder

`insights/` is generated and never committed. If the source is switched to "Deploy from a branch", GitHub publishes only what is committed:

| Part | Result |
|---|---|
| Sims and gallery | Still work. |
| Sim Insights | **Returns 404.** |
| Insights data | Stops updating. |

**If it was changed by mistake:** set it back to **GitHub Actions**. Then re-run the latest "Deploy to GitHub Pages" run in the **Actions** tab, or push any commit.

<br>

<details>
<summary><b>If you do switch to "Deploy from a branch"</b>: how to keep Insights working (click to open)</summary>

<br>

Then GitHub no longer builds Insights, so it has to be built on your computer and committed. You need Python 3; Node.js is optional and adds the script syntax check.

**One-time:**

1. In the **Actions** tab, open "Deploy to GitHub Pages" and choose **Disable workflow**. In branch mode its deploy step fails on every push.
2. In the root `.gitignore`, delete the line `/insights/`, so the folder can be committed.
3. Build it and commit it:

   ```bash
   python sim-insights/build.py
   git add .gitignore insights
   git commit -m "Commit Sim Insights for branch deploys"
   git push
   ```

**Every time** you push a change to a sim, a zip, `data/projects.js` or a note, rebuild and commit Insights in the same push:

```bash
python sim-insights/build.py
git add insights
git commit -m "Rebuild Sim Insights"
git push
```

If you skip the rebuild, the site keeps working but Insights shows old data.

Times in Insights then come from your computer's clock, not from GitHub.

</details>

<details>
<summary><b>Going back to GitHub Actions</b> (click to open)</summary>

<br>

1. Set the source back to **GitHub Actions**.
2. Enable the workflow again.
3. Put `/insights/` back in `.gitignore`.
4. Run `git rm -r --cached insights` and push.

</details>

<br>

<div align="center">
<img src=".github/readme/divider.svg" width="100%" alt="">
<br><br>
<sub><b>LOF Simulations</b> · Robotics · Aerospace · Space &amp; Astronomy</sub>
</div>
