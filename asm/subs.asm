; Subtitles for the barn radio (docs/re/radio.md). Included at the end of text.asm's area.
; tools/subs.py builds one block per programme, stored in the disc's unused dummy file at programme * SUB_SIZE:
;   +0 'SUB1' | +4 cues, 8 bytes each: u16 voice, u16 from, u16 to, u16 text offset; voice FFFF ends the list
;   text: per line, x byte, ASCII 20-7F; 0A next line, 00 end
; from/to are values of the game's own countdown of the clip (frames left): a cue shows while to < left <= from.
; Nothing here may write into 0x80017E60-0x8008BC26 (VS mode checksums it): variables live with the block.
SUBS      equ 0x800EE800        ; zero in every scene's savestate, past the largest overlay
SUB_SIZE  equ 0x2000
SUB_VOICE equ SUBS + SUB_SIZE   ; voice number playing
SUB_PRIMS equ SUBS + 0x2800     ; two packet buffers, one per frame buffer
PRIM_SIZE equ 0x4000            ; (4 outline passes + 1) * 96 letters * 20 bytes + 8 = 9608
SUB_Y     equ 196
LOAD_FILE equ 0x80022CD0        ; (name, dest, byte offset, bytes)
LOAD_BUSY equ 0x80022F68
CHOOSE    equ 0x800C59A0        ; MAP.BIN: today's programme number
STEP      equ 0x800C5B18        ; MAP.BIN: run the programme one frame
PLAY      equ 0x8001CC14        ; (voice, 0)
CLIP_STATE equ 0x80093AFC       ; 3 = playing
CLIP_LEFT equ 0x800B5C74
MALLOC    equ 0x8001B800
RACE_OFF  equ 0x100000          ; the race's block in the dummy file, after the radio's
RACE_SIZE equ 0x1B000           ; the heap is free from 0x800EE400 to 0x8010B000 all through a race; RS_BUF follows
SELECT_OFF equ 0x11B000         ; the pig select screen's block, after the race's; its own files start at 0x80147880
SELECT_SIZE equ 0x5000
SELECT_INIT equ 0x800387C8

sub_load:                       ; in place of CHOOSE: also fetch the programme's subtitles
    addiu   sp, sp, -0x20
    sw      ra, 0x18(sp)
    jal     CHOOSE
    nop
    sw      v0, 0x14(sp)
    lui     v1, hi(SUB_VOICE)
    sw      zero, lo(SUB_VOICE)(v1)
    sll     a2, v0, 13          ; * SUB_SIZE
    b       sub_fetch
    li      a3, SUB_SIZE

race_load:                      ; in place of the race's malloc of its commentary state: also fetch race_subs.asm's block
    addiu   sp, sp, -0x20
    sw      ra, 0x18(sp)
    jal     MALLOC
    nop
    sw      v0, 0x14(sp)
    li      a2, RACE_OFF
    b       sub_fetch
    li      a3, RACE_SIZE

select_load:                    ; in place of the pig select screen's first call after its own files are in: fetch its block
    addiu   sp, sp, -0x20
    sw      ra, 0x18(sp)
    jal     SELECT_INIT
    nop
    sw      v0, 0x14(sp)
    li      a2, SELECT_OFF
    li      a3, SELECT_SIZE

sub_fetch:                      ; a2 offset, a3 bytes of the dummy file -> SUBS; returns for its caller, v0 = 0x14(sp)
    lui     a0, hi(sub_file)
    addiu   a0, a0, lo(sub_file)
    lui     a1, hi(SUBS)
    addiu   a1, a1, lo(SUBS)
    jal     LOAD_FILE
    sw      zero, 0(a1)
@@wait:
    jal     LOAD_BUSY
    nop
    bnez    v0, @@wait
    nop
    lw      ra, 0x18(sp)
    lw      v0, 0x14(sp)
    jr      ra
    addiu   sp, sp, 0x20

sub_play:                       ; in place of PLAY
    lui     v1, hi(SUB_VOICE)
    j       PLAY
    sw      a0, lo(SUB_VOICE)(v1)

sub_frame:                      ; in place of STEP: also draw the line being spoken
    addiu   sp, sp, -0x18
    sw      ra, 0x10(sp)
    jal     STEP
    nop
    lw      ra, 0x10(sp)
    addiu   sp, sp, 0x18
    lui     t0, hi(CLIP_STATE)
    lh      t0, lo(CLIP_STATE)(t0)
    li      t1, 3
    bne     t0, t1, @@ret
    lui     t9, hi(SUBS)
    addiu   t9, t9, lo(SUBS)
    lw      t0, 0(t9)
    li      t1, 0x31425553      ; 'SUB1'
    bne     t0, t1, @@ret
    lui     t0, hi(CLIP_LEFT)
    lw      t0, lo(CLIP_LEFT)(t0)
    lui     t1, hi(SUB_VOICE)
    lw      t1, lo(SUB_VOICE)(t1)
    addiu   t2, t9, 4
