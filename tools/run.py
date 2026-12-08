"""Run a ROM headless in Mesen 2.1.1 (--testrunner) with scripted input, pokes, dumps and savestates.

python tools/run.py ROM OUTDIR --frames N
   --input "0-10:start;200-260:b,right"     pad 1 buttons per frame range (a b select start up down left right)
   --shots 100,200                          PNG screenshots f<frame>.png
   --ram 0x40,0x42                          log CPU bytes every frame to ram.tsv
   --dump 300,400                           d<frame>.bin: 2KB CPU RAM + 4KB nametables ($2000-$2FFF) + 32B palette + 256B OAM
   --poke "frame:addr=val;..."              hex addr/val, CPU writes at end of that frame (diagnostic setup only)
   --hold "addr=val;..."                    hex, write every frame, optional @from-to frames (diagnostic cheats; label results)
   --save FRAME:path.mss                    savestate at that frame
   --load path.mss                          load savestate at start; frame counter restarts at 0
   --trace 8A45,8AAA                        log PC hits (frame, A X Y, $40 $42 $4E) to trace.tsv
"""
import argparse, subprocess, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
MESEN = ROOT / ".tools" / "mesen211" / "Mesen.exe"

LUA = r'''
local OUT = [[%(out)s]]
local FRAMES = %(frames)d
local INPUTS = {%(inputs)s}
local SHOTS = {%(shots)s}
local DUMPS = {%(dumps)s}
local RAM = {%(ram)s}
local POKES = {%(pokes)s}
local HOLDS = {%(holds)s}
local SAVEF, SAVEP = %(savef)d, [[%(savep)s]]
local LOADP = [[%(loadp)s]]
local TRACE = {%(trace)s}
local WATCH = {%(watch)s}
local wcount = {}
local f = 0
local loaded = (LOADP == "")
local M = emu.memType.nesMemory
local ramlog = io.open(OUT .. "/ram.tsv", "w")
local tlog = io.open(OUT .. "/trace.tsv", "w")
local function rd(a) return emu.read(a, M) end
for _, a in ipairs(TRACE) do
  emu.addMemoryCallback(function()
    local s = emu.getState()
    tlog:write(string.format("%%d\t%%04X\t%%02X\t%%02X\t%%02X\t%%02X\t%%02X\t%%02X\n", f, a, s["cpu.a"], s["cpu.x"], s["cpu.y"], rd(0x40), rd(0x42), rd(0x4E)))
  end, emu.callbackType.exec, a, a)
end
for _, a in ipairs(WATCH) do
  wcount[a] = {0, 0}
  wcount[a][3] = {}
  emu.addMemoryCallback(function() wcount[a][1] = wcount[a][1] + 1; wcount[a][3][string.format("r%%04X", emu.getState()["cpu.pc"])] = true end, emu.callbackType.read, a, a)
  emu.addMemoryCallback(function() wcount[a][2] = wcount[a][2] + 1; wcount[a][3][string.format("w%%04X", emu.getState()["cpu.pc"])] = true end, emu.callbackType.write, a, a)
end
emu.addMemoryCallback(function()
  if not loaded then
    local h = io.open(LOADP, "rb"); local d = h:read("*a"); h:close()
    emu.loadSavestate(d); loaded = true; f = 0
  elseif SAVEF > 0 and f == SAVEF then
    local h = io.open(SAVEP, "wb"); h:write(emu.createSavestate()); h:close()
    SAVEF = -1
  end
end, emu.callbackType.exec, 0x82B7, 0x82B7)
emu.addEventCallback(function()
  local pad = {}
  for _, r in ipairs(INPUTS) do
    if f >= r[1] and f <= r[2] then for _, b in ipairs(r[3]) do pad[b] = true end end
  end
  emu.setInput(pad, 0)
end, emu.eventType.inputPolled)
emu.addEventCallback(function()
  if not loaded then return end
  f = f + 1
  for _, pk in ipairs(POKES) do if pk[1] == f then emu.write(pk[2], pk[3], M) end end
  for _, pk in ipairs(HOLDS) do if f >= pk[3] and f <= pk[4] then emu.write(pk[1], pk[2], M) end end
  if #RAM > 0 then
    local row = {tostring(f)}
    for _, a in ipairs(RAM) do row[#row+1] = string.format("%%02X", rd(a)) end
    ramlog:write(table.concat(row, "\t") .. "\n")
  end
  if SHOTS[f] then
    local h = io.open(OUT .. "/f" .. f .. ".png", "wb"); h:write(emu.takeScreenshot()); h:close()
  end
  if DUMPS[f] then
    local t = {}
    for a = 0, 0x7FF do t[#t+1] = string.char(rd(a)) end
    for a = 0x2000, 0x2FFF do t[#t+1] = string.char(emu.read(a, emu.memType.nesPpuMemory)) end
    for a = 0, 31 do t[#t+1] = string.char(emu.read(a, emu.memType.nesPaletteRam)) end
    for a = 0, 255 do t[#t+1] = string.char(emu.read(a, emu.memType.nesSpriteRam)) end
    local h = io.open(OUT .. "/d" .. f .. ".bin", "wb"); h:write(table.concat(t)); h:close()
  end
  if f >= FRAMES then
    ramlog:close(); tlog:close()
    local wl = io.open(OUT .. "/watch.tsv", "w")
    for _, a in ipairs(WATCH) do local pcs = {}; for k, _ in pairs(wcount[a][3]) do pcs[#pcs+1] = k end
      wl:write(string.format("%%04X %%d %%d ", a, wcount[a][1], wcount[a][2]) .. table.concat(pcs, " ") .. string.char(10)) end
    wl:close()
    local h = io.open(OUT .. "/done.txt", "w"); h:write(tostring(f)); h:close()
    emu.stop(0)
  end
end, emu.eventType.endFrame)
'''


