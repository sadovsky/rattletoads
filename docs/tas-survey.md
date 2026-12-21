# TAS sync survey: the user's movies for the discrete mappers

Written 2026-12-20 for the lead's list item 3 ("A sync survey over the user's TAS library for those
mappers"). Unproved measurements, except the four certificates, whose verdicts come from the proved
verifier.

## What was run

- **Movies.** Every BizHawk movie in the user's library (`~/code/rob-data/sources/tas/`,
  `~/code/tas/nes/`, read-only) for a game on a mapper the model now has: NROM, CNROM (3), UxROM (2),
  AxROM (7), Color Dreams (11), NINA-03/06 (79) and Camerica (71).
- **Inputs.** 27 movies in all, 13 of them pressing controller 2 (RP9).
- **Skipped.**
  - Four movies are PAL (BizHawk region override 2): Asterix, The Smurfs, Aladdin and The Lion King. The
    model is NTSC only (class b, PAL timing).
  - One needs the Reset button (Linus Spacehead, password-reset); its no-reset movie is surveyed.
  - Challenge of the Dragon has no movie.
- **References.**
  - The recording core: libretro QuickNES for the QuickNes and quickerNES movies.
  - For NesHawk movies: Mesen for Roger Rabbit any%, and FCEUmm for Back to the Future, because that
    movie presses opposite directions and Mesen's libretro core has no option to pass them.
  - QuickNES fills power-on RAM with a pattern, while our spec's power-on RAM is zero. So every reference
    core was also run with RAM zeroed before frame 0 (`coreram.py --zero-ram`), which is the retime
    reference.
  - Mesen is the cross-check for accuracy.
- **Tools** (all unproved; ROMs and pads are under gitignored `fixtures/tas/`; RAM and pictures are in
  `~/big/rattletoads/survey/`):
  - `tools/survey-game.sh` and `tools/survey-all.sh` run each movie.
  - `tools/bk2pads.py` reads the movie.
  - `tools/coreram.py` runs the reference cores.
  - `tools/retime.py` finds up to 5 inserted or dropped frames against the zeroed reference.
  - `tools/survey-compare.py` gives the RAM measures.
  - `tools/survey-end.sh` and `tools/endshot.py` compare the end screens of the last 30 frames, with
    colours matched per frame.
  - `tools/survey-table.py` collects the per-game files.
  - Per-game output is in `results/phase6/survey/<game>/run.txt`.
- **Measures.**
  - *Last equal frame*: the last frame whose RAM, outside the stack page, is equal.
  - *Split*: the first of 60 frames in a row with 16 or more bytes different. Some games stir random
    numbers in scratch bytes every frame, so a last-equal frame can be early without a real desync.
  - *End screen*: differing pixels at the last compared frame. 0 means the same screen.

## Results

"Ours retimed = ref end" is 0 when our model, on the retimed inputs, ends on exactly the recording
core's screen. "Ours = Mesen" gives the last equal RAM frame and the split, original inputs, frame k
against frame k. Frame counts are to the movie's last input.

