"""Sim Insights data builder.

Scans every simulation under ../sims, the catalog (../data/projects.js), the SCORM
packages and the git history, then writes data.js for index.html to show.

  python build.py           write a snapshot (data.js) once
  serve.py                  imports this module, serves the page and pushes live updates

Standard library only (plus Node.js for the syntax check). GitHub Actions runs it on every push to main\nand publishes the result at insights/.
"""
import glob, hashlib, html, json, math, os, re, subprocess, sys, time, zipfile
from datetime import datetime, date

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "data.js")
NOTES = os.path.join(HERE, "notes")
PUB = os.path.join(ROOT, "insights")   # the published copy, built by GitHub Actions on every push
CATS = {"aerospace": "Aerospace", "robotics": "Robotics", "space-astronomy": "Space & Astronomy"}

B64_URI = re.compile(r"data:([a-z]+)/([a-z0-9.+-]+);base64,([A-Za-z0-9+/=]+)")
B64_STR = re.compile(r"[\"'`]([A-Za-z0-9+/=]{20000,})[\"'`]")


def rd(p):
    with open(p, "rb") as f:
        return f.read()


def git(*args):
    try:
        # stdin and no-window flags keep git working, and invisible, when started by pythonw
        r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, stdin=subprocess.DEVNULL, timeout=120,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        return r.stdout.decode("utf-8", "replace")
    except Exception:
        return ""


def has(s, *pats):
    return any(re.search(p, s) for p in pats)


def clean_text(t):
    t = re.sub(r"<[^>]+>", "", t)
    return re.sub(r"\s+", " ", html.unescape(t)).strip()


def panel_items(s, name):
    m = re.search(r'class="tabpanel[^"]*"\s+data-panel="%s"[^>]*>(.*?)</div>' % name, s, re.S)
    if not m:
        return []
    return [clean_text(x) for x in re.findall(r"<li[^>]*>(.*?)</li>", m.group(1), re.S) if clean_text(x)]


# ---------------- people ----------------
# Names, emails and machine logins that belong to one person. The first name is shown.
# "machine" = (email login with only letters and digits, first day it was this person's).
SAME_PERSON = [
    dict(names=("Lochan S", "Lochan Lalithya"), emails=("lochan@laboffuture.com",), machine=("trglof183160", "2026-09-16")),
    dict(names=("Shifana Mahaboob", "Shifana")),
    dict(names=("Gnanateja Katepalli", "Gnanateja")),
]


def name_key(name):
    # full cleaned name: "Lochan S" and "Lochan S. (System Administrator ...)" give the same key
    w = " ".join(re.sub(r"[^a-z ]", "", clean_name(name).lower()).split())
    return w or name.strip().lower()


def person_key(name, email="", day=""):
    k = name_key(name)
    email = email.strip().lower()
    login = re.sub(r"[^a-z0-9]", "", email.split("@")[0])
    for p in SAME_PERSON:
        m = p.get("machine")
        if (k in {name_key(n) for n in p["names"]} or email in p.get("emails", ())
                or (m and login == m[0] and day >= m[1])):
            return name_key(p["names"][0])
    return k


def display_name(key):
    for p in SAME_PERSON:
        if name_key(p["names"][0]) == key:
            return p["names"][0]
    return None


def clean_name(n):
    n = re.sub(r"\(.*?\)", "", n)
    n = re.split(r"\s+-\s*|-\s+", n)[0]
    n = re.sub(r"\d+", "", n).strip().rstrip(".")
    return " ".join(w[:1].upper() + w[1:] for w in n.split())


# ---------------- catalog ----------------
def catalog():
    p = os.path.join(ROOT, "data", "projects.js")
    out = {}
    if not os.path.exists(p):
        return out
    s = rd(p).decode("utf-8", "replace")
    for m in re.finditer(r"\{[^{}]*\}", s):
        e = m.group(0)
        u = re.search(r'url:\s*"([^"]+)"', e)
        if not u:
            continue
        g = lambda k: (re.search(k + r':\s*"((?:[^"\\]|\\.)*)"', e) or [None, ""])[1]
        folder = u.group(1).replace("../sims/", "").rsplit("/", 1)[0]
        out[folder] = dict(title=g("title"), status=g("status"), description=g("description"), id=g("id"), url=u.group(1))
    return out


# ---------------- SCORM ----------------
FAV = '<link rel="icon" type="image/png" href="../../../assets/logo.png" />'
CDN3 = "https://cdn.jsdelivr.net/npm/three@0.128.0/"
GFONT = re.compile(r'https://fonts\.googleapis\.com/css2\?[^"]+')
PRECONNECT = re.compile(r'[ \t]*<link rel="preconnect" href="https://fonts\.(?:googleapis|gstatic)\.com"(?: crossorigin)?\s*/?>\n')


def scorm_status(sim_rel, sim_text):
    folder = sim_rel.split("/")
    z = os.path.join(ROOT, "scorm file", folder[1], folder[2] + ".zip")
    if not os.path.exists(z):
        return dict(exists=False, bytes=0, status="missing")
    try:
        with zipfile.ZipFile(z) as zf:
            t = zf.read("index.html").decode("utf-8").replace("\r\n", "\n")
            files = set(zf.namelist())
            man = zf.read("imsmanifest.xml").decode("utf-8", "replace") if "imsmanifest.xml" in files else ""
    except Exception:
        return dict(exists=True, bytes=os.path.getsize(z), status="unreadable")
    t = re.sub(r'    <script>window\.SCORM_CFG = [^<]*</script>\n    <script src="scorm\.js"></script>\n', "", t)
    t = t.replace('<link rel="icon" type="image/png" href="logo.png" />', FAV)
    # packages ship three.js and the Google Fonts files themselves: apply the same swaps to the sim before comparing
    s = sim_text.replace("\r\n", "\n").replace(CDN3, "lib/three/")
    s = GFONT.sub("fonts/fonts.css", s)
    if s != sim_text.replace("\r\n", "\n"):
        s = PRECONNECT.sub("", s)
    ok = t == s
    refs = set(re.findall(r'"(lib/three/[^"]+[^/"]|fonts/fonts\.css)"', t))
    complete = {"imsmanifest.xml", "index.html", "scorm.js", "logo.png"} <= files and refs <= files
    selfcontained = not re.search(r"cdn\.jsdelivr\.net|fonts\.googleapis\.com|fonts\.gstatic\.com", t)
    mt = re.findall(r"<title>\s*(.*?)\s*</title>", man, re.S)
    return dict(exists=True, bytes=os.path.getsize(z), selfContained=selfcontained, title=html.unescape(mt[0]) if mt else "",
                status=("current" if ok else "outdated") if complete else "incomplete")


