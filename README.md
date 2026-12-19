# diyPod

Kieszonkowy odtwarzacz muzyki lossless z kółkiem, inspirowany iPodem: Raspberry Pi Zero 2 W, karta microSD, DAC z gniazdem 3,5 mm, Bluetooth, obudowa z druku 3D w dwóch grubościach.

Stan: oprogramowanie działa w symulatorze na Macu, obudowa ma wstępny model. Części nie zostały jeszcze kupione.

## Jak to jest połączone

![Schemat połączeń: zasilanie z ogniwa przez ładowarkę do Raspberry Pi i DAC-a, kółko, karta, ekran i słuchawki](dashboard/schemat.svg)

Piny i zasady bezpieczeństwa przy ogniwie: [hardware/wiring.md](hardware/wiring.md).

## Wstępna obudowa

![Złożone urządzenie i jego części rozłożone warstwami](dashboard/obudowa.png)

Wspólny przód 80 × 125 mm i dwa tyły: 17 mm z ogniwem 2600 mAh albo 24 mm z 4000 mAh. To model do przymiarki: grubości części są jeszcze szacunkami. Szczegóły: [hardware/case](hardware/case/README.md).

## Co gdzie jest

- `docs/superpowers/specs/` – projekt urządzenia
- `docs/superpowers/plans/` – plan wykonania
- `hardware/` – okablowanie i model obudowy
- `app/` – aplikacja i symulator, uruchamianie w [app/README.md](app/README.md)
- `dashboard/` – rysunki i źródło [dashboardu „diyPod”](https://claude.ai/artifact/2fx79Q1HtbaCsXYcSm21ki); po zmianie trzeba go opublikować ponownie

Każda zmiana w projekcie trafia do osobnego commita.
