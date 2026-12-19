; unoffcheck: runs the unofficial immediate opcodes ANC ($0B, $2B), ALR ($4B), ARR ($6B) and AXS ($CB)
; for every A, operand and carry (X = A XOR $A5), and folds A, X and P after each into a Fletcher-style
; sum (two 16-bit sums). The opcode runs from RAM ($0300: op, operand, RTS), so the assembler only emits
; official opcodes. Results: 4 bytes per opcode at $10 (s1 low, s1 high, s2 low, s2 high); $0F = $AA
; when done. For comparison with reference emulators (MIT, like the rest of the repository).

s1 = $00
s2 = $02
avar = $04
cvar = $05
opi = $06
resa = $07
resx = $08
outp = $09
done = $0F
out = $10
code = $0300

.org $C000
reset:
    sei
    cld
    ldx #$FF
    txs
    lda #$60
    sta code+2
    lda #0
    sta opi
    lda #out
    sta outp
nextop:
    ldx opi
    lda ops,x
    sta code
    lda #0
    sta s1
    sta s1+1
    sta s2
    sta s2+1
    sta code+1
immloop:
    lda #0
    sta avar
aloop:
    lda #0
    sta cvar
cloop:
    lda avar
    eor #$A5
    tax
    lda cvar
    lsr a
    lda avar
    jsr code
    php
    sta resa
    stx resx
    pla
    jsr fold
    lda resa
    jsr fold
    lda resx
    jsr fold
    inc cvar
    lda cvar
    cmp #2
    bne cloop
    inc avar
    bne aloop
    inc code+1
    bne immloop
    ldx outp
    lda s1
    sta $00,x
    lda s1+1
    sta $01,x
    lda s2
    sta $02,x
    lda s2+1
    sta $03,x
    inx
    inx
    inx
    inx
    stx outp
    inc opi
    lda opi
    cmp #5
    bne nextop
    lda #$AA
    sta done
forever:
    jmp forever

fold:
    clc
    adc s1
    sta s1
    lda s1+1
    adc #0
    sta s1+1
    clc
    lda s2
    adc s1
    sta s2
    lda s2+1
    adc s1+1
    sta s2+1
    rts

nmi:
irq:
    rti

ops:
    .byte $0B, $2B, $4B, $6B, $CB

.org $FFFA
    .word nmi, reset, irq
