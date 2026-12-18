# Spinny Annotation Guide - change log

Version rule (set by the user 2026-12-12):
- +0.1 (v1.5 -> v1.6) ONLY when images are added to a model that had none before.
- Next whole number (v2.0) ONLY for a major change to the tool/guide.
- Anything else (more images in a model that already has some, replacing images, tag removal, label removal, small fixes) keeps the same version; the file is rebuilt under the same number and the change is noted here.

| Version | Date | Type | What changed |
|---|---|---|---|
| v1.0 | 2026-12-12 | - | Baseline: 10 models, 218 labels; Parts & Panels reference images (52 labels, 89 images) with scroll-wheel zoom, drag, full screen; label tags removed from images; new Antenna images; arrow keys move between images, then labels. |
| v1.1 | 2026-12-12 | minor | SVM Housing: 2 reference images added (label tag removed). |
| v1.2 | 2026-12-12 | minor | Quarter panel glass: 3 reference images added. |
| v1.3 | 2026-12-12 | minor | Side Branding: 2 reference images added (label tag removed). |
| v1.4 | 2026-12-12 | minor | Tow hook cap: 2 reference images added. |
| v1.5 | 2026-12-12 | minor | Reverse parking sensor: 1 reference image added. |
| v1.5 | 2026-12-12 | fix | Every image now sits in the same 16:9 frame with an even margin (taller 4:3 photos no longer touch the frame edge); zoom hint moved below the image. |
| v1.5 | 2026-12-12 | fix | Polish: home text and empty labels say "reference image" instead of video/recording; footer shows guide name + version; label list shows image count per label; full-screen title in Title Case. |
| v1.5 | 2026-12-12 | fix | No white strip above the purple header when scrolling/bouncing past the top of the page. |
| v1.5 | 2026-12-12 | images | Dickey Mounted Tail Light: 3 reference images added (label tag removed). |
| v1.5 | 2026-12-12 | fix | Label list: long names with "/" (e.g. Sealant Missing/Crack/Repaired) wrap inside the card; "No image yet" no longer overflows. |
| v1.5 | 2026-12-18 | fix | Phones: pinch to zoom, one-finger drag when zoomed, double-tap to reset; at 1x a finger on the image still scrolls the page. No visual change; mouse and keyboard work as before. |
| v1.5 | 2026-12-18 | fix | First load: the header shows at once with a slim purple-pink progress line under it, and a shimmering skeleton of the home page (hero + model cards) fills the page until the guide is ready. Appears only if loading takes over ~0.3 s; replaces the earlier full-screen loader. |
| v1.5 | 2026-12-18 | fix | Website is now light: the page is ~0.1 MB (was 20 MB) and each image is its own file, downloaded only when its label is opened; the label's other images and the next label's first image preload in the background; a soft shimmer shows in the frame while an image downloads. The single self-contained file (all images inside, 20 MB) is still built and attached to the GitHub Release for offline sharing. |