# ---------------- one sim ----------------
# ---------------- code reading: languages, browser features, practices, lint ----------------
SCRIPT = re.compile(r"<script\b([^>]*)>(.*?)</script>", re.S | re.I)
STYLE = re.compile(r"<style\b[^>]*>(.*?)</style>", re.S | re.I)
SHADER_STR = re.compile(r"`[^`]*?(?:void\s+main\s*\(|gl_FragColor|gl_Position)[^`]*`")
JS_TYPES = ("", "text/javascript", "application/javascript", "module")

# id, name, what it means for the learner/teacher, regex over the script code
APIS = [
    ("raf", "Animation frames", "requestAnimationFrame: redraws in step with the screen refresh", r"requestAnimationFrame"),
    ("canvas2d", "Canvas 2D", "CanvasRenderingContext2D drawing surface", r"getContext\(\s*[\"']2d"),
    ("webgl", "WebGL", "graphics-card rendering (directly or through three.js)", r"WebGLRenderer|getContext\(\s*[\"']webgl"),
    ("webaudio", "Web Audio", "AudioContext: synthesised tones and effects", r"AudioContext"),
    ("speech", "Speech synthesis", "speechSynthesis: reads text aloud", r"speechSynthesis"),
    ("pointer", "Pointer events", "one code path for mouse, pen and touch", r"pointerdown|onPointerDown|PointerEvent"),
    ("touch", "Touch events", "touchstart/touchmove handlers", r"touchstart|onTouchStart"),
    ("keyboard", "Keyboard events", "keydown/keyup handlers", r"keydown|onKeyDown"),
    ("plock", "Pointer lock", "requestPointerLock: mouse-look without a cursor", r"requestPointerLock"),
    ("fullscreen", "Fullscreen", "requestFullscreen", r"requestFullscreen"),
    ("resizeobs", "ResizeObserver", "reacts when a panel changes size, not just the window", r"ResizeObserver"),
    ("intersect", "IntersectionObserver", "notices when parts scroll into view", r"IntersectionObserver"),
    ("matchmedia", "matchMedia", "reads device settings (reduced motion, touch, dark mode) from script", r"matchMedia"),
    ("visibility", "Page Visibility", "visibilitychange / document.hidden", r"visibilitychange|document\.hidden"),
    ("perfnow", "High-resolution timer", "performance.now for frame timing", r"performance\.now"),
    ("local", "localStorage", "saves settings in the browser between visits", r"localStorage"),
    ("session", "sessionStorage", "keeps state for the open tab only", r"sessionStorage"),
    ("blob", "Blob / object URLs", "builds files in memory (downloads, generated textures)", r"createObjectURL|new Blob\("),
    ("worker", "Web Workers", "runs heavy work off the main thread", r"new Worker\("),
    ("fetch", "fetch", "loads data over the network", r"\bfetch\("),
    ("gamepad", "Gamepad", "reads game controllers", r"getGamepads"),
    ("vibrate", "Vibration", "navigator.vibrate on phones", r"navigator\.vibrate"),
    ("clipboard", "Clipboard", "copies results to the clipboard", r"navigator\.clipboard"),
    ("intl", "Intl formatting", "locale-aware number and date formatting", r"\bIntl\.|toLocaleString\("),
    ("dpr", "Device pixel ratio", "sharp drawing on high-density screens", r"devicePixelRatio"),
]

# 3D rendering measures for smooth running in an LMS (also used by the Lightness score and the 3D checks)
PIXCAP = r"Math\.sqrt\(\s*\d+(?:\.\d+)?e6\s*/"
FPSCAP = r"1000\s*/\s*60\b"
GLRESET = r"webglcontextlost"
HPGPU = r"powerPreference\s*:\s*[\"']high-performance"

