<div align="center">

<img src="docs/figures/cubeocc-overview.png" alt="Concept illustration of CubeOCC, from an RGB optical display through camera capture and FPGA processing to recovered bits" width="1100">

<sub>AI-generated concept illustration of the intended communication workflow.</sub>

# CubeOCC

**From optical colour grids to verified FPGA receiver logic**

SystemVerilog · Python · Optical Camera Communication · Multiclass SVM

[Results](#rgb-results) · [Quick start](#quick-start) · [My contributions](#my-contributions) · [Documentation](#documentation)

</div>

CubeOCC encodes a digital message into illuminated grids and recovers it from camera images. It combines optical frame design, perspective correction, colour classification, error-correction experiments and FPGA verification.

This is **Mohsen Safari's fork** of the project developed collaboratively with **Armin Mashhadi Ebrahim**. It includes the RGB receiver experiments and a documented account of my contributions. [Upstream repository](https://github.com/ARSHMINGHM/CubeOCC) · [Contribution details](docs/MOHSEN_CONTRIBUTIONS.md)

<p align="center">
<img src="sim/rgb_baseline_pilot_20261127/qa/grid_overlays_contact_sheet.png" alt="Captured optical frames after perspective correction, showing the 8 by 8 RGB grid" width="900">
</p>

## How it works

```mermaid
flowchart LR
    A["Message / file"] --> B["ECC and frame mapping"]
    B --> C["Optical display"]
    C --> D["Camera capture"]
    D --> E["ROI and perspective correction"]
    E --> F["8 × 8 cell sampling"]
    F --> G["RGB classification"]
    G --> H["Ordered bits and payload recovery"]
```

Python prepares a rectified **160 × 120 RGB image**. Each cell contributes 81 pixels from a central circular region. The original classifier uses the three channel sums, evaluates eight class scores and selects a three-bit colour symbol.

The **three-input integer classifier and sampler** run in SystemVerilog/XSim. The **15-feature calibrated classifier** runs in Python, combining RGB intensity, START-frame reference, per-frame scaling, channel ranks and colour proportions. Implementing those features in hardware is a planned next step.

## Frame protocol

An **8 × 8 grid** contains four corner markers, one toggling CLK cell and **59 data-bearing cells**. All eight RGB combinations are legal, including black and white.

| Property | Grayscale | RGB |
|---|---:|---:|
| Bits per data cell | 1 | 3 |
| Physical data capacity per frame | 59 bits | 177 bits |
| Mapping | Off / on | `4R + 2G + B` |

The reviewed RGB dataset uses an eight-bit sequence field, leaving up to **169 stream bits per DATA frame**. Useful payload depends on metadata and ECC settings. The default CLK is at row 0, column 1.

| Frame | Pattern |
|---|---|
| **START** | All 64 cells white |
| **DATA** | White corner markers, toggling CLK and data symbols |
| **END** | Top-left, top-right and bottom-left white; every other cell off |

[Confirmed requirements](CubeOCC_Obsidian_Vault/01_CONFIRMED_REQUIREMENTS.md) · [Sender mapping](CubeOCC_Obsidian_Vault/07_03_SENDER_FRAME_MAPPING.md)

## RGB results

### Hardware arithmetic verification

| XSim experiment | Coverage | Result |
|---|---|---|
| Standalone classifier | 116,755 vectors and 934,040 scores | Exact match with the integer reference |
| Pixels → sampler → classifier | 360 images, 6,912,000 pixels and 23,040 cells | All 184,320 scores and packed 192-bit words matched the integer reference |

The tests exercise arithmetic, pixel ordering, ready/valid stalls and resets. Full-corpus inputs use software-reviewed ROI and perspective correction. [Classifier verification](project_knowledge/rgb/RTL_CLASSIFIER_2026-11-27.md) · [Full-corpus evidence](project_knowledge/rgb/FULL_CORPUS_2026-11-28.md)

![Recorded XSim scores compared with the integer reference, with zero score mismatches across all 60 capture groups](docs/figures/rgb_xsim_verification.png)

*Recorded output from the simulated three-input RGB sampler/classifier. Every plotted score is decoded as a signed 33-bit value and compared with its reference vector. The per-group plot covers all 360 frames. These figures use the stored XSim run.*

### Colour recognition and message recovery

The local corpus contains **360 RGB images from 60 capture groups**, covering distance, angle, focus, reflection and brightness conditions. Folder numbering reaches 062; RGB groups 046 and 048 are absent.

| Evaluation | Symbol errors | Exact 76-byte messages |
|---|---:|---:|
| Initial RGB model in XSim, all 60 groups | 411 / 14,160 DATA cells | 36 / 60 |
| Retrained raw RGB model, 31-group evaluation | 166 / 6,661 readable DATA cells | 10 / 31 |
| Calibrated RGB model, same 31-group evaluation | **45 / 6,661 readable DATA cells** | **18 / 31** |
| Final calibrated model, 29 additional groups with transferred labels | 1 / 6,844 DATA cells | 28 / 29 |

The calibrated model achieved **99.32% accuracy on readable DATA cells**, with each test capture group excluded from training. Inner grouped validation selects the calibration method. Message recovery also includes visually ambiguous cells whose expected symbols come from the associated sender frame.

Across the two calibrated evaluation scopes, **46 of 60 messages** were recovered exactly. The additional 29 groups retain transferred labels. All groups display the same short message; evaluation on new content and an independent recording session remains planned. [Results for every group](CubeOCC_Obsidian_Vault/18_06_RGB_CORPUS.md) · [Calibration and evaluation splits](CubeOCC_Obsidian_Vault/18_07_RGB_CALIBRATION.md)

![Raw and calibrated SVM comparison showing symbol errors, message bit errors and exact messages](docs/figures/rgb_grouped_comparison.png)

*The same 31-group evaluation compares the raw RGB SVM with the calibrated software model. Readable-cell errors fall from 166 to 45, while exact messages rise from 10 to 18. The message metrics also include visually ambiguous cells with sender-associated targets.*

![Confusion matrices for eight RGB colours before and after calibration](docs/figures/rgb_confusion_comparison.png)

*Eight-class confusion matrices on 6,661 readable DATA cells. Rows are reviewed colours, columns are predictions and annotations are cell counts. Blue intensity is normalised within each row. Remaining confusions include cyan and yellow being read as white.*

The figures are generated directly from the saved evaluation JSON, XSim CSV and integer vectors. [Figure-generation script](docs/figures/generate_rgb_results.py) · [Machine-learning metrics](sim/rgb_calibration_20261128/evaluation/evaluation.json) · [Recorded RTL scores](sim/rgb_full_20261128/rtl_cells.csv)

## Quick start

The recorded workflow uses **Python 3.11** and **Vivado/XSim 2019.1**. From PowerShell, clone the fork and install the Python dependencies.

```powershell
git clone https://github.com/MohsenSafari83/CubeOCC.git
cd CubeOCC
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install numpy scipy scikit-learn pillow opencv-python pandas joblib
```

Run commands from the repository root. Inspect tool options and run the RGB test suite.

```powershell
python dataset/run_tool.py preprocessing.prepare_rgb_pilot --help
python dataset/run_tool.py rtl_validation.rgb_corpus_sim --help
python -m unittest discover -s dataset -p 'test_*rgb*.py'
```

Reproduce the calibration evaluation into a **fresh output directory**.

```powershell
python dataset/run_tool.py rgb.evaluate_calibration --out sim/rgb_calibration_replay/evaluation
```

Outputs include `predictions.csv`, `per_capture.csv`, `evaluation.json` and the fitted model. The current RGB suite has 36 tests. Saved joblib models depend on library versions; this evaluation fits a model from the recorded input features. [Tool guide](dataset/README.md) · [Vivado replay instructions](project_knowledge/rgb/FULL_CORPUS_2026-11-28.md)

## Repository map

```text
CubeOCC/
├── camera_sim/                 Camera register and pixel-stream models
├── sender/                     Bitstreams, ECC and frame mapping
├── captures_rgb/               Original RGB captures
├── captures_grayscale/         Original grayscale captures
├── dataset/
│   ├── preprocessing/         Frame extraction, ROI and perspective correction
│   ├── labeling/              Annotation and visual review
│   ├── rgb/                   Dataset assembly, training and evaluation
│   ├── rtl_validation/        Integer export and simulation verification
│   ├── experiments/           Feature analysis and earlier experiments
│   ├── tests/                 Automated regressions
│   └── legacy/                Compatibility entry points
├── rtl/                       SystemVerilog receiver modules
├── tb/                        RTL testbenches
├── sim/                       Inputs, models and recorded results
├── CubeOCC_Obsidian_Vault/     Requirements, design notes and roadmap
└── project_knowledge/         Review records and validation evidence
```

## My contributions

My work in the collaborative project spans camera simulation, capture datasets and receiver validation.

- **Camera models and interfaces** — behavioural DVP/MIPI-style models, testbench pixel streams and I2C/DVP integration.
- **Datasets and inspection** — RGB/grayscale extraction, preprocessing comparisons and visual review of receiver outputs.
- **Model evaluation** — grouped SVM validation, feature correlation/PCA experiments and cell-level error analysis.
- **Hardware verification** — integer classifier export, software references and RTL output comparisons.
- **Recent AI-assisted development** — RGB label review, calibrated classification, full-corpus simulation and dataset-tool organisation.

The audit links recorded commits and affected files, including subsequent collaborative edits. [Detailed contributions](docs/MOHSEN_CONTRIBUTIONS.md) · [Historical commit audit](project_knowledge/contributions/REPORT_FA.md)

## Next milestones

The active work is the **V1.5 RGB receiver**, alongside **V2 SVM calibration**.

- Compare feature subsets to reduce hardware cost while measuring exact message recovery.
- Capture paired exposures for the saturated Dark_Screen100 condition.
- Freeze the selected model and evaluate a new message in a fresh session.
- Implement selected features and classification in integer arithmetic and RTL.
- Integrate RGB warp, guard, CLK and UART, measure timing and validate with physical hardware.

Physical camera/FPGA validation remains open. Current review findings include timing and continuous-camera-stream issues in the connected receiver paths. [Next-step criteria](CubeOCC_Obsidian_Vault/18_09_RGB_NEXT_STEPS.md) · [Code review](project_knowledge/reviews/GENERAL_CODE_REVIEW.md)

## Documentation

| Start here | Contents |
|---|---|
| [Project notebook](CubeOCC_Obsidian_Vault/18_NOVEMBER_REVIEW.md) | History, RGB development and results |
| [Obsidian vault](CubeOCC_Obsidian_Vault/00_HOME.md) | Protocol, requirements and roadmap |
| [Dataset guide](dataset/README.md) | Tool locations, inputs, outputs and commands |
| [Project knowledge](project_knowledge/00_START_HERE.md) | Architecture, findings and evidence |
| [Saved-output audit](project_knowledge/reviews/SAVED_OUTPUT_IMPACT_2026-11-24.md) | Verified effects on stored results |

## License and credits

Developed collaboratively by **Armin Mashhadi Ebrahim** and **Mohsen Safari**. This fork retains the upstream project's **MIT license** and copyright notice. [License](LICENSE) · [Upstream](https://github.com/ARSHMINGHM/CubeOCC)

