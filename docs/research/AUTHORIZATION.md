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
| Original emails in this file | Recorded verbatim, 3 Dec 2026 (headers and dates not supplied). |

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

Kevin calls the approved testing environment the **GGPoker Testing Hub** (3 Dec 2026). The
engineering plan that works within this record is `CAPTURE_REQUIREMENTS.md` (the one camera
plan since 3 Dec 2026; `CAMERA.md` points there); its restricted parts are listed in its
section 2 (R-a to R-d). Environment identity can't be established from pixels: a live session
with an operator profile also needs Kevin's written per-session attestation, kept in the local
sandbox profile (its section 11), never in the repository.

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
- The software must not affect other players (Email 1).
- Keep the GGPoker contact informed of significant developments, unexpected findings, and any
  proposed change that would materially expand the original scope (Email 2). Sessions flag
  these to Kevin; Kevin does the informing.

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

Both emails as Kevin pasted them on 3 Dec 2026, unedited. Kevin gave the titles (in the
headings). Headers (sender address, date) were not supplied; add them here if available, with
Kevin's own address replaced by `<owner>` (the repository is public).

### Email 1: Initial Research Authorization

```
Hello Kevin,
Following our review of your proposed PokerScribe research project, we grant permission to conduct controlled technical testing involving the GGPoker interface, subject to the conditions outlined below.
The authorized testing activities include:

* Capturing live frames of the GGPoker interface using an external phone camera.
* Extracting poker game-state information using optical character recognition (OCR).
* Integrating the camera-based OCR system with PokerScribe's poker analysis and decision engine.
* Evaluating recognition accuracy, processing latency, and decision-engine performance.

This authorization applies exclusively to designated testing accounts and approved testing environments. The software must not provide unauthorized assistance in public real-money games or affect other players.
Any activities outside this scope require additional written approval.
Regards,
Tyler Keung
Security and Ecology Team
GGPoker
```

### Email 2: Extended Authorization and Technical Autonomy

```
Hi Kevin,
Thank you for following up and for taking the time to clarify these details.
Having reviewed the progress so far, along with the roadmap and proposed approach you presented, I'm comfortable giving you a substantial degree of autonomy in carrying out the project.
Regarding access, let's coordinate the necessary credentials and permissions for the designated testing accounts and approved environments. I'll ensure you have the access needed to execute the roadmap without unnecessary delays or administrative overhead.
Regarding the external HDMI/UVC capture device, I'm comfortable extending the authorization to include its use as an alternative to a phone camera, provided it serves the objectives of the project and remains subject to the same testing restrictions and approved scope.
I want you to have the flexibility to make technical decisions, explore approaches, and carry out the planned work independently. You do not need to seek approval for every routine implementation decision. Just keep me informed of significant developments, unexpected findings, or any proposed changes that would materially expand the original scope.
I appreciate the work you've put into this, and I'm looking forward to seeing what you accomplish as we move into the next phase.
Best regards,
Tyler
```

## Change log

- 3 Dec 2026: record created at Kevin's request; verification, credentials, environment access
  and the original emails pending.
- 3 Dec 2026: both emails recorded verbatim, with the two conditions they state that the
  summary lacked (not affecting other players; keeping the contact informed).
