-- String viewer for "Butagee" de Iinja Nai? (SLPS-01169)
-- Hooks the primary Shift-JIS text draw routine 0x80029f2c(str, x, y, cols, slot) under --debugger.
-- Usage:
--   emu.py ROM --out work/qa/strview --debugger --script tools/debug/stringview.lua \
--     --var "STR_LIST={{'id1','\x82\xa0\x82\xa2'},{'id2','\x82\xa4\x82\xa6'}}" --frames 5000
-- Or with a TSV file (id<TAB>hex_bytes):
--   --var "STR_FILE='work/qa/strings_sample.tsv'" --var "STR_HOLD=20"
--
-- When STR_LIST or STR_FILE is given, each draw_text call swaps $a0 to a free scratch RAM buffer
-- (0x801f0000, below stack 0x801ffff0) holding the current string's raw bytes, logs "TEXT <id>",
-- and steps through every string in order. With no list, logs every real string drawn at runtime.

local mem = PCSX.getMemPtr()
local SCRATCH = 0x801f0000
local SCRATCH_OFF = SCRATCH % 0x200000

local function read_cstr(addr)
  local o = addr % 0x200000
  local out = {}
  for i = 0, 255 do
    local b = mem[o + i]
    if b == 0 then break end
    out[#out + 1] = string.format("%02X", b)
  end
  return table.concat(out)
end

local function write_cstr(bytes)
  for i = 1, #bytes do
    mem[SCRATCH_OFF + i - 1] = bytes:byte(i)
  end
  mem[SCRATCH_OFF + #bytes] = 0
end

local function unhex(h)
  return (h:gsub("%x%x", function(cc) return string.char(tonumber(cc, 16)) end))
end

local items = {}
if STR_LIST then
  for _, row in ipairs(STR_LIST) do
    items[#items + 1] = { row[1], row[2] }
  end
elseif STR_FILE then
  local f = Support.File.open(STR_FILE, "READ")
  local txt = tostring(f:read(f:size()))
  f:close()
  for line in txt:gmatch("[^\r\n]+") do
    local id, hx = line:match("^([^\t]+)\t(%x+)$")
    if id and hx then
      items[#items + 1] = { id, unhex(hx) }
    end
  end
end

local hold = STR_HOLD or 25
local idx = 1
local count = 0
local seen = {}

L.on_exec(0x80029f2c, function()
  local r = PCSX.getRegisters()
  if #items == 0 then
    local a0 = r.GPR.n.a0
    local h = read_cstr(a0)
    if #h > 0 and not seen[a0] then
      seen[a0] = true
      L.log(string.format("TEXT %08X %s", a0 % 2^32, h))
    end
    return
  end
  if idx > #items then return end
  local cur = items[idx]
  write_cstr(cur[2])
  r.GPR.n.a0 = SCRATCH
  if count == 0 then
    L.log("TEXT " .. cur[1])
  end
  count = count + 1
  if count >= hold then
    count = 0
    idx = idx + 1
  end
end)
