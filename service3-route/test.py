import webbrowser, os

import sample
from core import Profile, render



if __name__ == "__main__":
    src = sample.src
    dst = sample.dst
    landmarks = sample.landmarks
    path = car.path(src, dst, landmarks, 50)

    m = render_path(car.gpx(path), landmarks)
    m.save("map.html")
    webbrowser.open("file://" + os.path.abspath("map.html"))
