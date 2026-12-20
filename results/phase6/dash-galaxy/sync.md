# Dash Galaxy: sync of the user's v7 movie on our model and the reference cores (2026-12-20)

RAM per frame from `tools/coreram.py` (cores) and `nes_frames ROM N OUT PADS ram` (ours, the proved
replay). Floor = Level $0553; Game_Completed = $056F. Frame numbers are 0-based dump indices.

| Run | Floor changes | Game_Completed = 1 |
|---|---|---|
| QuickNES, original v7 | 547 →1, 2981, 3275, 3569, 3863, 4157 →6, 6588 →10, 6999, 7307, 7601, 7896, 8190 →15, 11786 →20, 14646 →23, 17227 →21, 17588 →22, 19034 →24, 23646 →0 (title) | 23604 |
| Mesen, original v7 | 896 →1, 2962 →0 (game over) | never |
| ours, original v7 (first 3,000 frames) | 896 →1, 2962 →0; RAM equal to Mesen's outside the stack page in all 3,000 frames | — |
| ours, v7 + 1 frame at power-on | 548 →1 … 4158 →6, 7211 →0 (game over on floor 6, DG1 at 5288) | never |
| Mesen, v7 + 1 | 548 →1 … 6589 →10, 7000 →11, 8070 →0 (game over on floor 11) | never |
| Nestopia, v7 + 1 | 548 →1 … 4158 →6, 7211 →0 (same as ours) | never |
| **ours, retimed (3 edits)** | 548, 2982, 3276, 3570, 3864, 4158, 6590 →10, 7001, 7309, 7603, 7898, 8192 →15, 11788 →20, 14648 →23, 17230 →21, 17591 →22, 19037 →24, 23649 →0 | **23607** |
| Mesen, retimed | the same frames as ours through 19037 →24; 23647 →0 | 23605 |
| Nestopia, retimed | the same as ours through 11788 →20, then 15822 →0 (game over on floor 20) | never |

`tools/retime.py` against QuickNES: in sync (RAM outside the stack page and $8E, $90-$98, $A2) at the
mapped frame for all 24,000 reference frames with the edits +1 at 0, +1 at 5287, +1 at 16408
(`games/dash-galaxy/v7-retimed.map`). Causes: boot timing (frame 0), DG1 (5287, 16408), found with
`nes_frames … trace` (one line per instruction; the `LDA $2002` at $93F6 starts at 240/333 and reads
at 241/1).

Reading: at DG1 our model and Nestopia agree, and Mesen and QuickNES agree; hardware alignment decides
it. With the retimed trace, Mesen also completes the game, two frames earlier than ours.