# id, simple name, technical name, plain explanation, technical explanation, regex over script code (or None: computed)
PRACTICES = [
    ("dtclamp", "Steady physics when the tab lags", "Clamped frame delta",
     "Caps the time step per frame, so a lag spike or a background tab does not make objects jump.",
     "dt is clamped (Math.min on the frame delta) before integrating.",
     r"Math\.min\(\s*(?:dt|delta|elapsed|frameDt|rawDt)\s*,\s*(?:0?\.\d+|1\s*/\s*\d+|MAX_DT|maxDt)\s*\)|Math\.min\(\s*(?:0?\.\d+|1\s*/\s*\d+|MAX_DT|maxDt)\s*,\s*(?:dt|delta|elapsed|rawDt|\(\s*now\s*-|\(\s*t\s*-)"),
    ("fixedstep", "Fixed physics steps", "Fixed timestep / substepping",
     "Physics advances in fixed steps, independent of frame rate.",
     "Accumulator or substep loop decoupling simulation step from render rate.",
     r"\b(?:substeps?|SUBSTEPS?|subSteps|accumulator|acc\s*\+=\s*dt|fixedDt|FIXED_DT|FIXED_STEP|STEP_DT|stepsPerFrame)\b"),
    ("integrator", "Named maths method for motion", "Explicit integrator (RK4 / Verlet / semi-implicit Euler)",
     "Moves objects with RK4, Verlet or semi-implicit Euler, which stays accurate over long runs.",
     "RK4, Verlet or semi-implicit Euler integration named in code.",
     r"\b(?:rk4|RK4|rungeKutta|RungeKutta|verlet|Verlet|semiImplicit|symplectic|leapfrog)\b"),
    ("seeded", "Repeatable randomness", "Seeded PRNG",
     "Random elements (stars, terrain, noise) are the same on every load.",
     "Seeded generator (mulberry32 / xorshift / sfc32 or a seed variable) instead of Math.random.",
     r"mulberry32|xorshift|sfc32|splitmix|0x6D2B79F5|seededRandom|seedRandom|\bmakeRng\b|\brng\s*=\s*\w+\(\s*\d+"),
    ("hysteresis", "No flickering on/off", "Hysteresis on thresholds",
     "Separate on and off thresholds, so alarms and modes do not flicker at the limit.",
     "Separate on/off thresholds for state changes.", r"(?<!no )[Hh]ysteresis"),
    ("smoothing", "Smooth motion", "Interpolation / easing / damping",
     "Values ease toward their targets instead of jumping.",
     "lerp, smoothstep, easing curves or exponential damping.",
     r"\blerp\b|\bsmoothstep\b|\bdamp\w*\(|\bease(?:In|Out|InOut)\w*|MathUtils\.lerp"),
    ("clamp", "Keeps values in range", "Input clamping",
     "Inputs and results are clamped to fixed limits.",
     "clamp() helper or nested Math.max(Math.min()) on inputs/state.",
     r"function\s+clamp\w*\s*\(|\bclamp\w*\s*=\s*(?:function|\()|MathUtils\.clamp"),
    ("constants", "Real physical constants", "Physical constants in SI units",
     "Uses measured values: gravity 9.81 m/s², air density, speed of sound.",
     "Literals such as g = 9.81, rho = 1.225, c = 343 / 299792458, G = 6.674e-11.",
     r"\b9\.8(?:1|0665)\b|6\.674|\b1\.225\b|299792458|\b101325\b|\b343\s*[;,)]"),
    ("dprcap", "Fast on sharp screens", "Capped device pixel ratio",
     "Caps render resolution on high-density screens to keep 3D smooth.",
     "setPixelRatio(Math.min(devicePixelRatio, n)) or equivalent.",
     r"Math\.min\(\s*(?:window\.)?devicePixelRatio|setPixelRatio\(\s*Math\.min|devicePixelRatio\s*\|\|\s*1\)\s*,\s*\d"),
    ("pixbudget", "Bounded 3D resolution", "Pixel budget",
     "Limits how many pixels the 3D view draws, so big or sharp screens stay smooth at full quality.",
     "Pixel ratio capped by a pixel count on every resize, e.g. Math.sqrt(2.4e6 / (w * h)).", PIXCAP),
    ("fpscap", "No wasted frames", "60 fps frame cap",
     "Draws at most 60 frames a second, so fast screens do not spend the graphics chip on frames that look the same.",
     "Frame loop skips frames sooner than 1000 / 60 ms after the last one.", FPSCAP),
    ("glreset", "Survives graphics resets", "WebGL context-loss recovery",
     "If the graphics driver resets the 3D view, the sim says so and carries on instead of going black.",
     "webglcontextlost / webglcontextrestored handlers.", GLRESET),
    ("hpgpu", "Uses the stronger graphics chip", "High-performance GPU request",
     "On laptops with two graphics chips, asks for the stronger one.",
     "WebGLRenderer({ powerPreference: \"high-performance\" }).", HPGPU),
    ("dispose", "Frees graphics memory", "GPU resource disposal",
     "Frees unused 3D geometry and textures.",
     ".dispose() on geometries, materials, textures or renderers.", r"\.dispose\(\)"),
    ("pause", "Pauses in the background", "Visibility-aware loop",
     "Pauses when the tab is hidden.",
     "visibilitychange / document.hidden handling.", r"visibilitychange|document\.hidden"),
    ("resize", "Fits any window", "Resize handling",
     "Redraws when the window or panel is resized.",
     "resize listener or ResizeObserver updating canvas / camera aspect.",
     r"ResizeObserver|addEventListener\(\s*[\"']resize|onresize"),
    ("reduced", "Calmer motion when asked", "prefers-reduced-motion",
     "Cuts animation when the system reduce-motion setting is on.",
     "@media (prefers-reduced-motion) or matchMedia check.", r"prefers-reduced-motion"),
    ("arialive", "Speaks changes to screen readers", "ARIA live regions",
     "Changing readouts are read out by screen readers.", "aria-live on status/readout elements.", r"aria-live"),
    ("guard", "Fails safely", "Error guards",
     "try/catch around audio, storage and 3D start-up, so one failure does not stop the simulation.",
     "try/catch around platform calls.", r"\btry\s*\{"),
    ("persist", "Remembers settings", "Persisted preferences",
     "Saves settings in the browser between visits.", "localStorage read/write.", r"localStorage\.(?:getItem|setItem)"),
    ("cssvars", "Easy to re-theme", "CSS custom properties",
     "Colours and sizes come from CSS variables.",
     "var(--token) design tokens.", r"var\(--"),
    ("strict", "Strict JavaScript", "'use strict' / ES modules",
     "Runs in JavaScript strict mode.",
     "'use strict' directive or type=module (strict by default).", None),
    ("selfcontained", "One file, works offline", "Self-contained single file",
     "Everything is in one file. No internet needed.",
     "No CDN scripts or remote fonts; assets embedded as data URIs.", None),
    ("lofshared", "Uses the shared LOF help and theme", "Shared LOF components",
     "Uses the shared LOF help panel and theme.",
     "lof-help panel markup and/or lof-bg theme.", None),
]


def snippet(code, m):
    a = code.rfind("\n", 0, m.start()) + 1
    b = code.find("\n", m.end())
    line = code[a:b if b >= 0 else len(code)].strip()
    if len(line) > 110:
        c = max(0, m.start() - a - 40)
        line = ("…" if c else "") + line[c:c + 110].strip() + "…"
    return line


def read_code(s, code):
    """Split the page into languages and pull out the inline scripts."""
    scripts = []
    for m in SCRIPT.finditer(code):
        attrs, body = m.group(1), m.group(2)
        if re.search(r"\bsrc\s*=", attrs):
            continue
        t = (re.search(r"type\s*=\s*[\"']([^\"']*)", attrs) or [None, ""])[1].strip().lower()
        if t in JS_TYPES and body.strip():
            scripts.append(dict(code=body, module=(t == "module")))
    js = "\n".join(x["code"] for x in scripts)
    css = sum(len(x.encode("utf-8")) for x in STYLE.findall(code))
    glsl = sum(len(x.encode("utf-8")) for x in SHADER_STR.findall(js))
    glsl += sum(len(m.group(2).encode("utf-8")) for m in SCRIPT.finditer(code) if "shader" in m.group(1).lower())
    total_js = len(js.encode("utf-8"))
    html_b = max(0, len(code.encode("utf-8")) - css - total_js)
    lang_bytes = dict(HTML=html_b, CSS=css, JavaScript=max(0, total_js - glsl), GLSL=glsl)
    markup = re.sub(r"<!--.*?-->", "", STYLE.sub("", SCRIPT.sub("", s)), flags=re.S)
    return scripts, js, markup, lang_bytes


