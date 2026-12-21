-- Debug warp for "Butagee" de Iinja Nai? (PS1, SLPS-01169)
-- Cold-boot warps every major scene, menu, shop, minigame, and ending without --debugger.
--   emu.py ROM --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='shop'" --frames 4600 --sheet
--   options (--var NAME=1): GOD (keep turns/stamina full), FAST (max money/stats)
--   scene_states.py regen passes SCENE_FLAG/SCENE_VAL and expects SCENE_OK / SCENE_FAIL lines.
-- When SCENE is omitted/empty, only cheats and SCENE_FLAG checking run (used by --sav-cases).

local mem = PCSX.getMemPtr()
local function peek(a) return mem[a % 0x200000] end
local function poke(a, v) mem[a % 0x200000] = v % 256 end
local function peek16(a)
  local o = a % 0x200000
  return mem[o] + mem[o + 1] * 256
end
local function poke16(a, v)
  local o = a % 0x200000
  mem[o] = v % 256
  mem[o + 1] = math.floor(v / 256) % 256
end
local function peek32(a)
  local o = a % 0x200000
  return mem[o] + mem[o + 1] * 256 + mem[o + 2] * 65536 + mem[o + 3] * 16777216
end
local function poke32(a, v)
  local o = a % 0x200000
  mem[o] = v % 256
  mem[o + 1] = math.floor(v / 256) % 256
  mem[o + 2] = math.floor(v / 65536) % 256
  mem[o + 3] = math.floor(v / 16777216) % 256
end

-- PROJECT 1: Title screen ready flag (0x800bc0ac == 70 / 0x46)
local SAFE_ADDR, SAFE_VAL = 0x800bc0ac, 0x46

local function queue_title_to_barn()
  L.press("start", 8); L.press("-", 90)
  L.press("circle", 8); L.press("-", 400)
  L.press("circle", 8); L.press("-", 200)
  L.press("circle", 8); L.press("-", 200)
  L.press("circle", 8); L.press("-", 200)
  L.press("circle", 8); L.press("-", 400)
end

-- PROJECT 2: Scene table
-- mode: "title" (press from title screen), "barn" (enter barn first, then write RAM + trigger exit),
--       "barn_press" (enter barn, then press buttons cleanly for submenus that own VRAM BGs)
local SCENES = {
  title = { mode = "title", route = {} },
  pig_select = {
    mode = "title",
    route = { { "start", 8 }, { "-", 90 }, { "circle", 8 } },
  },
  memcard_load = {
    mode = "title",
    route = { { "start", 8 }, { "-", 90 }, { "right", 8 }, { "-", 30 }, { "circle", 8 } },
  },
  vs_menu = {
    mode = "title",
    route = {
      { "start", 8 }, { "-", 90 },
      { "right", 8 }, { "-", 30 },
      { "right", 8 }, { "-", 30 },
      { "circle", 8 },
    },
  },
  config = {
    mode = "title",
    route = {
      { "start", 8 }, { "-", 90 },
      { "right", 8 }, { "-", 30 },
      { "right", 8 }, { "-", 30 },
      { "right", 8 }, { "-", 30 },
      { "circle", 8 },
    },
  },
  barn = { mode = "barn", ram = {} },
  barn_calendar = { mode = "barn", ram = { [0x800c2768] = 0x02 }, exit = true },
  barn_system = {
    mode = "barn_press",
    route = { { "-", 250 }, { "left", 8 }, { "-", 40 }, { "circle", 8 } },
  },
  memcard_save = {
    mode = "barn_press",
    route = { { "-", 250 }, { "left", 8 }, { "-", 40 }, { "circle", 8 }, { "-", 250 }, { "circle", 8 } },
  },
  shop = { mode = "barn", ram = { [0x800c2768] = 0x0a }, exit = true },
  race_select = { mode = "barn", ram = { [0x800c2768] = 0x13 }, exit = true },
  vs_password = { mode = "barn", ram = { [0x800c2768] = 0x17 }, exit = true },
  ending = { mode = "barn", ram = { [0x800c2768] = 0x18 }, exit = true },
  -- 9 training minigames (EVENT.BIN: 0x800c4930 = game id 0..8, 0x800bdb9c = intensity 0..2)
  minigame_0 = { mode = "barn", ram = { [0x800c2768] = 0x12, [0x800c4930] = 0, [0x800bdb9c] = 0 }, exit = true },
  minigame_1 = { mode = "barn", ram = { [0x800c2768] = 0x12, [0x800c4930] = 1, [0x800bdb9c] = 0 }, exit = true },
  minigame_2 = { mode = "barn", ram = { [0x800c2768] = 0x12, [0x800c4930] = 2, [0x800bdb9c] = 0 }, exit = true },
  minigame_3 = { mode = "barn", ram = { [0x800c2768] = 0x12, [0x800c4930] = 3, [0x800bdb9c] = 0 }, exit = true },
  minigame_4 = { mode = "barn", ram = { [0x800c2768] = 0x12, [0x800c4930] = 4, [0x800bdb9c] = 0 }, exit = true },
  minigame_5 = { mode = "barn", ram = { [0x800c2768] = 0x12, [0x800c4930] = 5, [0x800bdb9c] = 0 }, exit = true },
  minigame_6 = { mode = "barn", ram = { [0x800c2768] = 0x12, [0x800c4930] = 6, [0x800bdb9c] = 0 }, exit = true },
  minigame_7 = { mode = "barn", ram = { [0x800c2768] = 0x12, [0x800c4930] = 7, [0x800bdb9c] = 0 }, exit = true },
  minigame_8 = { mode = "barn", ram = { [0x800c2768] = 0x12, [0x800c4930] = 8, [0x800bdb9c] = 0 }, exit = true },
}

