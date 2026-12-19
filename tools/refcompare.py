#!/usr/bin/env python3
"""Compare the proved emulator with a reference libretro NES core, frame by frame. Unproved tooling.

    python3 -I tools/refcompare.py CORE.so ROM FRAMES OURS.bin [--report OUT.txt] [--png PREFIX]

OURS.bin comes from `bazel-bin/harness/frames/nes_frames ROM FRAMES OURS.bin`: per frame, 61,440
NES colour indices and 2,048 bytes of RAM, taken at the start of vblank. The core is run from power-on
with no input for FRAMES video frames (`retro_run` calls); after each, its picture and its system RAM
(libretro memory id 2) are recorded.

Colours: the core gives RGB, not NES colour numbers. For each frame the most common RGB for each of
our colour indices is taken as that index's colour; a pixel mismatches when the core's RGB there is not
the colour of our index. Two indices mapping to one RGB are reported (the mapping should be one to
one). RAM is compared byte for byte. Frames are compared at offsets -2..2 (the two emulators may count
the first frame differently); the offset with the fewest mismatches over the last 10 frames is used.

The core is loaded read-only from where it is installed; nothing is written next to it. Core options
the caller does not set are answered "not set" with the value pointer cleared.
"""
import argparse
import ctypes
import struct
import sys
import zlib
from collections import Counter

ENV_GET_CAN_DUPE, ENV_GET_SYSTEM_DIRECTORY, ENV_SET_PIXEL_FORMAT = 3, 9, 10
ENV_GET_VARIABLE, ENV_GET_VARIABLE_UPDATE, ENV_GET_SAVE_DIRECTORY = 15, 17, 31
MEMORY_SYSTEM_RAM = 2
FRAME, RAM = 61440, 2048


class GameInfo(ctypes.Structure):
    _fields_ = [("path", ctypes.c_char_p), ("data", ctypes.c_void_p),
                ("size", ctypes.c_size_t), ("meta", ctypes.c_char_p)]


class Variable(ctypes.Structure):
    _fields_ = [("key", ctypes.c_char_p), ("value", ctypes.c_char_p)]


ENV_CB = ctypes.CFUNCTYPE(ctypes.c_bool, ctypes.c_uint, ctypes.c_void_p)
VIDEO_CB = ctypes.CFUNCTYPE(None, ctypes.c_void_p, ctypes.c_uint, ctypes.c_uint, ctypes.c_size_t)
AUDIO_CB = ctypes.CFUNCTYPE(None, ctypes.c_int16, ctypes.c_int16)
AUDIO_BATCH_CB = ctypes.CFUNCTYPE(ctypes.c_size_t, ctypes.c_void_p, ctypes.c_size_t)
POLL_CB = ctypes.CFUNCTYPE(None)
STATE_CB = ctypes.CFUNCTYPE(ctypes.c_int16, ctypes.c_uint, ctypes.c_uint, ctypes.c_uint, ctypes.c_uint)