def lint(path, s, code, scripts, js, markup):
    here = os.path.dirname(path)
    broken = []
    for ref in re.findall(r"(?<![\w-])(?:src|href)\s*=\s*[\"']([^\"'#?]+)", markup):
        if re.match(r"^[a-z][a-z0-9+.-]*:|^//", ref, re.I) or any(c in ref for c in "${}+<>") or not ref.strip():
            continue
        if not os.path.exists(os.path.normpath(os.path.join(here, ref))):
            broken.append(ref)
    mixed = sorted(set(re.findall(r"(?:(?<![\w-])(?:src|href|action)\s*=\s*[\"']|url\(\s*[\"']?|fetch\(\s*[\"']|from\s*[\"'])(http://(?!localhost|127\.0\.0\.1)[^\"')\s]+)", s)))
    ids = re.findall(r"(?<![\w-])id\s*=\s*[\"']([^\"'${}]+)[\"']", markup)
    dup = sorted(set(i for i in ids if ids.count(i) > 1))
    return dict(
        broken=sorted(set(broken)), mixed=mixed, dupIds=dup,
        debugger=len(re.findall(r"(?<![\w$.\"'])debugger\s*[;\n}]", js)),
        logs=len(re.findall(r"\bconsole\.log\(", js)),
        imgNoAlt=len(re.findall(r"<img\b(?![^>]*\balt\s*=)[^>]*>", markup, re.I)),
        lang=bool(re.search(r"<html\b[^>]*\blang\s*=", s, re.I)),
        viewport=bool(re.search(r"<meta\b[^>]*name\s*=\s*[\"']viewport", s, re.I)),
        title=bool(re.search(r"<title>\s*\S", s, re.I)),
        modules=sum(1 for x in scripts if x["module"]),
    )


def analyse(path, cat):
    raw = rd(path)
    s = raw.decode("utf-8", "replace")
    rel = os.path.relpath(path, ROOT).replace("\\", "/")
    folder = "/".join(rel.split("/")[1:3])

    sizes = dict(images=0, fonts=0, audio=0, models=0)
    img_types, audio_types = set(), set()
    counts = dict(images=0, fonts=0, audio=0, models=0)
    for m in B64_URI.finditer(s):
        kind, sub, n = m.group(1), m.group(2), len(m.group(0))
        if kind == "image":
            sizes["images"] += n; counts["images"] += 1; img_types.add(sub.replace("svg+xml", "svg").replace("jpg", "jpeg"))
        elif kind == "font" or "font" in sub:
            sizes["fonts"] += n; counts["fonts"] += 1
        elif kind == "audio":
            sizes["audio"] += n; counts["audio"] += 1; audio_types.add(sub.replace("mpeg", "mp3"))
    code = B64_URI.sub("D", s)
    model_kinds = []
    for m in B64_STR.finditer(code):
        head = m.group(1)[:8]
        sizes["models"] += len(m.group(1)); counts["models"] += 1
        model_kinds.append("glTF 3D model" if head.startswith("Z2xURg") else "binary data")
    code = B64_STR.sub("B", code)
    sizes["code"] = len(code.encode("utf-8"))
    scripts, js, markup, lang_bytes = read_code(s, code)
    apis = [a[0] for a in APIS if re.search(a[3], js)]
    total = len(raw)

    lines = code.count("\n") + 1
    cdn = sorted(set(re.findall(r'<script[^>]*\bsrc=["\'](https?://[^"\']+)', s)))
    gfonts = sorted(set(f.replace("+", " ") for f in re.findall(r"family=([A-Za-z0-9+]+)", s)))
    emb_fonts = sorted(set(re.findall(r"font-family:\s*[\"']?([A-Z][\w ]+?)[\"';,]", s))) if counts["fonts"] else []
    emb_fonts = [f for f in emb_fonts if f.strip() in ("Orbitron", "Rajdhani", "IBM Plex Mono", "Outfit", "Roboto Mono", "Inter")] or emb_fonts[:3]

    react = has(code, r"__SECRET_INTERNALS", r"react\.(production|development)") or len(re.findall(r"\.jsxs?\(", code)) > 20
    react_v = (re.findall(r'"(1[6-9]\.\d+\.\d+)"', code) or [""])[0] if react else ""
    three = has(code, r"THREE\.", r"three(\.min)?\.js")
    three_v = (re.findall(r"three@([0-9.]+)", s) or [""])[0]
    if three_v.startswith("0."):
        three_v = "r" + three_v.split(".")[1]
    orbit = "OrbitControls" in code
    gltf = "GLTFLoader" in code
    draco = "DRACOLoader" in code
    glsl = len(re.findall(r"gl_FragColor|gl_Position|ShaderMaterial|onBeforeCompile", code))
    canvas2d = has(code, r"getContext\(\s*[\"']2d")
    webgl = three or has(code, r"getContext\(\s*[\"']webgl")
    audio = "AudioContext" in code
    speech = "speechSynthesis" in code
    storage = "localStorage" in code
    pointer = has(code, r"pointerdown|onPointerDown|mousedown|onMouseDown")
    touch = has(code, r"touchstart|pointer:\s*coarse|onTouchStart")
    keyboard = has(code, r"keydown|onKeyDown")
    reduced = "prefers-reduced-motion" in code
    media = len(re.findall(r"@media", code))
    aria = len(re.findall(r"aria-", code))
    svg = len(re.findall(r"<svg|\"svg\"", code))
    fn = len(re.findall(r"\bfunction\b|=>", code))
    vite = react and ('type="module"' in s)
    sliders = len(re.findall(r"type=[\"']range|type:\s*[\"']range", code))
    checks = len(re.findall(r"type=[\"']checkbox|type:\s*[\"']checkbox", code))
    selects = len(re.findall(r"<select|\(\"select\"", code))
    buttons = len(re.findall(r"<button|\(\"button\"", code))
    shared = dict(help="lof-help" in code or 'data-panel="use"' in s, theme="lof-bg" in code, mobile="lof-mobile" in code)

    how_to, learn = panel_items(s, "use"), panel_items(s, "learn")
    title = (re.findall(r"<title>(.*?)</title>", s, re.S) or [""])[0].strip()

    langs = ["HTML", "CSS", "JavaScript"]
    if react:
        langs.append("JSX (compiled)")
    if glsl:
        langs.append("GLSL shaders")
    if svg:
        langs.append("SVG")

    libs = []
    if react:
        libs.append(dict(name="React", version=react_v, how="bundled into the file", note="UI library: builds the screen from reusable components"))
        libs.append(dict(name="ReactDOM", version=react_v, how="bundled into the file", note="puts React components on the page"))
        libs.append(dict(name="Vite", version="", how="build tool (not shipped)", note="packed the source files into this single HTML file"))
    if three:
        libs.append(dict(name="three.js", version=three_v, how="loaded from jsDelivr CDN", note="3D engine running on the graphics card (WebGL)"))
    if orbit:
        libs.append(dict(name="OrbitControls", version=three_v, how="loaded from jsDelivr CDN", note="three.js add-on: drag to orbit, scroll to zoom"))
    if gltf:
        libs.append(dict(name="GLTFLoader", version=three_v, how="loaded from jsDelivr CDN", note="three.js add-on: reads glTF 3D models"))
    if draco:
        libs.append(dict(name="DRACOLoader", version=three_v, how="loaded from jsDelivr CDN", note="three.js add-on: unpacks Draco-compressed geometry"))

    needs_net = []
    if cdn:
        needs_net.append("three.js from a CDN (required: the 3D view will not load offline)")
    if gfonts:
        needs_net.append("Google Fonts (optional: falls back to system fonts offline)")

    sc = scorm_status(rel, s)
    st = os.stat(path)
    return dict(
        folder=folder, file=rel, link="../" + rel, category=cat, area=CATS.get(cat, cat), htmlTitle=title,
        bytes=total, sizes=sizes, counts=counts, imgTypes=sorted(img_types), audioTypes=sorted(audio_types), modelKinds=model_kinds,
        lines=lines, logic=fn, controls=dict(sliders=sliders, toggles=checks, menus=selects, buttons=buttons),
        langs=langs, libs=libs, cdn=cdn, googleFonts=gfonts, embeddedFonts=emb_fonts, needsNet=needs_net,
        offline=not cdn,
        tech=dict(react=react, vite=vite, three=three, orbit=orbit, gltf=gltf, draco=draco, glsl=glsl, canvas2d=canvas2d, webgl=webgl,
                  audio=audio, speech=speech, storage=storage, pointer=pointer, touch=touch, keyboard=keyboard),
        a11y=dict(aria=aria, reduced=reduced, media=media, touch=touch, mobile=shared["mobile"], help=shared["help"]),
        langBytes=lang_bytes, apis=apis, lint=lint(path, s, code, scripts, js, markup), sha=hashlib.sha256(raw).hexdigest(), shaLF=hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest()[:16],
        _scripts=scripts, _js=js, _code=code,
        shared=shared, svg=svg, howTo=how_to, learn=learn, scorm=sc, modified=datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M"),
    )


