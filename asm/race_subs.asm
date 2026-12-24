; Subtitles for the race commentary and the pig select screen (docs/re/race-voice.md). tools/race_subs.py appends each
; one's data to this code and stores the blocks in the dummy file at RACE_OFF and SELECT_OFF; race_load and select_load
; (subs.asm) read them to SUBS before the scene.
; The race has no font in VRAM and no room for one: a line is composed in RAM when it starts and sent each frame as
; four small images to gaps between the textures. The start-gate intro draws none: its voice reads out the title on the screen.
RS_GLYPHS equ SUBS + 0x600      ; 96 cells, 16x18 4bpp, outline included: 144 bytes each
RS_DATA   equ RS_GLYPHS + 96 * 144
RS_CUES   equ RS_DATA + 0x100   ; u32: offset of the cues, like the radio's: u16 voice, from, to, text offset; FFFF ends
RS_BUF    equ SUBS + RACE_SIZE  ; four tiles of 160x18 4bpp: line 1 left, right, line 2 left, right
RS_ROW    equ 80
RS_TILE   equ RS_ROW * 18
RS_LIST   equ 5 * 12 + 4        ; a set's packets, after its images
RS_Y      equ 90                ; under the stamina bar
VS_MODE   equ 0x800BFF18        ; 0 = the single player's race
DRAW_OTAG equ 0x80077784
LOAD_IMAGE equ 0x8007743C

.create RACE_OUT, SUBS
.area 0x600, 0x00

race_play:                      ; in place of PLAY (voice, 0): find the voice's first cue
    lui     t1, hi(RS_DATA)
    addiu   t1, t1, lo(RS_DATA)
    lui     t0, hi(RS_CUES)
    lw      t0, lo(RS_CUES)(t0)
    ori     t3, zero, 0xFFFF
    addu    t0, t0, t1
@@next:
    lhu     t2, 0(t0)
    lui     t4, hi(rs_first)
    beq     t2, a0, @@found
    nop
    bne     t2, t3, @@next
    addiu   t0, t0, 8
    move    t0, zero
@@found:
    sw      t0, lo(rs_first)(t4)
    lui     t4, hi(rs_shown)
    j       PLAY
    sw      zero, lo(rs_shown)(t4)

race_draw:                      ; in place of the last layer's DrawOTag (table): draw the line being spoken over it
    lui     a1, hi(VS_MODE)
    lw      a1, lo(VS_MODE)(a1)
    lui     t0, hi(rs_single)
    beqz    a1, rs_over
    addiu   a1, t0, lo(rs_single)
    lui     a1, hi(rs_vs)
    b       rs_over
    addiu   a1, a1, lo(rs_vs)

select_draw:                    ; the same for the only DrawOTag of the pig select screen
    lui     a1, hi(rs_select)
    addiu   a1, a1, lo(rs_select)

rs_over:                        ; a0 the game's table, a1 the set to draw with
    addiu   sp, sp, -0x20
    sw      ra, 0x18(sp)
    sw      a1, 0x14(sp)
    jal     DRAW_OTAG
    sw      s0, 0x10(sp)
    lui     t0, hi(CLIP_STATE)
    lh      t0, lo(CLIP_STATE)(t0)
    li      t1, 3
    bne     t0, t1, @@ret
    lui     s0, hi(rs_first)
    lw      s0, lo(rs_first)(s0)
    lui     t0, hi(CLIP_LEFT)
    beqz    s0, @@ret
    lw      t0, lo(CLIP_LEFT)(t0)
    lhu     t1, 0(s0)
@@cue:
    lhu     t2, 0(s0)
    lhu     t3, 2(s0)
    lhu     t4, 4(s0)
    bne     t2, t1, @@ret       ; past the voice's last cue
    slt     t5, t3, t0          ; left > from: not yet
    bnez    t5, @@more
    slt     t5, t4, t0          ; left > to: still on
    bnez    t5, @@show
    nop
@@more:
    b       @@cue
    addiu   s0, s0, 8
@@show:
    lui     t0, hi(rs_shown)
    lw      t1, lo(rs_shown)(t0)
    lhu     a0, 6(s0)
    beq     t1, s0, @@send
    nop
    jal     rs_render
    sw      s0, lo(rs_shown)(t0)
@@send:                         ; every frame: the wide pig poses share the tiles, the game sends those again each frame
    lw      s0, 0x14(sp)
    nop
@@image:
    lw      a1, 8(s0)
    jal     LOAD_IMAGE
    move    a0, s0
    addiu   s0, s0, 12
    lw      t0, 0(s0)
    nop
    bnez    t0, @@image
    nop
    lw      a0, 0x14(sp)
    jal     DRAW_OTAG
    addiu   a0, a0, RS_LIST
@@ret:
    lw      ra, 0x18(sp)
    lw      s0, 0x10(sp)
    jr      ra
    addiu   sp, sp, 0x20

; rs_render(a0 text offset). Text: per line, x byte, characters; 0A next line, 00 end. Characters 80-FF stand for
; a string of the dictionary at the start of the data (u16 offset each); those hold plain characters only.
rs_render:
    lui     a2, hi(RS_BUF)
    addiu   a2, a2, lo(RS_BUF)  ; the line's first tile
    move    t0, a2
    li      t1, RS_TILE * 4
@@clear:
    sw      zero, 0(t0)
    addiu   t1, t1, -4
    bnez    t1, @@clear
    addiu   t0, t0, 4
    lui     t9, hi(RS_DATA)
    addiu   t9, t9, lo(RS_DATA)
    addu    a0, a0, t9
    move    a1, zero            ; where to go on after a dictionary string
