# Dataset provenance, licensing and reproducibility

Last reviewed: 2026-12-18

## Separation of data kinds

Real, synthetic and unlabelled data are kept separate and must not be mixed
silently in training or evaluation:

| Kind | Sets | Use |
|---|---|---|
| Synthetic (generated here) | Hard Synthetic Punjab Plates | Pretraining / augmentation. Synthetic accuracy is **not** evidence of real-world performance. |
| Synthetic + real (third-party) | P-LPCD (40,000 synthetic + 650 real) | Pretrain on synthetic, fine-tune/evaluate on real. |
| Real, labelled/draft-labelled | Pakistani Plate Crops (101, draft OCR labels); collected Kaggle/GitHub sets credited in README | Fine-tuning and held-out evaluation. Draft labels need verification before use as ground truth. |
| Real, unlabelled | Bike Plate Crops (2,141; general robustness, not all Pakistani) | Labelling candidates / robustness checks only. |

## Provenance and licensing

- **Generator code + Hard Synthetic Punjab Plates** — Muhammad Ahmar, MIT
  (see `LICENSE`). Generated plates are synthetic renderings; they do not
  depict real vehicles or people.
- **P-LPCD** — Punjab Pakistan Synthetic and Real License Plate Character
  Datasets, Zenodo DOI 10.5281/zenodo.17182320, **CC BY 4.0**. Cite and credit
  the original authors; this repository does not re-license it.
- **Collected real-photo sets** (Kaggle/GitHub, authors credited in README) —
  each remains under its original owner's terms. They are redistributed for
  research/education with attribution; check the source page before any
  commercial use. Owners can request removal via an issue.
- No licence in this repository grants rights over third-party images beyond
  what their original terms allow.

## Annotation format

- YOLO detection format, one `.txt` per image: `class cx cy w h`, all
  coordinates normalised to 0–1.
- 37 classes: ids `0–25` = `A–Z`, `26–35` = `0–9`, `36` = `PUNJAB` (green strip).
- Synthetic image size varies (plate templates ~416–500 px wide before
  degradation/rotation); exact per-file dimensions are in `manifest.json`.

## Reproducible generation and splits

Setup order — Windows, then Apple/macOS, then Linux:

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
```

- `--seed` controls plate content, degradation and the train/val/test split
  (default ratios 0.8/0.1/0.1, override with `--train-ratio` etc.).
- `--font PATH` (repeatable) or the `PLATE_FONT` environment variable pins a
  font; otherwise system fonts are tried (Windows/macOS/Linux paths) and
  finally Pillow's bundled default font, so generation does not crash on a
  machine without the original fonts. The fonts actually available are
  recorded in the manifest — pin a font if you need identical pixels across
  machines.
- Output: `images/`, `labels/`, `train.txt`, `val.txt`, `test.txt`,
  `dataset.yaml`, and `manifest.json`.
- `manifest.json` records dataset version, seed, count, split ratios/counts,
  class list and per-class box counts, fonts, annotation format, and a
  SHA-256 checksum, dimensions and box count for every file. Verify a copy
  by recomputing the checksums.
- Same seed + same Pillow/NumPy versions + same font set reproduces the same
  labels and splits; JPEG bytes can differ across Pillow versions.

## Known limitations

- Synthetic plates approximate Punjab styles (green strip, two-line back
  plates, year digits) but do not cover every province, plate colour,
  font, camera angle or occlusion found in the wild.
- Rotation box transforms are axis-aligned approximations.
- The 101-crop labels are drafts (auto-labelled, verification pending).
- Report real-world results only on held-out **real** plates, never on
  synthetic test splits.
