# Aplikacja diyPod

Środowisko (raz):

```bash
cd ~/diyPod/app
uv venv --managed-python --python 3.11 .venv
uv pip install --python .venv/bin/python -r requirements.txt
```

Symulator na Macu, z przykładową biblioteką i bez dźwięku:

```bash
cd ~/diyPod/app && .venv/bin/python -m diypod.sim
```

| Klawisz | Kółko |
|---|---|
| strzałki góra i dół albo kółko myszy | obrót; przy odtwarzaniu w górę jest głośniej |
| Enter | środek |
| Esc, przytrzymany: menu główne | góra (wstecz) |
| strzałki lewo i prawo | poprzedni i następny utwór |
| spacja | dół (play i pauza) |

Szybkie kręcenie (albo przytrzymana strzałka) na liście od 20 pozycji skacze po literach.

Ekran gaśnie po 15 s. Budzi go tylko przycisk (pierwszy tylko budzi), a obrót kółka przy zgaszonym ekranie nic nie robi, żeby w kieszeni nie zmieniała się głośność.

Testy: `.venv/bin/python -m pytest -q`
