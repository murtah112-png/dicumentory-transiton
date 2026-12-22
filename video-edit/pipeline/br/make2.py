import sys, os, subprocess
sys.path.insert(0, os.path.dirname(__file__))
from build import EDL, F, TOTAL, B
import collage as C

old = {round(a, 2): i for i, (a, b, *_) in enumerate(EDL)}
def P(a): return f'{B}p_{old[a]:02d}.mp4'

# scenes: (idx, a, b, label, [(id, appear)], rocket)
SCENES = [
    (1, 14.9, 20.0, 'EXHIBITION FLOOR', [('006663fd', 14.9), ('c74a229d', 15.6), ('ebc69aa6', 16.6), ('5a731bf9', 17.5), ('025d6b17', 18.6)], None),
    (2, 20.0, 25.4, 'TO THE STARS', [('839e3ba5', 20.0), ('7dd77061', 21.4), ('ee8ac003', 22.9)], (24.0, 1.4, 150, 2000, 950, -350, -20)),
    (3, 30.4, 34.4, 'NETWORKING', [('bc730f4d', 30.4), ('7781f123', 31.9), ('97c6b292', 33.4)], None),
    (4, 34.4, 39.6, 'ASTRONAUTS I MET', [('b357b678', 34.4), ('7e621a7f', 35.3), ('8906a027', 36.4), ('6514d47e', 37.6)], None),
    (5, 54.7, 60.9, 'MY CREW', [('84762bb2', 54.7), ('cd3f2fcf', 55.8), ('fdd46ed0', 56.5), ('436eb3a0', 57.4), ('7b388b3e', 58.6)], None),
    (6, 74.0, 77.7, 'SEE YOU AT IAC 2027', [('89692240', 74.0), ('55ce650f', 74.9), ('9f7826b4', 76.0)], None),
]
END = (7, 79.9, 81.7)

# final timeline: (a, b, file)
TL = [
    (7.7, 9.6, P(7.7)),
    (12.4, 13.5, P(12.4)), (13.5, 14.9, P(13.5)),
    (14.9, 20.0, f'{B}c_01.mp4'), (20.0, 25.4, f'{B}c_02.mp4'),
    (30.4, 34.4, f'{B}c_03.mp4'), (34.4, 39.6, f'{B}c_04.mp4'),
    (41.4, 42.6, P(41.4)), (42.6, 45.0, P(42.6)), (45.0, 48.0, P(45.0)),
    (51.0, 52.8, P(51.0)),
    (54.7, 60.9, f'{B}c_05.mp4'),
    (64.3, 66.4, P(64.3)), (67.2, 68.6, P(67.2)), (72.0, 74.0, P(72.0)),
    (74.0, 77.7, f'{B}c_06.mp4'),
    (79.9, 81.7, f'{B}c_07.mp4'),
]

if __name__ == '__main__':
    only = sys.argv[1:]
    for s in SCENES:
        if not only or str(s[0]) in only:
            C.scene(*s); print('scene', s[0], flush=True)
    if not only or '7' in only:
        C.end_rocket(*END); print('end', flush=True)