def parse_ranges(s):
    out = []
    for seg in filter(None, s.split(";")):
        rng, btns = seg.split(":")
        a, b = rng.split("-")
        out.append("{%d,%d,{%s}}" % (int(a), int(b), ",".join('"%s"' % x for x in btns.split(","))))
    return ",".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom"); ap.add_argument("out")
    ap.add_argument("--frames", type=int, default=300)
    ap.add_argument("--input", default="")
    ap.add_argument("--shots", default="")
    ap.add_argument("--dump", default="")
    ap.add_argument("--ram", default="")
    ap.add_argument("--poke", default="")
    ap.add_argument("--hold", default="")
    ap.add_argument("--save", default="")
    ap.add_argument("--load", default="")
    ap.add_argument("--trace", default="")
    ap.add_argument("--watch", default="", help="hex addresses; count reads/writes to watch.tsv")
    ap.add_argument("--timeout", type=int, default=180)
    a = ap.parse_args()
    out = pathlib.Path(a.out).resolve()
    if out.exists():
        for p in out.iterdir():
            if p.is_file(): p.unlink()
    out.mkdir(parents=True, exist_ok=True)
    pokes = []
    for seg in filter(None, a.poke.split(';')):
        fr, rest = seg.split(':'); ad, v = rest.split('=')
        pokes.append('{%d,%d,%d}' % (int(fr), int(ad, 16), int(v, 16)))
    holds = []
    for seg in filter(None, a.hold.split(';')):
        lo, hi = 0, 10 ** 9
        if '@' in seg:
            seg, rng = seg.split('@'); lo, hi = map(int, rng.split('-'))
        ad, v = seg.split('=')
        holds.append('{%d,%d,%d,%d}' % (int(ad, 16), int(v, 16), lo, hi))
    savef, savep = 0, ""
    if a.save:
        fr, p = a.save.split(':', 1); savef, savep = int(fr), str(pathlib.Path(p).resolve()).replace("\\", "/")
    lua = LUA % dict(
        out=str(out).replace("\\", "/"), frames=a.frames, inputs=parse_ranges(a.input),
        shots=",".join("[%d]=true" % int(n) for n in filter(None, a.shots.split(","))),
        dumps=",".join("[%d]=true" % int(n) for n in filter(None, a.dump.split(","))),
        ram=",".join(str(int(x, 0)) for x in filter(None, a.ram.split(","))),
        pokes=",".join(pokes), holds=",".join(holds), savef=savef, savep=savep,
        loadp=str(pathlib.Path(a.load).resolve()).replace("\\", "/") if a.load else "",
        trace=",".join(str(int(x, 16)) for x in filter(None, a.trace.split(","))),
        watch=",".join(str(int(x, 16)) for x in filter(None, a.watch.split(","))))
    script = out / "run.lua"
    script.write_text(lua)
    r = subprocess.run([str(MESEN), "--testrunner", str(pathlib.Path(a.rom).resolve()), str(script)],
                       timeout=a.timeout, capture_output=True, text=True)
    ok = (out / "done.txt").exists()
    print("exit", r.returncode, "done" if ok else "NOT DONE", r.stdout[-800:], r.stderr[-800:])
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
