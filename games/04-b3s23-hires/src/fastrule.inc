; fastrule.inc: the 40 by 38 game's other rules, in slice 3. FRuleNow and
; the rules' own terms go before the table of bit counts, FRule after it.
;
; A cell's nine-cell total T is s0 + 2k: s0 is its bit 0, and k, 0 to 4,
; counts the four inputs worth 2. FRule works out, for the eight cells of
; a byte at once, gK = "k is K or more" for K = 1 to 4. A rule is then a
; few terms, each a gK and a mask made from the cell and s0, XORed
; together: a term turns on a run of k at gK, and another turns it off. For
; a dead cell T counts its neighbours; for a live one, its neighbours and
; itself. tools/check_rules.py checks each rule against its B and S.

fg1     = nlo                   ; spare while the 40 by 38 game runs
fg2     = nhi
fg3     = elo
fg4     = tEnd
frp     = wr                    ; the rule's terms
frule   = loC                   ; the rule this generation runs by
        IF fg1 < hC+2*FW || frule < hC+2*FW
            ECHO "FRule's bytes run into the 40 by 38 game's sums"
            ERR
        ENDIF

        MAC FRULE_TERMS
; FRuleNow: A = the rule the engine runs by, with Z set for Life.
        SUBROUTINE
FRuleNow
        lda flags
        and #FL_TITLE
        bne .life
        lda optR
        rts
.life   lda #0
        rts

; Each rule's terms. In: s0, tX the cells, fg1 to fg4. Out: A, the new
; cells. "Born" and "survives" count neighbours.

; Maze, B3/S12345: g1.(a|s) ^ g2.s.~a ^ g3.a.s ^ g4.a.~s
FRMaze  lda tX
        and s0
        and fg3
        sta tA
        lda s0
        eor #$FF
        and tX
        and fg4
        eor tA
        sta tA
        lda tX
        eor #$FF
        and s0
        and fg2
        eor tA
        sta tA
        lda tX
        ora s0
        and fg1
        eor tA
        jmp FRuleBack

        ENDM

        MAC FRULE_MORE
; Walled Cities, B45678/S2345: (g1^g3).a.s ^ g2.~(a.s) ^ g4.(a^s)
FRCity  lda tX
        eor s0
        and fg4
        sta tA
        lda tX
        and s0
        sta t1
        eor #$FF
        and fg2
        eor tA
        sta tA
        lda fg1
        eor fg3
        and t1
        eor tA
        jmp FRuleBack
; Coral, B3/S45678: g1.s.~a ^ g2.s ^ g3.a.~s
FRCoral lda s0
        eor #$FF
        and tX
        and fg3
        sta tA
        lda s0
        and fg2
        eor tA
        sta tA
        lda tX
        eor #$FF
        and s0
        and fg1
        eor tA
        jmp FRuleBack

; Day and Night, B3678/S34678: g1.s.~a ^ g2.(a|s) ^ g3.~(a.s) ^ g4.(a^s)
FRNight lda tX
        eor s0
        and fg4
        sta tA
        lda tX
        and s0
        eor #$FF
        and fg3
        eor tA
        sta tA
        lda tX
        ora s0
        and fg2
        eor tA
        sta tA
        lda tX
        eor #$FF
        and s0
        and fg1
        eor tA
        jmp FRuleBack

; Seeds, B2/S: (g1^g2).~a.~s
FRSeeds lda tX
        ora s0
        eor #$FF
        sta tA
        lda fg1
        eor fg2
        and tA
        jmp FRuleBack

; FRule: row X by the rule in A, 1 to FRULES-1. Returns with X as it was.
; X counts the bytes of the row and Y is the grid's offset.
        SUBROUTINE
FRule
        tay
        lda FRuleLo-1,y
        sta frp
        lda FRuleHi-1,y
        sta frp+1
        txa
        tay
        ldx #0
.b      lda hA,x                ; bit 0 of T, and the carry out of it
        eor hC,x
        sta t1
        eor hB,x
        sta s0
        lda hA,x
        and hC,x
        sta tA
        lda t1
        and hB,x
        ora tA
        sta tA                  ; the carry, worth 2
        eor hB+FW,x
        sta tr                  ; one of the carry and the row below's 2
        lda tA
        and hB+FW,x
        sta ts                  ; both
        lda hA+FW,x
        eor hC+FW,x
        sta tp                  ; one of the row above's 2 and this row's
        lda hA+FW,x
        and hC+FW,x
        sta tq                  ; both
        and ts
        sta fg4                 ; k = 4
        lda tq
        ora ts
        sta tA                  ; a pair with both
        lda tp
        and tr
        ora tA
        sta fg2                 ; k >= 2
        lda tp
        ora tr
        sta t1                  ; a pair with one
        ora tA
        sta fg1                 ; k >= 1
        lda t1
        and tA
        ora fg4
        sta fg3                 ; k >= 3
        lda FG_R,y
        sta tX                  ; the cells as they are
        jmp (frp)
FRuleBack
        sta FG_W,y
        iny
        inx
        cpx #FW
        bne .b
        tya
        sec
        sbc #FW
        tax
        rts

; in the order of the settings' RULE, from 1
FRuleLo .byte <FRMaze,<FRCity,<FRCoral,<FRNight,<FRSeeds
FRuleHi .byte >FRMaze,>FRCity,>FRCoral,>FRNight,>FRSeeds
        IF FRuleHi-FRuleLo != FRULES-1
            ECHO "FRule's table and FRULES disagree"
            ERR
        ENDIF
        ENDM
