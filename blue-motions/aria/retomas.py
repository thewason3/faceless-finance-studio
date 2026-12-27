from engine import *
import cv2

cv2.setNumThreads(1)
for a, b in [(291.3, 294.65), (305.7, 308.45), (339.67, 341.77)]:
    for j in range(ceil(a * 12), ceil(b * 12)):
        cv2.imwrite(
            "/tmp/retoma%05d.png" % j,
            movie(j / 12)[:, :, ::-1],
            [cv2.IMWRITE_PNG_COMPRESSION, 1],
        )
