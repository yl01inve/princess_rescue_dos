; ===========================================================================
;  無名英雄救公主 / Nameless Hero Saves the Princess
;  DOS cutscene player - 8086/8088 (PC/XT) friendly. Needs VGA (Mode 13h):
;  a stock CGA/MDA XT cannot display this.
;
;  * 8086-only instructions (no 286/386, no int 15h/86h).
;  * Each frame stores ONLY the changed [x0,x1] span of each scanline, RLE'd,
;    so a static background costs nothing and only moving sprites are drawn.
;    Decoding writes straight into VGA A000:0000 -> no 64K buffer needed.
;  * Frame pacing uses the BIOS tick counter (int 1Ah AH=00), which exists in
;    the XT BIOS, instead of the AT-only int 15h wait.
; ===========================================================================
        bits 16
        org  0x100

OUTLEN  equ 64000
INBUF   equ 8192

start:
        mov     ax, 0x0013              ; VGA mode 13h
        int     0x10

        mov     dx, datname
        mov     ax, 0x3D00
        int     0x21
        jnc     .opened
        jmp     fail
.opened:
        mov     [handle], ax

        mov     bx, [handle]            ; header (14 bytes)
        mov     cx, 14
        mov     dx, header
        mov     ah, 0x3F
        int     0x21
        mov     ax, [header+6]
        mov     [nframes], ax
        mov     ax, [header+8]
        mov     [maxblob], ax
        mov     ax, [header+10]
        mov     [usec_lo], ax
        mov     ax, [header+12]
        mov     [usec_hi], ax

        mov     bx, [handle]            ; palette
        mov     cx, 768
        mov     dx, palbuf
        mov     ah, 0x3F
        int     0x21
        mov     bx, [handle]            ; fade table
        mov     cx, [nframes]
        mov     dx, fadebuf
        mov     ah, 0x3F
        int     0x21

        mov     ah, 0x00                ; start tick (int 1Ah = XT BIOS)
        int     0x1A
        mov     [start_tick], dx
        mov     word [tgt_lo], 0
        mov     word [tgt_hi], 0
        mov     word [fidx], 0

frame_loop:
        mov     ax, [fidx]
        cmp     ax, [nframes]
        jb      .go
        jmp     all_done
.go:
        cmp     byte [fast], 0
        jne     .render
%ifdef MEASURE
        mov     byte [prewait], 0
%endif

        ; ---- wait until (tick-start)*54925us >= target ----
.wait:
        mov     ah, 0x00
        int     0x1A                    ; DX = tick low word
        mov     ax, dx
        sub     ax, [start_tick]
        mov     cx, 54925               ; microseconds per BIOS tick
        mul     cx                      ; DX:AX = elapsed us
        cmp     dx, [tgt_hi]
        jb      .notyet
        ja      .ready
        cmp     ax, [tgt_lo]
        jb      .notyet
.ready:
%ifdef MEASURE
        test    byte [prewait], 0xFF
        jnz     .rm
        inc     word [drops]
.rm:
%endif
        jmp     .render
.notyet:
%ifdef MEASURE
        mov     byte [prewait], 1
%endif
        mov     ah, 0x01                ; stay responsive during the wait
        int     0x16
        jz      .wait
        mov     ah, 0x00
        int     0x16
        cmp     al, 27
        je      all_done
        mov     byte [fast], 1
        jmp     .render

.render:
        mov     bx, [handle]            ; blob length
        mov     cx, 2
        mov     dx, lenbuf
        mov     ah, 0x3F
        int     0x21
        mov     ax, [lenbuf]
        mov     bx, [handle]            ; blob
        mov     cx, ax
        mov     dx, inbuf
        mov     ah, 0x3F
        int     0x21

        mov     ax, 0xA000
        mov     es, ax
        call    decode_frame

%ifdef DUMPTEST
        mov     ax, [fidx]
        cmp     ax, DUMPFRAME
        jne     .nodump
        call    dump_frame
        jmp     all_done
.nodump:
%endif

        mov     bx, fadebuf             ; palette fade (only if changed)
        add     bx, [fidx]
        mov     al, [bx]
        cmp     al, [lastfade]
        je      .samefade
        mov     [lastfade], al
        mov     [curfade], al
        call    set_palette
.samefade:

        mov     ah, 0x01                ; key: ESC quit, else fast-forward
        int     0x16
        jz      .nokey
        mov     ah, 0x00
        int     0x16
        cmp     al, 27
        je      all_done
        mov     byte [fast], 1
.nokey:
        mov     ax, [usec_lo]           ; target += usec
        add     [tgt_lo], ax
        mov     ax, [usec_hi]
        adc     [tgt_hi], ax
        inc     word [fidx]
        jmp     frame_loop

all_done:
%ifdef MEASURE
        call    meas_dump