# ---------------- git history ----------------
def history(sims):
    by_folder = {s["folder"]: s for s in sims}
    for s in sims:
        s["git"] = dict(commits=0, first="", last="", authors={}, recent=[], addedBy="")
    log = git("log", "--no-renames", "--format=@@%H\x1f%an\x1f%ae\x1f%as\x1f%s", "--numstat")
    people = {}
    months = {}
    cur = None
    for line in log.splitlines():
        if line.startswith("@@"):
            h, an, ae, d, subj = (line[2:].split("\x1f") + [""] * 5)[:5]
            k = person_key(an, ae, d)  # by full name, plus the SAME_PERSON list (shared machines make email alone unreliable)
            p = people.setdefault(k, dict(key=k, names={}, commits=0, first=d, last=d, sims=set(), added=0, removed=0, months={}))
            p["names"][an] = p["names"].get(an, 0) + 1
            p["commits"] += 1
            p["first"] = min(p["first"], d); p["last"] = max(p["last"], d)
            mo = d[:7]
            months[mo] = months.get(mo, 0) + 1
            p["months"][mo] = p["months"].get(mo, 0) + 1
            cur = dict(k=k, d=d, subj=subj, touched=set())
            continue
        if not line.strip() or cur is None:
            continue
        parts = line.split("\t")
        if len(parts) != 3:
            continue
        a, r, f = parts
        segs = f.split("/")
        fol = None
        if segs[0] == "sims" and len(segs) >= 4:
            fol = segs[1] + "/" + segs[2]
        elif segs[0] == "scorm file" and len(segs) >= 3:
            fol = segs[1] + "/" + segs[2].rsplit(".", 1)[0]
        if fol not in by_folder:
            continue
        s = by_folder[fol]
        g = s["git"]
        add = int(a) if a.isdigit() else 0
        rem = int(r) if r.isdigit() else 0
        if fol not in cur["touched"]:
            cur["touched"].add(fol)
            g["commits"] += 1
            g["first"] = min(g["first"] or cur["d"], cur["d"]); g["last"] = max(g["last"], cur["d"])
            g["addedBy"] = cur["k"]  # log runs newest first, so the last one seen is the oldest
            au = g["authors"].setdefault(cur["k"], dict(commits=0, added=0, removed=0))
            au["commits"] += 1
            if len(g["recent"]) < 6:
                g["recent"].append(dict(date=cur["d"], who=cur["k"], what=cur["subj"][:220]))
            people[cur["k"]]["sims"].add(fol)
        if f.endswith(".html"):
            au = g["authors"][cur["k"]]
            au["added"] += add; au["removed"] += rem
            people[cur["k"]]["added"] += add; people[cur["k"]]["removed"] += rem

    # display names: the longest cleaned variant
    names = {}
    for k, p in people.items():
        cands = sorted({clean_name(n) for n in p["names"]}, key=lambda n: (-len(n.split()), -len(n)))
        names[k] = display_name(k) or (cands[0] if cands else k)
    for s in sims:
        g = s["git"]
        auth = [dict(name=names.get(k, k), **v) for k, v in g["authors"].items()]
        auth.sort(key=lambda a: (-a["commits"], -a["added"]))
        g["authors"] = auth
        for r in g["recent"]:
            r["who"] = names.get(r["who"], r["who"])
        g["lead"] = auth[0]["name"] if auth else ""
        g["addedBy"] = names.get(g.get("addedBy"), g.get("addedBy", ""))
    team = []
    for k, p in people.items():
        led = [s["folder"] for s in sims if s["git"].get("lead") == names[k]]
        added = [s["folder"] for s in sims if s["git"].get("addedBy") == names[k]]
        team.append(dict(name=names[k], variants=len(p["names"]), commits=p["commits"], first=p["first"], last=p["last"],
                         sims=sorted(p["sims"]), led=led, addedSims=added, added=p["added"], removed=p["removed"], months=p["months"]))
    team.sort(key=lambda t: -t["commits"])
    return team, dict(sorted(months.items()))


# ---------------- scores ----------------
def clamp(x):
    return max(0.0, min(10.0, x))


def score(s):
    t, a = s["tech"], s["a11y"]
    depth = clamp(10 * math.log(max(s["lines"], 1500) / 1500) / math.log(10) * 0.65 + (2.2 if t["three"] else 0) + (0.8 if t["glsl"] else 0) + (0.5 if t["audio"] else 0))
    inter = clamp(4 * t["pointer"] + 1.5 * t["touch"] + 1.5 * t["keyboard"] + (2 if t["three"] else (1 if t["canvas2d"] else 0)) + 1 * t["audio"] + (0.5 if t["storage"] else 0))
    acc = clamp(min(a["aria"], 40) / 40 * 3.5 + 1.5 * a["reduced"] + min(a["media"], 12) / 12 * 2.5 + 1.0 * a["touch"] + 1.0 * a["mobile"] + 0.5 * a["help"])
    light = round(0.5 * download_score(s) + 0.5 * running_score(s), 2)
    mat = clamp(s["git"]["commits"] / 16 * 7 + 1.5 * s["shared"]["help"] + 1.5 * s["shared"]["theme"])
    sc = dict(depth=depth, interaction=inter, accessibility=acc, lightness=light, maturity=mat)
    sc = {k: round(v, 1) for k, v in sc.items()}
    sc["overall"] = round(0.30 * depth + 0.20 * inter + 0.20 * acc + 0.15 * light + 0.15 * mat, 2)
    return sc