| Game | Mapper | Frames | Core | P2 | Retime edits | Ours retimed vs ref, end px | Ours vs Mesen (last equal / split) | Mesen vs ref, end px | Class | Certificate |
|---|---|---|---|---|---|---|---|---|---|---|
| Shockwave | 11 | 160 | quickerNES | | none | 0 | 279 / none | 0 | S | `games/shockwave/` (unmodified movie) |
| Dudes With Attitude | 79 | 1,267 | quickerNES | | boot +1 | 0 | 1,386 / none | 3,496 | S | `games/dudes-with-attitude/` |
| Fun House (any% v3) | 2 | 66,962 | quickerNES | | boot +1 (at frame 4) | 0 | 67,081 / none | 9,840 | S | `games/fun-house/` |
| Commando (debug code) | 2 | 8,014 | quickerNES | yes | boot +1 | 0 | 8,133 / none | 29,243 | S | `games/commando/` (pads 1 and 2) |
| Trolls on Treasure Island | 79 | 655 | quickerNES | | none | 0 (original inputs) | 647 / 648 (Mesen drops Up+Down) | 3,473 | S | `games/trolls-on-treasure-island/` |
| Destination Earthstar | 3 | 6,213 | quickerNES | yes | boot +1 | 0 | 5,404 / 5,432 | 5,911 | S | `games/destination-earthstar/` |
| Championship Pool | 2 | 18,042 | quickerNES | | boot +1 | 0 | 18,161 / none | 8,046 | S (RAM differs for a while from 554, then agrees again) | `games/retired/championship-pool/` (retired) |
| Castle of Deceit | 11 | 56 | quickerNES | yes | boot +1 | 0 | 175 / none | 12,851 | S | `games/castle-of-deceit/` |
| King Neptune's Adventure | 11 | 15 | quickerNES | yes | boot +1 | 0 | 134 / none | 1,529 | S | `games/king-neptunes-adventure/` |
| Secret Scout | 11 | 188 | quickerNES | yes | +1 at 139, -1 at 189 | 0 | 109 / 110 | 10,160 | S, edits not yet explained | `games/secret-scout/` |
| Raid 2020 | 11 | 103 | QuickNes | yes | +1 at 4, +2 at 36, +1 at 99 | 0 | 222 / none | 6,246 | S, edits not yet explained | `games/raid-2020/` |
| Crystal Mines | 11 | 4,151 | quickerNES | | boot +1, then a break at 781 that no shift fixes | 7,584 | 4,270 / none (equal in every frame) | 7,589 | Q | |
| Linus Spacehead | 71 | 618 | quickerNES | | break at 36, no fix | 11,327 | 737 / none | 11,327 | Q | |
| Ultimate League Soccer | 79 | 20 | QuickNes | | break at 4, no fix | 16,588 | 34 / none, same end screen | 16,607 | Q (the code is not taken; title screen) | |
| Star Trek TNG (Borg) | 2 | 1,606 | quickerNES | | break at 3, no fix | 18,787 | 1,725 / none | 18,787 | Q | |
| Star Trek TNG (Vash) | 2 | 4,907 | quickerNES | | break at 3, no fix | 21,704 | 5,026 / none | 21,704 | Q | |
| Star Trek TNG (any%) | 2 | 33,011 | quickerNES | | break at 3, no fix | 21,611 | 33,130 / none | 21,611 | Q | |
| Robodemons | 11 | 54 | quickerNES | yes | +2 at 3, break at 50 | 5,762 | 173 / none | 7,027 | S by its goal (was Q; see "Goal reached on main") | `games/robodemons/` |
| Hollywood Squares | 7 | 3,047 | quickerNES | | boot +1, -1 at 1199 | 3,108 (0 against zeroed QuickNES) | 2,734 / none | 3,108 | P | |
| Pesterminator | 11 | 83 | quickerNES | yes | boot +1 | 20,963 (0 against zeroed QuickNES) | 202 / none | 13,152 | P | |
| Moon Ranger | 11 | 1,212 | quickerNES | yes | break at 3, no fix | 34,400 | 1,331 / none | 34,400 | P and Q (zeroed QuickNES ends 30,368 px away from native) | |
| Metal Fighter | 11 | 684 | quickerNES | | break at 3, no fix | 5,007 | 85 / none (511 px at the end) | 5,007 | A, then Q | |
| Roger Rabbit (password) | 7 | 7,365 | quickerNES | | none found | 33,471 | 13 / none (2,159 px) | 32,803 | A, then Q | |
| Roger Rabbit (any%) | 7 | 13,515 | NesHawk (Mesen as ref) | | none found | 3,915 against Mesen | 13 / 729 | (Mesen is the ref) | A | |
| Menace Beach | 11 | 188 | quickerNES | yes | break at 13, no fix | 29,958 | 50 / 61 | 30,225 | D (ours one frame behind Mesen from 51) | |
| Robo Warrior | 2 | 4,351 | quickerNES | yes | break at 12, no fix | 30,737 | 12 / 26 | 28,155 | D (ours one frame behind Mesen from 12) | |
| Back to the Future (TASVideos 5002M) | 3 | 61,807 | NesHawk (FCEUmm as ref; opposite directions in 1,226 frames) | | break at 3, no fix | 12,480 | 1,157 / 1,506 | 0 | D (ours leaves Mesen at 1,157; Mesen and FCEUmm end on the same screen) | |

## MMC1 and MMC3 survey (after R8 and R9, 2026-12-20)

MMC1 (R8) and MMC3 (R9) were added after the first survey. The same method was then run on 18 MMC1
movies (`list-mmc1.txt`, 17 games; Superman twice) and 18 MMC3 movies (`list-mmc3.txt`, the shorter
ones first). The Legend of Prince Valiant (MMC1) is PAL and was skipped. "Retimed = ref" is the last
frame where our RAM on the retimed inputs equals the reference core with zeroed RAM. "Ours = Mesen"
compares the original inputs, frame k against frame k. Both columns give the last equal frame, then
the split.

