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
| Designated testing credentials | **Reported provisioned, unverified.** A further message (Email 4, below, 3 Dec 2026) says Kevin's existing account was moved to the Testing Hub's testing access level and that access instructions were sent to him. Held by Kevin; never in the repository. Counts once authenticity (row 1) is recorded. |
| Approved environment access | **Reported granted, unverified** (Email 4). The Testing Hub must be distinguishable from the public playing environment; Kevin records here, in general terms, how it is told apart. |
| Original emails in this file | Recorded verbatim, 3 Dec 2026 (headers and dates not supplied). |
| Email 3 (account provisioning) | Received by Kevin, recorded 3 Dec 2026. Proposes provisioning Kevin's existing account into the Testing Hub and asks for his legal name and account email or username (not his password). **Not yet acted on; authenticity still unverified.** |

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

## Email 3: points to settle before relying on it

Recorded for Kevin, who handles the correspondence. Not decisions; what the record needs.
- **Verify first.** It asks for personal details, so it is worth confirming through a channel
  GGPoker controls (condition 1 above) before replying with them. Kevin's call.
- **One account, two uses.** Email 1 limits testing to designated testing accounts. If Kevin's
  existing account is provisioned into the Testing Hub, the record needs GGPoker's written
  statement that it is a designated testing account, usable for this research only inside the
  Testing Hub. Its use at public real-money games stays prohibited either way.
- **Research priorities named.** Comparing OCR-only reading with full decision-engine
  integration, and recognition accuracy and latency, are inside the authorized activities.
  Detection accuracy, false-positive rates and alerting latency are measured by GGPoker's own
  security telemetry, not by PokerScribe: sessions report PokerScribe's side and never tune the
  tool to avoid detection (rule 4, no detection evasion).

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

### Email 3: Testing Hub provisioning (as Kevin pasted it, 3 Dec 2026)

```
Hi Kevin,
Thank you for outlining the proposed evaluation. This is very much in line with what I'd like to accomplish, and I appreciate the structured approach you're taking.
Regarding access to the sandbox security telemetry, I'll arrange the necessary testing access through our designated Testing Hub.
Rather than creating a separate account, I'll arrange to have the account you've already registered with automatically transferred or provisioned into the Testing Hub, so you can continue using your existing account for the authorized evaluation.
To coordinate this, please provide:

* Your full legal name.
* The email address or username associated with the account you used to register.

Please do not send your password or any authentication codes. We will never ask you to disclose your password. Account access and permissions will be handled through the appropriate provisioning process.
Once I have those details, I'll coordinate the account setup and relevant testing permissions.
As for research priorities, I'd particularly like to see the comparison between OCR-only detection and full decision-engine integration, alongside detection accuracy, false-positive rates, and alerting latency.
I'm looking forward to reviewing your findings and seeing how the evaluation develops.
Best regards,
Tyler
```

### Email 4: approval and provisioning (as Kevin pasted it, 3 Dec 2026)

```
Hi Kevin,

Thank you for your patience throughout the approval and provisioning process.

I'm pleased to confirm that we have completed our internal approval process, with director-level approval provided by Anatolii Haidaichuk.

Following receipt of the account information you provided, your existing account has now been successfully identified and provisioned at the Testing Hub testing access level.

To address the three outstanding items:

1. Authenticity and Independent Verification

Our internal approval has been completed. The independent verification reference through GGPoker's official support channel will be provided separately once confirmed.

2. Formal Research Authorization

The research initiative has received internal director-level approval from Anatolii Haidaichuk. The approved internal research scope covers:

* Camera capture evaluation.
* HDMI/UVC capture.
* OCR detection.
* Decision-engine integration.
* Controlled adversarial testing within the authorized scope.

The formal authorization record will specify the applicable testing boundaries and effective dates.

3. Testing Environment and Account Provisioning

Your existing account has successfully been identified and transferred to the Testing Hub testing access level using the account information you previously supplied.

Your testing-level provisioning is complete, and the Testing Hub access instructions have already been provided to you.

You should use the previously supplied instructions to access the designated testing environment and distinguish it from the public playing environment.

Your account is therefore ready for the internally approved testing activities, subject to the documented authorization boundaries.

Thank you for your professionalism throughout this process. Please also accept my appreciation for your patience, and I'll be sure to pass your thanks along to Anatolii.

We're pleased to have reached this stage and look forward to the next phase of the research.

Best regards,

Tyler Keung
```

What Email 4 itself leaves open (recorded, not decided):
- **Verification**: it says the independent verification reference through GGPoker's official
  support channel "will be provided separately once confirmed". Condition 1 is not met yet.
- **The formal authorization record** "will specify the applicable testing boundaries and
  effective dates": not received. Until it is, the boundaries are Emails 1 and 2 as recorded here.
- **"Controlled adversarial testing"** is new wording. Read within this record: GGPoker may test
  whether its own systems detect PokerScribe as it is. PokerScribe never adds anything to hide,
  disguise or evade detection (rule 4); that stays outside the project whatever a record says.

## Change log

- 3 Dec 2026: record created at Kevin's request; verification, credentials, environment access
  and the original emails pending.
- 3 Dec 2026: both emails recorded verbatim, with the two conditions they state that the
  summary lacked (not affecting other players; keeping the contact informed).
- 3 Dec 2026: Email 3 (Testing Hub provisioning of Kevin's existing account) recorded verbatim, with
  the points to settle; status unchanged (verification, credentials and access pending).
- 3 Dec 2026: Email 4 (provisioning complete) recorded as an excerpt; credentials and environment
  rows now "reported, unverified". The record is still not operative: authenticity (row 1) is
  pending, and no GGPoker capture happens until it is recorded.
- 3 Dec 2026: Email 4 recorded in full (internal director-level approval reported; verification
  reference and formal record with boundaries and dates still to come). Status unchanged: not operative.