def package_bytes(s):
    """What a learner downloads: the zipped SCORM package if there is one, else the page itself."""
    return s["scorm"]["bytes"] if s["scorm"].get("exists") and s["scorm"]["bytes"] else s["bytes"]


def download_score(s):
    kb = package_bytes(s) / 1024
    offline = s["scorm"].get("selfContained", not s["cdn"])
    return clamp(10 - 2.2 * math.log2(max(kb, 100) / 100) - (0 if offline else 1.0) + (0.5 if s["counts"]["fonts"] else 0))


def running_score(s):
    """Running cost. 3D: pixel budget 3, 60 fps cap 2.5, context-loss recovery 1.5, capped pixel ratio 1, base 2.
    2D pages are cheap to draw: 9, +1 for a frame cap or pausing when hidden."""
    js = s["_js"]
    if not s["tech"]["three"]:
        return clamp(9 + (1 if re.search(FPSCAP, js) or re.search(r"visibilitychange|document\.hidden", js) else 0))
    return clamp(2 + 3 * bool(re.search(PIXCAP, js)) + 2.5 * bool(re.search(FPSCAP, js)) + 1.5 * bool(re.search(GLRESET, js))
                 + 1 * bool(re.search(r"Math\.min\(\s*(?:window\.)?devicePixelRatio|setPixelRatio\(\s*Math\.min|devicePixelRatio\s*\|\|\s*1\)\s*,\s*\d", js)))


# ---------------- plain-language explanations ----------------
def kb(n):
    return ("%.1f MB" % (n / 1048576)) if n >= 1048576 else ("%d KB" % round(n / 1024))


def explain(s):
    t = s["tech"]
    plain = []
    if t["react"]:
        plain.append("Built with React: written as separate source files and compiled into this one file with Vite.")
    else:
        plain.append("Plain JavaScript, no framework. All code is in this file.")
    if t["three"]:
        extra = " Includes a 3D model stored in the file." if t["gltf"] else ""
        plain.append("Draws a 3D scene with three.js (WebGL)." + extra)
    elif t["canvas2d"]:
        plain.append("Draws its scene on a 2D canvas, redrawn every frame.")
    if t["glsl"]:
        plain.append("Uses GLSL shaders for sky, lighting or surfaces.")
    if t["audio"]:
        plain.append("Generates sound with Web Audio.")
    if s["counts"]["audio"]:
        plain.append("Contains %d recorded sound clip%s." % (s["counts"]["audio"], "s" if s["counts"]["audio"] != 1 else ""))
    if t["storage"]:
        plain.append("Saves some settings in the browser between visits.")
    plain.append("Works offline." if s["offline"] and not s["googleFonts"] else
                 ("Needs the internet to load three.js." if s["cdn"] else "Works offline; fonts load from Google and fall back to system fonts."))

    pro = []
    for l in s["libs"]:
        pro.append("%s %s - %s" % (l["name"], l["version"], l["how"]) if l["version"] else "%s - %s" % (l["name"], l["how"]))
    if not s["libs"]:
        pro.append("No third-party libraries; vanilla ES2015+ in inline scripts")
    pro.append("Rendering: " + ", ".join([x for x, on in (("WebGL", t["webgl"]), ("Canvas 2D", t["canvas2d"]), ("inline SVG", s["svg"] > 0)) if on]) or "DOM")
    if t["glsl"]:
        pro.append("Custom shader hooks found: %d (ShaderMaterial / GLSL / onBeforeCompile)" % t["glsl"])
    apis = [x for x, on in (("Web Audio", t["audio"]), ("Speech synthesis", t["speech"]), ("localStorage", t["storage"]), ("Pointer events", t["pointer"]), ("Touch input", t["touch"]), ("Keyboard input", t["keyboard"])) if on]
    if apis:
        pro.append("Browser APIs: " + ", ".join(apis))
    pro.append("Payload %s: code %s, images %s, fonts %s, audio %s, models %s" % (kb(s["bytes"]), kb(s["sizes"]["code"]), kb(s["sizes"]["images"]), kb(s["sizes"]["fonts"]), kb(s["sizes"]["audio"]), kb(s["sizes"]["models"])))
    pro.append("Responsive rules: %d @media blocks; reduced-motion %s; %d ARIA attributes" % (s["a11y"]["media"], "handled" if s["a11y"]["reduced"] else "not handled", s["a11y"]["aria"]))
    return plain, pro


def practices(s):
    out = {}
    js = s["_js"]
    for pid, *_, rx in PRACTICES:
        if rx:
            src = s["_code"] if pid in ("reduced", "arialive", "cssvars") else js   # markup/CSS practices
            m = re.search(rx, src)
            if m:
                out[pid] = snippet(src, m)
    if s["lint"]["modules"] or re.search(r"[\"']use strict[\"']", js):
        out["strict"] = "type=\"module\"" if s["lint"]["modules"] else "'use strict'"
    if s["offline"] and not s["googleFonts"]:
        out["selfcontained"] = "no external scripts or fonts"
    if s["shared"]["help"] or s["shared"]["theme"]:
        out["lofshared"] = ", ".join(k for k in ("help", "theme") if s["shared"][k])
    return out


# --- syntax checks run through Node, cached by file hash (local cache file, never published) ---
CACHE = os.path.join(HERE, ".check-cache.json")


