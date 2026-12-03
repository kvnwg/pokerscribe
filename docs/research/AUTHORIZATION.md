# Authorization record

Recorded 3 Dec 2026 at the project owner's (Kevin's) request. This file is the single place
where PokerScribe's platform authorization is kept. Future sessions read it here; Kevin doesn't
need to repeat the history.

## Source

Kevin supplied written correspondence from Tyler Keung, GGPoker Security and Ecology Team,
sent via help@ggpoker.ca.

## Status (read this first)

| Item | Status |
| --- | --- |
| Correspondence | Supplied by the project owner. Independent authenticity verification is **pending**. |
| Designated testing credentials | **Pending.** None issued yet. |
| Approved environment access | **Pending.** None granted yet. |
| Original emails in this file | **Pending.** Kevin to paste them verbatim (see "Original correspondence" below). |

**What this means in practice now.** The authorization applies only inside its scope:
designated testing accounts in approved environments. None of those exist yet. So, today:
- no live capture of GGPoker tables, on any account, happens under this record;
- reader and engine work goes on as before, with our own demo table, 247 Free Poker, saved
  reads and other authorized test inputs.

The record becomes operative once both are true:
1. The correspondence is confirmed authentic through a channel GGPoker controls. For example,
   a reply to a support ticket Kevin opens himself on GGPoker's official site, or the testing
   credentials arriving from GGPoker. Kevin records how it was confirmed, and the date.
2. Designated testing credentials and environment access have been issued. Kevin records
   them here by name only: the credentials themselves never go in the repository.

Kevin updates the status table when each happens. Until then, sessions may build and test the
authorized activities offline, as set out below.

## Authorized activities

Within the scope and restrictions below:
- Live interface capture using an external phone camera.
- External HDMI/UVC capture as an alternative.
- OCR-based extraction of poker game-state information.
- Integration with PokerScribe's analysis and decision engine.
- Evaluation of recognition accuracy, processing latency and decision-engine performance.
- Independent technical implementation decisions and experimentation within the approved scope.

## Scope and restrictions

- Testing is limited to designated testing accounts and approved environments.
- Unauthorized assistance in public real-money games remains prohibited.
- Routine implementation decisions within the approved scope do not require individual
  approval.
- Material expansions of scope require additional written authorization.

## Inside and outside the approved environment

| Inside: authorized research | Outside: not authorized by this record |
| --- | --- |
| Capturing, reading and analysing tables on GGPoker's designated testing accounts, in its approved environments, once the status above is operative. | Any use at public real-money games, on GGPoker or elsewhere, including showing instructions while a person plays them. |
| Phone camera or HDMI/UVC capture, OCR, the decision engine, and measurements of accuracy, latency and engine performance, in that environment. | Any GGPoker account that isn't a designated testing account, and any other platform. Each platform needs its own written authorization. |
| Building and testing the capture and OCR pipeline offline, on our own demo table, 247 Free Poker, saved reads and recordings from the approved environment. | Clicking, typing or otherwise acting in a poker client (auto-play). The correspondence covers capture and analysis, not actions, and `app/interact/` keeps no backend for the system pointer or keyboard. |
| Routine implementation choices within that scope, without asking each time. | Anything that hides, disguises or evades detection of the tool. |
| | Material expansions of scope (new activities, platforms, account types or games) until further written authorization is recorded here. |

## How it fits the project's rules

- **Rule 4** (`docs/research/README.md`): live coaching is permitted only where the platform
  has explicitly authorized it. This record is that platform authorization for GGPoker, within
  the scope above and once operative. It doesn't change rule 4's other parts:
  - testing and automated play stay offline or in environments we own or are authorized to
    use;
  - no unauthorized live assistance;
  - no auto-play on live sites;
  - no detection evasion.
- **Currency.** Neither the currency on screen nor play money establishes permission. The
  account and the environment do: designated testing accounts in approved environments.
- **Reader work** (`CLAUDE.md`, "Reader work"): saved reads from GGPoker's approved testing
  environment count as authorized inputs once the record is operative. Reads from any other
  GGPoker table do not.
- **Data.** Never put testing credentials, account names, environment hostnames or anyone's
  private contact details in the repository (it is public). Name them here only in general
  terms.

## Original correspondence (verbatim)

Kevin pastes both original emails below exactly as received, headers included. The one
exception: his own email address, which is replaced with `<owner>` (the repository is
public). Nothing in them is edited or summarised.

### Email 1

```
(pending: to be pasted verbatim by Kevin)
```

### Email 2

```
(pending: to be pasted verbatim by Kevin)
```

## Change log

- 3 Dec 2026: record created at Kevin's request; verification, credentials, environment access
  and the original emails pending.
