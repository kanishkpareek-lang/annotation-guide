"""Build the Spinny Annotation Guide as ONE self-contained page: site/index.html.

Usage:   python build_guide.py
Labels:  labels.json (label lists copied from the annotation tool).
Images:  images/<model>/<label>_1.jpg ... - embedded in the page, shrunk to max 1600 px.
Version: VERSION file. GitHub Actions runs this on every push and publishes site/.
"""
import base64, io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
jobs = json.load(open(os.path.join(HERE, "labels.json"), encoding="utf-8"))

# card order, folder key, title, job in the tool, one-line description
MODELS = [
    ("dent",      "Dent",            "dent_segmentation",           "Dents on the outer body panels"),
    ("parts",     "Parts & Panels",  "panel_and_part_segmentation", "Every outer panel, glass, light and trim part"),
    ("diffuse",   "Diffuse",         "scratch_segmentation",        "Scratches, cracks, fading and other surface damage"),
    ("interior",  "Interior",        "interior_segmentation",       "Cabin parts and their condition"),
    ("ub",        "Underbody",       "ub_parts_segmentation",       "Parts under the car and their condition"),
    ("bonnet",    "Bonnet",          "bonnet_segmentation",         "Engine bay parts under the bonnet and their condition"),
    ("structure", "Structure",       "punches_segmentation",        "Structural damage, repairs and punches"),
    ("corrosion", "Corrosion",       "corrosion_segmentation",      "Rust, major and minor"),
    ("tyre",      "Tyre",            "tyre_segmentation",           "Tyre damage on the sidewall and tread"),
    ("battery",   "Battery",         "battery_segmentation",        "Battery terminals and leakage"),
]

# labels left out of the guide (the tool still has them)
HIDE = {
    "parts": {"Front Windshield Moulding", "Rear Windshield Moulding", "Sunvisor", "Cowl top corner"},
}


def file_name(label):
    return re.sub(r'[\\/:*?"<>|]+', "-", label).strip()


def norm(s):
    """Match key for reference images: lowercase letters/digits only, '_1' '_2' suffix removed."""
    return re.sub(r"[^a-z0-9]", "", re.sub(r"_\d+$", "", s).lower())


def ref_images(key):
    """images/<model>/*.jpg|png -> {label key: [(file, jpeg data URI), ...]}, shrunk to max 1600 px."""
    folder = os.path.join(HERE, "images", key)
    out = {}
    if not os.path.isdir(folder):
        return out
    from PIL import Image, ImageOps
    for f in sorted(os.listdir(folder), key=lambda s: (norm(os.path.splitext(s)[0]), s.lower())):
        stem, ext = os.path.splitext(f)
        if ext.lower() not in (".jpg", ".jpeg", ".png", ".webp"):
            continue
        im = ImageOps.exif_transpose(Image.open(os.path.join(folder, f))).convert("RGB")
        im.thumbnail((1600, 1600), Image.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=85, optimize=True)
        out.setdefault(norm(stem), []).append((f, "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()))
    return out


data, unused_imgs = [], []
for key, title, job, desc in MODELS:
    if job not in jobs:
        sys.exit("STOP: labels.json has no %s list" % job)
    labels = [l for l in jobs[job] if l not in HIDE.get(key, ())]
    refs = ref_images(key)
    rows = [{"name": l, "file": file_name(l), "imgs": [u for _, u in refs.pop(norm(l), [])]} for l in labels]
    unused_imgs += ["images/%s/%s" % (key, f) for v in refs.values() for f, _ in v]
    data.append({"key": key, "title": title, "job": job, "desc": desc, "labels": rows})

read = lambda n: open(os.path.join(HERE, n), encoding="utf-8").read().strip()
VERSION = read("VERSION")
page = (open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
        .replace("__VERSION__", VERSION)
        .replace("__DATA__", json.dumps(data, ensure_ascii=False))
        .replace("__LOGO__", read("spinny_logo_64_base64.txt"))
        .replace("__CAR__", read("car_base64.txt"))
        .replace("__EMBED__", "{}")
        .replace("__STANDALONE__", "true"))

os.makedirs(os.path.join(HERE, "site"), exist_ok=True)
out = os.path.join(HERE, "site", "index.html")
open(out, "w", encoding="utf-8", newline="\n").write(page)
# no Jekyll processing on GitHub Pages: serve index.html exactly as built
open(os.path.join(HERE, "site", ".nojekyll"), "w").close()

print("version:", VERSION)
print("labels:", ", ".join("%s %d" % (d["title"], len(d["labels"])) for d in data))
print("file size %.1f MB -> %s" % (os.path.getsize(out) / 1e6, out))
for u in unused_imgs:
    print("  WARNING: not used, name matches no label:", u)
for d in data:
    n = sum(1 for l in d["labels"] if l["imgs"])
    if n:
        print("reference images: %s - %d labels, %d images | no image: %s" % (d["title"], n,
              sum(len(l["imgs"]) for l in d["labels"]),
              ", ".join(l["name"] for l in d["labels"] if not l["imgs"]) or "-"))
