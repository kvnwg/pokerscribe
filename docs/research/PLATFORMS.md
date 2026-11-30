# Poker platforms: what each allows, and the order we support them

Written 30 Nov 2026 for rule 4a to 4f (`README.md`). Covers the 19 platforms Kevin listed.

## Status of this file: nothing here is verified yet

The web searches run on 30 Nov returned only redesign articles and reviews, not terms of service
or support pages. Everything below the "Known" column is **unverified**: general knowledge of how
the industry works, written down so it can be checked, not relied on. Rule 4a needs the platform's
terms to allow recording your own play and analysing it afterwards, so **no platform counts as
cleared until its row says "checked" with the page and the date**. Until then only our own drawn
tables, Kevin's 247 Free Poker reads and footage the player supplies with consent (and Kevin has
checked the terms for) are used.

How to check one platform (about 20 minutes each): read its terms of service, its "fair play" or
"prohibited software" page and its hand-history page; record the URLs and the dates in the row;
note separately (a) recording or screenshotting your own play, (b) exporting or requesting hand
histories, (c) analysing them with third-party tools afterwards, (d) any rule against real-time
assistance (always prohibited here anyway, rule 4e).

## The 19, grouped by software (one reader fix often serves a whole family)

| Family | Platforms | Operator | Client look-alike? (to confirm) |
| --- | --- | --- | --- |
| GGNetwork | GGPoker, Natural8 | GGNetwork | same client, different brand and region |
| PokerStars | PokerStars | Flutter Entertainment | one client, many skins and table themes |
| WPT Global | WPT Global | WPT Global | own client |
| Winning Poker Network | ACR Poker | Winning Poker Network | own client |
| 888 | 888poker | 888 Network | own client |
| Entain | partypoker | Entain | own client |
| CoinPoker | CoinPoker | CoinPoker | own client (crypto) |
| PaiWangLuo (Merge-style) | Ignition Casino, Bovada Poker | PaiWangLuo Network | same software, different skin |
| Chico | BetOnline Poker | Chico Poker Network | own client |
| Unibet | Unibet Poker | Unibet | own client or network software |
| Winamax | Winamax | Winamax | own client |
| Club apps | PokerBros, ClubGG, PPPoker | club-based | private clubs; different games and table styles |
| US regulated | BetMGM Poker, WSOP Online | BetMGM, Caesars | believed to run on a network's software (Entain / 888); confirm |

## Per-platform record (fill in as checked)

Columns: recording own play, hand-history export, third-party analysis, status. All start as
"unverified".

| Platform | Recording own play | Hand-history export | Third-party analysis | Status |
| --- | --- | --- | --- | --- |
| GGPoker | unverified | unverified | unverified | not checked |
| PokerStars | unverified | unverified | unverified | not checked |
| WPT Global | unverified | unverified | unverified | not checked |
| ACR Poker | unverified | unverified | unverified | not checked |
| 888poker | unverified | unverified | unverified | not checked |
| partypoker | unverified | unverified | unverified | not checked |
| CoinPoker | unverified | unverified | unverified | not checked |
| Ignition Casino | unverified | unverified | unverified | not checked |
| Bovada Poker | unverified | unverified | unverified | not checked |
| BetOnline Poker | unverified | unverified | unverified | not checked |
| Unibet Poker | unverified | unverified | unverified | not checked |
| Winamax | unverified | unverified | unverified | not checked |
| PokerBros | unverified | unverified | unverified | not checked |
| ClubGG | unverified | unverified | unverified | not checked |
| PPPoker | unverified | unverified | unverified | not checked |
| Natural8 | unverified | unverified | unverified | not checked |
| BetMGM Poker | unverified | unverified | unverified | not checked |
| WSOP Online | unverified | unverified | unverified | not checked |

Two things hold whatever a row says: a platform that allows analysis afterwards still prohibits
real-time help (4e), and a platform's hand-history export, where allowed, is a better source of
truth for scoring the reader than our own hand-written truth files.

## Compatibility roadmap (order of work)

Order is by reader work saved, not by what is allowed; permission is a gate on the material, not
on the engineering (the reader can be built on drawn tables first).

1. **Done:** our drawn tables (many layouts), 247 Free Poker, six outside screenshots read by eye.
2. **Layout features to draw on our generator** (see `PLATFORM_LAYOUTS.md`): so each family is a
   combination of known variations before a real picture is needed.
3. **First real material:** the permitted pictures Kevin supplies, one family at a time, starting
   with the family he plays most; each gets a truth file and a benchmark line.
4. **Family order proposal** (largest reader payoff first): GGNetwork (2 brands), PokerStars,
   PaiWangLuo (2 brands), club apps (3 brands, one table style each), then the single-brand clients.
5. **Per platform gate:** row "checked" above, a consented picture set in the private image set,
   truth checked by a person, a held-out family, benchmark numbers in `runs/vision/`.
