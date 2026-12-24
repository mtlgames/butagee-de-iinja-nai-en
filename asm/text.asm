; VWF replacement for the game's only text routine, 0x80029F2C (docs/re/engine.md).
; draw_text(a0 str, a1 x, a2 y, a3 cols, 0x10(sp) slot)
;
; Text codes: 00 end | 01 hi lo -> string at BANK + (hi&7F)<<7|(lo&7F), then carry on here | 02 x -> pen to x px
;             0A newline | 20-7F proportional ASCII (font cells 0-95) | 8xxx Shift-JIS, 18 px cells as before
; Glyph quads: the game gives each slot n GT4s x 2 buffers and only ever touches the first n/2 of them (colour, CLUT
; and number routines). Quad 0 is the slot's style template here; the upper halves of all 35 slots form one shared ring.
.psx
.open EXE_OUT, 0x8000F800

BUF_IDX equ 0x80094870
QUAD_N  equ 0x800BE4E8
POOL    equ 0x800C0A20
OT_PTR  equ 0x800BF984
KANJI   equ 0x80096180
; Ring position (u16 slot, u16 quad). It must not live in the code: VS mode checksums 0x80017E60-0x8008BC26 on entry and
; again every frame, and hangs on purpose when a byte changed. Entry 0 of the kanji table (白, used by no text).
ring    equ 0x80096180
bank    equ 0x80015F80          ; the commentary table: insert.py puts long strings in the unused tails of its slots

.org ring
    .word   0

.org 0x80029F2C
.area 0x8002A6A8-0x80029F2C, 0x00

    addiu   sp, sp, -0x28
    sw      s0, 0x00(sp)
    sw      s1, 0x04(sp)
    sw      s2, 0x08(sp)
    sw      s3, 0x0C(sp)
    sw      s4, 0x10(sp)
    sw      s5, 0x14(sp)
    sw      s6, 0x18(sp)
    sw      s7, 0x1C(sp)
    sw      ra, 0x20(sp)
    move    s0, a0                  ; text
    move    s1, zero                ; return address inside a 01 reference
    move    s2, a1                  ; pen x
    move    s3, a2                  ; pen y
    move    s7, zero                ; Shift-JIS cells drawn (column wrap)
    lui     v0, hi(QUAD_N)
    lbu     s6, lo(QUAD_N)(v0)      ; n
    lw      t0, 0x38(sp)            ; slot
    lui     v0, hi(BUF_IDX)
    lw      t1, lo(BUF_IDX)(v0)     ; buffer 0/1
    lui     v0, hi(POOL)
    lw      t9, lo(POOL)(v0)
    mult    t0, s6
    lui     v0, hi(OT_PTR)
    lw      s5, lo(OT_PTR)(v0)
    mflo    t0                      ; slot * n
    sll     t0, t0, 1
    addu    t0, t0, t1              ; quad index of the template
    sll     v0, t0, 1
    addu    v0, v0, t0
    sll     v0, v0, 2
    addu    v0, v0, t0
    mult    t1, s6
    sll     v0, v0, 2               ; * 52
    addu    s4, t9, v0              ; template quad
    mflo    v0
    sll     v0, v0, 2
    addu    s5, s5, v0              ; ot[buf * n]

next:
    lbu     v0, 0(s0)
    nop
    beqz    v0, end
    sltiu   v1, v0, 0x80
    beqz    v1, sjis
    addiu   v1, v0, -0x01
    beqz    v1, ref
    addiu   v1, v0, -0x02
    beqz    v1, setx
    addiu   v1, v0, -0x0A
    beqz    v1, newline
    addiu   v0, v0, -0x20
    blez    v0, @@space
    addiu   s0, s0, 1
    andi    t1, v0, 0x0F
    sll     t1, t1, 4               ; u
    andi    t2, v0, 0x70            ; v
    jal     emit
    li      t3, 15                  ; 15 px quad over 15 texels: exact pixels
@@space:
    lbu     v0, -1(s0)
    lui     v1, hi(widths - 0x20)
    addu    v1, v1, v0
    lbu     v0, lo(widths - 0x20)(v1)
    b       next
    addu    s2, s2, v0

