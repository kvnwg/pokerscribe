### Geometry (G against A)

  - benefit, phone-nominal: incorrect upper 98.75% +0.17, correct lower 98.75% -0.50: no
  - benefit, phone-hard: incorrect upper 98.75% +0.11, correct lower 98.75% +1.98: yes
  - no harm, phone-nominal incorrect: upper 95% +0.12 against +0.10 point: FAIL (lack of precision: the estimate is within the tolerance); estimate -0.01 (SE 0.08)
  - no harm, phone-nominal correct: lower 95% -0.33 against -0.50 point: pass; estimate +0.20 (SE 0.35)
  - no harm, phone-hard incorrect: upper 95% -0.01 against +0.10 point: pass; estimate -0.32 (SE 0.19)
  - no harm, phone-hard correct: lower 95% +2.27 against -0.50 point: pass; estimate +3.09 (SE 0.50)
  - **verdict: does not earn its place**

### Tone table (T against G)

  - benefit, phone-nominal: incorrect upper 98.75% +0.86, correct lower 98.75% -7.40: no
  - benefit, phone-hard: incorrect upper 98.75% +0.52, correct lower 98.75% -28.62: no
  - no harm, phone-nominal incorrect: upper 95% +0.76 against +0.10 point: FAIL (harm: the estimate itself is past the tolerance; so is the other 95% bound, +0.26); estimate +0.51 (SE 0.15)
  - no harm, phone-nominal correct: lower 95% -6.73 against -0.50 point: FAIL (harm: the estimate itself is past the tolerance; so is the other 95% bound, -3.36); estimate -5.08 (SE 1.03)
  - no harm, phone-hard incorrect: upper 95% +0.37 against +0.10 point: FAIL (lack of precision: the estimate is within the tolerance); estimate -0.07 (SE 0.27)
  - no harm, phone-hard correct: lower 95% -27.19 against -0.50 point: FAIL (harm: the estimate itself is past the tolerance; so is the other 95% bound, -20.10); estimate -23.63 (SE 2.16)
  - **verdict: does not earn its place**

### Gate (B against T)

  - benefit, phone-nominal: incorrect upper 98.33% +0.00 (estimate +0.00): no
  - benefit, phone-hard: incorrect upper 98.33% +0.00 (estimate +0.00): no
  - benefit, bad: incorrect upper 98.33% -0.67 (estimate -0.96): yes
  - no harm, refusals on phone-nominal: 0/1325 (0.00%) against 5%: pass
  - no harm, phone-nominal incorrect: upper 95% +0.00 against +0.10 point: pass; estimate +0.00 (SE 0.00)
  - no harm, phone-hard incorrect: upper 95% +0.00 against +0.10 point: pass; estimate +0.00 (SE 0.00)
  - coverage, phone-nominal: refuses 0/1325, under 1%: not tested
  - coverage, phone-hard: refuses 0/1325, under 1%: not tested
  - coverage, bad: refused 1311/1325; incorrect through T on refused 0.96% against accepted 0.00%: pass
  - **verdict: earns its place**
