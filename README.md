# diyPod

**[Interaktywna strona projektu](https://papamodule.github.io/diyPod/)**: model 3D obudowy, schemat, części i menu.

[![Wersje z ekranem 2,4″ i 2″ oraz większa z nich rozłożona na części](dashboard/obudowa.png)](https://papamodule.github.io/diyPod/)

Kieszonkowy odtwarzacz muzyki lossless z kółkiem, inspirowany iPodem: Raspberry Pi Zero 2 W, karta microSD, DAC z gniazdem 3,5 mm, Bluetooth, obudowa z druku 3D z przezroczystym przodem. Dwie wersje: z ekranem 2,4″ i 2″.

Stan: oprogramowanie działa w symulatorze na Macu, obudowa ma wstępne modele. Części nie zostały jeszcze kupione.

## Jak to jest połączone

![Schemat połączeń: zasilanie z ogniwa przez ładowarkę do Raspberry Pi i DAC-a, kółko, karta, ekran i słuchawki](dashboard/schemat.svg)

Piny i zasady bezpieczeństwa przy ogniwie: [hardware/wiring.md](hardware/wiring.md).

## Wstępna obudowa

| | Ekran 2,4″ | Ekran 2″ |
|---|---|---|
| Wymiary | 80 × 116 × 18,5 mm | 70 × 108 × 18,5 mm |
| Ogniwo | 2600 mAh | 2100 mAh |
| Granie (szacunek) | 3,5–5 h | 3–4 h |

Przód to płyta plexi 2 mm, przez którą widać elektronikę; ramka i tył są drukowane. Reszta elektroniki i oprogramowanie są wspólne. To modele do przymiarki: grubości części są jeszcze szacunkami. Szczegóły: [hardware/case](hardware/case/README.md).

## Co gdzie jest

- `docs/superpowers/specs/` – projekt urządzenia
- `docs/superpowers/plans/` – plan wykonania
- `hardware/` – okablowanie i model obudowy
- `app/` – aplikacja i symulator, uruchamianie w [app/README.md](app/README.md)
- `index.html` – strona projektu (GitHub Pages)
- `dashboard/` – rysunki, style i skrypty strony oraz źródło osobnego dashboardu z postępem prac

Każda zmiana w projekcie trafia do osobnego commita.

## Autor i licencja

Autor: PapaModule, [patch.audio](https://patch.audio)

| Co | Licencja |
|---|---|
| Kod: `app/`, strona i dashboard (HTML, CSS, JS) | [MIT](LICENSE) |
| Sprzęt: `hardware/` z modelem obudowy oraz plikami STL i DXF, `dashboard/obudowa.json` | [CERN-OHL-P-2.0](LICENSES/CERN-OHL-P-2.0.txt) |
| Opisy i obrazy: `docs/`, pliki README, teksty strony, SVG i PNG | [CC BY 4.0](LICENSES/CC-BY-4.0.txt) |

Font Liberation w `app/diypod/fonts/` ma [własną licencję](app/diypod/fonts/LICENSE) (SIL OFL 1.1).

iPod jest znakiem towarowym Apple. diyPod nie jest związany z Apple ani z producentami części.
