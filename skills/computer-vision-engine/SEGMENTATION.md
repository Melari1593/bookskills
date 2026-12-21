# v0.3.0 — Biological segmentation
Run from skill root: python -m pip install -r requirements-vision.txt
Then python -m pytest tests
Example: python -m algorithms.biological_pipeline micrograph.png results --pixel-size 0.5 --unit um
For connected hyphae do not use --split by default; for touching approximately round cells try --split and validate instances. For dark fibers use --polarity dark. Without calibration outputs are in pixels. Labels are saved as NumPy arrays and measurements as JSON. Area fraction is not volumetric porosity.
## Optional models
Cellpose and SAM adapters accept caller-loaded models; weights, installation and domain validation are not included. SAM uses a user-provided box; Cellpose parameters depend on model version. Compare against manual masks using Dice/IoU, and instance-level precision/recall for cells. Split by biological sample, not image tiles.
## References
https://docs.opencv.org/
https://cellpose.readthedocs.io/
https://github.com/facebookresearch/segment-anything
https://scikit-image.org/
