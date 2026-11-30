# Poker platforms: what each allows, and the order we support them

Written 30 Nov 2026 for rule 4a to 4f (`README.md`), updated 1 Dec 2026. Covers the 19 platforms Kevin listed.

## Status of this file

Updated 1 Dec 2026 from official operator pages read on 30 Nov 2026 (a research pass of about 40
fetches and searches). Each finding has a status:

- **verified**: the official page was fetched and the quote comes from it;
- **official snippet**: the text is a search excerpt of a page on the operator's own domain that
  was not opened (blocked, 403 or not fetched): treat as not yet verified;
- **third-party only**: news or affiliate sites only: unverified;
- **not found**: nothing on the official pages reached.

Quotes were extracted by a summarising fetcher: check the exact wording on the page before relying
on any of them. Nothing here is legal advice, and terms change (GGPoker's changed in October 2026).

**The main finding: no operator page read says anything explicit about recording or screenshotting
your own play** (question a), for or against. Several ban screen-*sharing* or remote-desktop
software (GGPoker, Natural8, WPT Global, partypoker), two allow delayed *streaming* (PokerStars,
ACR), and one search excerpt (Unibet's poker rules) mentions detecting "screen capture techniques"
among prohibited programs. Rule 4a needs the platform's terms to allow the workflow, so where the
terms are silent the honest status is **unclear: ask the operator in writing** before footage of
that platform is used beyond our own testing.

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

## Per-platform record

(a) recording or screenshotting your own play, (b) your own hand histories, (c) third-party
analysis of your own hands after the session, (d) real-time assistance (always prohibited here,
rule 4e; listed for context).

| Platform | (a) Recording own play | (b) Hand histories | (c) Analysis after the session | (d) Real-time help | Sources |
| --- | --- | --- | --- | --- | --- |
| GGPoker | not found; screen-sharing banned (third-party reports of a "Screen Guard") | not found officially (PokerCraft download: third-party only) | verified, restrictive: "The sole permitted use for importing hand histories is to track one's own gameplay and results"; third-party tools to import or convert hand histories "strictly prohibited"; HUD and tracker ban from 15 Oct 2026 (third-party only) | verified: prohibited | ggpoker.com/network/security-ecology-policy/ (version 20261029) |
| Natural8 (GGNetwork) | not found; screen-sharing for advantage banned | not found | verified (2021 page): "prohibits the use of any 3rd party tools to datamine or import hand histories" | verified: prohibited | brazil.natural8.com/legal/security-ecology-policy |
| PokerStars | verified: live streaming is not hole-card sharing; recording not addressed | verified: play-money histories not stored; real-money archive requests: official snippet ("Get Hand History", 100 hands a request) | verified: not addressed for trackers; equity and GTO tools allowed with no tables open | verified: prohibited ("real-time advice") | pokerstars.com/poker/room/prohibited/, pokerstars.com/help/articles/hh-pm-older-7-days/ |
| WPT Global | not found; screen-sharing and screen scrapers banned | not found (bans sharing hands not played on your own account) | official snippet (blog): off-table study tools legitimate | verified: decision aids and HUDs banned | wptglobal.com/terms-and-conditions |
| ACR Poker | verified: streaming with a 15-minute delay allowed; ACR may ask for a recorded session for verification | official snippet: saved locally | verified but conflicting: trackers on your own histories allowed (4.1.3), yet "any tool ... ACR Poker has not developed" prohibited (4.3.0) | verified: prohibited | acrpoker.eu/security/ |
| 888poker | not found | verified: "All your played hands history can be saved in text files on your hard drive" | verified: "import your hands to external software to analyze your game" | not found | 888poker.com/poker-software/features/ |
| partypoker | verified: screen-sharing and remote access prohibited; recording not mentioned | verified: download from MyGame, opponents anonymised | verified: HM3, HM2, PT4 permitted; "analyse your gameplay data, not opponents'" | verified: prohibited | partypoker.com/en/poker/p/safer-poker |
| CoinPoker | not found | not found | official snippet: trackers prohibited in connection with play, allowed "for personal study" | not found | coinpoker.com/third-party-tools/ (403) |
| Ignition Casino | not found | official snippet: download, full histories 24 h after the session | official snippet: third-party software to track progress allowed afterwards | official snippet: external assistance banned | ignitioncasino.eu (not fetched) |
| Bovada Poker | not found | official snippet: complete histories 24 h after the session | official snippet: import into a tracker afterwards | official snippet: banned | bovada.lv (not fetched) |
| BetOnline Poker | not found | official snippet: a help article on reviewing hand history | official snippet: trackers on your own play's information; unlisted software prohibited | official snippet: real-time solvers banned | help.betonline.ag (403) |
| Unibet Poker | official snippet, unverified: rules mention detecting "screen capture techniques" | official snippet: PlayCheck, 90 days, text export | official snippet: "no 3rd party software is allowed" | official snippet: banned | Unibet Poker Rules v3.0 PDF (unreadable) |
| Winamax | not found | official snippet: saved locally | verified: personal statistics and history software allowed (HM, PT); solvers banned | verified: banned | winamax.fr/cgu-poker |
| PokerBros | not found | not found | not found | official snippet: solvers and automation banned in game | pokerbros.net (empty page) |
| ClubGG | not found | not found | not found | verified: automation banned (RTA not named) | clubgg.com/poker-terms-of-service (17 Jun 2026) |
| PPPoker | not found | not found | not found | official snippet: unapproved third-party software banned | pppoker.net (search only) |
| BetMGM Poker | not found | official snippet (blog): hand histories to review your own hands | not found | not found | poker.betmgm.com blog |
| WSOP Online | not found | verified: hand history stored on your device can be turned off; official snippet: one request a month | not found (bans exchanging opponents' histories) | verified: AI aids banned | wsoponline.com/legal/terms-conditions-nv/ (14 Apr 2026) |

Software: WSOP Online's terms name only an unnamed "Company's licensor"; ClubGG is "operated by
NSUS Group Inc."; BetMGM's provider was not found. The family column above stays to be confirmed.

What this means for rule 4a, per platform (to confirm with each operator):

- **Closest to permitted** (post-session analysis of your own hands documented as allowed):
  888poker, partypoker, Winamax (trackers), PokerStars (study tools away from the tables),
  Ignition and Bovada (snippets only). Recording itself is still unaddressed on all of them.
- **Restrictive or conflicting**: GGPoker and Natural8 (third-party hand-history import tools
  prohibited; whether OCR of a recording counts is not stated), ACR (two clauses conflict), Unibet
  ("no 3rd party software"; screen capture mentioned), CoinPoker (personal study only).
- **Nothing found**: PokerBros, ClubGG, PPPoker, BetMGM, WSOP Online (beyond hand-history storage).

Pages that failed: several ggpoker.com paths (404), pokerstars.eu (not reachable from the session),
coinpoker.com, help.betonline.ag and help.nv.wsop.com (403), the Unibet rules PDF (unreadable),
pokerbros.net (empty).

## Compatibility roadmap (order of work)

**No platform is supported yet: the reader has not been tested on a single permitted picture of
any of these 19 clients.** Support is claimed per interface only when its folder of labeled
pictures has a score in the accuracy report (`python -m pokerscribe_vision report`) and an
interface profile calibrated on those pictures (`vision/profiles/`, `verified` filled in).

Order: where the terms are closest to allowing post-session analysis first (rule 4a is the gate
on the material), then by how many brands share one client.

1. **Done:** our drawn tables (14 layouts, plus the `scaled` and `wild` benchmark suites), 247
   Free Poker, six outside screenshots read by eye. Calibration, correction and per-interface
   reports work (`VISION_ENGINE.md`, "Interface profiles").
2. **Confirm in writing** with the operators (one email each): 888poker, partypoker, PokerStars,
   Winamax: is recording your own play and analysing the recording afterwards allowed?
3. **First real material** from those, as Kevin supplies it: 20 to 50 pictures per client,
   labeled in the viewer (Correct tab, Save as fixture), calibrated, scored. Hold out one client
   entirely to judge on.
4. **Then** PokerStars' other table themes, Ignition and Bovada (one client, two brands), ACR
   once its two clauses are clarified, the club apps (PokerBros, ClubGG, PPPoker) once their
   terms are found.
5. **GGPoker and Natural8**: their policy restricts third-party hand-history tools and changed in
   October 2026; ask GGNetwork before using any footage of them.
6. **Per platform gate:** terms confirmed (this file), consent recorded, pictures labeled and
   checked by a person, a profile calibrated, accuracy report numbers, and a held-out set.
