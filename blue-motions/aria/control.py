import sys, cv2, numpy as np
from pathlib import Path

cv2.setNumThreads(1)
for a in sys.argv[1:]:
    v = cv2.VideoCapture(
        "/tmp/aria" + a + ".mp4", cv2.CAP_FFMPEG, [cv2.CAP_PROP_N_THREADS, 1]
    )
    idx = 0
    scores = []
    while v.grab():
        if idx % 4 == 0:
            b, img = v.retrieve()
            if not b:
                raise ValueError(idx)
            gray = cv2.resize(
                cv2.cvtColor(img, cv2.COLOR_BGR2GRAY),
                (176, 99),
                interpolation=cv2.INTER_AREA,
            )
            scores.append(
                (
                    round(cv2.Laplacian(gray, cv2.CV_32F).std(), 1),
                    round(float(a) + idx / 12, 1),
                )
            )
        idx += 1
    print(a, idx, sorted(scores)[:14], flush=True)
