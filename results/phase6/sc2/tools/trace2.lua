-- Logs NMI/IRQ entries and accesses to PPU/APU registers, feeding a one-byte-per-frame pad file.
local pads_path = os.getenv("PADS"); local out_path = os.getenv("OUT"); local nframes = tonumber(os.getenv("FRAMES"))
local fh = io.open(pads_path, "rb"); local pads = fh:read("a"); fh:close()
local out = io.open(out_path, "w")
local frame = 0
local names = {"a","b","select","start","up","down","left","right"}
local function st() return emu.getState() end
local from = tonumber(os.getenv("FROM") or "0")
local function pos(tag, addr, value)
  if frame < from then return end
  local s = st()
  out:write(string.format("%s %d %d %d %d %04X %02X %04X\n", tag, frame, s["cpu.cycleCount"], s["ppu.scanline"], s["ppu.cycle"], addr, value, s["cpu.pc"]))
end
emu.addEventCallback(function()
  local b = 0
  if frame < #pads then b = string.byte(pads, frame + 1) end
  local inp = {}
  for i = 0, 7 do inp[names[i + 1]] = (b >> i) & 1 == 1 end
  emu.setInput(inp, 0)
end, emu.eventType.inputPolled)
emu.addEventCallback(function() pos("N", 0, 0) end, emu.eventType.nmi)
emu.addEventCallback(function() pos("I", 0, 0) end, emu.eventType.irq)
emu.addMemoryCallback(function(a, v) pos("R", a, v) end, emu.callbackType.read, 0x2002, 0x2002)
emu.addMemoryCallback(function(a, v) pos("W", a, v) end, emu.callbackType.write, 0x2000, 0x2001)
emu.addMemoryCallback(function(a, v) pos("W", a, v) end, emu.callbackType.write, 0x4014, 0x4017)
emu.addMemoryCallback(function(a, v) pos("R", a, v) end, emu.callbackType.read, 0x4015, 0x4015)
emu.addEventCallback(function()
  local s = st()
  if frame >= from then out:write(string.format("F %d %d %d %d\n", frame, s["cpu.cycleCount"], s["ppu.scanline"], s["ppu.cycle"])) end
  frame = frame + 1
  if frame >= nframes then out:close(); emu.stop(0) end
end, emu.eventType.endFrame)