@@line:
    lbu     a3, 0(a0)           ; x
    addiu   a0, a0, 1
@@char:
    lbu     t0, 0(a0)
    addiu   a0, a0, 1
    beqz    t0, @@end
    addiu   t1, t0, -0x0A
    beqz    t1, @@newline
    andi    t1, t0, 0x80
    beqz    t1, @@glyph
    addiu   t1, t0, -0x20       ; cell
    move    a1, a0
    andi    t0, t0, 0x7F
    sll     t0, t0, 1
    addu    t0, t0, t9
    lhu     a0, 0(t0)
    b       @@char
    addu    a0, a0, t9
@@newline:
    b       @@line
    addiu   a2, a2, RS_TILE * 2
@@end:
    beqz    a1, @@done
    move    a0, a1
    b       @@char
    move    a1, zero
@@done:
    jr      ra
    nop

@@glyph:
    sll     t2, t1, 4
    sll     t3, t1, 7
    addu    t3, t3, t2
    lui     t2, hi(RS_GLYPHS)
    addiu   t2, t2, lo(RS_GLYPHS)
    addu    t3, t3, t2          ; cell's pixels
    andi    t4, a3, 7
    sll     t4, t4, 2           ; shift inside a word of 8 pixels
    li      v0, 31
    subu    v0, v0, t4
    srl     t5, a3, 3           ; first of the three words a cell can touch
    lui     t2, hi(widths - 0x20)
    addu    t2, t2, t0
    lbu     t2, lo(widths - 0x20)(t2)
    sll     t6, t5, 2
    addu    a3, a3, t2
    addu    t6, t6, a2
    addiu   t7, t6, 4
    addiu   t8, t6, 8
    slti    t0, t5, 20          ; words 20-39 are the right tile
    bnez    t0, @@left0
    slti    t0, t5, 19
    addiu   t6, t6, RS_TILE - RS_ROW
@@left0:
    bnez    t0, @@left1
    slti    t0, t5, 18
    addiu   t7, t7, RS_TILE - RS_ROW
@@left1:
    bnez    t0, @@left2
    li      t5, 18
    addiu   t8, t8, RS_TILE - RS_ROW
@@left2:
@@row:
    lw      t0, 0(t3)
    lw      t1, 4(t3)
    lw      v1, 0(t6)
    sllv    t2, t0, t4
    or      v1, v1, t2
    sw      v1, 0(t6)
    srl     t0, t0, 1
    srlv    t0, t0, v0
    lw      v1, 0(t7)
    sllv    t2, t1, t4
    or      v1, v1, t2
    or      v1, v1, t0
    sw      v1, 0(t7)
    srl     t1, t1, 1
    lw      v1, 0(t8)
    srlv    t1, t1, v0
    or      v1, v1, t1
    sw      v1, 0(t8)
    addiu   t3, t3, 8
    addiu   t6, t6, RS_ROW
    addiu   t7, t7, RS_ROW
    addiu   t5, t5, -1
    bnez    t5, @@row
    addiu   t8, t8, RS_ROW
    b       @@char
    nop

rs_first:                       ; first cue of the voice, 0 = it has none
    .word   0
rs_shown:                       ; the cue in VRAM
    .word   0

.macro rs_image, x, y, n        ; LoadImage: rectangle in words, pixels
    .halfword x, y, 40, 18
    .word   RS_BUF + RS_TILE * n
.endmacro

.macro rs_sprite, next, tx, ty, x, y, clut_x, clut_y
    .word   0x05000000 | (next & 0xFFFFFF)
    .word   0xE1000000 | (ty >> 8 << 4) | (tx >> 6)
    .word   0x65808080
    .halfword x, y
    .byte   (tx & 63) * 4, ty & 255
    .halfword clut_y << 6 | clut_x >> 4
    .halfword 160, 18
.endmacro

.macro rs_set, set, y, clut_x, clut_y, x1, y1, x2, y2, x3, y3, x4, y4 ; images, then the finished packets: nothing in them changes
    .halfword clut_x, clut_y, 16, 1
    .word   rs_palette
    rs_image x1, y1, 0
    rs_image x2, y2, 1
    rs_image x3, y3, 2
    rs_image x4, y4, 3
    .word   0
    rs_sprite set + RS_LIST + 0x18, x1, y1, 0, y, clut_x, clut_y
    rs_sprite set + RS_LIST + 0x30, x2, y2, 160, y, clut_x, clut_y
    rs_sprite set + RS_LIST + 0x48, x3, y3, 0, y + 17, clut_x, clut_y
    rs_sprite 0xFFFFFF, x4, y4, 160, y + 17, clut_x, clut_y
.endmacro

    ; corners of the pigs' pages, words 24-63 of the last 32 rows: only the wide poses reach in, to word 40
rs_single:
    rs_set  rs_single, RS_Y, 736, 500, 728, 480, 792, 480, 856, 480, 920, 480
    ; VS mode packs other sheets, one per pig, and leaves these gaps
rs_vs:
    rs_set  rs_vs, RS_Y, 640, 500, 384, 480, 448, 480, 640, 448, 640, 466
rs_select:                      ; x 704-863, rows 144-239 are blank all through the scene and no packet of it reads them
    rs_set  rs_select, SUB_Y, 704, 228, 704, 176, 768, 176, 704, 194, 768, 194

rs_palette:                     ; clear, outline, then 14 greys up to white
    .halfword 0, 0x8000
    .halfword 0x0842, 0x14A5, 0x1CE7, 0x294A, 0x318C, 0x3DEF, 0x4631, 0x5294, 0x5AD6, 0x6318, 0x6B5A, 0x739C, 0x77BD, 0x7FFF

.endarea
.close