ref:
    lbu     v0, 1(s0)
    lbu     v1, 2(s0)
    addiu   s1, s0, 3
    andi    v0, v0, 0x7F
    sll     v0, v0, 7
    andi    v1, v1, 0x7F
    or      v0, v0, v1
    lui     s0, hi(bank)
    addiu   s0, s0, lo(bank)
    b       next
    addu    s0, s0, v0

setx:
    lbu     v0, 1(s0)
    addiu   s0, s0, 2
    b       next
    addu    s2, a1, v0

newline:
    addiu   s0, s0, 1
    addiu   s3, s3, 18
    b       next
    move    s2, a1

end:
    beqz    s1, @@ret
    move    s0, s1
    b       next
    move    s1, zero
@@ret:
    lw      ra, 0x20(sp)
    lw      s7, 0x1C(sp)
    lw      s6, 0x18(sp)
    lw      s5, 0x14(sp)
    lw      s4, 0x10(sp)
    lw      s3, 0x0C(sp)
    lw      s2, 0x08(sp)
    lw      s1, 0x04(sp)
    lw      s0, 0x00(sp)
    jr      ra
    addiu   sp, sp, 0x28

; ---- Shift-JIS: numbers the game builds at run time, and symbols
sjis:
    lbu     v1, 1(s0)
    sll     v0, v0, 8
    or      t0, v0, v1
    ori     v0, zero, 0x8140
    beq     t0, v0, @@advance       ; the space neither draws nor wraps, as in the original
    addiu   s0, s0, 2
    lui     t4, hi(ranges)
    addiu   t4, t4, lo(ranges)
@@range:
    lhu     v0, 0(t4)               ; first code
    lhu     v1, 2(t4)               ; count
    beqz    v0, @@table
    subu    v0, t0, v0
    sltu    v1, v0, v1
    bnez    v1, @@found
    lhu     v1, 4(t4)               ; first cell
    b       @@range
    addiu   t4, t4, 6
@@table:
    lui     t4, hi(KANJI)
    addiu   t4, t4, lo(KANJI)
    move    v0, zero
@@kanji:
    lw      v1, 0(t4)
    addiu   t4, t4, 4
    beq     v1, t0, @@found
    li      v1, 0xC3
    addiu   v0, v0, 1
    sltiu   v1, v0, 61
    bnez    v1, @@kanji
    nop
    b       @@advance               ; not in the font
    nop
@@found:
    nop                             ; v1 may come from the branch's delay-slot load
    addu    t0, v0, v1              ; cell
    divu    s7, a3
    beqz    s7, @@draw
    mfhi    v0
    bnez    v0, @@draw
    nop
    addiu   s3, s3, 18
    move    s2, a1
@@draw:
    andi    t1, t0, 0x0F
    sll     t1, t1, 4
    andi    t2, t0, 0xF0
    jal     emit
    li      t3, 16
@@advance:
    addiu   s7, s7, 1
    b       next
    addiu   s2, s2, 18

; ---- one quad: t1 u, t2 v, t3 size on screen; pen s2,s3
emit:
    lui     t8, hi(ring)
    lhu     t5, lo(ring)(t8)        ; slot 0..34
    lhu     t6, lo(ring + 2)(t8)    ; k 0..n-1 (n/2 quads x 2 buffers)
    nop
    sltu    v0, t6, s6
    bnez    v0, @@k_ok
    sltiu   v0, t5, 34
    move    t6, zero
    bnez    v0, @@k_ok
    addiu   t5, t5, 1
    move    t5, zero
@@k_ok:
    mult    t5, s6
    sh      t5, lo(ring)(t8)
    addiu   v0, t6, 1
    sh      v0, lo(ring + 2)(t8)
    mflo    v0
    sll     v0, v0, 1
    addu    v0, v0, s6
    addu    v0, v0, t6              ; quad index = 2 * slot * n + n + k
    sll     t6, v0, 1
    addu    t6, t6, v0
    sll     t6, t6, 2
    addu    t6, t6, v0
    sll     t6, t6, 2
    addu    t6, t9, t6              ; quad
    move    t4, s4
    addiu   t5, s4, 52
    move    t7, t6
