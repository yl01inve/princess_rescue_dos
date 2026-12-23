; ===========================================================================
;  無名英雄救公主  (Nameless Hero Saves the Princess)
;  DOS cutscene player - 16-bit real-mode, targets original 8086 (VGA mode 13h)
;  Plays frames from GAME.DAT: LZ4-compressed 320x200 256-colour images,
;  with a per-frame palette fade/brighten controlled by the data file.
; ===========================================================================
        bits 16
        org  0x100

OUTLEN  equ 64000
INBUF   equ 12288

start:
        mov     ax, 0x0013              ; set mode 13h (320x200x256)
        int     0x10

        mov     dx, datname             ; open GAME.DAT
        mov     ax, 0x3D00
        int     0x21
        jnc     .opened
        jmp     fail
.opened:
        mov     [handle], ax
%ifdef DUMPTEST
        mov     al, 1
        call    mark
%endif

        mov     bx, [handle]            ; read header
        mov     cx, 14
        mov     dx, header
        mov     ah, 0x3F
        int     0x21

        ; header: 'BCPM'(0..3) ver(4) fps(5) nframes(6..7) maxframe(8..9) usec(10..13)
        mov     ax, [header+6]
        mov     [nframes], ax
        mov     ax, [header+8]
        mov     [maxframe], ax
%ifdef DUMPTEST
        mov     al, 2
        call    mark
%endif

        mov     ax, [header+10]         ; microsecond delay (u32)
        mov     [usec_lo], ax
        mov     ax, [header+12]
        mov     [usec_hi], ax
%ifdef DUMPTEST
        mov     al, 21
        call    mark
%endif

        mov     bx, [handle]            ; read palette (768 bytes)
        mov     cx, 768
        mov     dx, palbuf
        mov     ah, 0x3F
        int     0x21
%ifdef DUMPTEST
        mov     al, 3
        call    mark
%endif

        mov     bx, [handle]            ; read fade table (nframes bytes)
        mov     cx, [nframes]
        mov     dx, fadebuf
        mov     ah, 0x3F
        int     0x21
%ifdef DUMPTEST
        mov     al, 4
        call    mark
%endif

        mov     word [fidx], 0

frame_loop:
        mov     ax, [fidx]
        cmp     ax, [nframes]
        jb      .go
        jmp     all_done
.go:
        mov     bx, [handle]            ; read frame length (u16)
        mov     cx, 2
        mov     dx, lenbuf
        mov     ah, 0x3F
        int     0x21
        mov     ax, [lenbuf]
        mov     [curlen], ax

        mov     bx, [handle]            ; read compressed frame
        mov     cx, ax
        mov     dx, inbuf
        mov     ah, 0x3F
        int     0x21

        mov     ax, 0xA000              ; decode straight into VGA memory
        mov     es, ax
        call    decode_frame
%ifdef DUMPTEST
        mov     al, 5
        call    mark
        mov     ax, [fidx]
        cmp     ax, DUMPFRAME
        jne     .skipdump
        call    dump_frame
        jmp     all_done
.skipdump:
%endif

        mov     bx, fadebuf             ; apply per-frame fade/brightness
        add     bx, [fidx]
        mov     al, [bx]
        cmp     al, [lastfade]          ; only touch the DAC if it changed
        je      .samefade
        mov     [lastfade], al
        mov     [curfade], al
        call    set_palette
.samefade:

        cmp     byte [fast], 0
        jne     .nowait
        mov     dx, [usec_lo]           ; BIOS wait (microseconds)
        mov     cx, [usec_hi]
        mov     ax, 0x8600
        int     0x15
.nowait:
        mov     byte [fast], 0

        mov     ah, 0x01                ; key pressed?
        int     0x16
        jz      .nokey
        mov     ah, 0x00
        int     0x16
        cmp     al, 27                  ; ESC -> quit
        je      all_done
        mov     byte [fast], 1          ; any other key -> fast forward
.nokey:
        inc     word [fidx]
%ifdef PERF
        mov     al, [fidx]
        call    mark
%endif
        jmp     frame_loop

