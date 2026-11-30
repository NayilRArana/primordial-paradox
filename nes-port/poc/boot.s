; =============================================================================
; Primordial Paradox NES port, proof of concept (boot.s)
;
; NROM-128 (mapper 0): 16 KB PRG-ROM, 8 KB CHR-ROM. Boots straight to a title
; screen drawn from Primordial Paradox's own title logo tiles, and plays a short
; 2A03 tune (pulse 1 melody over a triangle bass) on a loop.
;
; The iNES header is NOT here: build.sh concatenates header.bin + prg.bin +
; assets.chr into boot.nes, which keeps the ROM layout explicit and auditable.
;
; Build (on Pine, with cc65):
;     ca65 boot.s -o boot.o
;     ld65 -C nrom.cfg boot.o -o prg.bin
;     cat header.bin prg.bin assets.chr > boot.nes
; =============================================================================

.segment "ZEROPAGE"
ptr:      .res 2          ; 16-bit nametable pointer
note_idx: .res 1          ; index into the melody
step:     .res 1          ; frames elapsed within the current note
note_len: .res 1          ; frames the current note lasts
bass_idx: .res 1          ; index into the bass line

.segment "CODE"

; -----------------------------------------------------------------------------
; Reset. Canonical NES init order from the NESdev wiki.
; -----------------------------------------------------------------------------
RESET:
    sei
    cld
    ldx #$40
    stx $4017              ; disable APU frame IRQ
    ldx #$FF
    txs                    ; set the stack pointer
    inx                    ; X = 0
    stx $2000              ; disable NMI
    stx $2001              ; disable rendering
    stx $4010              ; disable DMC IRQ
    stx $4015              ; silence all channels

:   bit $2002              ; wait for a vblank flag before touching the PPU
    bpl :-

    ; Zero the 2 KB of CPU RAM.
    lda #$00
    ldx #$00
@clearloop:
    sta $000,x
    sta $100,x
    sta $200,x
    sta $300,x
    sta $400,x
    sta $500,x
    sta $600,x
    sta $700,x
    inx
    bne @clearloop

    ; Load the 32-byte palette into $3F00.
    lda #$3F
    sta $2006
    lda #$00
    sta $2006
    ldx #$00
@pal:
    lda palette, x
    sta $2007
    inx
    cpx #$20
    bne @pal

    ; Load the 1 KB nametable + attribute table into $2000. The 960 nametable
    ; bytes then the 64 attribute bytes land contiguously through $23FF.
    lda #$20
    sta $2006
    lda #$00
    sta $2006
    lda #<nametable
    sta ptr
    lda #>nametable
    sta ptr+1
    ldx #$04              ; 4 pages = 1024 bytes
    ldy #$00
@ntloop:
    lda (ptr), y
    sta $2007
    iny
    bne @ntloop
    inc ptr+1
    dex
    bne @ntloop

    ; Reset scroll and set the control registers.
    lda #$00
    sta $2005
    sta $2005
    lda #%10000000        ; NMI on, background pattern table $0000, sprite table $0000, increment 1
    sta $2000
    lda #%00011110        ; show background and sprites
    sta $2001

    ; Prime the music state and write the first note so there is no silence.
    lda #$00
    sta note_idx
    sta step
    sta bass_idx
    ldy #$00
    lda melody_len, y
    sta note_len
    lda melody_lo, y
    sta $4002
    lda melody_hi, y
    sta $4003
    lda bass_lo, y
    sta $400A
    lda bass_hi, y
    sta $400B

    ; Enable the APU channels the tune uses, and set their voices.
    lda #%00000101        ; pulse 1 + triangle on
    sta $4015
    lda #%10101010        ; pulse 1: duty 10 (50%), loop, constant volume 10
    sta $4000
    lda #$08              ; disable the sweep unit
    sta $4001
    lda #$80              ; triangle: linear counter control
    sta $4008

    ; Main loop: nothing but wait for NMI, where the tune advances.
forever:
    jmp forever

; -----------------------------------------------------------------------------
; NMI: once per frame. Preserve A, X and Y around the music tick.
; -----------------------------------------------------------------------------
NMI:
    pha
    txa
    pha
    tya
    pha
    jsr music_tick
    pla
    tay
    pla
    tax
    pla
    rti

IRQ:
    rti

; -----------------------------------------------------------------------------
; music_tick: one frame of the tune. A fixed-length loop over MELODY_LEN notes;
; each note carries its own duration. The triangle bass advances every 4 melody
; notes, cycling through BASS_LEN notes.
; -----------------------------------------------------------------------------
music_tick:
    inc step
    lda step
    cmp note_len
    bcc @done              ; still inside this note

    lda #$00
    sta step
    inc note_idx
    lda note_idx
    cmp #MELODY_LEN
    bcc @noteok
    lda #$00
    sta note_idx
@noteok:
    ldy note_idx
    lda melody_len, y
    sta note_len
    lda melody_lo, y
    sta $4002
    lda melody_hi, y
    sta $4003

    ; Triangle bass on every fourth melody note.
    lda note_idx
    and #%00000011
    bne @done
    inc bass_idx
    lda bass_idx
    cmp #BASS_LEN
    bcc @bassok
    lda #$00
    sta bass_idx
@bassok:
    ldy bass_idx
    lda bass_lo, y
    sta $400A
    lda bass_hi, y
    sta $400B
@done:
    rts

; -----------------------------------------------------------------------------
; Data: palette, nametable, CHR, and the tune.
; -----------------------------------------------------------------------------
.segment "RODATA"

palette:
    .incbin "palette.bin"

nametable:
    .incbin "nametable.bin"

; --- The tune. NTSC periods. ---

MELODY_LEN = 8

; A C-major phrase: C4 E4 G4 C5 | A4 F4 G4 C4. Periods in CPU cycles / 16.
; C4 428, E4 339, G4 285, C5 214, A4 254, F4 320.
melody_lo:
    .byte <428, <339, <285, <214, <254, <320, <285, <428
melody_hi:
    .byte >428, >339, >285, >214, >254, >320, >285, >428
melody_len:
    .byte 6, 6, 6, 10, 6, 6, 6, 12

; Triangle bass, one note per 4 melody notes: C3 F2 G2 C3.
; C3 856, F2 1281, G2 1141.
BASS_LEN = 4
bass_lo:
    .byte <856, <1281, <1141, <856
bass_hi:
    .byte >856, >1281, >1141, >856

.segment "VECTORS"
    .word NMI
    .word RESET
    .word IRQ