@@copy:
    lw      v0, 0(t4)
    addiu   t4, t4, 4
    sw      v0, 0(t7)
    bne     t4, t5, @@copy
    addiu   t7, t7, 4
    sb      t1, 0x0C(t6)
    sb      t2, 0x0D(t6)
    sb      t2, 0x19(t6)
    sb      t1, 0x24(t6)
    addiu   t1, t1, 15
    addiu   t2, t2, 15
    sb      t1, 0x18(t6)
    sb      t2, 0x25(t6)
    sb      t1, 0x30(t6)
    sb      t2, 0x31(t6)
    sh      s2, 0x08(t6)
    sh      s3, 0x0A(t6)
    sh      s3, 0x16(t6)
    sh      s2, 0x20(t6)
    addu    v0, s2, t3
    addu    v1, s3, t3
    sh      v0, 0x14(t6)
    sh      v1, 0x22(t6)
    sh      v0, 0x2C(t6)
    sh      v1, 0x2E(t6)
    lw      v0, 0(s5)               ; AddPrim
    lui     t4, 0x00FF
    ori     t4, t4, 0xFFFF
    and     v1, v0, t4
    lui     t5, 0x0C00              ; GT4: 12 words
    or      v1, v1, t5
    sw      v1, 0(t6)
    and     t6, t6, t4
    nor     t4, t4, zero
    and     v0, v0, t4
    or      v0, v0, t6
    jr      ra
    sw      v0, 0(s5)

; ---- pig name centring (3 screens): the game does x = centre - 18 * (strlen / 4) - (strlen % 4 ? 9 : 0) with two
; strlen calls. The first now returns 0; the second takes half the pixel width off s0 (= centre there) and returns 0.
name_len0:
    jr      ra
    move    v0, zero
name_centre:
    move    t0, zero
@@loop:
    lbu     v0, 0(a0)
    addiu   a0, a0, 1
    beqz    v0, @@done
    sltiu   v1, v0, 0x80
    bnez    v1, @@ascii
    lui     v1, hi(widths - 0x20)
    addiu   a0, a0, 1
    b       @@loop
    addiu   t0, t0, 18
@@ascii:
    addu    v1, v1, v0
    lbu     v0, lo(widths - 0x20)(v1)
    b       @@loop
    addu    t0, t0, v0
@@done:
    srl     t0, t0, 1
    subu    s0, s0, t0
    jr      ra
    move    v0, zero

ranges:                             ; first code, count, first font cell
    .halfword 0x829F, 0x53, 0x00
    .halfword 0x8340, 0x3F, 0x53
    .halfword 0x8380, 0x17, 0x92
    .halfword 0x8260, 0x1A, 0xA9
    .halfword 0, 0
widths:
    .incbin WIDTHS_BIN
    .align  4
.relativeinclude on
.include "subs.asm"
.endarea

.org 0x8001886C                 ; file name search: 434 names, not 435. The end marker "0" was searched too, and sorts
    addiu   v0, zero, 0x1B2     ; before ___DUMMY.DAT, the last name: looking that one up ran off the table and crashed

.org 0x8002E508                 ; memory card title: pig name one cell later, "Butagee" is longer than the Japanese
    addiu   a1, s0, 0x10

.org 0x80037C48                 ; pig select: first call after its loads, DrawOTag, PLAY of the slogans and of the prompt
    jal     select_load
.org 0x800387B0
    jal     select_draw
.org 0x8003A190
    jal     race_play
.org 0x8003A6E4
    jal     race_play

.org 0x8005EEE8
    jal     name_len0
.org 0x8005EF28
    jal     name_centre
.org 0x8005F060
    jal     name_len0
.org 0x8005F0A4
    jal     name_centre
.org 0x8005F408
    jal     name_len0
.org 0x8005F450
    jal     name_centre
.close

.include "race_subs.asm"

.open RACE_BIN_OUT, 0x800C4980  ; the race: DrawOTag of its last layer, malloc of the commentary state, PLAY
.org 0x800C6970
    jal     race_draw
.org 0x800D9390
    jal     race_load
.org 0x800DA674
    jal     race_play
.close

.open MAP_OUT, 0x800C4980       ; the barn radio's only calls of CHOOSE, STEP and PLAY
.org 0x800C58F8
    jal     sub_load
.org 0x800C592C
    jal     sub_frame
.org 0x800C60F0
    jal     sub_play
.close