-- PROJECT 3: trigger Barn loop exit so 0x80029208 / main dispatcher loads the target scene
local function trigger(def)
  if def.exit then
    poke32(0x800be308, 1)
  end
end

-- PROJECT 4: opt-in cheats, applied every frame
local function cheats()
  if GOD then
    poke(0x800c3281, 3)  -- full daily turns
  end
  if FAST then
    poke32(0x800c3468, 99999)
    for off = 0, 8, 2 do
      poke16(0x800c307a + off, 1500)
    end
  end
end

local has_scene = SCENE ~= nil and SCENE ~= ""
if has_scene and not SCENES[SCENE] then error("warp.lua: no scene " .. tostring(SCENE)) end
local def = has_scene and SCENES[SCENE] or nil
local stage = has_scene and 0 or 2  -- no SCENE: only cheats and SCENE_FLAG check (--sav-cases)
local warped = not has_scene
local barn_wait_frame = 0
local last

L.on_frame(function(n)
  cheats()
  -- After a race the headless emulator never delivers libspu's DMA-done event and SpuIsTransferCompleted (0x8008acb8)
  -- spins forever, on the original disc too. Drop its retry branch (0x8008ad28 beqz) as soon as the EXE is in RAM.
  if peek32(0x8008ad28) == 0x1040fffb then poke32(0x8008ad28, 0) end
  -- shots.py: AFTER="8 right;40 -" is pressed once from frame AFTER_AT
  if AFTER and n == AFTER_AT then
    for frames, keys in AFTER:gmatch("(%d+) ([^;]+)") do L.press(keys, tonumber(frames)) end
  end
  if stage == 0 and peek32(SAFE_ADDR) == SAFE_VAL then
    if def.mode == "title" then
      for _, step in ipairs(def.route) do L.press(step[1], step[2]) end
      warped = true
      stage = 2
      L.log("WARP " .. SCENE .. " frame " .. n)
    else
      queue_title_to_barn()
      stage = 1
      barn_wait_frame = n + 1600
    end
  elseif stage == 1 and n >= barn_wait_frame and peek(0x800c2768) == 0 and peek32(0x800bff30) == 4 then
    if def.mode == "barn" then
      for a, v in pairs(def.ram) do poke(a, v) end
      trigger(def)
    elseif def.mode == "barn_press" then
      for _, step in ipairs(def.route) do L.press(step[1], step[2]) end
    end
    warped = true
    stage = 2
    L.log("WARP " .. SCENE .. " frame " .. n)
  end

  if SCENE_FLAG then
    local ok = warped and peek(SCENE_FLAG) == SCENE_VAL
    if ok ~= last then
      L.log((ok and "SCENE_OK " or "SCENE_FAIL ") .. (SCENE or "-") .. " frame " .. n)
      last = ok
    end
  end
end)