def syntax_all(sims):
    try:
        cache = json.load(open(CACHE, encoding="utf-8"))
    except (OSError, ValueError):
        cache = {}
    todo = [s for s in sims if s["sha"] not in cache]
    if todo:
        items = [dict(id="%s|%d" % (s["sha"], i), code=x["code"], module=x["module"]) for s in todo for i, x in enumerate(s["_scripts"])]
        tin, tout = os.path.join(HERE, ".syntax-in.json"), os.path.join(HERE, ".syntax-out.json")
        with open(tin, "w", encoding="utf-8") as f:
            json.dump(items, f)
        try:
            r = subprocess.run(["node", "--experimental-vm-modules", "--no-warnings", os.path.join(HERE, "syntax.mjs"), tin, tout],
                               capture_output=True, text=True, stdin=subprocess.DEVNULL, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), timeout=300)
            res = json.load(open(tout, encoding="utf-8")) if r.returncode == 0 else None
        except (OSError, ValueError, subprocess.TimeoutExpired):
            res = None
        finally:
            for t in (tin, tout):
                if os.path.exists(t):
                    os.remove(t)
        if res is None:
            return False
        for s in todo:
            cache[s["sha"]] = [dict(script=int(x["id"].split("|")[1]) + 1, error=x["error"], line=x["line"]) for x in res if x["id"].startswith(s["sha"] + "|") and x["error"]]
        keep = {s["sha"] for s in sims}
        cache = {k: v for k, v in cache.items() if k in keep}
        with open(CACHE, "w", encoding="utf-8") as f:
            json.dump(cache, f)
    for s in sims:
        s["lint"]["syntax"] = cache.get(s["sha"], [])
    return True


def checks(s, catalog_entry):
    """level: critical = broken for learners now; improve = worth doing."""
    out, L = [], s["lint"]
    C = lambda area, text: out.append(dict(level="critical", area=area, text=text))
    I = lambda area, text: out.append(dict(level="improve", area=area, text=text))
    for e in L.get("syntax", []):
        C("Syntax", "Script %d does not parse%s: %s" % (e["script"], " (line %d)" % e["line"] if e["line"] else "", e["error"]))
    if L["broken"]:
        C("BrokenRef", "Points to file%s that do not exist: %s" % ("s" if len(L["broken"]) > 1 else "", ", ".join(L["broken"][:4])))
    if L["mixed"]:
        C("Mixed", "Loads %s over plain http, which browsers block on the https site." % ", ".join(L["mixed"][:3]))
    if L["debugger"]:
        C("Debugger", "Contains %d debugger statement%s: pauses the page when developer tools are open." % (L["debugger"], "s" if L["debugger"] > 1 else ""))
    if s["scorm"]["status"] != "current":
        C("SCORM", {"missing": "No SCORM package yet.", "outdated": "SCORM package is older than the simulation: rebuild it.", "incomplete": "SCORM package is missing files.", "unreadable": "SCORM package could not be opened."}[s["scorm"]["status"]])
    if s["cdn"] and not s["scorm"].get("selfContained"):
        C("OfflinePkg", "Loads three.js from a CDN and its SCORM package does not carry a copy: fails in an LMS that blocks outside scripts.")
    if catalog_entry is None:
        I("Catalog", "Not listed in data/projects.js, so the gallery does not show it.")
    if package_bytes(s) > 1.5 * 1048576:
        big = max(("images", "fonts", "audio", "models", "code"), key=lambda k: s["sizes"][k])
        what = "SCORM package (zipped)" if s["scorm"].get("exists") else "file"
        I("Weight", "%s %s, mostly %s. Slow to open on weak connections and in an LMS." % (kb(package_bytes(s)), what, big))
    # one name everywhere: the LMS title and the gallery title match, and the page title shows that name
    # (a subtitle after it is fine)
    names = []
    gal = html.unescape((catalog_entry or {}).get("title") or "")
    lms = s["scorm"].get("title", "")
    page = html.unescape(s["htmlTitle"] or "")
    if gal and lms and gal != lms:
        names.append("LMS title \u201c%s\u201d, gallery \u201c%s\u201d" % (lms, gal))
    want = lms or gal
    if want and page and want.lower() not in page.lower():
        names.append("page title \u201c%s\u201d does not contain \u201c%s\u201d" % (page, want))
    if names:
        I("Names", "Names differ: " + "; ".join(names) + ".")
    if s["tech"]["three"]:
        js = s["_js"]
        if not re.search(GLRESET, js):
            I("GLReset", "No recovery from graphics resets: if the graphics driver resets the 3D view, it stays black or frozen.")
        if not re.search(PIXCAP, js):
            I("PixelCap", "No cap on the pixels the 3D view draws: on large or sharp screens it can draw over 10 million pixels a frame and stutter.")
    if s["cdn"] and s["scorm"].get("selfContained"):
        I("Offline", "Opened on its own it loads three.js from a CDN and needs the internet; its SCORM package carries a copy.")
    if s["scores"]["accessibility"] < 3:
        I("Accessibility", "Few screen-reader labels and little layout adaptation for small screens.")
    if not s["a11y"]["reduced"]:
        I("Motion", "Does not respect the system's reduce-motion setting.")
    if L["imgNoAlt"]:
        I("Alt", "%d image%s without alt text." % (L["imgNoAlt"], "s" if L["imgNoAlt"] > 1 else ""))
    if L["dupIds"]:
        I("DupIds", "Repeated element ids: %s. Labels and scripts may pick the wrong element." % ", ".join(L["dupIds"][:5]))
    miss = [x for x, ok in (("lang attribute", L["lang"]), ("viewport tag", L["viewport"]), ("title", L["title"])) if not ok]
    if miss:
        I("Basics", "Missing " + ", ".join(miss) + ".")
    if L["logs"] > 3:
        I("Logs", "%d console.log calls left in the code." % L["logs"])
    if s.get("notesStale"):
        I("Notes", "The simulation changed after its Inside-the-sim note was written: review the note.")
    if not s["howTo"]:
        I("Help", "No How to Use steps found.")
    if s["git"]["commits"] <= 2:
        I("History", "Only %d change%s in git: likely little review so far." % (s["git"]["commits"], "" if s["git"]["commits"] == 1 else "s"))
    return out


def catalog_problems(cat):
    """Gallery entries that link to a simulation file that is not there."""
    out = []
    for folder, e in cat.items():
        if e.get("status") == "coming-soon" or not e.get("url"):
            continue
        if not os.path.exists(os.path.normpath(os.path.join(ROOT, "categories", e["url"]))):
            out.append(dict(title=e.get("title") or folder, url=e["url"]))
    return out


def project_tooling():
    files = git("ls-files").split("\n")
    ext = lambda e: sum(1 for f in files if f.lower().endswith(e))
    return [
        dict(name="Simulations", langs="HTML, CSS, JavaScript (+ GLSL in 3D sims)", what="%d single-file pages under sims/" % ext(".html")),
        dict(name="Gallery site", langs="HTML, CSS, JavaScript", what="index.html, categories/, assets/, data/projects.js"),
        dict(name="Deployment", langs="YAML", what="GitHub Actions workflow publishes the repository to GitHub Pages on every push to main"),
        dict(name="SCORM packages", langs="XML + zip", what="%d zips, each with imsmanifest.xml, the simulation and its offline copies of libraries and fonts" % ext(".zip")),
        dict(name="Sim Insights builder", langs="Python 3 (standard library) + Node.js", what="sim-insights/: reads the code and git history, checks syntax with Node; GitHub Actions rebuilds it on every push"),
    ]


