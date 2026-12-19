; Maze: a tiny NROM-128 game written for this project (MIT, like the rest of the repository).
; Move the square with the D-pad, one pixel per frame; walls block. Reaching the goal tile sets
; `won` ($04) to 1, freezes the player and turns the backdrop green. `frames` ($09-$0A) counts NMIs.
; Assembled by tools/asm6502.py; map, palette and CHR data are appended by build.py.

PPUCTRL = $2000
PPUMASK = $2001
PPUSTATUS = $2002
OAMADDR = $2003
PPUSCROLL = $2005
PPUADDR = $2006
PPUDATA = $2007
OAMDMA = $4014
JOY1 = $4016

px = $00
py = $01
buttons = $02
nmi_flag = $03
won = $04
ptr = $05
tx = $07
ty = $08
frames = $09
nx = $0B
ny = $0C
oam = $0200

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
    lda #$20
    sta PPUADDR
    lda #$00
    sta PPUADDR
    lda #<map
    sta ptr
    lda #>map
    sta ptr+1
    ldx #4
    ldy #0
load_map:
    lda (ptr),y
    sta PPUDATA
    iny
    bne load_map
    inc ptr+1
    dex
    bne load_map
    lda #16
    sta px
    sta py
    jsr set_sprite
    lda #0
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
    jsr move
    jsr check_goal
    jsr set_sprite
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

move:
    lda px
    sta nx
    lda py
    sta ny
    lda buttons
    and #$08
    beq no_up
    dec ny
no_up:
    lda buttons
    and #$04
    beq no_down
    inc ny
no_down:
    lda buttons
    and #$02
    beq no_left
    dec nx
no_left:
    lda buttons
    and #$01
    beq no_right
    inc nx
no_right:
    lda nx
    sta tx
    lda ny
    sta ty
    jsr solid
    bne blocked
    lda nx
    clc
    adc #7
    sta tx
    jsr solid
    bne blocked
    lda ny
    clc
    adc #7
    sta ty
    jsr solid
    bne blocked
    lda nx
    sta tx
    jsr solid
    bne blocked
    lda nx
    sta px
    lda ny
    sta py
blocked:
    rts

; A = map tile under pixel (tx, ty)
tile_at:
    lda #0
    sta ptr+1
    lda ty
    lsr a
    lsr a
    lsr a
    asl a
    asl a
    asl a
    rol ptr+1
    asl a
    rol ptr+1
    asl a
    rol ptr+1
    sta ptr
    lda tx
    lsr a
    lsr a
    lsr a
    clc
    adc ptr
    sta ptr
    lda ptr+1
    adc #0
    sta ptr+1
    lda ptr
    clc
    adc #<map
    sta ptr
    lda ptr+1
    adc #>map
    sta ptr+1
    ldy #0
    lda (ptr),y
    rts

; Z clear when the tile under (tx, ty) is a wall
solid:
    jsr tile_at
    cmp #1
    beq is_wall
    lda #0
    rts
is_wall:
    lda #1
    rts

check_goal:
    lda px
    clc
    adc #4
    sta tx
    lda py
    clc
    adc #4
    sta ty
    jsr tile_at
    cmp #2
    bne not_goal
    lda #1
    sta won
not_goal:
    rts

set_sprite:
    ldx py
    dex
    stx oam
    lda #3
    sta oam+1
    lda #0
    sta oam+2
    lda px
    sta oam+3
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
    lda won
    beq nmi_scroll
    lda #$3F
    sta PPUADDR
    lda #$00
    sta PPUADDR
    lda #$2A
    sta PPUDATA
nmi_scroll:
    lda #0
    sta PPUSCROLL
    sta PPUSCROLL
    lda #$80
    sta PPUCTRL
    inc frames
    bne nmi_count
    inc frames+1
nmi_count:
    lda #1
    sta nmi_flag
    pla
    tay
    pla
    tax
    pla
irq:
    rti
