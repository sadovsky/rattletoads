; Warp: a tiny NROM-128 game written for this project (MIT, like the rest of the repository), with a
; deliberately planted game glitch for glitch detection (docs/review-queue.md G1).
; Four rooms, `level` ($10) 0-3, each shown by its backdrop colour (`colours`, one byte per room).
; Right walks right; at the right edge the exit leads to the next room (from room 3: `won` set, the
; player stops). Left walks left; at the left edge a door leads back to the previous room.
; THE PLANTED GLITCH: the back door does not check for room 0, so walking left out of room 0 wraps
; `level` to $FF, an out-of-range room index: the colour is read 255 bytes past the table (the warp).
; build.py makes warp.nes with the glitch and warp-fixed.nes with the check (GLITCH_CHECK below).
; Assembled by tools/asm6502.py.

PPUCTRL = $2000
PPUMASK = $2001
PPUSTATUS = $2002
OAMADDR = $2003
PPUSCROLL = $2005
PPUADDR = $2006
PPUDATA = $2007
OAMDMA = $4014
JOY1 = $4016

buttons = $00
nmi_flag = $01
px = $02
won = $03
level = $10
oam = $0200

LEFT_EDGE = 8
RIGHT_EDGE = 240
ENTRY_LEFT = 16
ENTRY_RIGHT = 232

.org $C000
reset:
    sei
    cld
    ldx #$FF
    txs
    inx
    stx PPUCTRL
    stx PPUMASK
    bit PPUSTATUS
vbl1:
    bit PPUSTATUS
    bpl vbl1
    lda #0
    tax
clear:
    sta $00,x
    sta $0100,x
    sta $0300,x
    sta $0400,x
    sta $0500,x
    sta $0600,x
    sta $0700,x
    inx
    bne clear
    lda #$FF
clear_oam:
    sta oam,x
    inx
    bne clear_oam
vbl2:
    bit PPUSTATUS
    bpl vbl2
    lda #$3F
    sta PPUADDR
    lda #$00
    sta PPUADDR
    ldx #0
load_palette:
    lda palette,x
    sta PPUDATA
    inx
    cpx #32
    bne load_palette
    lda #ENTRY_LEFT
    sta px
    lda #120
    sta oam
    lda #1
    sta oam+1
    lda #0
    sta oam+2
    sta PPUSCROLL
    sta PPUSCROLL
    lda #$80
    sta PPUCTRL
    lda #$1E
    sta PPUMASK
main:
    lda nmi_flag
    beq main
    lda #0
    sta nmi_flag
    jsr read_pad
    lda won
    bne main
    jsr walk
    lda px
    sta oam+3
    jmp main

; buttons: bit 7 A, 6 B, 5 Select, 4 Start, 3 Up, 2 Down, 1 Left, 0 Right
read_pad:
    lda #1
    sta JOY1
    lda #0
    sta JOY1
    ldx #8
read_bit:
    lda JOY1
    lsr a
    rol buttons
    dex
    bne read_bit
    rts

walk:
    lda buttons
    and #$01
    beq no_right
    inc px
    lda px
    cmp #RIGHT_EDGE
    bne no_right
    lda level
    cmp #3
    bne next_room
    lda #1
    sta won
    rts
next_room:
    inc level
    lda #ENTRY_LEFT
    sta px
    rts
no_right:
    lda buttons
    and #$02
    beq done
    dec px
    lda px
    cmp #LEFT_EDGE
    bne done
GLITCH_CHECK
    dec level
    lda #ENTRY_RIGHT
    sta px
done:
    rts

nmi:
    pha
    txa
    pha
    tya
    pha
    lda #0
    sta OAMADDR
    lda #>oam
    sta OAMDMA
    lda #$3F
    sta PPUADDR
    lda #$00
    sta PPUADDR
    ldx level
    lda colours,x
    and #$3F
    sta PPUDATA
    lda #0
    sta PPUSCROLL
    sta PPUSCROLL
    lda #$80
    sta PPUCTRL
    lda #1
    sta nmi_flag
    pla
    tay
    pla
    tax
    pla
irq:
    rti

colours:
.byte $11, $19, $16, $28
