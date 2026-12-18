# Pakistani Number Plate Datasets 🇵🇰

**Open datasets for Automatic Number Plate Recognition (ANPR) in Pakistan** — real and synthetic
Punjab plate crops with character-level labels, ready for YOLO training.

Built for the [University Gate Security System](https://github.com/itxAhmar/gate-security-system)
by [Muhammad Ahmar](https://github.com/itxAhmar), BS Artificial Intelligence, University of Layyah.

![Hard synthetic Punjab plate samples](docs/hard_synthetic_samples.png)

## Why this exists

Pakistan has no standard national plate dataset, and public Pakistani plate data is scarce.
Punjab plates have their own style — green Punjab strip, two-line back plates, small year
digits — and generic OCR models struggle with them. This repository collects and generates
training data specifically for that reality.

## Datasets

| Dataset | Images | Labels | Download |
|---|---|---|---|
| **Hard Synthetic Punjab Plates** (generated here) | 30,000 | YOLO character boxes, 37 classes | [Releases](https://github.com/itxAhmar/pakistani-plate-datasets/releases) / [Drive folder](https://drive.google.com/drive/folders/1AxTuT1eqHd2Wj90lztZjLfdXZQdwTtpP) |
| **P-LPCD** (Punjab synthetic + real) | 40,000 synthetic + 650 real | YOLO character boxes, 37 classes | [Drive folder](https://drive.google.com/drive/folders/1AxTuT1eqHd2Wj90lztZjLfdXZQdwTtpP) / [Zenodo](https://doi.org/10.5281/zenodo.17182320) |
| **Pakistani Plate Crops** | 101 real crops | Draft OCR labels (CSV) | [Releases](https://github.com/itxAhmar/pakistani-plate-datasets/releases) / [Drive folder](https://drive.google.com/drive/folders/1AxTuT1eqHd2Wj90lztZjLfdXZQdwTtpP) |
| **Bike Plate Crops** | 2,141 crops | Unlabelled | [Releases](https://github.com/itxAhmar/pakistani-plate-datasets/releases) / [Drive folder](https://drive.google.com/drive/folders/1AxTuT1eqHd2Wj90lztZjLfdXZQdwTtpP) |

### Real-world datasets collected from public sources

Original photos collected from Kaggle and GitHub, each credited to its author.
Together with P-LPCD real plates and the crops above: **2,100+ real Pakistani plate images**.

| Dataset | Images | Labels | Source |
|---|---|---|---|
| Pakistani License Plates (Roboflow export) | 645 | YOLO plate boxes | [Kaggle — Awais Bhatti](https://www.kaggle.com/datasets/awaisbhatti2811/pakistani-number-plate1) |
| Pakistani License Number Plates Data Set | 260 | — | [GitHub — iAhsanJaved](https://github.com/iAhsanJaved/Pakistani-License-Number-Plates-Data-Set) |
| Pakistan Vehicle Number Plate Dataset | 203 | — | [GitHub — usmanweb](https://github.com/usmanweb/Pakistan-Vehicle-Number-Plate-Dataset) |
| Pakistani License Number Plates Data | 108 | — | [Kaggle — Zakir Khan](https://www.kaggle.com/datasets/zakirkhanaleemi/pakistani-car-number-plates-data) |
| Pakistani Number Plates YOLOv11 | 100 | YOLO plate boxes | [Kaggle — Muhammad Aizaz](https://www.kaggle.com/datasets/muhammadaizaz1/pakistani-number-plates-yolov11) |
| Pakistani Vehicle Number Plate (ANPR) Yolo | 76 | YOLO plate boxes | [Kaggle — Ubaid Ahmad](https://www.kaggle.com/datasets/ubaidp1049/pakistani-vehicle-number-plate-anpr-yolo) |

Classes: `A–Z`, `0–9`, and `PUNJAB` (the green strip), ids `0–36`.

![Punjab plate templates](docs/punjab_templates_samples.png)

## Quick start

```bash
# 1. Download a dataset zip from Releases and unzip it
# 2. Train a character detector with Ultralytics YOLO
pip install ultralytics
yolo detect train model=yolo11s.pt data=dataset.yaml imgsz=640 epochs=40 batch=64
```

Generate your own hard synthetic plates (blur, night, tilt, dirt, year digits),
reproducibly — seed, count, output directory and font are configurable, and
every run writes YOLO labels, deterministic train/val/test splits and a
`manifest.json` with per-file SHA-256 checksums and class counts:

Setup (Windows first, then Apple/macOS, then Linux):

```powershell
# Windows
py -m pip install -r requirements.txt
py generate_hard_synthetic.py --seed 42 --count 30000 --output-dir output/hard_synthetic
```

```bash
# Apple / macOS, then Linux
python3 -m pip install -r requirements.txt
python3 generate_hard_synthetic.py --seed 42 --count 30000 \
    --output-dir output/hard_synthetic
# optional: --font /path/to/Font-Bold.ttf  (falls back to system fonts,
# then Pillow's bundled font, on Windows/macOS/Linux)
```

Provenance, licensing, data-kind separation (real vs synthetic vs
unlabelled), annotation format and limitations:
[docs/PROVENANCE.md](docs/PROVENANCE.md). Tests:
`python -m unittest discover -s tests -v` (also run in CI).

## Results so far

Trained on P-LPCD (synthetic pretrain → real fine-tune), evaluated on 150 held-out real
Punjab plates, full-plate exact match:

| Model | Character mAP50 | Exact plates |
|---|---|---|
| YOLO11s v1 | 0.979 | 118/150 (78.7%) |
| YOLO11s v2 (hard synthetic + augmentation) | training | target 90% |

Training notebooks (Kaggle, free GPU):
- v1: https://www.kaggle.com/code/ahmar786/punjab-plate-char-training-gate-security
- v2: https://www.kaggle.com/code/ahmar786/punjab-plate-char-training-v2-90-target

## Credits and licences

- **P-LPCD** — Punjab Pakistan Synthetic and Real License Plate Character Datasets,
  [Zenodo 17182320](https://doi.org/10.5281/zenodo.17182320), CC BY 4.0. Please cite the original authors.
- **Hard Synthetic Punjab Plates** and the generator code — Muhammad Ahmar, MIT licence (see `LICENSE`; third-party sets keep their own terms — see [docs/PROVENANCE.md](docs/PROVENANCE.md)).
- Plate crops were collected for research/education. If you are the owner of any image
  and want it removed, open an issue.

## Citation

```bibtex
@misc{ahmar_pakistani_plate_datasets,
  author = {Muhammad Ahmar},
  title  = {Pakistani Number Plate Datasets},
  year   = {2026},
  url    = {https://github.com/itxAhmar/pakistani-plate-datasets}
}
```

⭐ If this helps your ANPR project, a star helps other Pakistani developers find it.
