# Erklärvideos „Warum eigentlich?“ – Arbeitsweise

TikTok-Erklärvideos (9:16, 1080×1920, ca. 55–60 s), komplett per Code gerendert.
Sprache mit dem Nutzer: Deutsch, einfach und ohne Fachjargon.

## Ablauf für ein neues Video
1. Themenvorschläge machen (Format „Warum …?“, starker Einstieg, gut animierbar).
2. **Skript zuerst zum Absegnen zeigen** (Sprechertext + Bildidee pro Szene, ca. 850–950 Zeichen).
   Erst nach OK das Video bauen – jede Textänderung kostet bei ElevenLabs den ganzen Text neu.
3. Neue Datei `videos/NN_thema.py` nach Vorbild von `videos/03_meer.py` / `02_zeit.py`:
   - `VIDEO = Video([(dauer, szene_fn, [(sekunde_in_szene, "Satz"), ...]), ...])`
   - Untertitel-Zeiten in der Szene = Zeiten der Sätze (die Engine verzerrt die Zeit passend zur Stimme).
   - `*Wort*` in Untertiteln = gelb hervorgehoben; geschütztes Leerzeichen (` `) gegen Umbruch, z. B. „100 m“.
   - Eigene Farbwelt pro Folge, gleiche Schrift/Untertitel; Ende immer „Hättest du's gewusst? / Folge für mehr Warum eigentlich?“.
   - **Kein Ausblick auf das nächste Thema** (Wunsch des Nutzers).
   - **Starker Einstieg (Hook)** nach Vorbild `videos/05_traeume.py`: erster Satz spricht den Zuschauer direkt
     mit einer Überraschung an („Du hast heute Nacht …“), ab dem ersten Bild Bewegung + Untertitel
     (`caption(..., -1, ...)`), kurzer Zoom `punch()`, Titelbild ≈ Anfangsbild.
     Noch stärker (`videos/07_weltall.py`): Zuschauer in die Szene holen („Steig in eine Rakete.“),
     Wackeln `hook_cam()`, und das Rätsel in den ersten 3 s *zeigen*, bevor die Frage kommt.
     Gut ankommen (Nutzer-Favorit Folge 6): Staun-Zahl am Anfang + Alltagsbeispiel in der Mitte.
   - **Kein „Am Ende verrate ich dir …“-Satz** (Wunsch des Nutzers).
   - **Kurzformat (seit Folge 8, Test):** Folge 7 hatte nur Ø 8,6 s Wiedergabezeit (2,4 % bis zum Ende).
     Daher: ca. 30–40 s / ~600 Zeichen, erster Satz ≤ 3 s, kein Satz > ~5 s, neue Szene alle 3–5 s,
     Stimme schneller (`tts.TEMPO = 1.12` im Video-Skript), letztes Bild = erstes Bild (Loop).
     Optik/Stil bleibt gleich (gefällt dem Nutzer).
   - **Spannendere Stimme (seit Folge 16, Nutzerwunsch):** gleiche Stimme Brian, aber ausdrucksstärker:
     `tts.VOICE_SETTINGS = {"stability": 0.3, "similarity_boost": 0.8, "style": 0.5, "use_speaker_boost": True}`.
   - **Themenwahl:** Folge 10 (Dart) hatte doppelt so viele Aufrufe (≈1.000 statt ≈500). Alltagsdinge mit
     sichtbarem Rätsel + klarer Antwort bevorzugt vorschlagen.
3b. **Zweite Reihe „Du machst das falsch!“ (seit Folge 24, Hauptformat):** hilfreiche Alltagstipps
   (Fehler → warum → wie besser), Vorbild `videos/24_lueften.py`:
   - Wort-für-Wort-Untertitel: `VIDEO.overlay = word_captions(VIDEO)` aus `ev/shorts.py` (keine `caption()`-Aufrufe).
   - Soundeffekte: `Video(SCENES, sfx=[(t_original, "whoosh"|"pop"|"stamp"|"ding"|"wrong", lautstärke), ...])`
     (werden in `voices/sfx/` gecacht; Prompts in `ev/tts.py` → `SFX_PROMPTS`).
   - Schnitte alle 2–4 s mit kurzem Zoom (`punch()`), Hook mit „FALSCH!“-Stempel, Ende „Speicher dir das! Und folge für mehr.“
   - „Warum eigentlich?“-Videos weiterhin ab und zu (Nutzer mag sie).
3c. **Dritte Reihe „Wer macht's richtig?“ (seit Folge 38, Idee des Nutzers):** Vorbild `videos/38_gewitter.py`.
   Drei Figuren (Tim/Lea/Max, A/B/C) treffen je eine Entscheidung → „Was glaubst du? Schreib's in die Kommentare!
   Drei, zwei, eins …“ (Countdown synchron per `countdown_overlay`) → Auflösung nacheinander mit FALSCH!/RICHTIG!-Stempel,
   Folgen comic-haft (nie realistisch verletzt) → hilfreicher Tipp → Ende „Für wen hättest du dich entschieden?“.
   Die Lösung soll selbst hilfreich sein (Sicherheit, Geld, Alltag).
3d. **Quiz-Format „Was machst du?“ (seit Folge 44, Test wegen max. ~500 Aufrufen):** Vorbild `videos/44_auto_wasser.py`.
   Du-Perspektive mit Gefahr ab Sekunde 1 („Dein Auto stürzt ins Wasser.“), sichtbare Uhr läuft die ganze Zeit runter,
   A/B/C-Knöpfe wie Quizshow, Countdown, falsche Antworten rot durchgestrichen, richtige grün + kurze Schritte,
   ca. 25–30 s / ~420 Zeichen, Ende „Speicher dir das – …“, letztes Bild = erstes Bild (Loop).
   Der Nutzer lädt täglich um 12 und 18 Uhr hoch. Für Auswertung nach Analysen fragen (Ø Wiedergabezeit, % bis Ende).
4. Vorschau prüfen: `python3 videos/NN_thema.py --stills` (Bilder ansehen, Fehler beheben).
5. Rendern: `python3 videos/NN_thema.py` → ElevenLabs-Stimme „Brian“, ganzer Text in einem Durchgang.
6. `videos/NN_thema.md` (Sprechertext, Fakten/Quellen, TikTok-Beschreibung) anlegen, README-Tabelle ergänzen,
   committen, pushen, Video mit SendUserFile schicken.

## Technik
- Engine: `ev/engine.py` (Zeichnen, Untertitel, Rendern, `cli()`), Stimme: `ev/tts.py`.
- ElevenLabs-Schlüssel wird von der Cloud-Umgebung „erkl-rvideos“ automatisch eingespeist (nie im Chat erfragen).
  Seit 01.12.2026 Paket „Starter“: ca. 30.000 Zeichen/Monat, kommerzielle Nutzung erlaubt.
  Kontostand ohne Zeichenverbrauch prüfen: `curl -s -H "xi-api-key: x" https://api.elevenlabs.io/v1/user/subscription`
  (HTTP 401 beim Rendern = meist Kontingent aufgebraucht).
- Offline-Alternative: `--piper` (braucht `bash tools/get_voice.sh`).
- Fakten sorgfältig prüfen, Unsicheres vorsichtig formulieren („Forscher vermuten …“).
