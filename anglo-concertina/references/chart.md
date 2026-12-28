# Version 2 chart guide

Start with [Harbour Lights](../assets/compound.json), an original 6/8 study. Its first bar sustains C and E while the bass moves from G to A. The upper voice changes independently. Its first ending includes a four-button left-hand chord. Play through both endings and watch the cursor.

## Chart fields

- Set title and optional credit. Set meter to a string such as "6/8". The older integer beats field still selects quarter-note meters. Use key "C" or "G" for the corresponding key signature. For a relative minor, specify the signature and put the tonal center in the title or credit.
- Enter all positions and lengths in eighth notes. Tempo is always quarter notes per minute. For a dotted-quarter pulse of 64 in 6/8, use bpm 96. Use per_line from 1 to 4 and reduce it for dense bars. A pickup of 2 means the first entry is only two eighths long. Its first event can begin at 0.
- Add section and chord strings to bars as needed. Sections populate the navigation list. A chord label covers the bar. Spell the actual voicing in backing. Place melody and upper harmonies in melody, including those played on the left.
- For example, a backing of [[0,8,"3","4"],[0,4,"2"],[4,4,"2a"]] holds C and E for a full 4/4 measure while only the bass changes. Buttons must release within their bar. Use a separate event for each release time. The staff ties sustained pitches over changes inside the bar. The tab shows individual dashed holds. Compound eighths beam in threes.
- Set join_backing to true on an individual bar or the chart to combine touching events on the same backing button within a measure. Leave it off for repeated rhythmic attacks. The actual sounding group at each backing attack determines the diagrams. Single bass attacks alone need no diagram.
- For a two-pass repeat of entries 2 through 5, use "repeats": [{"start":2,"end":5}]. Add "second":6 to use 5 as the first ending and 6 as the second. The resulting playback is 1 2 3 4 5 2 3 4 6. These are one-based array positions including any pickup. Begin repeats after the pickup. Use disjoint blocks in ascending order. Expand nested repeats, longer endings and differing returns manually.

## Choosing buttons

Strings lock physical buttons. Integers are MIDI pitches, including in a mixed event such as [0,2,72,"R2"]. The search considers matching pitches on both hands for melody, only the left hand for backing, and respects held notes. It favors familiar shapes, nearby fingers, smooth bass, fewer abrupt reversals and balanced air. It remembers signed buttons for individual pitches and gives extra preference to repeated sequences of 3–8 melody attacks, ignoring backing changes and small timing differences. Explicit button strings still take priority. It searches a limited set of paths in written order. Audit the resulting performance order, especially at repeats. A failed search can require a different voicing even when another solution exists.

Use allow_lower only with permission for octave changes. It adds options one octave lower for MIDI integers. Check phrase continuity and lock selected buttons if a single note drops awkwardly. Inspect all voicings against the keyboard chart. The planner cannot judge finger independence precisely.

## Air and reach

The report counts every sounding button for each eighth note in playback order. One eighth costs 30 divided by bpm reed-seconds per button. Pull adds and push subtracts. Examine the largest same-direction demand, net drift and both limits of the signed range. The optional air_budget defaults to 12 reed-seconds as a review threshold, not a physical capacity. The interactive estimate updates with tempo and accompaniment. It assumes the written duration and equal flow through every reed. Rests do not reset the estimate.

Runs longer than four quarter beats warn by default. Set strict_air to true to reject them. Repeated buttons, contradictory directions and more than four fingers on one hand are errors. Wide spans and crowded columns are review flags. A clean report cannot prove physical playability.

## Verification

From the skill directory run:

~~~sh
python -B -m unittest discover -s tests
python -B tests/browser_check.py
~~~

The optional browser check uses Playwright, Chromium and PyMuPDF. Pass --browser msedge or --browser chrome for an installed channel. It opens all reference pages, checks for visible content and exercises generated fixtures offline. It does not automatically grade the musical decisions in the PDFs.

Compare the independent holds to Wild Mountain Thyme, the four-button texture to Espresso, right-hand layers to Mazurka Choro, compound meter to Far Away in Australia, and repeated attacks to Your Idol. Use the [full index](arrangements.md) for the other comparisons. Inspect each PDF for clipping, orphaned diagrams, awkward page turns and misplaced ties. If dense, reduce per_line, select a shorter practice excerpt or print diagrams separately.
