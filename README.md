# Smart Toll System | Computer Vision and Intelligent Transportation

**Abhishek Kumar — academic research and engineering prototype**

> Can vehicle identification, location-based charging and traffic analytics make toll collection more reliable and transparent?

This repository brings together my NIT Kurukshetra research internship prototype and our later academic paper, *AI-Based Smart Toll Management Using YOLOv8 License Plate Detection*. It is a research portfolio, not an operational toll collection or FASTag integration.

## Start here

| Explore | Purpose |
|---|---|
| [Interactive browser demo](ts/home.html) | Explain GPS distance, illustrative pricing and simulated payment without credentials |
| [Python reference implementation](toll.py) | Testable distance, pricing and SQLite wallet transactions |
| [Research summary](RESEARCH.md) | Methodology, reported results, evidence gaps and interview explanation |
| [Original academic paper](major_project_paper.pdf) | Full research document |
| [Internship report](internship%20report.pdf) | Original internship work |
| [Training notebook](carnumberplate-main/yolov8_object_detection_on_custom_dataset.ipynb) | Historical model development |
| [Original presentation](internship%20presentation.pptx) | Internship presentation |

## Problem and approach

Toll collection needs reliable vehicle identification, accurate charging and visibility into traffic. I explored GPS and computer vision as complementary approaches: GPS estimates distance, ANPR identifies a vehicle, and a transaction layer applies a tariff to a simulated wallet. The subsequent paper extends this idea with OCR evaluation, category-based FASTag simulation and lane congestion forecasting.

```mermaid
flowchart LR
    A[Video frames] --> B[YOLOv8 plate detection]
    B --> C[Crop and OCR]
    C --> D[Format validation and human review]
    E[GPS coordinates] --> F[Haversine distance]
    F --> G[Illustrative tariff]
    D -. verified identity .-> H[Simulated transaction]
    G --> H
    H --> I[Wallet and audit record]
    I -. research extension .-> J[Lane analytics]
```

The camera script emits OCR candidates only; it does not automatically debit wallets. The browser and Python demos use synthetic accounts and separate state. The research forecasting pipeline is documented in the paper, not supplied as a runnable model here.

## Run in minutes

Install Python 3.10+; the core demo needs no packages, API key, database server or internet.

```bash
git clone https://github.com/DynamicAk/Smart_toll_system.git
cd Smart_toll_system
python toll.py demo
python -m unittest discover -s tests -v
python toll.py audit-data
python -m http.server 8000
```

Visit http://localhost:8000/ts/home.html for the browser demo. The Python demo uses an in-memory SQLite database and starts fresh each run. All fees are illustrative, not official toll rates.

### Optional plate detection

Install Tesseract OCR on the operating system (ensure it is on PATH), then install the optional Python dependencies:

```bash
python -m pip install -r requirements.txt
python carnumberplate-main/main1.py --no-display
```

Use `--video PATH`, `--weights PATH`, `--output PATH`, `--stride 3` or `--tesseract PATH` as needed. Only run trusted model weights and authorized footage. The included model is a historical artifact, not independently verified as either model in the later paper. The CSV contains candidate readings and should remain local.

## Research results (as reported in the paper)

| Metric | YOLOv8n | YOLOv8s |
|---|---:|---:|
| Precision | 96.70% | 96.98% |
| Recall | 100.00% | 99.69% |
| mAP@50 | 97.57% | 97.53% |
| mAP@50–95 | 84.88% | 85.22% |

EasyOCR: 47.9% exact plate accuracy and 85.96% character accuracy on 119 images, according to the results table. Random Forest: 86.45% congestion classification accuracy on synthetic logs. These are paper-reported numbers, not results reproduced by this repository refresh. The original abstract and OCR results table disagree on detection rate. See [research notes](RESEARCH.md).

## Simple repository structure

```text
Smart_toll_system/
├── README.md             # Project entry point
├── RESEARCH.md           # Paper-style explanation and limitations
├── toll.py               # GPS, tariff and wallet reference implementation
├── requirements.txt      # Optional computer vision dependencies
├── tests/                # Standard-library regression tests
├── ts/                   # Browser demonstration and historical web assets
├── carnumberplate-main/  # ANPR, notebook, historical dataset and model
├── images/               # Historical illustrations
└── research documents    # Original PDF, LaTeX, slides and archive at root
```

Original large research assets remain in place to preserve links. The historical PHP write endpoints are disabled and the old registration/database view replaced by a synthetic demonstration; old versions remain in Git history. The bundled historical dataset has identical training and validation trees, so it cannot establish independent generalization. Do not train or report validation performance on those splits as-is.

## Safety and scope

No bank details, real money, payment credentials, live gate control or external OCR service are needed. Haversine measures straight-line distance, not actual route distance. OCR may misread plates; a verified identity and independently measured route are necessary for any real billing. Original binary assets and history have not been privacy-audited; obtain permissions before reuse. Rotate any previously exposed credentials and review the Git history before public deployment.
