"""Face enrolment cache and live recognition for the attendance app."""
import os
import pickle
from pathlib import Path

import cv2
import face_recognition
import numpy as np

MIN_FACE_DISTANCE = 0.5
FRAME_SCALE_FACTOR = 0.25   # raise to 0.5 if people farther from the camera are missed
PROCESS_EVERY_N_FRAMES = 3  # run detection on 1 frame in N
CONFIRM_HITS = 3            # consecutive matches needed before marking attendance
MAX_ENROL_SIDE = 800        # enrolment photos are shrunk to this many pixels
CACHE_VERSION = 2           # bump whenever the way encodings are computed changes
IMAGE_TYPES = {'.jpg', '.jpeg', '.png', '.bmp', '.webp'}
WINDOW = "Face Recognition - Press 'q' to quit"


def _encode_image(path):
    """Return the encoding of the largest face in the image, or None."""
    img = cv2.imread(str(path))
    if img is None:
        return None
    scale = MAX_ENROL_SIDE / max(img.shape[:2])
    if scale < 1:
        img = cv2.resize(img, (0, 0), fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)  # face_recognition expects RGB
    boxes = face_recognition.face_locations(rgb)
    if not boxes:
        return None
    largest = max(boxes, key=lambda b: (b[2] - b[0]) * (b[1] - b[3]))  # (top, right, bottom, left)
    return face_recognition.face_encodings(rgb, [largest])[0]


def _read_cache(cache_file):
    try:
        with open(cache_file, 'rb') as f:
            data = pickle.load(f)
        if data.get('version') == CACHE_VERSION:
            return data['files']
    except (OSError, EOFError, pickle.UnpicklingError, AttributeError, KeyError):
        pass
    return {}


def load_known_faces(faces_dir, cache_file):
    """Return (N x 128 array, names, roll_nos), encoding only new or changed photos."""
    faces_dir, cache_file = Path(faces_dir), Path(cache_file)
    old = _read_cache(cache_file)
    new, encodings, names, roll_nos = {}, [], [], []

    for folder in sorted(faces_dir.iterdir()):
        if not folder.is_dir() or '_' not in folder.name:
            continue
        name, roll = folder.name.rsplit('_', 1)

        for path in sorted(folder.iterdir()):
            if path.suffix.lower() not in IMAGE_TYPES:
                continue
            stat = path.stat()
            key = path.relative_to(faces_dir).as_posix()
            signature = (stat.st_mtime_ns, stat.st_size)
            entry = old.get(key)
            if entry is None or entry[0] != signature:
                entry = (signature, _encode_image(path))
                if entry[1] is None:
                    print(f"[faces] no usable face in {key}")
            new[key] = entry
            if entry[1] is not None:
                encodings.append(entry[1])
                names.append(name)
                roll_nos.append(roll)

    if new != old or not cache_file.exists():  # keys/signatures differ only if photos changed
        tmp = cache_file.with_suffix('.tmp')
        with open(tmp, 'wb') as f:
            pickle.dump({'version': CACHE_VERSION, 'files': new}, f)
        os.replace(tmp, cache_file)

    matrix = np.array(encodings) if encodings else np.empty((0, 128))
    return matrix, names, roll_nos


def _recognise(frame, matrix, names, roll_nos):
    """Return [(box, name, roll_no)] for one frame; name is None for unknown faces."""
    small = cv2.resize(frame, (0, 0), fx=FRAME_SCALE_FACTOR, fy=FRAME_SCALE_FACTOR,
                       interpolation=cv2.INTER_AREA)
    rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
    locations = face_recognition.face_locations(rgb)

    results = []
    for location, encoding in zip(locations, face_recognition.face_encodings(rgb, locations)):
        box = tuple(int(p / FRAME_SCALE_FACTOR) for p in location)
        name = roll = None
        if len(matrix):
            distances = np.linalg.norm(matrix - encoding, axis=1)
            best = int(np.argmin(distances))
            if distances[best] < MIN_FACE_DISTANCE:
                name, roll = names[best], roll_nos[best]
        results.append((box, name, roll))
    return results


def _draw(frame, results):
    for (top, right, bottom, left), name, roll in results:
        label = f"Name: {name} | Roll No: {roll}" if name else "Unknown"
        color = (0, 255, 0) if name else (0, 0, 255)
        cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
        (width, height), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
        y = bottom + 20
        cv2.rectangle(frame, (left - 2, y - height - 4), (left + width + 2, y + 4), color, cv2.FILLED)
        cv2.putText(frame, label, (left, y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)


def run_recognition(source, matrix, names, roll_nos, on_recognised):
    """Show the camera feed until 'q'; call on_recognised(name, roll_no) once per student."""
    cap = cv2.VideoCapture(source)
    marked, streak, results = set(), {}, []
    frame_no = 0
    try:
        while cap.isOpened():
            ok, frame = cap.read()
            if not ok:
                break

            if frame_no % PROCESS_EVERY_N_FRAMES == 0:
                results = _recognise(frame, matrix, names, roll_nos)
                seen = {roll: name for _, name, roll in results if name}
                streak = {roll: streak.get(roll, 0) + 1 for roll in seen}
                for roll, hits in streak.items():
                    if hits >= CONFIRM_HITS and roll not in marked:
                        on_recognised(seen[roll], roll)
                        marked.add(roll)
            frame_no += 1

            _draw(frame, results)  # skipped frames reuse the last boxes
            cv2.imshow(WINDOW, frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()
