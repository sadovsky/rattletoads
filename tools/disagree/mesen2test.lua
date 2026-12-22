-- blargg $6000 reader and AccuracyCoin runner for Mesen2 --testRunner. Unproved tooling.
-- Mesen2 setup: MESEN2_DIR/home/.config/Mesen2/settings.json needs "Nes": {"Port1": {"Type": "NesController"}} for MODE=coin
-- (a fresh config has no controller in port 1, and AccuracyCoin then never sees Start).
-- MODE=blargg: same rule as libtest.py (signature, $80 seen, final status twice 30 frames apart, Reset on $81).
-- MODE=coin: Start held frames 60-61, then $0000-$07FF written to OUT after FRAMES frames.
local mode, out, n = os.getenv("MODE"), os.getenv("OUT"), tonumber(os.getenv("FRAMES"))
local f, seen80, done, resets, lastreset = 0, false, 0, 0, -1000
-- $6000-$60FF through the CPU map; where that gives open bus (MMC3 with its RAM protected from the debugger),
-- through the cartridge RAM itself (save RAM, then work RAM), offset 0 = $6000.
local function cpu(a) return emu.read(a, emu.memType.nesMemory) end
local function sig_at(r) return r(0x6001) == 0xDE and r(0x6002) == 0xB0 and r(0x6003) == 0x61 end
local readers = {cpu,
  function(a) if a < 0x6000 then return cpu(a) end return emu.read(a - 0x6000, emu.memType.nesSaveRam) end,
  function(a) if a < 0x6000 then return cpu(a) end return emu.read(a - 0x6000, emu.memType.nesWorkRam) end}
local rd = cpu
local function sig()
  for _, r in ipairs(readers) do if sig_at(r) then rd = r; return true end end
  return false
end
local function finish(line)
  local h = io.open(out, "w"); h:write(line); h:close(); emu.stop(0)
end
-- Run with --testRunner --timeout=SECONDS: the runner otherwise ends after 100 s of wall time.
if mode == "coin" then
  emu.addEventCallback(function()
    if f == 60 or f == 61 then emu.setInput({start = true}, 0) end
  end, emu.eventType.inputPolled)
end
emu.addEventCallback(function()
  f = f + 1
  if mode == "nt" then
    -- every 30 frames: the frame number and nametable 0 ($2000-$23BF through the PPU map), for mesen2nt.py
    if f % 30 == 0 then
      local t = {string.format("%08d", f)}
      for a = 0x2000, 0x23BF do t[#t + 1] = string.char(emu.read(a, emu.memType.nesPpuMemory)) end
      local h = io.open(out, "ab"); h:write(table.concat(t)); h:close()
    end
    if f >= n then emu.stop(0) end
    return
  end
  if mode == "coin" then
    if f >= n then
      local t = {}
      for a = 0, 2047 do t[#t + 1] = string.char(rd(a)) end
      local h = io.open(out, "wb"); h:write(table.concat(t)); h:close(); emu.stop(0)
    end
    return
  end
  if sig() and rd(0x6000) == 0x80 then seen80 = true end
  if f % 30 == 0 and sig() then
    local s = rd(0x6000)
    if s == 0x81 and f - lastreset >= 60 and resets < 5 then emu.reset(); resets = resets + 1; lastreset = f
    elseif s < 0x80 and seen80 then
      done = done + 1
      if done == 2 then
        local t = {}
        for a = 0x6004, 0x60FF do local b = rd(a); if b == 0 then break end; t[#t + 1] = string.char(b) end
        local txt = table.concat(t):gsub("%s+$", "")
        local last = txt:match("([^\n]*)$") or ""
        finish(string.format("status %02X frames %d%s | %s\n", s, f, resets > 0 and (" (after " .. resets .. " Reset" .. (resets > 1 and "s" or "") .. ")") or "", last))
      end
    end
  end
  if f >= n then finish(string.format("no result (status %02X, running status $80 %s)\n", rd(0x6000), seen80 and "seen" or "never seen")) end
end, emu.eventType.endFrame)
