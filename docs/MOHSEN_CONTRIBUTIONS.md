# Mohsen Safari — contributions to CubeOCC

CubeOCC is an FPGA-based optical camera communication project developed collaboratively with Armin. The upstream repository is [ARSHMINGHM/CubeOCC](https://github.com/ARSHMINGHM/CubeOCC). My work has focused on camera simulation, dataset tooling, receiver validation and SVM-based symbol recovery.

## Historical contributions

The commit audit covers my recorded work from August to October 2026. It traces authorship, file renames and changes in the reviewed repository snapshot.

| Area | My contributions | Selected current files |
|---|---|---|
| Camera simulation | Behavioural DVP and MIPI-style camera models and camera-stream testbenches | [DVP model](../camera_sim/dvp_camera_model.sv), [camera testbench](../tb/dvp_camera_tb.sv) |
| Capture datasets | Video-frame extraction and preparation of grayscale and RGB capture datasets | [RGB frame extraction](../dataset/preprocessing/extract_frames_rgb.py), [grayscale extraction](../dataset/preprocessing/extract_frames_grayscale.py) |
| Receiver analysis | Cell error baselines, preprocessing comparisons and visual inspection of receiver output | [cell error analysis](../dataset/experiments/cell_error_report.py), [preprocessing visualisation](../dataset/preprocessing/preprocess_visualize.py) |
| Machine learning | Grouped SVM evaluation, feature correlation and PCA experiments | [SVM evaluation](../dataset/experiments/svm_cv_report.py), [feature analysis](../dataset/experiments/feature_correlation_pca.py) |
| Software-to-RTL validation | Integer linear-rule export and comparison of RTL results against a software reference | [rule exporter](../dataset/rtl_validation/export_linear_rule.py), [RTL checker](../dataset/rtl_validation/check_linear_rule_rtl.py) |

The detailed audit contains the commits and affected paths for the wider contribution history, including I2C/DVP interfaces, START white calibration and ambiguous-frame detection. Later edits by collaborators are recorded in that history. [Contribution audit](../project_knowledge/contributions/REPORT_FA.md) · [Files by commit](../project_knowledge/contributions/FILES_BY_COMMIT.md)

## Recent RGB development and evaluation

In November 2026, I extended the receiver development workflow with AI-assisted implementation and review. This work includes RGB preprocessing and label review, eight-class linear SVM evaluation, an integer classifier reference, standalone RGB classifier and sampler RTL, and reproducible simulation evidence.

- The three-input RGB classifier and sampler were simulated on all 360 locally available RGB images from 60 capture groups. All 184,320 RTL scores matched the integer reference. The associated sender message was recovered exactly for 36 groups.
- The calibrated software classifier was evaluated with capture-group separation. On 6,661 readable DATA cells across 31 reviewed groups it made 45 symbol errors, corresponding to 99.32% cell accuracy. It recovered 18 of those 31 messages exactly. A further 29 groups with transferred reference labels yielded 28 exact messages.
- The dataset tools were organised into preprocessing, labeling, RGB modelling, RTL validation, experiments and tests, with compatibility commands retained under legacy.

The calibration model currently runs in Python. Physical camera/FPGA validation and evaluation on a new message and recording session remain open tasks. [RGB evaluation](../CubeOCC_Obsidian_Vault/18_07_RGB_CALIBRATION.md) · [Full-corpus results](../CubeOCC_Obsidian_Vault/18_06_RGB_CORPUS.md) · [Next experiments](../CubeOCC_Obsidian_Vault/18_09_RGB_NEXT_STEPS.md)

## Short portfolio description

> Collaborated on CubeOCC, an FPGA-based optical camera communication project. Contributed camera simulation models, grayscale/RGB capture tooling, grouped SVM evaluation, feature analysis and software-to-RTL verification. Recent AI-assisted work added reproducible RGB receiver experiments and full-corpus simulation.

The project is distributed under its existing [MIT license](../LICENSE), which includes Armin's copyright notice.
