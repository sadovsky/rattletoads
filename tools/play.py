#!/usr/bin/env python3
"""Play a cartridge on the proved core: a window, the keyboard as controller 1, about 60 frames a second.
Unproved I/O glue, outside the proved core and not used by any check.

    python3 tools/play.py ROM [--scale N] [--exe PATH]

Runs `bazel-bin/harness/play/nes_play ROM` and, once a frame, sends it the keys held and draws the
picture it sends back (NES colour numbers, drawn with the same common NTSC display palette as
harness/blargg; colours on real sets vary). Needs pygame (SDL2). Silent: the core models the APU's
registers and timing but does not produce samples.

Keys: arrows = D-pad, X = A, Z = B, Enter = Start, Right Shift or Tab = Select, R = console Reset,
P = pause, Esc or closing the window quits. Pacing is NTSC's 60.0988 frames a second; when the core is
slower than that the game runs slower, it never skips frames.
"""
import argparse, os, subprocess, sys, time

PALETTE = [124, 124, 124, 0, 0, 252, 0, 0, 188, 68, 40, 188, 148, 0, 132, 168, 0, 32, 168, 16, 0, 136, 20, 0, 80, 48, 0, 0, 120, 0, 0, 104, 0, 0, 88, 0, 0, 64, 88, 0, 0, 0, 0, 0, 0, 0, 0, 0, 188, 188, 188, 0, 120, 248, 0, 88, 248, 104, 68, 252, 216, 0, 204, 228, 0, 88, 248, 56, 0, 228, 92, 16, 172, 124, 0, 0, 184, 0, 0, 168, 0, 0, 168, 68, 0, 136, 136, 0, 0, 0, 0, 0, 0, 0, 0, 0, 248, 248, 248, 60, 188, 252, 104, 136, 252, 152, 120, 248, 248, 120, 248, 248, 88, 152, 248, 120, 88, 252, 160, 68, 248, 184, 0, 184, 248, 24, 88, 216, 84, 88, 248, 152, 0, 232, 216, 120, 120, 120, 0, 0, 0, 0, 0, 0, 252, 252, 252, 164, 228, 252, 184, 184, 248, 216, 184, 248, 248, 184, 248, 248, 164, 192, 240, 208, 176, 252, 224, 168, 248, 216, 120, 216, 248, 120, 184, 248, 184, 184, 248, 216, 0, 252, 252, 248, 216, 248, 0, 0, 0, 0, 0, 0]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("--scale", type=int, default=3)
    ap.add_argument("--exe", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bazel-bin", "harness", "play", "nes_play"))
    ap.add_argument("--frames", type=int, default=0, help="stop after this many frames (testing)")
    ap.add_argument("--pads", help="take controller 1 from this file, one byte a frame, instead of the keyboard (testing)")
    ap.add_argument("--shot", help="save the last frame as a PNG (testing, with --frames)")
    ap.add_argument("--pygame", default=os.environ.get("RATTLETOADS_PYGAME", ""), help="directory pygame is installed in, if not on the path")
    a = ap.parse_args()
    if a.pygame:
        sys.path.insert(0, a.pygame)
    os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
    import pygame

    core = subprocess.Popen([a.exe, a.rom], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    pygame.display.init()
    screen = pygame.display.set_mode((256 * a.scale, 240 * a.scale))
    pygame.display.set_caption("Rattletoads (proved core, unproved front end)")
    frame = pygame.Surface((256, 240), depth=8)
    frame.set_palette([tuple(PALETTE[3 * i:3 * i + 3]) for i in range(64)])
    keys = [(pygame.K_x, 1), (pygame.K_z, 2), (pygame.K_RSHIFT, 4), (pygame.K_TAB, 4), (pygame.K_RETURN, 8),
            (pygame.K_UP, 16), (pygame.K_DOWN, 32), (pygame.K_LEFT, 64), (pygame.K_RIGHT, 128)]
    period = 1 / 60.0988
    due = time.perf_counter()
    count, paused, t0 = 0, False, time.perf_counter()
    state = {"reset": False, "sent": 0}
    script = open(a.pads, "rb").read() if a.pads else None

    def ask():
        held = pygame.key.get_pressed()
        pad = 0
        for k, bit in keys:
            if held[k]:
                pad |= bit
        if pad & 0x30 == 0x30: pad &= ~0x30      # a real D-pad can't press Up and Down together
        if pad & 0xC0 == 0xC0: pad &= ~0xC0      # nor Left and Right
        if script is not None:
            pad = script[state["sent"]] if state["sent"] < len(script) else 0
        state["sent"] += 1
        core.stdin.write(bytes([pad, 1 if state["reset"] else 0])); core.stdin.flush()
        state["reset"] = False

    pygame.event.pump()
    ask()
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                core.stdin.close(); core.wait(); return 0
            if e.type == pygame.KEYDOWN and e.key == pygame.K_p:
                paused = not paused
            if e.type == pygame.KEYDOWN and e.key == pygame.K_r:
                state["reset"] = True
        if paused:
            time.sleep(0.05); due = time.perf_counter(); continue
        picture = core.stdout.read(61440)        # the frame asked for last time round
        if len(picture) != 61440:
            print("the core stopped", file=sys.stderr); return 1
        ask()                                    # the core computes the next frame while this one is drawn
        frame.get_buffer().write(picture)
        if a.shot and count + 1 == a.frames: pygame.image.save(frame, a.shot)
        screen.blit(pygame.transform.scale(frame, screen.get_size()), (0, 0))
        pygame.display.flip()
        count += 1
        if a.frames and count >= a.frames:
            dt = time.perf_counter() - t0
            print("frames %d in %.2f s: %.1f a second" % (count, dt, count / dt))
            core.stdin.close(); core.wait(); return 0
        due += period
        now = time.perf_counter()
        if due > now:
            time.sleep(due - now)
        else:
            due = now                            # behind: don't try to catch up
    return 0

if __name__ == "__main__":
    sys.exit(main())