class Core:
    def __init__(self, core_path, rom_path, options=None):
        self.lib = lib = ctypes.CDLL(core_path)
        self.options = {k.encode(): ctypes.c_char_p(v.encode()) for k, v in (options or {}).items()}
        self.pixel_format = 0
        self.last = None
        self._dir = ctypes.c_char_p(b"/nonexistent")

        self._log = ctypes.CFUNCTYPE(None, ctypes.c_int, ctypes.c_char_p)(lambda level, fmt: None)
        self._keep = []

        def env(cmd, data):
            cmd &= 0xFFFF                           # drop the experimental flag
            if cmd == 27:                           # GET_LOG_INTERFACE: swallow the core's messages
                ctypes.cast(data, ctypes.POINTER(ctypes.c_void_p))[0] = ctypes.cast(self._log, ctypes.c_void_p)
                return True
            if cmd == ENV_SET_PIXEL_FORMAT:
                self.pixel_format = ctypes.cast(data, ctypes.POINTER(ctypes.c_int))[0]
                return True
            if cmd == ENV_GET_CAN_DUPE:
                ctypes.cast(data, ctypes.POINTER(ctypes.c_bool))[0] = True
                return True
            if cmd in (ENV_GET_SYSTEM_DIRECTORY, ENV_GET_SAVE_DIRECTORY):
                ctypes.cast(data, ctypes.POINTER(ctypes.c_char_p))[0] = self._dir
                return True
            if cmd == ENV_GET_VARIABLE_UPDATE:
                ctypes.cast(data, ctypes.POINTER(ctypes.c_bool))[0] = False
                return True
            if cmd == ENV_GET_VARIABLE:
                var = ctypes.cast(data, ctypes.POINTER(Variable))
                value = self.options.get(var[0].key)
                if value is None:
                    var[0].value = None             # clear it: never leave a stale string behind
                    return False
                self._keep.append(value)
                var[0].value = value.value
                return True
            return False

        def video(data, width, height, pitch):
            if data:
                self.last = (ctypes.string_at(data, pitch * height), width, height, pitch)

        self._cbs = (ENV_CB(env), VIDEO_CB(video), AUDIO_CB(lambda *a: None),
                     AUDIO_BATCH_CB(lambda d, n: n), POLL_CB(lambda: None), STATE_CB(lambda *a: 0))
        lib.retro_set_environment(self._cbs[0])
        lib.retro_init()                    # before the other callbacks: Mesen needs its console first
        lib.retro_set_video_refresh(self._cbs[1])
        lib.retro_set_audio_sample(self._cbs[2])
        lib.retro_set_audio_sample_batch(self._cbs[3])
        lib.retro_set_input_poll(self._cbs[4])
        lib.retro_set_input_state(self._cbs[5])
        self._rom = open(rom_path, "rb").read()
        info = GameInfo(rom_path.encode(), ctypes.cast(ctypes.c_char_p(self._rom), ctypes.c_void_p),
                        len(self._rom), None)
        lib.retro_load_game.argtypes = [ctypes.POINTER(GameInfo)]
        lib.retro_load_game.restype = ctypes.c_bool
        if not lib.retro_load_game(ctypes.byref(info)):
            raise RuntimeError("the core would not load %s" % rom_path)
        lib.retro_get_memory_data.restype = ctypes.c_void_p
        lib.retro_get_memory_size.restype = ctypes.c_size_t
        size = lib.retro_get_memory_size(MEMORY_SYSTEM_RAM)
        address = lib.retro_get_memory_data(MEMORY_SYSTEM_RAM)
        self.ram = (ctypes.c_uint8 * size).from_address(address) if address and size else None

    def frame(self):
        """The last picture as a list of 256x240 RGB tuples (cropped or padded to 256x240)."""
        data, width, height, pitch = self.last
        out = []
        for y in range(240):
            for x in range(256):
                if y >= height or x >= width:
                    out.append(None)
                    continue
                if self.pixel_format == 1:          # XRGB8888
                    v = struct.unpack_from("<I", data, y * pitch + 4 * x)[0]
                    out.append(((v >> 16) & 255, (v >> 8) & 255, v & 255))
                else:                               # RGB565 or 0RGB1555: keep the raw 16-bit value
                    out.append(struct.unpack_from("<H", data, y * pitch + 2 * x)[0])
        return out


def compare(ours, theirs):
    """(pixel mismatches, indices sharing an RGB, mapping) for one frame."""
    pairs = Counter(zip(ours, theirs))
    colour = {}
    for (i, rgb), n in pairs.most_common():
        colour.setdefault(i, rgb)
    bad = sum(n for (i, rgb), n in pairs.items() if colour[i] != rgb)
    shared = [rgb for rgb, n in Counter(colour.values()).items() if n > 1]
    return bad, shared, colour


