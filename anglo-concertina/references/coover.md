# Reading and writing Coover tablature

Read the staff for melody and rhythm. Read the numbers for physical buttons. Use the [C/G keyboard chart](keyboard.md) to look up pitches.

| Mark | Action |
|---|---|
| Number above the staff | Play the right-hand button. |
| Number below the staff | Play the left-hand button. Either hand can carry the melody. |
| 1–5, 6–10, 1a–5a | Use the C row, G row or accidental row respectively. |
| Solid line above the numbers | Pull both ends apart for the whole span. |
| No solid line | Push the ends together while playing. |
| Dashes extending right from a number | Keep that button depressed. Other buttons can change underneath a sustained note. |
| Vertically aligned numbers | Press together, including numbers on opposite sides of the staff. |
| Chord symbol such as D | Harmonic context. Use the printed buttons for the actual voicing. |

## Stack order for this skill

Normally read each hand’s stack **from the bottom up in ascending numerical order**, regardless of pitch, bellows direction or which button carries the melody. Use the same orientation on both sides of the staff. In this illustration each hand plays buttons 2, 6 and 7.

~~~text
      7
      6
      2
════ staff ════
      7
      6
      2
~~~

Above the staff, the smallest number is nearest the staff. Below it, the largest number is nearest. Compare numbers numerically, so 10 goes above 9. For a tie, this renderer puts 2a just above 2. Keep each hold on its button’s line. This is a preference, not a validation rule. For example, if 2 is already held on the top line when 7 enters, let 7 sit below it instead of interrupting the dash. Follow the musical voices or a clear source layout when that is easier to read. Do not flag a score solely for departing from numeric order.

## Worked example

![Four bars of Lantern Walk showing shared pull lines and held chords](lantern.png)

The [example chart](../assets/example.json) generates this score. Bar numbers are enabled here for reference. Black melody numbers and gold accompaniment numbers are display choices in this player. The position and line markings still work in monochrome.

1. **Bar 1, G.** Push. Start with left 9 and 2 together. The melody crosses to right 1, back to left 10, then left 5. The right-hand number has no line above it.
2. **Bar 2, D.** Pull throughout. At the start all sounding buttons are on the left, so the top number row starts empty. The solid line still starts on beat one. On beat two, play right 2 with left 6, 7 and 3. Rearticulate left 7 as the melody on beat three. Keep pulling.
3. **Bar 3, C.** Push right 1 with left 2, 3 and 4. The dashes extend for two beats. Change to left 5 with left 1 on beat three.
4. **Bar 4, G.** Pull right 1, then left 5, then left 4a over the left-hand triad 1, 2 and 3. The single pull line continues over the entire bar.

## Encoding a passage

In the renderer, use R for right hand and a leading minus sign for pull. These are input codes. The printed score shows hand by placement and direction by the shared line. For example, bar 2 is encoded in eighth-note units as follows.

~~~json
{
  "chord": "D",
  "melody": [[0, 2, "-5"], [2, 2, "-R2"], [4, 4, "-7"]],
  "backing": [[0, 2, "-3"], [2, 2, "-6", "-7", "-3"], [4, 2, "-3", "-6"]]
}
~~~

Build the pull span from both hands combined. Never place an extra solid line over a lower number or over each note in a continuous pull. Break at a push. If a pull crosses a system break, start the next system with the line still above the top row. Keep each button’s dashed hold separate from the bellows line. A reversal changes the pitch of a held button, so resolve any conflicting sustain before engraving.
