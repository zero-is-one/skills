# C/G Anglo keyboard

Read each hand from left to right in the player's view. The hands face each other across the bellows. The left pinky is near 1 and the left index near 5. The right index is near R1 and the right pinky near R5. The air button is outside the 30 sounding buttons.

Each cell gives **button · push / pull**. Push closes the bellows and pull opens them. Middle C is C4 (MIDI 60). E♭ and D♯ are the same pitch here. The [pitch map](../assets/wheatstone.json) supplies both this Wheatstone chart and the interactive player. Each pair in the map is ordered push, pull.

## Left hand

| Row | 1st | 2nd | 3rd | 4th | 5th |
|---|---|---|---|---|---|
| Accidentals | **1a** · E3 / F3 | **2a** · A3 / B♭3 | **3a** · C♯4 / E♭4 | **4a** · A4 / G4 | **5a** · G♯4 / B♭4 |
| C | **1** · C3 / G3 | **2** · G3 / B3 | **3** · C4 / D4 | **4** · E4 / F4 | **5** · G4 / A4 |
| G | **6** · B3 / A3 | **7** · D4 / F♯4 | **8** · G4 / A4 | **9** · B4 / C5 | **10** · D5 / E5 |

## Right hand

| Row | 1st | 2nd | 3rd | 4th | 5th |
|---|---|---|---|---|---|
| Accidentals | **R1a** · C♯5 / E♭5 | **R2a** · A5 / G5 | **R3a** · G♯5 / B♭5 | **R4a** · C♯6 / E♭6 | **R5a** · A6 / F6 |
| C | **R1** · C5 / B4 | **R2** · E5 / D5 | **R3** · G5 / F5 | **R4** · C6 / A5 | **R5** · E6 / B5 |
| G | **R6** · G5 / F♯5 | **R7** · B5 / A5 | **R8** · D6 / C6 | **R9** · G6 / E6 | **R10** · B6 / F♯6 |

## Finding another fingering

For C5, push R1 or pull left 9. For B4, push left 9 or pull R1. A G4 can be pushed on 5 or 8, or pulled on 4a. When moving a note between hands, move its printed number to the appropriate side of the staff too. Check that the new hand still has a free finger.

For a D-major accompaniment, pulling 6, 7 and 3 gives A3, F♯4 and D4. A melody D5 can sound with it on R2 pull. Using left 10 for that melody would require a push and break the chord.

## Other keyboards

The default is the 30-button Wheatstone variant above. A common Jeffries right accidental row differs as follows. Check the actual instrument before using these substitutions.

| Button | Push | Pull |
|---|---|---|
| R1a | E♭5 | C♯5 |
| R2a | C♯5 | E♭5 |
| R3a | G♯5 | G5 |
| R4a | C6 | B♭5 |
| R5a | A5 | D6 |

For a custom instrument, copy the skill to a working directory, edit the MIDI pairs in the copy, and change the instrument label in the player template. Preserve key order because the player builds its button rows in that order. Recheck octaves, especially the low left G row and the high right accidentals. For 20 buttons, omit accidental-row fingerings and adapt the diagram before delivery.
