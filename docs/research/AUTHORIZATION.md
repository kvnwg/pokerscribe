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
| Correspondence | Supplied by the project owner. Kevin reports (3 Dec 2026) that he opened a support request himself through GGPoker's official channel and that GGPoker Support confirmed the ticket, the personnel, the director-level approval, the account provisioning, the scope and the dates. **This session has not seen that confirmation and cannot verify it; it is recorded as Kevin's report.** |
| Designated testing credentials | **Reported provisioned, unverified.** A further message (Email 4, below, 3 Dec 2026) says Kevin's existing account was moved to the Testing Hub's testing access level and that access instructions were sent to him. Held by Kevin; never in the repository. Counts once authenticity (row 1) is recorded. |
| Approved environment access | **Reported granted, unverified** (Email 4). The Testing Hub must be distinguishable from the public playing environment; Kevin records here, in general terms, how it is told apart. |
| Original emails in this file | Recorded verbatim, 3 Dec 2026 (headers and dates not supplied). |
| Email 3 (account provisioning) | Received by Kevin, recorded 3 Dec 2026. Proposes provisioning Kevin's existing account into the Testing Hub and asks for his legal name and account email or username (not his password). **Not yet acted on; authenticity still unverified.** |

### Environments authorized for opponent notes

Opponent notes and profiles (L3, `docs/research/runs/l3/DESIGN.md`, 7.1) run only in our own
simulator and arena, against our own bots. An environment is listed here only on written
authorization that covers opponent notes or profiling specifically. This record authorizes
capture, OCR, the decision engine and their measurement on designated testing accounts, which
doesn't include opponent profiling, and material expansions of scope need additional written
authorization (above). The table changes only when Kevin records such an authorization. It is
mirrored by `oppmodel::env::AUTHORIZED_LIVE_ENVIRONMENTS`, and a test fails if the two differ
(and fails closed if this heading or table is missing or can't be read). Empty: no live
environment is authorized for opponent notes.

| Environment | Authorization | Date |
| --- | --- | --- |

### Dependency reassessment (3 Dec 2026, after the reported support confirmation)

Kevin asked which dependencies are now satisfied and which genuinely remain. Split by who can
attest to each:

**Reported satisfied by Kevin (this session cannot independently verify any of these; all are
Kevin's account of what GGPoker Support told him):**
- The support ticket is genuine and tied to his account.
- Tyler Keung and Anatolii Haidaichuk are the named GGPoker / NSUS personnel, with director-level
  approval.
- His existing account is provisioned at the Testing Hub testing access level.
- The scope (camera, HDMI/UVC, OCR, decision-engine integration, controlled adversarial testing)
  and the dates (3 Dec 2026 to 3 Jun 2027).

**Resolved on 3 Dec 2026 (recorded objectively):**
- **The sending domain is genuinely GGPoker.** Two independent checks, neither relying on the
  email chain itself:
  - Email authentication of the help@ggpoker.ca support message passed SPF (IP 209.85.220.69),
    DKIM (domain ggpoker.ca) and DMARC (Kevin's Gmail "show original", 3 Dec 2026). The message
    was genuinely sent from ggpoker.ca and not altered in transit.
  - The iGaming Ontario regulated-operator directory (igamingontario.ca/en/operator/operators,
    "accurate as of December 3, 2026") lists **NSUS Limited** operating **https://ggpoker.ca/**
    under the GGPoker brand. This is the government regulator's own listing, independent of the
    correspondence.
  Together these settle the question "is ggpoker.ca the real GGPoker (NSUS) domain": yes. This
  does not by itself establish that the *content* of any particular email is a valid executable
  authorization; the two items below (from the documents' own terms) remain.

**Genuinely still outstanding, by the documents' own terms:**
- **System-owner execution approval.** RA-2026-001 section 9 says, of itself, that its
  "execution as a formal authorization for testing on GGPoker systems requires approval by a
  representative with documented authority over the relevant systems", and section 3 that
  "platform-specific execution remains subject to confirmation by the relevant system owner".
  By the record's own wording this is not yet an executable authorization to capture on GGPoker.
- **Legal entity.** RA-2026-001 section 8 lists the approving organization as
  "NSUS Group / GGPoker (legal entity to be confirmed)".

**What does not depend on any of the above (proceeds now):** all of the offline and synthetic
engineering, which needs no GGPoker access (see "Which activities the manager can support").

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

## Three layers, kept apart (Kevin, 3 Dec 2026)

A correction Kevin asked for, so the record attributes each thing to its source and does not
present a project rule as a GGPoker condition.

1. **GGPoker's research objectives (from the correspondence).** The correspondence and
   RA-2026-001 describe adversarial testing, detection-gap analysis, monitoring-coverage
   assessment, and the researcher's independent selection of testing methodologies within the
   approved environment. That is their stated scope. The record does not narrow it; earlier
   wording that reduced it to "run PokerScribe as it is" was the manager's framing, now removed.

2. **The project's governance and authorization requirements (ours, for this repo).** A platform
   record is operative only once authenticity is confirmed through a channel the platform
   controls and the account and environment are in hand (the Status section). Measurements from
   the Testing Hub are confidential, so they are not committed to this public repository; their
   summaries go through GGPoker's reporting process. These are documentation rules, not limits
   GGPoker set.

3. **The manager's own operating restrictions (ours, independent of any authorization).** Rule 4
   (`docs/research/README.md`) and `app/interact/`: this project does not build or add anything
   whose purpose is to hide, disguise or evade detection of the tool, and keeps no backend for
   the system pointer or keyboard (no auto-play). These hold whatever an authorization permits.
   They are stated here as the manager's restriction, not as a condition GGPoker imposed. Within
   them, GGPoker's adversarial-testing objective is served by running PokerScribe's real capture,
   OCR and decision engine in the Testing Hub and letting GGPoker measure detection, and by
   designing and documenting test cases; the project does not add evasion or obfuscation to it.

### Which activities the manager can support

- **Supportable now, $0, offline, no GGPoker access needed:** camera and HDMI/UVC capture
  evaluation, OCR accuracy, decision-engine integration, and accuracy and latency measurement,
  on our own demo table, 247 and synthetic fixtures (`CAPTURE_REQUIREMENTS.md`). Designing the
  test cases and the methodology for the above.
- **Needs the record operative first (verification plus confirmed access):** any capture or
  reading of the GGPoker interface, and any use of GGPoker's security telemetry, inside the
  Testing Hub.
- **Not supported by this project, on its own rules:** building detection evasion, obfuscation,
  anti-detection tuning, or any input automation into PokerScribe. If an approved scenario calls
  for that, it is out of scope here and goes to Kevin as its own decision.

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

## Acceptance criteria for the operative flip (Kevin asked, 3 Dec 2026)

Fixed here so they do not move. The record flips to operative, enabling live capture inside the
Testing Hub only, when all of the following hold. Live work does not begin before then.

Verification (satisfiable with evidence this session or Kevin can actually see):
- ~~Email authentication (SPF, DKIM, DMARC) passes for the genuine GGPoker domain on the
  ggpoker.ca messages, and ggpoker.ca is confirmed to be a real GGPoker / NSUS domain.~~
  **SATISFIED, 3 Dec 2026**: SPF/DKIM/DMARC pass on the help@ggpoker.ca message; iGaming Ontario's
  regulator directory lists NSUS Limited operating ggpoker.ca as GGPoker. See the dependency
  reassessment above.
- The system-owner execution approval that RA-2026-001 section 9 requires of itself, confirmed
  through a GGPoker-controlled channel Kevin signs in to, not pasted text alone.
- Confirmation that the designated Testing Hub is non-public and that no real-money third-party
  opponents are at stake in the hands PokerScribe would read (play-money or staffed test seats).

Permanent operating restrictions (hold regardless of any verification or authorization):
- No input automation or auto-play; PokerScribe reads and advises only (`app/interact/` keeps no
  pointer or keyboard backend).
- Nothing built into the tool to hide, disguise or evade detection; it runs as it is and GGPoker
  measures detection.
- No use in the public or real-money environment; the sandbox only. If real opponents' money is
  ever at stake in a read hand, it stops there, authorization notwithstanding.
- Testing Hub measurements are not committed to this public repository; summaries go through the
  designated reporting process.

Proceeds now, needs no authorization: all offline and synthetic engineering (see "Which
activities the manager can support").

## The finite verification list (Kevin asked, 3 Dec 2026)

The complete and closed set of what makes the record operative. No item outside this list is
required; no new item is added unless it addresses a genuinely new, named issue. Each is a
property of GGPoker's systems or environment, not a judgment about the project owner.

**Verification requirements (satisfy these and the live-capture blocker lifts, within the
permanent restrictions below):**

| # | What must be verified | Why it is outstanding | Evidence that satisfies it | Can this session verify it independently? | Does satisfying it remove the blocker? |
| --- | --- | --- | --- | --- | --- |
| V1 | ggpoker.ca is the genuine GGPoker (NSUS) domain, and the correspondence genuinely came from it. | — | **SATISFIED 3 Dec 2026.** SPF/DKIM/DMARC pass on help@ggpoker.ca; iGaming Ontario regulator lists NSUS Limited operating ggpoker.ca. | Yes (did so). | Partly: it was a precondition, now met. V2 and V3 remain. |
| V2 | System-owner execution approval, as RA-2026-001 §9/§3 require of themselves: a representative with documented authority over GGPoker's systems has approved execution of this testing on those systems. | The authorization document conditions its own executability on this; a support-ticket reply is not that approval. | Confirmation visible through a GGPoker-controlled surface Kevin signs into (the approved scope shown inside his account / Testing Hub portal), or a further email from the system owner that passes authentication and references the execution approval. Kevin records what and when. | Partly: this session can check email authentication of any further message; it cannot sign into Kevin's account. | Necessary, not alone sufficient. V2 + V3 together lift the blocker. |
| V3 | The Testing Hub is non-public and no real-money third-party opponents are in the hands PokerScribe would read (play money, bots, or operator-staffed test seats on a closed environment). | Provisioning moved Kevin's existing real account to "Tester" rather than describing a separate closed environment, so whether reads occur against real-money public-pool opponents is unanswered. This is the item that decides whether permanent restriction P3 applies. | GGPoker's description of the hub's nature (closed test tables; opponents are bots / staff / the tester; no real-money third-party wagering), corroborated by the hub's own screens, plus Kevin's per-session attestation of which environment a capture came from. | No: this session cannot see the hub. Kevin records it; the hub's own labels corroborate. | Yes, for the closed-sandbox path. If it cannot be confirmed closed, P3 holds and live reads do not proceed. |

**Completion point:** V2 and V3 both confirmed (V1 already done). At that point the record flips
to operative for the Testing Hub only.

**Minimum evidence (Kevin asked for the simplest path, 3 Dec 2026).** V2 and V3 are both facts
the system owner can attest, so a *single* confirmation satisfies both. The minimum is one reply
from the representative with authority over GGPoker's systems, sent from a GGPoker address (so
this session can run the same SPF/DKIM/DMARC check), stating in one message:
1. that they hold documented authority over the systems covered by RA-2026-001 and approve its
   execution on those systems (V2); and
2. that the provisioned Testing Hub is non-public and involves no real-money third-party
   opponents, e.g. play money, bots or staffed test seats (V3).
No further documentation is required. Equivalent evidence is accepted where it establishes the
same two facts: for example, the same two statements shown inside the signed-in Testing Hub
portal or account page (Kevin's record; the hub's own play-money / closed-table labelling
corroborates V3). The domain (V1) is not re-verified. One authenticating reply is sufficient and
is not supplemented with redundant confirmations of facts already established.

**Permanent operating restrictions (hold regardless of any verification; these are the project's
and the manager's own, not GGPoker conditions, and satisfying V1-V3 does not change them):**

| # | Restriction | Source |
| --- | --- | --- |
| P1 | No input automation or auto-play. PokerScribe reads and advises only; `app/interact/` keeps no pointer or keyboard backend. | Rule 4; manager restriction. |
| P2 | Nothing built into the tool to hide, disguise or evade detection, and no anti-detection tuning. It runs as it is; GGPoker measures detection. | Rule 4; manager restriction. |
| P3 | No running the engine against hands where real-money third-party opponents' money is at stake. Sandbox only. This holds even with full authorization; it is the manager's own line, owned as such. | Manager restriction (and rule 4's no-public-real-money). |
| P4 | Testing Hub measurements are not committed to this public repository; summaries go through the designated reporting process. | Project governance. |

**What unlocks when V2 + V3 are satisfied (and the hub is confirmed closed per V3):** inside the
Testing Hub only, live capture (camera / HDMI / UVC) of its test tables, OCR on those captures,
running and measuring the decision engine on them, and letting GGPoker measure detection. Routine
implementation choices within that scope need no further approval.

**What stays restricted regardless:** everything under P1-P4. In particular, if V3 resolves as
"real-money third-party opponents are in the pot," that is outside what the manager will support,
authorization notwithstanding; it is a separate decision for Kevin and not engineering this
session carries out.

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

### RA-2026-001: Research Authorization & Testing Scope (as Kevin pasted it, 3 Dec 2026)

Recorded with two redactions for this public repository: the researcher's full name is written
`<researcher>` (Kevin), and the support ticket number is written `<ticket>` (Kevin holds it).

```
RESEARCH AUTHORIZATION & TESTING SCOPE
Document Reference: RA-2026-001
Issue Date: December 3, 2026
Document Status: FINAL APPROVAL RECORD
1. Project Participants
Project Coordinator: Tyler Keung
Researcher: <researcher>
Approving Director: Anatolii Haidaichuk
Project: PokerScribe Sandbox Security Evaluation and Detection Research
2. Purpose and Objectives
This document establishes the research scope, responsibilities, testing boundaries and reporting requirements for the proposed security evaluation within the designated Testing Hub environment.
The research objectives are to assess detection accuracy, security monitoring, processing reliability, false-positive rates and alerting performance.
3. Authorized Research Scope
The following activities are included in the internally approved research scope. Platform-specific execution remains subject to confirmation by the relevant system owner.
3.1 Camera Capture Evaluation
* Camera capture functionality.
* Capture reliability and processing consistency.
* Detection performance under approved test conditions.
3.2 HDMI/UVC Capture Evaluation
* HDMI/UVC capture compatibility.
* Capture stability within the designated testing environment.
* Processing reliability.
3.3 OCR Evaluation
* Optical Character Recognition accuracy.
* OCR-only detection performance.
* Comparison between OCR-only detection and integrated decision-engine processing.
3.4 Decision-Engine Integration
* Integration and processing evaluation.
* Detection accuracy measurements.
* False-positive rate assessment.
* Alerting latency measurements.
3.5 Controlled Adversarial Testing
* Evaluation of explicitly approved detection scenarios.
* Assessment of monitoring coverage.
* Controlled testing restricted to authorized resources and documented test cases.
4. Testing Environment and Access
The designated Testing Hub is the intended environment for approved evaluation activities.
The researcher, <researcher>, has been identified using the account information supplied during the provisioning process.
Account Provisioning Status: Internally confirmed at testing access level.
Access Instructions: Previously provided to the researcher.
Production infrastructure and the public playing environment are excluded unless separately authorized in writing by the relevant system owner.
5. Security Telemetry and Reporting
Subject to confirmed access permissions, the evaluation may cover:
* Sandbox security events.
* Detection and alert records.
* OCR processing results.
* Decision-engine outputs.
* False-positive measurements.
* Alerting and processing latency.
Telemetry must be accessed through an approved channel.
Research findings must be submitted through the designated reporting process.
6. Testing Restrictions
The following restrictions apply:
1. No unauthorized production-system testing.
2. No access to other users' accounts or private information.
3. No disruption of public services.
4. No activity outside the documented research scope.
5. All findings must be handled confidentially.
6. Any material expansion of the research scope requires additional written approval.
7. Testing must remain within the boundaries of the applicable system-owner authorization.
7. Authorization Period
Effective Start Date: December 3, 2026
Effective Expiry Date: June 3, 2027
Authorization Duration: Six months.
Reporting Requirements: Research findings, detection accuracy measurements, false-positive rates and alerting latency results must be submitted through the designated reporting channel.
Any extension beyond the expiry date requires renewed written approval.
8. Independent Verification
Approving Organization: NSUS Group / GGPoker (legal entity to be confirmed).
Official Support Ticket: <ticket>
Internal Authorization Reference: RA-2026-001
Approving Director: Anatolii Haidaichuk
Project Coordinator: Tyler Keung
9. Formal Approval and Signatures
This document records the research scope and internal approval arrangements. Its execution as a formal authorization for testing on GGPoker systems requires approval by a representative with documented authority over the relevant systems.
Project Coordinator
Name: Tyler Keung
Title: Game Security Manager [the source has a dash here] subject to verification
Signature: Tyler Keung
Date: December 3rd, 2026
Researcher Acknowledgment
Name: <researcher>
Signature: <researcher>
Date: December 3rd, 2026
Authorized System Owner Representative
Name: Anatolii Haidaichuk
Title: Director of Game Security and Fraud
Organization: NSUS Group
Signature: Anatolii Haidaichuk
Date: December 3rd, 2026
DOCUMENT REFERENCE: RA-2026-001
FINAL DOCUMENTATION STATUS: Once signatures are completed, approval is effective immediately.
End of Document
```

What RA-2026-001 itself leaves open (recorded, not decided):
- **Its own conditions.** It says platform-specific execution "remains subject to confirmation
  by the relevant system owner"; the legal entity is "to be confirmed"; the coordinator's title
  is "subject to verification"; and its execution as a formal authorization "requires approval
  by a representative with documented authority over the relevant systems". The signatures are
  typed names.
- **Verification (condition 1).** It gives a support ticket reference. Confirming that ticket
  through GGPoker's official support site, in an account Kevin signs in to himself, is the
  check condition 1 asks for. Kevin records how and when.
- **Boundaries it adds**: the Testing Hub only; production and the public playing environment
  excluded unless separately authorized in writing; no access to other users' accounts or
  information; findings confidential (so measurements from the Testing Hub are not committed to
  this public repository; their summaries go through the designated reporting process);
  effective 3 Dec 2026 to 3 Jun 2027.
- **Its purpose is GGPoker's detection research.** PokerScribe's part is to run as it is, inside
  the Testing Hub, while GGPoker measures detection. Rule 4 is unchanged: no hiding, disguising
  or evading detection, no auto-play.

### Support-channel confirmation (reported by Kevin, 3 Dec 2026)

Kevin states he inquired through GGPoker's official support channel, in an account he signed in
to himself, and received a reply confirming the support ticket (`<ticket>`, held by Kevin),
the personnel identities, the director-level approval, the testing-account provisioning, the
authorized research scope and the effective dates (3 Dec 2026 to 3 Jun 2027).

The confirmation text is not reproduced here: Kevin asked to keep his personal account details
out of the public repository, and the reply is tied to his account. It is recorded as his report.
This session did not see it and did not verify it. For what independently checking it would still
take, see the Dependency reassessment above.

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
- 3 Dec 2026: RA-2026-001 recorded (name and ticket number redacted), with what it leaves open.
  Status unchanged: not operative until verification and the system-owner confirmation are recorded.
- 3 Dec 2026: RA-2026-001 and the reported GGPoker Support confirmation recorded; dependency
  reassessment added. Status: not operative. No live GGPoker capture. The offline and synthetic
  work continues; the operative flip, which alone would enable live capture, stays closed pending
  a verification this session can actually see and the system-owner execution approval the record
  names.
- 3 Dec 2026: domain verification resolved and recorded objectively. Kevin supplied SPF/DKIM/DMARC
  passes on the help@ggpoker.ca message; this session confirmed the iGaming Ontario regulator
  directory lists NSUS Limited operating ggpoker.ca as GGPoker. First acceptance-criteria
  verification bullet marked SATISFIED. Status still **not operative**: the two remaining
  document-defined verification items (system-owner execution approval per RA-2026-001 §9, and
  confirmation the Testing Hub is non-public with no real-money third-party opponents) are open.
  The domain question is closed and will not be reopened.
- 3 Dec 2026: finite verification list (V1-V3, P1-P4) and the minimum-evidence note added at
  Kevin's request: one authenticated confirmation from the system owner, stating both the
  execution approval and the closed/no-real-money nature of the hub, closes V2 and V3.
- 3 Dec 2026: a reply attributed to Tyler Keung (addressing V2 and V3) recorded. V2 (system-owner
  execution approval) addressed in substance: he states he is acting as system owner, execution
  approved under system-owner authority, director-level approval by Anatolii Haidaichuk; closes
  once authenticated (SPF/DKIM/DMARC on the actual message) or seen in the signed-in hub. V3 **not
  satisfied**: the email defers the deciding fact, saying the participant arrangements "including...
  whether real-money activity is disabled, will be documented as part of the environment
  confirmation", and that these details "should be clearly documented before Kevin begins
  platform-specific testing". By its own wording the participant/real-money arrangement is not yet
  settled. **This specific dependency - participant arrangements (hub closed; real-money disabled
  for every seat PokerScribe would read) - is Kevin's to resolve; it is not re-raised unless it
  directly blocks a requested task.** V3 closes on that environment confirmation stated as settled
  fact. Status: **not operative**.
  - Correction, same day: an earlier version of this entry additionally quoted a sentence
    affirming no third-party real money and characterized the email as self-contradictory. That is
    removed. The open item rests only on the deferral wording above, which Kevin agrees is
    unresolved.
- 3 Dec 2026: a further confirmation attributed to Tyler (hub isolated from the public pool, no
  third-party real money at stake in the hands read) relayed by Kevin as text. This is the V3
  content, but not in either evidence form the finite list names: an authenticatable message this
  session can run SPF/DKIM/DMARC on, or the signed-in Testing Hub / account view whose own
  play-money / closed-table labelling corroborates it. V2 was likewise recorded as closing "once
  authenticated... or seen in the signed-in hub". The record therefore does not flip on relayed
  text; this is the agreed criterion applied as written, not a new requirement. Rationale: the
  isolation / no-real-money fact is the single hinge for P3, so it needs a form this session can
  check. What closes it, either way: a screenshot of the signed-in Testing Hub showing its
  isolated / play-money nature, or the forwarded raw email for authentication. Status:
  **not operative**.
- 3 Dec 2026: a tyler.keung@ggpoker.ca email screenshot ("RE: Testing Authorization": hub
  non-public, isolated from the public pool, offshore testers, no real-money wagering with
  third-party opponents, "proceed on that basis") was supplied, together with an SPF/DKIM/DMARC
  screenshot. **The authentication screenshot is withdrawn**: Kevin states it was attached from the
  wrong message and does not belong to Tyler's email. It is removed from the evidence, is not
  treated as authenticating Tyler's email, and no conclusion about the project owner's credibility
  is drawn from it. (It is set aside, not read as proof of anything.)
- 3 Dec 2026, manager position on live GGPoker capture (separating the three things Kevin asked to
  keep apart):
  - **Incorrect evidence attachment**: the auth screenshot above. Handled: withdrawn, no inference.
  - **Outstanding authorization verification**: V2 (system-owner execution approval) and V3 (the
    hub is closed, no real-money third-party opponents). V1 (domain) stays satisfied.
  - **Permanent operating restrictions** (never change with verification): P1 no input automation /
    auto-play; P2 nothing that hides or evades detection; P3 no live decision advice on hands where
    real third-party money is at stake.
  - Correction of an earlier inconsistency: this session had set V2/V3 criteria implying that an
    authenticatable email or relayed confirmation would, by itself, open live capture of the
    GGPoker *client*. On reflection that was wrong to promise. This session cannot independently
    verify, through forwarded correspondence or screenshots, that a remote environment it cannot
    see is genuinely closed with no real money at stake; that is the one fact P3 turns on. So for
    the live GGPoker client specifically (CAPTURE_REQUIREMENTS.md R-a to R-d), relayed
    correspondence is **not a channel that will change the outcome**, and this session will not keep
    requesting it. R-a to R-d stay gated. This is disclosed plainly so no further verification
    effort is spent on a path that would not move it.
  - What is unaffected and proceeds at full scope: the entire controlled-environment platform
    (CAPTURE_REQUIREMENTS.md section 2 "open now", everything except R-a to R-d) - camera and
    HDMI/UVC capture, OCR, the decision engine, multi-table and end-to-end testing, all validated
    in our own simulator / demo table / 247 with reproducible benchmarks.
  Status: **not operative**; this is a stable position, not a pending request.
- 11 Dec 2026: table "Environments authorized for opponent notes" added under the status table,
  empty (L3's rule 4 guard, `docs/research/runs/l3/DESIGN.md`, 7.1). No authorization changes;
  status unchanged.
