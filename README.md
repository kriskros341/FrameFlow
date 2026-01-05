# FrameFlow

Prosta aplikacja webowa do tworzenia animacji `.webp` lub `.webm` z sekwencji obrazów zbudowana przy użyciu **Streamlit** i **FFmpeg**.

## Funkcjonalności

- Przesyłanie wielu obrazów (PNG, JPG).
- Zmiana kolejności i usuwanie wgranych obrazów.
- Dostosowywanie czasu wyświetlania pojedynczego obrazu.
- Ustawianie czasu trwania przejścia (efektu fade) między obrazami.
- Wybór formatu wyjściowego: `.webp` lub `.webm`.
- Podgląd na żywo procesu tworzenia animacji.
- Pobieranie gotowej animacji bezpośrednio z przeglądarki.

## Wymagania

1.  **Python** (sprawdzane na 3.12)
2.  **FFmpeg** dostępny w ścieżce PATH

## Instalacja

Jeśli nie masz jeszcze uv:
```bash
pip install uv
```

```bash
uv venv
uv pip install streamlit pillow
```

## Uruchomienie

Aby uruchomić aplikację, wykonaj następujące polecenie w głównym katalogu projektu:

```bash
streamlit run page.py
```

Aplikacja zostanie uruchomiona i będzie dostępna w przeglądarce

## TODO:

- Dockerfile
- Operacje grupowe
- Okreslanie osobnych transitions/durations dla poszczególnych slajdów
