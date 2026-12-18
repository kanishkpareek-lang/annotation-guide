"""Build the Spinny Annotation Guide.

Usage:   python build_guide.py
Labels:  labels.json (label lists copied from the annotation tool).
Images:  images/<model>/<label>_1.jpg ... - shrunk to max 1600 px, JPEG q85.
Version: VERSION file.

Two outputs:
  site/index.html + site/images/...   the website (GitHub Pages): small page, each image is its own file,
                                       downloaded only when its label is opened.
  dist/Spinny_Annotation_Guide_v<ver>.html   ONE self-contained file (every image packed inside) for
                                       sending offline; attached to the GitHub Release.
"""
import base64, hashlib, io, json, os, re, shutil, sys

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
    """images/<model>/*.jpg|png -> {label key: [(source file, served name, jpeg bytes), ...]}, shrunk to max 1600 px."""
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
        served = re.sub(r"[^A-Za-z0-9_-]+", "_", stem).lower() + ".jpg"      # URL-safe file name
        out.setdefault(norm(stem), []).append((f, served, buf.getvalue()))
    return out


SITE = os.path.join(HERE, "site")
shutil.rmtree(os.path.join(SITE, "images"), ignore_errors=True)           # no stale images from older builds
data_web, data_one, unused_imgs = [], [], []
for key, title, job, desc in MODELS:
    if job not in jobs:
        sys.exit("STOP: labels.json has no %s list" % job)
    labels = [l for l in jobs[job] if l not in HIDE.get(key, ())]
    refs = ref_images(key)
    rows_web, rows_one = [], []
    for l in labels:
        web, one = [], []
        for _, served, raw in refs.pop(norm(l), []):
            d = os.path.join(SITE, "images", key)
            os.makedirs(d, exist_ok=True)
            open(os.path.join(d, served), "wb").write(raw)
            # ?v=<content hash>: a replaced image gets a new URL, so browsers never show the old cached copy
            web.append("images/%s/%s?v=%s" % (key, served, hashlib.md5(raw).hexdigest()[:8]))
            one.append("data:image/jpeg;base64," + base64.b64encode(raw).decode())
        rows_web.append({"name": l, "file": file_name(l), "imgs": web})
        rows_one.append({"name": l, "file": file_name(l), "imgs": one})
    unused_imgs += ["images/%s/%s" % (key, f) for v in refs.values() for f, _, _ in v]
    data_web.append({"key": key, "title": title, "job": job, "desc": desc, "labels": rows_web})
    data_one.append({"key": key, "title": title, "job": job, "desc": desc, "labels": rows_one})
data = data_web

read = lambda n: open(os.path.join(HERE, n), encoding="utf-8").read().strip()
VERSION = read("VERSION")
tpl = (open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
       .replace("__VERSION__", VERSION)
       .replace("__LOGO__", read("spinny_logo_64_base64.txt"))
       .replace("__CAR__", read("car_base64.txt"))
       .replace("__EMBED__", "{}")
       .replace("__STANDALONE__", "true"))
render = lambda d: tpl.replace("__DATA__", json.dumps(d, ensure_ascii=False))

# 1) website: small page + separate image files
out = os.path.join(SITE, "index.html")
open(out, "w", encoding="utf-8", newline="\n").write(render(data_web))
open(os.path.join(SITE, ".nojekyll"), "w").close()     # serve files exactly as built

# 2) single self-contained file for offline sharing (GitHub Release)
os.makedirs(os.path.join(HERE, "dist"), exist_ok=True)
one = os.path.join(HERE, "dist", "Spinny_Annotation_Guide_v%s.html" % VERSION)
open(one, "w", encoding="utf-8", newline="\n").write(render(data_one))

img_bytes = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(os.path.join(SITE, "images")) for f in fs)
print("version:", VERSION)
print("labels:", ", ".join("%s %d" % (d["title"], len(d["labels"])) for d in data))
print("website page %.2f MB + images %.1f MB (loaded one label at a time) -> %s" % (os.path.getsize(out) / 1e6, img_bytes / 1e6, out))
print("single file  %.1f MB -> %s" % (os.path.getsize(one) / 1e6, one))
for u in unused_imgs:
    print("  WARNING: not used, name matches no label:", u)
for d in data:
    n = sum(1 for l in d["labels"] if l["imgs"])
    if n:
        print("reference images: %s - %d labels, %d images | no image: %s" % (d["title"], n,
              sum(len(l["imgs"]) for l in d["labels"]),
              ", ".join(l["name"] for l in d["labels"] if not l["imgs"]) or "-"))