all_done:
        mov     bx, [handle]
        mov     ah, 0x3E                ; close file
        int     0x21
        mov     ax, 0x0003              ; back to text mode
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
; decode_frame : LZ4 block  DS:SI=inbuf  ->  ES:DI=A000:0000, OUTLEN bytes
; ---------------------------------------------------------------------------
decode_frame:
        cld
        xor     di, di
        mov     si, inbuf
.next:
        mov     dl, [si]                ; token
        inc     si
        mov     al, dl
        shr     al, 4                   ; literal length nibble
        call    readlen                 ; ax = literal length
        mov     cx, ax
        jcxz    .no_lit
        rep     movsb                   ; copy literals
.no_lit:
        cmp     di, OUTLEN
        jae     .done
        mov     bl, [si]                ; 16-bit offset (LE)
        mov     bh, [si+1]
        add     si, 2
        mov     bp, bx                  ; keep offset (readlen clobbers bx)
        mov     al, dl
        and     al, 15                  ; match length nibble
        call    readlen                 ; ax = matchlen-4
        add     ax, 4
        mov     cx, ax
        mov     ax, di
        sub     ax, bp                  ; source index (may overlap dest)
        cmp     bp, cx                  ; offset >= matchlen -> no overlap
        jae     .fast
        mov     bp, ax
.mcopy:
        mov     al, [es:bp]
        mov     [es:di], al
        inc     bp
        inc     di
        loop    .mcopy
        jmp     .next
.fast:
        push    ds                      ; copy within video segment
        push    si
        push    es
        pop     ds
        mov     si, ax
        rep     movsb
        pop     si
        pop     ds
        jmp     .next
.done:
        ret

; readlen : AL = nibble(0..15). returns AX = expanded length. advances SI.
readlen:
        mov     ah, 0
        cmp     al, 15
        jne     .rd
        xor     bh, bh
.loop:
        mov     bl, [si]
        inc     si
        add     ax, bx
        cmp     bl, 255
        je      .loop
.rd:
        ret

; ---------------------------------------------------------------------------
; set_palette : write DAC using palbuf scaled by curfade (0..31, 16=normal)
; ---------------------------------------------------------------------------
set_palette:
        cld
        mov     dx, 0x3C8
        xor     al, al
        out     dx, al                  ; start at colour 0
        mov     dx, 0x3C9
        mov     si, palbuf
        mov     di, 768
.lp:
        lodsb                           ; pal byte (8-bit)
        mov     bl, al
        shr     bl, 1
        shr     bl, 1                   ; -> 6-bit
        mov     al, bl
        mov     bh, [curfade]
        mul     bh                      ; ax = 6bit * fade
        mov     cl, 4
        shr     ax, cl                  ; /16
        cmp     ax, 63
        jbe     .ok
        mov     ax, 63
.ok:
        out     dx, al
        dec     di
        jnz     .lp
        ret

%ifdef DUMPTEST
; mark: AL = progress byte, written (overwrite) to MARK.TXT
mark:
        push    ax
        push    bx
        push    cx
        push    dx
        mov     dx, mkname
        xor     cx, cx
        mov     ah, 0x3C
        int     0x21
        mov     [mkh], ax
        pop     dx
        pop     cx
        pop     bx
        pop     ax
        mov     [mkbyte], al
        push    ax
        push    bx
        push    cx
        push    dx
        mov     bx, [mkh]
        mov     dx, mkbyte
        mov     cx, 1
        mov     ah, 0x40
        int     0x21
        mov     bx, [mkh]
        mov     ah, 0x3E
        int     0x21
        pop     dx
        pop     cx
        pop     bx
        pop     ax
        ret

; dump A000:0 (64000 bytes) to DUMP.RAW for verification
dump_frame:
        push    ds
        mov     ax, cs
        mov     ds, ax
        mov     dx, dumpname
        mov     cx, 0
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
        mkname   db "MARK.TXT", 0
        mkh      dw 0
        mkbyte   db 0
%endif

        handle    dw 0
        nframes   dw 0
        maxframe  dw 0
        usec_lo   dw 0
        usec_hi   dw 0
        fidx      dw 0
        curlen    dw 0
        curfade   db 16
        lastfade  db 255
        fast      db 0
%ifdef DUMPTEST
        dfh       dw 0
%endif
        lenbuf    dw 0
        header    times 16 db 0
        palbuf    times 768 db 0
        fadebuf   times 512 db 0
        inbuf     times INBUF db 0