| Game | Mapper | Frames | Core | P2 | Retime edits | Retimed = ref (last / split) | Ours = Mesen (last / split) | Class | Certificate |
|---|---|---|---|---|---|---|---|---|---|
| Shingen the Ruler (debug) | 1 | 220 | quickerNES | yes | boot +1 | end / none | end / none | S | eligible, no goal byte chosen yet |
| Predator (debug) | 1 | 5,397 | quickerNES | | boot +1 | end / none | end / none | S (opposite directions in 3,224 frames) | `games/predator/` |
| Motor City Patrol | 1 | 11,329 | quickerNES | | boot +1 | end / none | end / none | S | eligible, no goal byte chosen yet |
| Palamedes (Tournament) | 1 | 19,537 | QuickNes | | boot +1 | end / none | end / none | S | `games/retired/palamedes/` (retired) |
| Rocketeer (debug) | 1 | 1,540 | quickerNES | | break at 6, no fix | end / none (equal 1,344 of 1,657 frames) | end / none | S (RAM differs for a while, then agrees) | `games/rocketeer/` |
| Superman (password) | 1 | 3,163 | quickerNES | | boot +1, a break at 805 | end / none (1,979 of 3,280) | 3,063 / none | S (RAM differs for a while) | `games/superman/` |
| Barbie | 1 | 43,207 | NesHawk (FCEUmm as ref) | | (not needed) | FCEUmm splits at 16 | end / none | S against Mesen (NesHawk boots as ours and Mesen do) | `games/barbie/` (inputs unmodified) |
| Dynowarz (debug) | 1 | 31 | quickerNES | | break at 4, no fix | 3 / 6 | end / none | Q | |
| Jekyll & Hyde (debug) | 1 | 1,136 | quickerNES | yes | break at 3, no fix | none / 66 (end screen 0 px) | 1,248 / none | Q | |
| Space Shuttle Project (debug) | 1 | 2,352 | quickerNES | | break at 3 | none / 540 | end / none | P (zeroed QuickNES differs from native in every frame) | |
| Kid Niki | 1 | 35,121 | QuickNes | | break at 25 | none / 25 | 554 / 684 | P, then D | |
| Godzilla (password) | 1 | 23,958 | quickerNES | | boot +1 | 2,045 / 2,108 | 2,024 / 2,112 | D | |
| The Addams Family | 1 | 32,567 | NesHawk (FCEUmm as ref) | | break at 7 | 7 / 353 | 425 / 353 | D | |
| Superman (any%) | 1 | 74,538 | quickerNES | | boot +1 | 1,357 / 2,953 | 14,693 / 14,754 | D | |
| Robin Hood | 1 | 81,259 | quickerNES | | +1 at 7 | 4,596 / 4,601 | 1,764 / 1,765 | D | |
| Muppet Adventure | 1 | 83,468 | quickerNES | | break at 38 | none / 38 | 38 / 18,094 | D | |
| Peter Pan and the Pirates | 1 | 19,479 | quickerNES | | +1 at 58 | 201 / 217 | 114 / 158 | D | |
| Ghoul School (debug) | 1 | 211 | quickerNES | | | | | rejected: the ROM's header sets the four-screen bit (byte 6 = $19) | |
| Rocky and Bullwinkle (debug) | 4 | 1,712 | quickerNES | yes | boot +1 | end / none | end / none | S | `games/rocky-bullwinkle/` (pads 1 and 2) |
| Wacky Races (debug) | 4 | 5,427 | quickerNES | | boot +1 | end / none | end / none | S | `games/wacky-races/` |
| The Terminator (debug) | 4 | 3,315 | quickerNES | yes | boot +1 | end / none | end / none | S | eligible, no goal byte chosen yet |
| The Last Ninja (password) | 4 | 1,994 | quickerNES | | none | end / none | end / none | S | `games/last-ninja/` (inputs unmodified) |
| Whomp 'Em (debug) | 4 | 2,577 | quickerNES | yes | +2 at 4 | end / none | 1,270 / none | S, edit not yet explained | |
| Zombie Nation (debug) | 4 | 572 | QuickNes | | boot +1 | end / none | end / none | not meaningful: the movie presses the console Reset 25 times, and replays (ours and the survey's cores) don't model Reset | |
| The Jungle Book (debug) | 4 | 1,139 | quickerNES | | boot +1 | end / none | end / none | not meaningful: one console Reset | |
| Rollerblade Racer (debug) | 4 | 610 | quickerNES | | boot +1 | 25 / 227 | end / none | Q | |
| Wurm (debug) | 4 | 1,377 | quickerNES | yes | break at 8 | none / 8 | end / none | Q | |
| Flintstones 2 (debug) | 4 | 378 | quickerNES | yes | break | 151 / none | 215 / none | D | |
| Vice: Project Doom (debug) | 4 | 19 | quickerNES | yes | break at 7 | none / 7 | 9 / none | D | |
| Little Ninja Brothers (debug) | 4 | 2,410 | quickerNES | | break at 3 | 3 / 249 | 276 / 2,362 | D | |
| The Immortal | 4 | 5,671 | quickerNES | | boot +1 | 541 / none | 195 / 200 | D | |
| The Punisher (debug) | 4 | 5,781 | quickerNES | yes | 6 edits | 615 / 1,655 | 247 / 261 | D | |
| Noah's Ark (debug) | 4 | 2,462 | NesHawk, PAL (Mesen NTSC as ref) | | none | 873 / 1,394 | 873 / 1,394 | (b) PAL: the movie header says PAL 1; found after the run | |
| Trolls in Crazyland (debug) | 4 | 3,634 | NesHawk, PAL (Mesen NTSC as ref) | | none | none / 1,471 | none / 1,471 | (b) PAL (the European ROM; header PAL 1) | |
| Bartman Meets Radioactive Man (debug) | 4 | 6,667 | NesHawk (Mesen as ref) | | none | 1,459 / 1,715 | 1,459 / 1,715 | D | |
| G.I. Joe: The Atlantis Factor (password) | 4 | 8,956 | quickerNES | | break at 814, no fix | none / 814 | 209 / 6,770 | D | |

Summary.

- **Counts over the 31 meaningful movies** (Ghoul School rejected, the two Reset movies and the two PAL movies, Noah's Ark and Trolls in Crazyland, set aside): 12 S, 4 Q, 2 P and 13 D.
- **In sync to the end (S): 12 movies.**
  - 7 MMC1: Shingen, Predator, Motor City Patrol, Palamedes, Rocketeer, Superman password, Barbie.
  - 5 MMC3: Rocky and Bullwinkle, Wacky Races, Terminator, Last Ninja, Whomp 'Em.
  - The scanline IRQ is exercised: Rocky and Bullwinkle, Wacky Races and Terminator are MMC3 games
    with status bars.
- **Certified: Predator, Palamedes (since retired), Barbie, Rocky and Bullwinkle, Wacky Races, Last Ninja.**
  - Shingen, Motor City Patrol and Terminator are eligible. They wait only for a RAM byte
    whose meaning is checked in the game's notes.
  - Zombie Nation and The Jungle Book can't be judged: they press the console Reset, which no replay
    here models.
  - Kid Niki, Space Shuttle Project and Rocky and Bullwinkle differ between QuickNES's own power-on RAM
    and zeroed RAM. Rocky's certificate holds from zeroed RAM, the spec's power-on state.
- **Fidelity gaps (D): 13 movies.**
  - One is a NesHawk movie where ours leaves Mesen: Bartman. Noah's Ark and Trolls in Crazyland
    looked like two more, but their movies are PAL, so they were moved to (b).
  - In most D games the first differences against Mesen are stack bytes: return addresses pushed by
    an NMI or IRQ that lands a few cycles apart. Several games keep a random byte stepped by a spin
    loop that waits for the NMI (Trolls in Crazyland's `Rng` $0074), so a few cycles of difference
    per frame grows into a split. That points at timing inside an instruction (TG1, DG1), which is
    the approved sub-cycle work.
  - None was investigated in this pass. The next fidelity work (sub-cycle timing, the open bus, the
    DMC) is where they point.

## Goal reached on main (2026-12-21)

The classes above compare screens and RAM with another emulator. This table asks the direct question:
does the movie reach its goal byte on our model? Main at the IH1 source (57e9b17), the documented
hardware behaviour, zero power-on RAM, APU phase 0, the console Resets the movie presses, run to 10,000 frames past the movie's
end, with the retimed and with the original inputs. Bytes: `results/phase6/goals/goal-bytes.tsv`;
raw results: `goal-results.tsv` (0-based frame records; here "main" is given as a certificate's
`frames` count); script: `goalrun.py`.

- **63 movies surveyed; 54 have a labelled goal byte.** The other 9 can't be tested this way: Dynowarz,
  Motor City Patrol, Noah's Ark, Punisher, Robin Hood, Rollerblade Racer, Shingen, Space Shuttle
  Project, Terminator.
- **23 of the 54 reach the goal on main**: 21 QuickNES-made, 2 NesHawk-made (Barbie, Trolls in Crazyland).
- **22 of those 23 were certified, and 20 still are** (see "Retired certificates"). Not certified: Trolls in Crazyland (PAL movie, NTSC model).
- **31 do not reach it**: 27 QuickNES-made, 4 NesHawk-made (Back to the Future, Addams Family, Roger
  Rabbit any%, Bartman). None of the 54 was made on FCEUX.
- "Reaches" means the byte takes its value. The ending picture was also checked by eye for the ten
  games certified on 2026-12-21 and for Trolls in Crazyland. For those ten certificates the goal byte
  does not hold after any earlier frame of the replay (`results/phase6/certs-goal/goal-byte-first.txt`).
- **A byte that is true too early proves nothing.** That applies to Crystal Mines, Jekyll & Hyde, Metal
  Fighter, Kid Niki, Little Ninja Brothers and G.I. Joe 2 (on QuickNES each fires before the ending).
  None is certified. G.I. Joe 2's byte also fires on main, falsely: see its row.
- **Mesen is left out on purpose.** The survey's Mesen recordings use the original inputs and mostly stop
  about 120 frames after the movie, so they cannot show that a goal is "not reached". The raw file's
  `mesen` column says `None` for that case too.

| Movie | Core | Frames | QuickNES reaches it | Main reaches it (frames) | Certificate | Note |
|---|---|---|---|---|---|---|
| addams-family | NesHawk | 32,567 | not run | no |  |  |
| back-to-the-future | NesHawk | 61,807 | not run | no |  |  |
| barbie | NesHawk | 43,207 | not run | **yes** (retimed 44,128, original 44,128) | `games/barbie/` |  |
| bartman-radioactive-man | NesHawk | 6,667 | not run | no |  |  |
| castle-of-deceit | quickerNES | 56 | 57 | **yes** (retimed 58) | `games/castle-of-deceit/` |  |
| championship-pool | quickerNES | 18,042 | 17,326 | **yes** (retimed 17,327) | `games/retired/championship-pool/` (retired) |  |
| commando | quickerNES | 8,014 | 8,621 | **yes** (retimed 8,622) | `games/commando/` |  |
| crystal-mines | quickerNES | 4,151 | 1 | no |  | byte already set at frame 0 on QuickNES |
| destination-earthstar | quickerNES | 6,213 | 6,625 | **yes** (retimed 6,626) | `games/destination-earthstar/` |  |
| dudes-with-attitude | quickerNES | 1,267 | 1,267 | **yes** (retimed 1,268) | `games/dudes-with-attitude/` |  |
| flintstones-2 | quickerNES | 378 | 456 | **yes** (retimed 456, original 456) | `games/flintstones-2/` |  |
| fun-house | quickerNES | 66,962 | 67,332 | **yes** (retimed 67,333) | `games/fun-house/` |  |
| ghoul-school | quickerNES | 211 | 212 | no |  |  |
| gi-joe-2 | quickerNES | 8,956 | not usable | no |  | $0073 = 1 also occurs at 5,229 on main and 823 on QuickNES, far from the ending: a scratch byte, about 200 changes on main. Main is on the mission map at the movie's end |
| godzilla | quickerNES | 23,958 | 23,958 | no |  |  |
| hollywood-squares | quickerNES | 3,047 | no | no |  | the surveyed movie; `games/hollywood-squares/` certifies the v3-full movie instead |
| immortal | quickerNES | 5,671 | 13,307 | no |  |  |
| jekyll-hyde | quickerNES | 1,136 | 1 | no |  | byte already set at frame 0 on QuickNES |
| jungle-book | quickerNES | 1,139 | 3,324 | **yes** (retimed 3,325) | `games/jungle-book/` | one Reset, replayed: movie frame 290, 291 retimed |
| kid-niki | QuickNes | 35,121 | 26,235 | no |  | on QuickNES the byte fires before the end of the movie |
| king-neptunes-adventure | quickerNES | 15 | 16 | **yes** (retimed 17) | `games/king-neptunes-adventure/` |  |
| last-ninja | quickerNES | 1,994 | 2,008 | **yes** (retimed 2,008, original 2,008) | `games/last-ninja/` |  |
| linus-spacehead | quickerNES | 618 | 1,204 | no |  |  |
| little-ninja-brothers | quickerNES | 2,410 | 458 | no |  | on QuickNES the byte fires before the ending |
| menace-beach | quickerNES | 188 | 189 | no |  |  |
| metal-fighter | quickerNES | 684 | 1 | no |  | byte already set at frame 0 on QuickNES |
| moon-ranger | quickerNES | 1,212 | 1,213 | no |  |  |
| muppet-adventure | quickerNES | 83,468 | 83,469 | no |  |  |
| palamedes | QuickNes | 19,537 | 20,000 | **yes** (retimed 20,001) | `games/retired/palamedes/` (retired) |  |
| pesterminator | quickerNES | 83 | 84 | no |  |  |
| peter-pan-the-pirates | quickerNES | 19,479 | 19,534 | no |  |  |
| predator | quickerNES | 5,397 | 4,720 | **yes** (retimed 4,721) | `games/predator/` |  |
| raid-2020 | QuickNes | 103 | 107 | **yes** (retimed 110) | `games/raid-2020/` | retimed inputs, 4 inserted frames, cause unexplained |
| robo-warrior | quickerNES | 4,351 | 4,348 | no |  |  |
| robodemons | quickerNES | 54 | 55 | **yes** (retimed 57) | `games/robodemons/` |  |
| rocketeer | quickerNES | 1,540 | 1,540 | **yes** (retimed 1,540, original 1,540) | `games/rocketeer/` |  |
| rocky-bullwinkle | quickerNES | 1,712 | 1 | **yes** (retimed 1,863) | `games/rocky-bullwinkle/` | byte already set at frame 0 on QuickNES, so that column proves nothing |
| roger-rabbit-anypercent | NesHawk | 13,515 | not run | no |  |  |
| roger-rabbit-password | quickerNES | 7,365 | 7,495 | no |  |  |
| secret-scout | quickerNES | 188 | 189 | **yes** (original 189) | `games/secret-scout/` | original inputs only; the retimed ones miss it |
| shockwave | quickerNES | 160 | 160 | **yes** (retimed 160, original 160) | `games/shockwave/` |  |
| star-trek-tng-anypercent | quickerNES | 33,011 | 33,472 | no |  |  |
| star-trek-tng-borg | quickerNES | 1,606 | 1,670 | no |  |  |
| star-trek-tng-vash | quickerNES | 4,907 | 5,390 | no |  |  |
| superman | quickerNES | 3,163 | 3,513 | **yes** (retimed 3,514) | `games/superman/` |  |
| superman-anypercent | quickerNES | 74,538 | 74,887 | no |  |  |
| trolls-in-crazyland | NesHawk | 3,634 | not run | **yes** (retimed 3,634, original 3,634) |  | PAL cartridge and movie on our NTSC model; ending seen; not certified |
| trolls-on-treasure-island | quickerNES | 655 | 655 | **yes** (retimed 655, original 655) | `games/trolls-on-treasure-island/` |  |
| ultimate-league-soccer | QuickNes | 20 | 22 | no |  |  |
| vice-project-doom | quickerNES | 19 | 19 | no |  |  |
| wacky-races | quickerNES | 5,427 | 5,436 | **yes** (retimed 5,437, original 5,436) | `games/wacky-races/` |  |
| whomp-em | quickerNES | 2,577 | no | no |  | QuickNES does not hit it either: the byte is unproven as a goal |
| wurm | quickerNES | 1,377 | 1,387 | no |  |  |
| zombie-nation | QuickNes | 572 | 639 | no |  | 25 Resets, replayed; the game counts 19 (retimed) or 20 (original) of them (press position inside the frame) |

Corrections to the classes above:

- **Robodemons is not class Q.** Its retimed inputs (two frames inserted at the start) reach the ending text on main.
- **Rocketeer needs no retiming**: the original inputs reach the ending.
- **Secret Scout**: the retimed inputs miss the goal although their screen matched; the original ones reach it.
- **Flintstones 2 is class D by RAM** and still reaches its ending (certified). A RAM split alone does not mean the goal is missed.
- **Ghoul School** was "rejected" for its four-screen header. It now runs and does not reach its goal byte.
- **G.I. Joe 2 does not reach its ending on main**: at the movie's end it is on the mission map.
- **The Jungle Book** is certified with its Reset stated; "can't be judged" is out of date.
- **Bartman and Back to the Future** miss their goals on main and in a scratch build with SC3 added
  (on LC1, IP1 and IH1). In that build the first RAM difference from Mesen, stack page excluded, is at
  frame 847 for Bartman and 1,158 for Back to the Future. Not traced.

## Causes of the early splits, from Mesen2 traces (2026-12-20)

Method: `results/phase6/sc2/tools/`. A headless Mesen2 run with a Lua logger and our proved replay
record the same bus events: PPU and APU register accesses, OAM DMA and joypad strobes. The two
agree to the CPU cycle and PPU dot from power-on. The first event that differs names the cause. A
split counts when RAM outside the stack page differs for 30 frames in a row.
- Many earlier "first differences" were stack bytes or spin-loop counters seen at slightly different
  points of a frame: ours ends a frame at an instruction boundary, Mesen at an exact dot. Kid Niki's
  frame-2 difference ($8BC6 against $8BC3) is two `JSR` return addresses of a VRAM upload loop. The
  next frame agrees again, so it is not a split.
- PPU warm-up (writes ignored for about 29,658 cycles after power-on) is ruled out for these games.
  In Vice and Addams every $2000/$2001 write and $2002 read matches Mesen to the cycle from power-on
  until the events below.

| Game | First differing event | Cause | Fix |
|---|---|---|---|
| Vice: Project Doom | After the $4014 write in frame 6 (Mesen cycle 176,330), every event of ours is 1 cycle early: our DMA took 513 cycles, Mesen's 514 | OAM DMA parity (choice T-D) | SC2 (queued). With it: no split against Mesen |
| Little Ninja Brothers, Punisher, G.I. Joe 2, Superman any%, Kid Niki (to 5,320), Godzilla (to 4,111), Robin Hood (to 17,504) | In a spin loop (e.g. Kid Niki `LDA $9E / BMI`, frame 28), Mesen takes the NMI right after the taken branch; ours one instruction later | Mesen polls NMI at the end of a taken branch's second cycle; our spec polls before the operand fetch (NESdev) | SC3 (Mesen's rule). With SC2 and SC3, Punisher (5,901 frames), Little Ninja Brothers (2,530), Superman any% (74,658) and G.I. Joe 2 (9,076) have no persistent split against Mesen |
| Godzilla (frame 4,111) | The joypad strobe at scanline 240, dot 246, after the frame boundary: Mesen latches the previous frame's buttons ($91), ours the new ones ($80) | Input timing: Mesen polls the controllers at its `InputScanline` (after 240 here); our replay sets frame k's pads at the frame boundary (scanline 240) | A replay-spec change (new input visible from scanline 241), to be queued |
| Muppet Adventure (frame 7), The Immortal (frame 2) | After a $4015 = $10 write (DMC on), Mesen's next instructions take 3-7 cycles more | DMC DMA cycle stealing (not modeled) | DMC |
| Peter Pan and the Pirates (frame 30) | PPU one dot apart, (0, 2) against (0, 1), in a $2002 loop | The odd-frame dot skip decision (choice T-G; blargg ppu_vbl_nmi 10 fails #3) | A T-G fix |
| Hollywood Squares | With SC2, ours leaves QuickNES (native RAM) at QuickNES frame 260. With zero RAM it equals Mesen for the whole movie (it split at 2,735 before) | QuickNES and Mesen differ in DMA parity: a power-on alignment | Proposed RP11: DMA parity as a stated certificate parameter |

Not yet traced: Addams (624, after SC2), Flintstones 2 (216), Bartman (922), Robin Hood (17,504),
Kid Niki (5,320: $0600 is $00 in ours and $FF in Mesen, probably power-on RAM).

## Cause classes

The lead's classes are (a) sub-cycle timing, (b) missing hardware, (c) spec defect and (d) unknown.
Three more came out of the data: Q, P and S.

| Class | Meaning | Games | Count |
|---|---|---|---|
| S | Syncs: on the retimed inputs our model ends on exactly the recording core's screen | Shockwave, Dudes With Attitude, Fun House, Commando, Trolls, Destination Earthstar, Championship Pool, Castle of Deceit, King Neptune's Adventure, Secret Scout, Raid 2020 | 11 |
| Q | QuickNES-specific: our model ends where Mesen ends, and Mesen does not reach the recording core's ending | Crystal Mines, Linus Spacehead, Ultimate League Soccer, Star Trek TNG ×3, Robodemons (and Moon Ranger, Metal Fighter, Roger Rabbit password after their own causes) | 7 |
| P | Power-on RAM: the movie needs the recording core's power-on RAM fill; with RAM zeroed, as in our spec, QuickNES itself misses the ending | Hollywood Squares, Pesterminator, Moon Ranger | 3 |
| (a) | Timing inside one CPU instruction; ours differs from Mesen | Metal Fighter, Roger Rabbit ×2 | 3 |
| (b) | Missing hardware: PAL | Asterix, The Smurfs, Aladdin, The Lion King (skipped) | 4 |
| (c) | Spec defect | none found | 0 |
| (d) | Unknown after the bounded look (parked) | Menace Beach, Robo Warrior | 2 |

### Notes on the causes

- **The boot shift is a QuickNES trait, not ours.**
  - The "boot +1" edit is one blank frame at the start. It appears in 9 of the 11 synced games.
  - Our model without the edit ends where Mesen ends: Commando, Fun House, Dudes, Castle of Deceit and
    Championship Pool all show 0 px between ours-original and Mesen.
  - So Mesen boots the way our model does, and QuickNES takes the first input one frame earlier.
- **QuickNES-specific (Q).**
  - Our model equals Mesen frame for frame, or ends on the same screen:
    - Crystal Mines: RAM equal in all 4,268 frames.
    - Star Trek TNG any%: 33,130 frames.
  - Mesen also misses the ending the movie reaches on QuickNES, and no retime of 5 frames or fewer
    repairs it. Most of these break within the first frames (Star Trek ×3 and Metal Fighter at frame 3,
    Ultimate League Soccer at 4), where QuickNES's power-on timing differs from Mesen's and ours.
  - A more Mesen-like model cannot fix this class. What would fix it is re-syncing those movies on an
    accurate emulator, or on our model, which is TAS work rather than verification.
- **Power-on RAM (P).**
  - Hollywood Squares seeds its random numbers from uncleared RAM. With zeroed RAM even QuickNES lands
    on a different board (`$5e/$5f` handler `c7cf` at frame 3,046 instead of the car screen `f61d`).
  - Our retimed run equals zeroed QuickNES at the end (0 px), so our model is faithful to the RAM it is
    given.
  - Pesterminator is the same: 0 px against zeroed QuickNES, and zeroed QuickNES ends 11,940 px from
    native.
- **(a), read from the traces.**
  - **Metal Fighter**: ours and Mesen part at `Sprite0WaitCount` (`$000F`) in frame 87. It counts the
    iterations of the NMI's sprite-0 wait loop ($82C5-$82CC). Ours counts one fewer: the hit is seen at
    190/26, one loop pass apart.
    - `MainLoopCounter` (`$053F`), which the game uses as a random index, then follows.
    - This is where the read happens inside the `BIT/LDA $2002` cycle, the TG1/DG1 kind.
  - **Roger Rabbit**: `IdleLoop` (00:84df) calls `Random` (00:8539) until the NMI comes, so `Rng`
    (`$12-$15`) depends on the exact CPU cycles left in each frame. Ours differs from Mesen in those
    bytes from frame 16.
    - The listing notes that the published movies do not sync in FCEUmm or rob either, for the same
      reason.
- **Trolls was a harness error, now fixed.**
  - The movie presses Up+Down at frame 648. libretro QuickNES drops opposite directions unless
    `quicknes_up_down_allowed` is set, and Mesen's libretro core always drops them.
  - With the option set (`coreram.py`, `endshot.py`), QuickNES takes the press exactly as our model does,
    and our model on the unmodified movie ends on QuickNES's screen (0 px).
  - The divergence from Mesen at 648 is Mesen's input filter.
- **(d), bounded look of about 20 minutes each.**
  - In Menace Beach and Robo Warrior our model falls one frame behind Mesen (a lag frame) at frame 51
    and frame 12. Ours[k] equals Mesen[k-1] for a while, then they part.
  - Menace Beach runs its logic every 3 frames; Robo Warrior is in its start-up code (`SelectBank`,
    `$0014`). No single racing read was pinned. Parked.
- **No spec defect (c) was found.** The tooling defects found and fixed along the way:
  - opposite directions in the reference cores;
  - the retime trace losing controller-2 input after controller 1's last press (Destination Earthstar);
  - `mutants-parallel.sh` counting its own lines in its total.

## Certificates

Four certificates, the lead's limit. Each needs at most the one-frame boot shift, so there are no other
edits to explain. Each is checked by `tools/verify-cert.sh` and by `tools/cert-tamper.py`
(`results/phase6/certs/`). The ROMs are the user's dumps: not committed, pinned by SHA-256.

| Certificate | Frames | Goal (RAM byte = value) | What it means |
|---|---|---|---|
| `games/shockwave/shockwave.cert` | 160 (earliest; 159 INVALID) | `$00B6` = `$33` | Level reaches 51: the main loop runs the ending. The movie's inputs unmodified. |
| `games/dudes-with-attitude/dudes-with-attitude.cert` | 1,268 (earliest) | `$0024` = `$0E` | GameMode $0E, the ending |
| `games/fun-house/fun-house.cert` | 67,333 (67,332 INVALID) | `$03D5` = `$49` | Room 73, the ending, reached with no input after the key in room 72 |
| `games/commando/commando.cert` | 8,622 | `$0701` = `$43` | The C of the ending's CONGRATULATIONS sprite text. Two controllers (RP9). |

Every tampered variant is INVALID (one frame fewer, a wrong value, the trace cut in half, a mapper-1
header, a changed PRG bit refused by the SHA-256 check, and for Commando the controller-2 trace set to
zero), with one expected exception. In Fun House, clearing the first press (frames 0-1) leaves the
certificate VALID, because the game does not read the pad during those boot frames; that variant
deletes no input the run needs. With these, seven certificates exist: Maze, Thwaite, Dash Galaxy and
these four.

With MMC1 and MMC3, six more were made: Predator, Palamedes and Barbie (MMC1), and Rocky and
Bullwinkle, Wacky Races and The Last Ninja (MMC3). Each has its tamper checks in `results/phase6/certs/`.
- All variants are INVALID except one expected case. Clearing Rocky and Bullwinkle's single pad-1
  press at frame 1,361 leaves it VALID, because the run doesn't need that press.
- The "bad mapper" variant now uses mapper 5. Mapper 1 is accepted since R8.

After the survey, RP10 (power-on RAM as a stated certificate parameter) certified Hollywood Squares, a
class P game. It uses the user's v3-full movie, which wins the car, from QuickNES's power-on RAM image:
`games/hollywood-squares/`, `results/phase6/rp10/`.

Ten more were made on 2026-12-21, from "Goal reached on main". Each ending was checked by eye on our
model. Verdicts: `results/phase6/certs-goal/certs.txt`. Tampered variants: INVALID, with the exceptions explained in that folder's README. The goal byte holds at no earlier frame: `goal-byte-first.txt`.

| Certificate | Frames | Goal | Inputs |
|---|---|---|---|
| `games/retired/championship-pool/championship-pool.cert` (**retired**, see below) | 17,327 | `$00EF` = `$0A` | one-frame boot shift |
| `games/destination-earthstar/destination-earthstar.cert` | 6,626 | `$0692` = `$80` | one-frame boot shift; two controllers |
| `games/superman/superman.cert` | 3,514 | `$00EF` = `$1A` | one-frame boot shift |
| `games/rocketeer/rocketeer.cert` | 1,540 | `$0618` = `$25` | unmodified |
| `games/trolls-on-treasure-island/trolls-on-treasure-island.cert` | 655 | `$0028` = `$0E` | unmodified (presses Up+Down together) |
| `games/secret-scout/secret-scout.cert` | 189 | `$0001` = `$58` | unmodified, two controllers |
| `games/raid-2020/raid-2020.cert` | 110 | `$0501` = `$87` | retimed inputs, 4 inserted frames, cause unexplained; two controllers. Not the original movie |
| `games/castle-of-deceit/castle-of-deceit.cert` | 58 | `$0501` = `$89` | one-frame boot shift; two controllers |
| `games/robodemons/robodemons.cert` | 57 | `$0501` = `$88` | 2 frames inserted at the start; two controllers |
| `games/king-neptunes-adventure/king-neptunes-adventure.cert` | 17 | `$0501` = `$81` | one-frame boot shift; two controllers |

### Retired certificates

Championship Pool (17,327 frames) and Palamedes (20,001) verified until 2026-12-21. They are INVALID since DMA is
modelled cycle by cycle (DA2-DA8), under either `apu_phase`, with the same inputs and zero RAM. Nothing else was tried.
Their files are in `games/retired/`. The tables above, and the count of movies that reach the goal, are from before this change;
the other surveyed movies have not been rerun.

**Cause: the DMC's conflict with controller reads, documented by NESdev ("DMA", "APU DMC").** The game plays a sample. A sample
fetch halts the CPU on its read of $4016 or $4017; the halted CPU repeats the read; the controller shifts once too often
and a button bit is lost. Both movies were made on QuickNES, and their inputs lose a button here.

| Game | `apu_phase 0` | `apu_phase 1` |
|---|---|---|
| Championship Pool | Frame 319, `LDA $4016` at $DFA6 | The same conflict, first in frame 710. In frame 1,565, at $DFA6, the buttons read are $A0 instead of $40; a game counter ($0307) differs from frame 1,568 on, and the game's memory differs widely from 1,709 on. $0200-$07FF never agree again |
| Palamedes | Frame 1,475, which mends itself, and for good in frame 1,777, `LDA $4016,X` at $C226 | The same conflict on 42 reads, the first in frame 605, frame 1,777 at $C226 among them. Which one loses the run was not traced |

How it was found: phase 0 by comparing traces with the build before the change; phase 1 by logging only the port reads that a
fetch lands on (`results/phase6/dma/port-conflicts.txt`).

## What blocks more games, ranked

Counted over the surveyed games and, for the mappers, over the 75 games in the library with an iNES ROM
and a movie (mapper 4: 29, mapper 1: 18, the discrete mappers: 28).

| Blocker | Surveyed games it would unblock | Library games | Cost |
|---|---|---|---|
| MMC3 (mapper 4) | done (R9): 5 of 18 surveyed movies in sync, 3 certified | 29 | took about 25 min to prove, the IRQ clocked at the fetch schedule's A12 rise |
| MMC1 (mapper 1) | done (R8): 7 of 18 surveyed movies in sync, 3 certified | 18 | took about 13 min to prove |
| Power-on RAM as a stated parameter (a certificate names the RAM image, e.g. QuickNES's fill) | done (RP10): Hollywood Squares certified | | |
| Sub-cycle timing (approved) | 0-1 directly: Metal Fighter and Roger Rabbit (password) still miss on Mesen; Roger Rabbit any% was made on NesHawk and might sync on a cycle-exact model | | 1-2 days. Also fixes TG1/DG1 (Dash Galaxy's inserted frames), blargg's cpu_interrupts_v2 2-5 and ppu_vbl_nmi 10, and movies made on accurate cores |
| Re-syncing QuickNES-only movies on an accurate core | 7 | | TAS work (the user's tools), outside verification |
| PAL timing | 4 | | A second timing table; not asked |

Since S is about 40% of the surveyed movies, the mappers are where most new certificates would come
from: with MMC1 and MMC3, 47 more library games could be tried.

The glitch-detection homebrew (approved after this write-up) does not unblock games, but it opens a new
objective.

Proposed order:
1. power-on RAM parameter (small);
2. MMC1;
3. the glitch-detection homebrew;
4. MMC3;
5. sub-cycle timing.

Sub-cycle timing could move earlier if the user wants the fidelity results (blargg, Dash Galaxy without
inserted frames) first.
