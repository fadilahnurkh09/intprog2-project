"""Pemeriksaan kualitas foto wajah (hasil temuan pengujian kelompok penguji).

Tidak menolak foto yang masih bisa dianalisis; yang dikembalikan adalah daftar
peringatan agar pengguna tahu hasilnya mungkin kurang akurat.
"""
import math

import numpy as np

LEFT_EYE_OUTER = 33
RIGHT_EYE_OUTER = 263
NOSE_TIP = 1
CHIN = 152
FOREHEAD = 10

MAX_ROLL_DEG = 15.0        # batas kemiringan (User Manual: toleransi ~15 derajat)
MAX_YAW_RATIO = 0.18       # hidung bergeser > 18% jarak mata dari tengah = wajah menoleh
MIN_BRIGHTNESS = 60        # rata-rata luminans wajah (0-255); di bawah ini = terlalu gelap
MIN_FACE_SHARE = 0.06      # lebar wajah minimal 6% dari lebar foto
LOW_CONFIDENCE = 0.60      # keyakinan model di bawah ini = beri peringatan


def warning(code: str, message: str) -> dict:
    return {"code": code, "message": message}


def inspect_face(detector, image):
    """Deteksi wajah + periksa kualitasnya.

    Mengembalikan (box, warnings). Melempar ValueError(kode) bila wajah tidak
    ditemukan ("no_face") atau lebih dari satu ("many_faces").
    """
    rgb = image.convert("RGB")
    data = np.asarray(rgb, dtype=np.uint8)
    result = detector.detector.detect(
        detector.mp.Image(image_format=detector.mp.ImageFormat.SRGB, data=data)
    )
    if len(result.face_landmarks) == 0:
        raise ValueError("no_face")
    if len(result.face_landmarks) > 1:
        raise ValueError("many_faces")

    pts = result.face_landmarks[0]
    w, h = rgb.size
    xs = np.asarray([p.x for p in pts]) * w
    ys = np.asarray([p.y for p in pts]) * h
    xmin, xmax, ymin, ymax = xs.min(), xs.max(), ys.min(), ys.max()
    fw, fh = xmax - xmin, ymax - ymin
    # sama persis dengan Landmarker.detect_box agar preprocessing tidak berubah
    box = (xmin - .22 * fw, ymin - .32 * fh, xmax + .22 * fw, ymax + .20 * fh)

    warns = []

    # 1) Kemiringan kepala (roll) dari dua sudut luar mata
    dx = xs[RIGHT_EYE_OUTER] - xs[LEFT_EYE_OUTER]
    dy = ys[RIGHT_EYE_OUTER] - ys[LEFT_EYE_OUTER]
    eye_dist = math.hypot(dx, dy) or 1.0
    roll = abs(math.degrees(math.atan2(dy, dx)))
    roll = min(roll, 180 - roll)
    if roll > MAX_ROLL_DEG:
        warns.append(warning(
            "tilted",
            f"Kepala tampak miring sekitar {round(roll)}°. Hasil kurang optimal — "
            "gunakan foto dengan wajah menghadap lurus ke kamera."))

    # 2) Wajah menoleh (yaw): hidung terlalu jauh dari titik tengah mata
    mid_x = (xs[LEFT_EYE_OUTER] + xs[RIGHT_EYE_OUTER]) / 2
    yaw = abs(xs[NOSE_TIP] - mid_x) / eye_dist
    if yaw > MAX_YAW_RATIO:
        warns.append(warning(
            "turned",
            "Wajah tampak menoleh ke samping. Hasil kurang optimal — "
            "gunakan foto dengan wajah menghadap lurus ke kamera."))

    # 3) Wajah terlalu kecil di dalam foto
    if fw / w < MIN_FACE_SHARE:
        warns.append(warning(
            "small_face",
            "Wajah terlalu kecil di dalam foto. Dekatkan kamera atau pangkas foto agar wajah memenuhi bingkai."))

    # 4) Pencahayaan: rata-rata kecerahan area wajah
    x0, y0 = max(0, int(xmin)), max(0, int(ymin))
    x1, y1 = min(w, int(xmax) + 1), min(h, int(ymax) + 1)
    if x1 > x0 and y1 > y0:
        region = data[y0:y1, x0:x1].astype(np.float32)
        luma = float((0.299 * region[..., 0] + 0.587 * region[..., 1] + 0.114 * region[..., 2]).mean())
        if luma < MIN_BRIGHTNESS:
            warns.append(warning(
                "dark",
                "Wajah terlalu gelap atau tidak terlihat jelas. Coba pencahayaan yang lebih terang dan merata."))

    return box, warns


def confidence_warning(confidence: float):
    if confidence < LOW_CONFIDENCE:
        return warning(
            "low_confidence",
            f"Keyakinan AI rendah ({round(confidence * 100)}%). Wajah mungkin tertutup (masker, tangan, "
            "rambut) atau fotonya kurang jelas. Lepas penutup wajah dan coba foto lain agar hasilnya lebih akurat.")
    return None
