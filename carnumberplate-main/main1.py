"""Optional historical YOLO/Tesseract inference; outputs candidates, never bills."""
import argparse
import csv
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from toll import normalize_plate


def run(args):
    import cv2
    import pytesseract
    from ultralytics import YOLO

    if args.tesseract:
        pytesseract.pytesseract.tesseract_cmd = args.tesseract
    pytesseract.get_tesseract_version()
    if not args.video.is_file() or not args.weights.is_file():
        raise FileNotFoundError("Supply an existing video and trusted weights")
    model = YOLO(str(args.weights))
    cap = cv2.VideoCapture(str(args.video))
    if not cap.isOpened():
        cap.release()
        raise RuntimeError("Unable to open video")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    seen = set()
    frame_id = 0
    try:
        with args.output.open("x", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream)
            writer.writerow(["plate_candidate", "frame", "observed_at_utc", "status"])
            while True:
                ok, frame = cap.read()
                if not ok:
                    break
                frame_id += 1
                if (frame_id - 1) % args.stride:
                    continue
                h, w = frame.shape[:2]
                for box in model.predict(frame, conf=args.confidence, verbose=False)[0].boxes:
                    x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
                    x1, x2 = max(0, x1), min(w, x2)
                    y1, y2 = max(0, y1), min(h, y2)
                    if x2 <= x1 or y2 <= y1:
                        continue
                    gray = cv2.cvtColor(frame[y1:y2, x1:x2], cv2.COLOR_BGR2GRAY)
                    gray = cv2.bilateralFilter(gray, 10, 20, 20)
                    raw = pytesseract.image_to_string(gray, config="--psm 7 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789")
                    plate = normalize_plate(raw)
                    if plate and plate not in seen:
                        seen.add(plate)
                        writer.writerow([plate, frame_id, datetime.now(timezone.utc).isoformat(), "REVIEW_REQUIRED"])
                        stream.flush()
                    if not args.no_display:
                        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 200, 0), 2)
                if not args.no_display:
                    cv2.imshow("ANPR candidates", frame)
                    if cv2.waitKey(1) & 0xFF == 27:
                        break
    finally:
        cap.release()
        if not args.no_display:
            cv2.destroyAllWindows()
    print(f"Recorded {len(seen)} unique candidates; review required. Output: {args.output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video", type=Path, default=HERE / "mycarplate.mp4")
    parser.add_argument("--weights", type=Path, default=HERE / "best.pt")
    parser.add_argument("--output", type=Path, default=Path("anpr_candidates.csv"))
    parser.add_argument("--stride", type=int, default=3)
    parser.add_argument("--confidence", type=float, default=0.5)
    parser.add_argument("--tesseract")
    parser.add_argument("--no-display", action="store_true")
    args = parser.parse_args()
    if args.stride < 1 or not 0 < args.confidence <= 1:
        parser.error("stride must be positive; confidence must be in (0,1]")
    run(args)


if __name__ == "__main__":
    main()
