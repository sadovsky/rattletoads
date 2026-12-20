local pads_path = os.getenv("PADS"); local out_path = os.getenv("OUT"); local nframes = tonumber(os.getenv("FRAMES"))
local lo = tonumber(os.getenv("LO")); local hi = tonumber(os.getenv("HI"))
local fh = io.open(pads_path, "rb"); local pads = fh:read("a"); fh:close()
local out = io.open(out_path, "w")
local frame = 0
local names = {"a","b","select","start","up","down","left","right"}
emu.addEventCallback(function()
  local b = 0
  if frame < #pads then b = string.byte(pads, frame + 1) end
  local inp = {}
  for i = 0, 7 do inp[names[i + 1]] = (b >> i) & 1 == 1 end
  emu.setInput(inp, 0)
end, emu.eventType.inputPolled)
local function execcb(a, v)
  local s = emu.getState()
  local c = s["cpu.cycleCount"]
  if c >= lo and c <= hi then
    out:write(string.format("%d %04X %02X %02X %02X %d %d %d\n", frame, a, s["cpu.a"], s["cpu.x"], s["cpu.y"], c, s["ppu.scanline"], s["ppu.cycle"]))
  end
end
local fromf = tonumber(os.getenv("FROMF") or "0")
local armed = false
if fromf == 0 then emu.addMemoryCallback(execcb, emu.callbackType.exec, 0x0000, 0xFFFF); armed = true end
emu.addEventCallback(function()
  frame = frame + 1
  if not armed and frame >= fromf then emu.addMemoryCallback(execcb, emu.callbackType.exec, 0x0000, 0xFFFF); armed = true end
  if frame >= nframes then out:close(); emu.stop(0) end
end, emu.eventType.endFrame)
