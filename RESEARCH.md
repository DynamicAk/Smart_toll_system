# Research note: GPS-assisted and AI-based smart toll management

**Abhishek Kumar | Academic project portfolio**

## Abstract

This work explores a prototype for combining location-based toll estimation, automatic number plate recognition (ANPR), simulated toll payments and lane-level traffic analytics. The internship implementation uses a GPS distance calculator, YOLOv8 and Tesseract. The later academic paper describes experiments comparing YOLOv8n and YOLOv8s, EasyOCR, SQLite-based FASTag simulation and Random Forest congestion classification. The refreshed repository adds a reproducible, dependency-free reference for the charging logic and a synthetic browser demonstration. It does not reproduce the paper's trained models or claim deployment readiness.

**Keywords:** ANPR, YOLOv8, OCR, GPS, Haversine, SQLite, congestion forecasting.

## 1. Research questions

1. Can plate detection identify candidate vehicle registrations from video?
2. How can a distance estimate become a transparent, configurable toll?
3. How should the system reject insufficient funds and prevent duplicate charges?
4. Can historical lane features help predict congestion 15 minutes ahead?

## 2. Methodology

| Stage | Input | Method | Output |
|---|---|---|---|
| Detection | Video frame | YOLOv8 bounding boxes | Plate crops |
| Recognition | Crop | Grayscale, bilateral filtering, Tesseract (original); EasyOCR (paper) | Candidate text |
| Validation | Candidate text | Normalization and conventional Indian plate pattern | Candidate for review, not proof of identity |
| Distance | Latitude/longitude pairs | Haversine | Great-circle kilometres |
| Charging | Verified synthetic account and explicit tariff | Integer paise, atomic SQLite transaction | Approved / insufficient / unknown |
| Forecasting (paper) | Synthetic ANPR events | 5-minute aggregation, Random Forest | Low / medium / high, 15 minutes ahead |

Haversine: let latitude and longitude be radians. Compute a = sin²(Δlat/2) + cos(lat1)cos(lat2)sin²(Δlon/2). Distance = 2R asin(√a), R = 6371 km. The Python reference clamps a to [0,1]. Illustrative fare = distance × rate, rounded to paise using decimal half-up rounding. A speed value is not a tariff.

For wallet transactions, the reference uses an event ID as a unique idempotency key, checks account balance inside an SQLite immediate transaction, and stores before/after balances. An insufficient or unknown account receives no debit. Reusing an event ID with different details is rejected. The example is not connected to NPCI or a physical barrier.

## 3. Training and evaluation described in the paper

The LaTeX source reports 640×640 input, batch size 16, 90 epochs, AdamW, learning rate 0.001, weight decay 0.0005 and patience 20 on Tesla T4 GPUs. The paper describes Indian plate images from Kaggle and additional sources. The later paper and the small historical dataset in this repository must not be assumed to be identical.

| Model | Precision | Recall | mAP@50 | mAP@50–95 |
|---|---:|---:|---:|---:|
| YOLOv8n | 0.9670 | 1.0000 | 0.9757 | 0.8488 |
| YOLOv8s | 0.9698 | 0.9969 | 0.9753 | 0.8522 |

Reported differences are small; no measured inference latency or confidence intervals are reproduced here. mAP measures detection quality, not complete plate recognition. The OCR table reports 119 images, 47.9% exact plate accuracy, 85.96% character accuracy and 14.04% character error rate. It reports 100% detection rate but the abstract gives 0.74; resolve this inconsistency from original experiment records before submission. Exact plate accuracy is the more relevant metric for account lookup.

The paper describes 200 Random Forest estimators, minimum leaf size 2, one-hot encoding and an 80/20 time-based split of synthetic logs. It reports 86.45% overall accuracy, but precision for medium/high congestion is only 0.53/0.54. This is preliminary evidence, not field validation. Compare against majority-class and persistence baselines, use a temporal gap at the split equal to the forecast horizon, and report macro F1 and per-class recall.

## 4. Reproducibility audit and next experiments

Run `python toll.py audit-data` for SHA-256 image overlap. The original training and validation directories are identical in the repository tree, including 19 JPEGs in each. Separate by source video/vehicle before training; remove duplicates, confirm annotation quality and keep an untouched test set. Do not reinterpret this audit as a finding about the paper's separate dataset.

| Experiment | Required evidence | Status |
|---|---|---|
| GPS and illustrative tariff | Known-coordinate tests and rounding checks | Reference tests supplied |
| Wallet decisions | Successful, insufficient, unknown and duplicate events | Reference tests supplied |
| Historical ANPR | Authorized video, trusted weight, candidate CSV | Optional runner supplied; inference not independently benchmarked |
| Detection/OCR | Independent labeled split, exact match, CER, latency | Paper-reported only |
| Congestion | Time-aware split, baseline, real logs | Paper-reported synthetic experiment only |
| Live billing | Verified GNSS routes, payment integration, review, privacy and security | Out of scope |

Additional evaluation should include night/rain/glare, unseen cameras, plate formats, duplicate reads, network loss and route deviation. Report test counts and failures rather than promising 100% accuracy. Preserve anonymous experiment metadata and raw evaluation outputs separately. The standalone LaTeX source references figures that may need extracting from the original archive; the PDF is the historical paper of record.

## 5. Limitations and conclusion

A straight-line GPS estimate cannot determine distance along a tolled road. OCR is uncertain even when detection is successful. The simulation has no authenticated real account, settlement, fraud protection or authorization to operate toll barriers. Synthetic forecasts may learn the assumptions used to generate the data. This project demonstrates the architecture and highlights the need for independent validation rather than proving a production solution.

## 6. How I explain the project in an interview

During my research internship, I explored how GPS-based tolling and computer vision could simplify toll collection. I used YOLOv8 to locate number plates and Tesseract to extract candidate registrations, and built a web interface for distance estimation. Our later paper extended the concept to compare detectors, evaluate OCR, simulate FASTag payments and predict congestion using synthetic logs. The main insight was that detecting a plate is not the same as reading it accurately. The reference prototype now illustrates how to calculate a fare, avoid duplicate debits and reject insufficient balances. Real deployment would require verified routes, reliable identity and field testing.

## References and evidence

- [Original paper PDF](major_project_paper.pdf) and [LaTeX source](paper_latex.tex): primary source of the reported metrics and bibliography.
- [Internship report](internship%20report.pdf): historical project documentation.
- [Historical training notebook](carnumberplate-main/yolov8_object_detection_on_custom_dataset.ipynb).
- [Ultralytics YOLO documentation](https://docs.ultralytics.com/), [Tesseract documentation](https://tesseract-ocr.github.io/), [SQLite transactions](https://www.sqlite.org/lang_transaction.html).