def png(path, pixels):
    raw = b"".join(b"\x00" + bytes(c for p in pixels[y * 256:(y + 1) * 256] for c in (p if isinstance(p, tuple) else (255, 0, 255)))
                   for y in range(240))

    def chunk(t, b):
        return struct.pack(">I", len(b)) + t + b + struct.pack(">I", zlib.crc32(t + b))
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 256, 240, 8, 2, 0, 0, 0))
                           + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("core")
    ap.add_argument("rom")
    ap.add_argument("frames", type=int)
    ap.add_argument("ours")
    ap.add_argument("--option", action="append", default=[], help="KEY=VALUE core option")
    ap.add_argument("--png", help="write PREFIX-ours.png / PREFIX-ref.png for the last frame")
    ap.add_argument("--tail", type=int, default=10, help="frames at the end whose pictures are compared")
    ap.add_argument("--ignore", default="", help="comma-separated RAM addresses (hex) left out of the RAM match")
    a = ap.parse_args()
    ignored = {int(x, 16) for x in a.ignore.split(",") if x}
    data = open(a.ours, "rb").read()
    step = FRAME + RAM
    n = len(data) // step
    def masked(ram):
        return bytes(0 if i in ignored else b for i, b in enumerate(ram)) if ignored else ram
    ours_ram = [masked(data[k * step + FRAME:(k + 1) * step]) for k in range(n)]
    core = Core(a.core, a.rom, dict(o.split("=", 1) for o in a.option))
    ref_ram, ref_pic = [], {}
    for k in range(a.frames):
        core.lib.retro_run()
        ref_ram.append(masked(bytes(core.ram[:RAM])) if core.ram else None)
        if n - a.tail - 2 <= k <= n + 2:        # around our last frames (our run may stop early)
            ref_pic[k] = core.frame()
    # Pictures: our last `tail` frames against the core's at offsets -2..2.
    best = None
    for d in range(-2, 3):
        ks = [k for k in range(max(0, n - a.tail), n) if k + d in ref_pic]
        if not ks:
            continue
        results = [compare(list(data[k * step:k * step + FRAME]), ref_pic[k + d]) for k in ks]
        score = sum(r[0] for r in results)
        if best is None or score < best[0]:
            best = (score, d, ks, results)
    if best is None:
        print("frames %d: no frames to compare" % n)
        return 1
    score, d, ks, results = best
    bad, shared, colour = results[-1]
    print("frames %d; pictures of the last %d frames at offset %+d: %d of them differ, %d pixels in all; "
          "last frame %d pixels differ, %d colours%s" % (
              n, len(ks), d, sum(1 for r in results if r[0]), score, bad, len(colour),
              (", %d colour(s) shared by two indices" % len(shared)) if shared else ""))
    # RAM: a frame of ours matches when the core had the same RAM within 3 frames of it.
    if ref_ram[0] is None:
        print("RAM: the core exposes no system RAM")
    else:
        unmatched = [k for k in range(n) if not any(0 <= k + e < len(ref_ram) and ours_ram[k] == ref_ram[k + e]
                                                     for e in range(-3, 4))]
        last = n - 1
        persistent = [i for i in range(RAM) if all(not (0 <= last + e < len(ref_ram)) or ours_ram[last][i] != ref_ram[last + e][i]
                                                   for e in range(-3, 4))]
        print(("RAM (ignoring %s): " % ",".join("$%03X" % i for i in sorted(ignored)) if ignored else "RAM: ") + "%d of %d frames match the core's RAM within 3 frames; first unmatched: %s; bytes differing "
              "in the last frame at every offset: %s" % (
                  n - len(unmatched), n, unmatched[0] if unmatched else "none",
                  " ".join("$%03X=%02X/%02X" % (i, ours_ram[last][i], ref_ram[min(last + d, len(ref_ram) - 1)][i])
                           for i in persistent[:12]) or "none"))
    if a.png:
        png(a.png + "-ref.png", ref_pic[ks[-1] + d])
        png(a.png + "-ours.png", [colour.get(i, (255, 0, 255)) for i in data[ks[-1] * step:ks[-1] * step + FRAME]])


if __name__ == "__main__":
    sys.exit(main())