@@cue:
    lhu     t3, 0(t2)
    lhu     t4, 2(t2)
    lhu     t5, 4(t2)
    lhu     t6, 6(t2)
    ori     t7, zero, 0xFFFF
    beq     t3, t7, @@ret
    addiu   t2, t2, 8
    bne     t3, t1, @@cue
    slt     t7, t4, t0          ; left > from: not yet
    bnez    t7, @@cue
    slt     t7, t5, t0          ; left > to: still on
    beqz    t7, @@cue
    nop
    addu    t9, t9, t6          ; text

    ; one chain of packets, drawn in the order they are written: texture page, outline, letters
    lui     t0, hi(BUF_IDX)
    lw      t0, lo(BUF_IDX)(t0)
    lui     t1, hi(QUAD_N)
    lbu     t1, lo(QUAD_N)(t1)
    lui     t8, hi(OT_PTR)
    lw      t8, lo(OT_PTR)(t8)
    mult    t0, t1
    sll     t0, t0, 14          ; * PRIM_SIZE
    lui     a0, hi(SUB_PRIMS)
    addiu   a0, a0, lo(SUB_PRIMS)
    addu    a0, a0, t0          ; packet
    mflo    t1
    sll     t1, t1, 2
    addu    t8, t8, t1          ; ot[buf * n]: where draw_text links its letters
    lw      a3, 0(t8)
    lui     a2, 0x00FF
    ori     a2, a2, 0xFFFF
    and     t0, a0, a2
    nor     t1, a2, zero
    and     t1, a3, t1
    or      t0, t0, t1
    sw      t0, 0(t8)
    lui     t0, 0xE100
    ori     t0, t0, 0x002E      ; the font's texture page
    sw      t0, 4(a0)
    li      t0, 0x01000000
    move    a1, a0              ; last packet, its tag not written yet
    addiu   a0, a0, 8
    lui     t7, hi(sub_pass)
    addiu   t7, t7, lo(sub_pass)
@@pass:
    lb      t1, 0(t7)           ; dx
    lb      t2, 1(t7)           ; dy
    lbu     t3, 2(t7)           ; brightness
    addiu   t2, t2, SUB_Y
    move    t4, t9
@@line:
    lbu     t5, 0(t4)           ; x
    addiu   t4, t4, 1
    addu    t5, t5, t1
@@char:
    lbu     t6, 0(t4)
    addiu   t4, t4, 1
    beqz    t6, @@next_pass
    addiu   v0, t6, -0x0A
    bnez    v0, @@letter
    addiu   v0, t6, -0x20
    b       @@line
    addiu   t2, t2, 17
@@letter:
    beqz    v0, @@space
    and     v1, a0, a2
    or      v1, v1, t0          ; previous packet: link here
    sw      v1, 0(a1)
    move    a1, a0
    li      t0, 0x04000000
    sll     v1, t3, 8
    or      v1, v1, t3
    sll     v1, v1, 8
    or      v1, v1, t3
    lui     t8, 0x6400          ; sprite, any size, textured
    or      v1, v1, t8
    sw      v1, 4(a0)
    sh      t5, 8(a0)
    sh      t2, 10(a0)
    andi    v1, v0, 0x0F
    sll     v1, v1, 4
    sb      v1, 12(a0)
    andi    v1, v0, 0x70
    sb      v1, 13(a0)
    li      v1, 0x3C00          ; the font's palette
    sh      v1, 14(a0)
    li      v1, 15
    sh      v1, 16(a0)
    sh      v1, 18(a0)
    addiu   a0, a0, 20
@@space:
    lui     v1, hi(widths - 0x20)
    addu    v1, v1, t6
    lbu     v1, lo(widths - 0x20)(v1)
    b       @@char
    addu    t5, t5, v1
@@next_pass:
    beqz    t3, @@pass          ; the white pass is the last
    addiu   t7, t7, 3
    and     a3, a3, a2
    or      a3, a3, t0
    sw      a3, 0(a1)           ; on to what the table entry held
@@ret:
    jr      ra
    nop

sub_pass:                       ; dx, dy, brightness
    .byte   -1, 0, 0,  1, 0, 0,  0, -1, 0,  0, 1, 0,  0, 0, 0x80
sub_file:
    .asciiz "\\GOGOPIG\\___DUMMY.DAT"
    .align  4