# ---------------- notes ----------------
# notes/<Folder>.json hold hand-written analysis of each simulation's code: its model,
# what each control changes, worked numbers, what it leaves out. Each note records the
# sha256 of the simulation file it was written against, so a later edit to the
# simulation flags the note as possibly out of date.
def sha256(p):
    """File hash with line endings normalised, so Windows and GitHub checkouts agree."""
    return hashlib.sha256(rd(p).replace(b"\r\n", b"\n")).hexdigest()


def load_notes():
    out = {}
    for p in glob.glob(os.path.join(NOTES, "*.json")):
        try:
            with open(p, encoding="utf-8") as f:
                n = json.load(f)
            out[n["sim"]] = n
        except (OSError, ValueError, KeyError):
            pass
    return out


def stamp_notes():
    """Record the current simulation hash in every note that has none yet."""
    done = 0
    for p in sorted(glob.glob(os.path.join(NOTES, "*.json"))):
        with open(p, encoding="utf-8") as f:
            n = json.load(f)
        if n.get("simSha256"):
            continue
        sims = glob.glob(os.path.join(ROOT, "sims", n["sim"], "*.html"))
        if len(sims) != 1:
            print("skip %s: %d html files" % (n["sim"], len(sims)))
            continue
        n["simSha256"] = sha256(sims[0])
        n["written"] = date.today().isoformat()
        with open(p, "w", encoding="utf-8") as f:
            json.dump(n, f, ensure_ascii=False, indent=1)
        done += 1
    print("stamped %d note(s)" % done)


# ---------------- build ----------------
def build(quiet=False):
    t0 = time.time()
    cat = catalog()
    notes = load_notes()
    sims = []
    for p in sorted(glob.glob(os.path.join(ROOT, "sims", "*", "*", "*.html"))):
        rp = p.replace("\\", "/")
        if "testing-dummies" in rp:
            continue
        c = rp.split("/sims/")[1].split("/")[0]
        s = analyse(p, c)
        info = cat.get(s["folder"], {})
        s["name"] = info.get("title") or s["htmlTitle"] or s["folder"].split("/")[1]
        s["status"] = info.get("status", "not in catalog")
        s["description"] = info.get("description", "")
        n = notes.get(s["folder"])
        if n:
            s["notes"] = {k: n.get(k) for k in ("summary", "model", "controls", "leavesOut", "teaching", "tech", "written")}
            s["notesStale"] = bool(n.get("simSha256")) and n["simSha256"] != sha256(p)
        sims.append(s)
    team, months = history(sims)
    syntax_ok = syntax_all(sims)
    for s in sims:
        s["scores"] = score(s)
        s["plain"], s["pro"] = explain(s)
        s["practices"] = practices(s)
        s["checks"] = checks(s, cat.get(s["folder"]))
        s.pop("_scripts"); s.pop("_js"); s.pop("_code")
    sims.sort(key=lambda s: -s["scores"]["overall"])
    for i, s in enumerate(sims, 1):
        s["rank"] = i
    head = git("log", "-1", "--format=%h\x1f%as\x1f%s").split("\x1f")
    data = dict(
        generatedAt=datetime.now().strftime("%Y-%m-%d %H:%M:%S"), buildSeconds=round(time.time() - t0, 1),
        repo=dict(head=head[0].strip() if head else "", headDate=head[1] if len(head) > 1 else "", headSubject=(head[2].strip()[:200] if len(head) > 2 else ""),
                  totalCommits=sum(t["commits"] for t in team), firstCommit=min((t["first"] for t in team), default="")),
        sims=sims, team=team, months=months,
        checkedAt=datetime.now().strftime("%Y-%m-%d %H:%M:%S"), syntaxChecked=syntax_ok, catalogProblems=catalog_problems(cat),
        apiDefs=[a[:3] for a in APIS], practiceDefs=[p[:5] for p in PRACTICES], tooling=project_tooling(),
    )
    data["version"] = "%s|%d|%s" % (data["repo"]["head"], len(sims), sum(s["bytes"] for s in sims))
    js = "window.SIM_INSIGHTS = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n"
    tmp = OUT + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(js)
    os.replace(tmp, OUT)
    data["published"] = publish(data, quiet)
    if not quiet:
        print("Sim Insights: %d simulations, %d contributors, built in %.1fs -> %s" % (len(sims), len(team), time.time() - t0, OUT))
    return data


# ---------------- published copy ----------------
def publish(data, quiet=True):
    """Write ../insights/: the page, its data (data.json) and version.json, which open pages poll.
    GitHub Actions runs this on every push to main, so the live copy always matches the repository.
    Files are only rewritten when they change."""
    os.makedirs(PUB, exist_ok=True)
    stable = {k: v for k, v in data.items() if k not in ("generatedAt", "checkedAt", "buildSeconds", "live", "serverVersion")}
    version = hashlib.sha256(json.dumps(stable, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:16]
    page = rd(os.path.join(HERE, "index.html")).decode("utf-8").replace("<head>", "<head>\n<script>window.SI_PUBLISHED = true;</script>", 1)
    page_path = os.path.join(PUB, "index.html")
    if not os.path.exists(page_path) or rd(page_path).decode("utf-8") != page:
        with open(page_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(page)
    vpath, dpath = os.path.join(PUB, "version.json"), os.path.join(PUB, "data.json")
    try:
        old = json.load(open(vpath, encoding="utf-8")).get("version")
    except (OSError, ValueError):
        old = None
    if old == version and os.path.exists(dpath):
        return "unchanged"
    with open(dpath, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    with open(vpath, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"version": version, "generatedAt": data["generatedAt"]}, f)
    if not quiet:
        print("Published copy updated -> insights/ (version %s)" % version)
    return "updated"


def signature():
    parts = []
    for pat in ("sims/*/*/*.html", "scorm file/*/*.zip", "data/projects.js", "sim-insights/notes/*.json", ".git/HEAD", ".git/logs/HEAD", ".git/refs/heads/*"):
        for p in glob.glob(os.path.join(ROOT, pat)):
            try:
                st = os.stat(p)
                parts.append("%s:%d:%d" % (p, st.st_mtime_ns, st.st_size))
            except OSError:
                pass
    return "|".join(sorted(parts))


if __name__ == "__main__":
    if "--stamp-notes" in sys.argv:
        stamp_notes()
    build(quiet="--quiet" in sys.argv)