%endif
        mov     bx, [handle]
        mov     ah, 0x3E
        int     0x21
        mov     ax, 0x0003
        int     0x10
        mov     ax, 0x4C00
        int     0x21

fail:
        mov     dx, msgfail
        mov     ah, 0x09
        int     0x21
        mov     ax, 0x0003
        int     0x10
        mov     ax, 0x4C01
        int     0x21

; ---------------------------------------------------------------------------
; decode_frame : DS:SI=blob -> ES:DI=VGA, only changed spans are written.
; ---------------------------------------------------------------------------
decode_frame:
        cld
        mov     si, inbuf
.rec:
        mov     al, [si]
        inc     si
        cmp     al, 0xFF
        je      .done
        mov     [cy], al                ; scanline y
        mov     ax, [si]                ; x0
        add     si, 2
        mov     [cx0], ax
        mov     ax, [si]                ; x1
        add     si, 2
        mov     [cx1], ax

        mov     al, [cy]                ; DI = y*320 + x0
        xor     ah, ah
        mov     cl, 6
        shl     ax, cl                  ; y*64
        mov     bx, ax
        mov     al, [cy]
        xor     ah, ah
        mov     cl, 8
        shl     ax, cl                  ; y*256
        add     ax, bx
        add     ax, [cx0]
        mov     di, ax

        mov     ax, [cx1]               ; remaining = x1-x0+1
        sub     ax, [cx0]
        inc     ax
        mov     bp, ax
.runs:
        mov     cl, [si]                ; run length
        inc     si
        mov     al, [si]                ; colour
        inc     si
        mov     ch, 0
        sub     bp, cx
        rep     stosb
        test    bp, bp
        jnz     .runs
        jmp     .rec
.done:
        ret

; ---------------------------------------------------------------------------
; set_palette : DAC = palbuf scaled by curfade (0..31, 16 = normal, >16 = flash)
; ---------------------------------------------------------------------------
set_palette:
        cld
        mov     dx, 0x3C8
        xor     al, al
        out     dx, al
        mov     dx, 0x3C9
        mov     si, palbuf
        mov     di, 768
.lp:
        lodsb
        mov     bl, al
        shr     bl, 1
        shr     bl, 1
        mov     al, bl
        mov     bh, [curfade]
        mul     bh
        mov     cl, 4
        shr     ax, cl
        cmp     ax, 63
        jbe     .ok
        mov     ax, 63
.ok:
        out     dx, al
        dec     di
        jnz     .lp
        ret

%ifdef MEASURE
meas_dump:
        push    ds
        mov     ax, cs
        mov     ds, ax
        mov     ah, 0x00
        int     0x1A
        sub     dx, [start_tick]
        mov     [measbuf+2], dx
        mov     ax, [drops]
        mov     [measbuf], ax
        mov     ax, [fidx]
        mov     [measbuf+4], ax
        mov     dx, measname
        xor     cx, cx
        mov     ah, 0x3C
        int     0x21
        mov     bx, ax
        mov     dx, measbuf
        mov     cx, 6
        mov     ah, 0x40
        int     0x21
        mov     ah, 0x3E
        int     0x21
        pop     ds
        ret
%endif

%ifdef DUMPTEST
dump_frame:
        push    ds
        mov     ax, cs
        mov     ds, ax
        mov     dx, dumpname
        xor     cx, cx
        mov     ah, 0x3C
        int     0x21
        mov     [dfh], ax
        mov     ax, 0xA000
        mov     ds, ax
        xor     dx, dx
        mov     cx, OUTLEN
        mov     bx, [cs:dfh]
        mov     ah, 0x40
        int     0x21
        mov     bx, [cs:dfh]
        mov     ah, 0x3E
        int     0x21
        pop     ds
        ret
%endif

; ---------------------------------------------------------------------------
        datname db "GAME.DAT", 0
        msgfail db "Cannot open GAME.DAT$"
%ifdef DUMPTEST
        dumpname db "DUMP.RAW", 0
%endif
        handle    dw 0
        nframes   dw 0
        maxblob   dw 0
        usec_lo   dw 0
        usec_hi   dw 0
        tgt_lo    dw 0
        tgt_hi    dw 0
        start_tick dw 0
        fidx      dw 0
        curfade   db 16
        lastfade  db 255
        fast      db 0
%ifdef MEASURE
        prewait   db 0
        drops     dw 0
        measbuf   times 6 db 0
        measname  db "MEAS.RAW", 0
%endif
        cy        db 0
        cx0       dw 0
        cx1       dw 0
%ifdef DUMPTEST
        dfh       dw 0
%endif
        lenbuf    dw 0
        header    times 16 db 0
        palbuf    times 768 db 0
        fadebuf   times 512 db 0
        inbuf     times INBUF db 0
