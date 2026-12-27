---
name: anglo-concertina
description: Transcribe or arrange a song, MP3, MIDI, score or tune for C/G Anglo concertina in Gary Coover tablature. Use for playable bellows-aware fingerings, two-hand accompaniment, interactive concertina practice pages, chord diagrams and printable sheet music.
---

# Arrange for C/G Anglo concertina

Use the requested instrument, source and output. By default make a new song page with synchronized playback and a printable PDF. Preserve existing arrangements unless revising one. The supplied renderer takes an arranged chart. Do the transcription and musical decisions first.

## Hear the song

- Prefer the supplied performance. For audio, inspect duration and listen to representative passages including the opening, changes, and ending. Mark timestamps for tempo changes, meter, pickup, section boundaries, repeated phrases and the final cadence. Use FFmpeg to decode a temporary PCM copy if needed. Compare a spectrogram or pitch tracker with listening. Strong peaks may be bass, overtones or guitar accompaniment. Check disputed notes against nearby repetitions or a score.
- For MIDI, use tempo, meter, onset, duration and track information. Separate melody and accompaniment. For PDF or image input, inspect rendered systems including ties, repeats, key changes and chord symbols. Distinguish recording silence from rests and a pickup. Start playback on the pickup and number the first complete bar 1.
- Keep the recognizable contour, important bass motion and characteristic rhythm. Favor comfortable fingering over literal transcription unless asked for fidelity. Simplify fast repeated sixteenths and tiny ties into beamed eighths and longer answers. Preserve meaningful syncopation. Try a lower register for a whole phrase or bass response. Label transposition, omitted sections, invented material and uncertainties. A chord chart alone cannot verify a vocal melody.

## Arrange both hands

Use [the Wheatstone layout](assets/wheatstone.json) for a 30-button C/G unless specified otherwise. Values are [push, pull] MIDI pitches with middle C = 60. Rows are accidentals 1a–5a, C 1–5, G 6–10 on each side. Alternate layouts require checking the actual pitches against the instrument before adapting the map, especially the accidentals. References include [keyboard charts](https://www.concertina.info/tina.faq/images/finger3.htm) and [Coover conventions](https://michaeleskin.com/abctools/userguide.html).

1. For each melody pitch, list all matching buttons in both directions. Consider cross-row alternatives and left-hand melody notes. Choose a common direction for every simultaneous note. Retain the same button and direction throughout a hold.
2. Alternate bass notes, open pairs and actual three-note chords. Use sustained triads at strong beats and cadences where comfortable. For example, push 2+3+4 gives G3 C4 E4, pull 1+2+3 gives G3 B3 D4, and pull 3+6+7 gives D4 A3 F♯4. Do not count a melody note as one of three backing notes. Check finger reach across rows, avoid assigning two buttons to one finger and thin the chord when melody occupies the same hand.
3. Plan reversals at phrase or beat boundaries. Default to at most four quarter beats per direction. Track cumulative sounding reed time, adding duration per pulled note and subtracting per pushed note. Minimize peak excursion as well as end imbalance. Rests alone do not guarantee an air reset. Prefer inversions or alternate fingerings before changing melody. If needed, shorten a dense chord, use a single bass, move a phrase or plan use of the air button. Reed time is a proxy. Do not claim physical testing from this check.
4. Keep the backing in the chart faithful to the buttons played. A chord symbol describes the harmony. A diagram shows the actual simultaneous buttons, including distinct push and pull shapes for identical numbers.

## Engrave and play

Use a single solid pull line above the entire system, higher than the right-hand numbers, including left-only passages. Join consecutive pulls, split at pushes and wrap at system breaks. Leave pushes unmarked. Put right-hand numbers above the staff and left-hand numbers below, stack chords vertically and use horizontal dashes beside individual held buttons. Keep the pull and hold marks independent.

Start from [the original example](assets/example.json). Work in a new destination folder. Use Python 3.10+ and resolve paths relative to this skill.

- JSON fields: title, credit, key (C or G major signature), beats (3 or 4 quarter beats per bar), bpm (45–175), per_line (1–4), optional pickup (length of first incomplete bar in eighths), bars.
- Each bar takes optional section and chord labels plus melody and backing arrays. Each event is [zero-based eighth offset within this bar, length in eighths, button, ...]. A pickup also starts at offset zero. Example: [0,2,"-R1"] sounds right 1 on the pull for one beat. [0,2,"-1","-2","-3"] plays a simultaneous left-hand triad. Omit R for left. Omit minus for push. Empty time is a rest.
- Supply one melody button per event and up to three simultaneous left backing buttons with a common onset and release. The built-in template supports diatonic C4–A5 within the selected signature, with F♯5 excluded. Use bar-contained events. It checks the chosen buttons, not agreement with your source. Compare every resulting pitch with the intended arrangement.
- For unusual meters, chromatic melodies, cross-bar ties or independent backing voices, extend a working copy or use MusicXML and a notation engine with the same Coover overlay. Preserve the music rather than silently forcing it through this template.

~~~sh
python scripts/render.py assets/example.json song.html --pdf
~~~

HTML-only needs no extra packages. For PDF and screenshot, install Playwright and Chromium if absent, or pass --browser msedge or --browser chrome for an installed browser. The script embeds the bundled Bravura font and license. Keep generated files outside the skill. Preserve the chart for future revisions.

## Review before delivery

- Check every sounding interval for duplicate buttons, direction conflicts, held-note continuity, air budget and feasible simultaneous reaches. Inspect the first and last bar, key, accidentals and octave assignments. Test a pull with no upper number.
- Inspect an actual screenshot during playback and rendered PDF pages. Verify cursor and button highlights, manual push/pull taps, backing mute, speed, looping, the draggable collapsible player, and chord auditions. Bar numbers default off. Printing should honor both toggles and hide the controls. Keep chord diagrams together. Aim for three or four measures per line with density-sensitive spacing.
- Verify page counts and readability. Use a single sheet for short pieces. For long arrangements offer a full score plus a one-page verse or chorus when useful. Link the HTML and PDFs and state what was simplified and what remains unverified.
