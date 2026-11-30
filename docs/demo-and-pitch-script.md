# SehatRelay — live demo and pitch script

**Presenter cue sheet.** The spoken passages are written to say aloud. Bracketed text gives screen, timing and recording directions; it is not spoken. Target the recorded pitch at **2:45–2:58**, within the hackathon’s three-minute limit. Practice once with a timer before recording.

## Before you present

- Open https://sehatrelay-avinash-yadav103s-projects.vercel.app in a fresh browser profile with a stable internet connection.
- Use fictional information only. Tara-01 is synthetic.
- The hosted demo has no AI provider key. Tara-01 has predefined sample fields; a new narrative uses the manual template unless you configure and verify an AI provider. Do not claim AI extracted a note.
- Prepare installed Wispr Flow (signed in, shortcut configured) or be ready to type/paste. The in-app browser microphone is a separate SpeechRecognition feature. Actual Wispr and microphone hardware were not tested for this release. Do not make first-time hardware tests part of the recorded pitch.
- Use one browser profile for both demo roles. The role selector is a public demo switch, not production authentication.
- If old synthetic referrals appear, choose the newest by status and timestamp. Avoid clearing shared records during a public presentation.
- Docker instructions are `docker compose up --build`; Docker Engine was unavailable here, so do not claim container startup has been tested.

## Three-minute video: exact recording script

### 0:00–0:22 — Problem and opening

[Screen: homepage, then show CareFolio/SehatRelay identity.]

“Hello, we’re presenting SehatRelay, a voice-first care handoff inside CareFolio. ASHA workers often need to turn a conversation into a written record that another healthcare worker can act on. Repeated typing can make that handoff harder. SehatRelay helps preserve the visit story, review the details, and pass a referral to a clinician.”

### 0:22–0:43 — Show where the story starts

[Click **Try the demo** or **Voice visits**. Choose **ASHA worker** if prompted. Start a synthetic visit.]

“The visit starts with the worker’s own words. This demo uses fictional information only. The field accepts ordinary typing and pasting too. I can place the cursor here and dictate with my installed Wispr Flow shortcut. Flow inserts text into this standard field; SehatRelay does not start Flow or access its audio.”

[If Flow is set up and works, dictate the Tara-01 narrative below. Otherwise select Tara-01 or type/paste it.]

### 0:43–1:05 — Narrative and extraction honesty

[Enter: “Demo patient Tara-01. Aaj pregnancy follow-up visit hai. Patient ne thakan batayi. Pregnancy 24 weeks hai. Clinician review ke liye referral chahiye.” Select **Generate structured note**.]

“Here is the original Hinglish narrative. The sample’s structured fields are predefined for this exact fictional example. A new narrative needs a configured AI provider for extraction; no AI key is configured for this demo, so I’ll use its manual template. That keeps the workflow usable without pretending a fallback understands arbitrary clinical text.”

[Only if an AI provider has since been configured and verified, replace the prior sentence with: “The configured provider proposes editable fields from the narrative. It is still a draft, and every field needs human review.”]

### 1:05–1:34 — SunoSure review

[Open **Review with SunoSure**. Point out the empty duration, source excerpt for fatigue, and review controls.]

“SunoSure makes the source and proposed note visible together. It shows that duration was not provided, and links available fields back to the text. I can edit a field and mark it reviewed. For unknown information, I leave it blank and confirm it was not provided. SunoSure is a review aid, not medical validation or a diagnosis.”

[Mark every field reviewed, including unknowns. Fill required patient identifier, fictional receiving facility `Demo PHC`, and a neutral referral reason. Do not invent measurements or history.]

### 1:34–1:55 — Referral submission

[Open **Referral & timeline**. Show the review count and confirmation dialog. Select **Review & submit**, then **Confirm submission**.]

“Submission requires the worker to review every field, including missing information, and enter the referral details. The referral is saved to the hosted demo store. Its timeline records the handoff and status, so the next person can see what happened.”

### 1:55–2:23 — Clinician acknowledgement

[Switch **Demo role** to Clinician. Open the submitted referral. Enter `Synthetic note and source reviewed for demo.` Click **Acknowledge referral**.]

“Now I’m switching to the clinician view. This role switch is only for the synthetic demo; it is not production authentication. The clinician opens the same referral, reads the original narrative and reviewed note, adds a review note, and acknowledges receipt. SehatRelay records the status change and actor in the timeline.”

### 2:23–2:48 — Value and close

[Show acknowledged state, timestamp, timeline, then homepage/dashboard.]

“That is the handoff: a visit story, a reviewable note, missing details made visible, and a clinician acknowledgement. SehatRelay does not diagnose or decide treatment. It helps care teams check what was said and see whether the referral was received. This prototype uses synthetic data. Thank you.”

## Optional live presentation: operator runbook

1. Open the live homepage. Introduce CareFolio and explain that SehatRelay is its voice visit and referral workflow. The main workflow is at `/visits`; `/referrals` opens the referral list.
2. Choose **ASHA worker** in the visible demo role selector. This is a demo role, not real staff authentication.
3. Select **Visit workspace** and **Start a synthetic visit**. Confirm replacing an old device draft only if you no longer need it.
4. Select **Use Wispr Flow** to focus the narrative and display setup instructions. Use the installed Flow app/mobile keyboard to insert text, then review it. This button does not launch or detect Flow. If unavailable, type or paste. If showing the browser mic, label it browser speech recognition, request permission, stop, review, then insert only after checking. It is not Wispr.
5. Use the exact Tara-01 text above. It has no symptom duration, so leave that field unknown.
6. Select **Generate structured note** for the predefined Tara-01 sample. For another narrative, the current deployment has no AI provider key; select **Open manual template (no AI request)** and enter only supported details. Never claim automatic understanding of arbitrary text.
7. In **Review with SunoSure**, inspect the narrative and each excerpt. Edit only from source evidence or worker-entered information. Confirm all fields or mark them not provided. Do not invent age, date, vitals, history, diagnosis, treatment, or triage.
8. Go to **Referral & timeline**. Use `Demo PHC` as the fictional facility and “Worker requested clinician review” as the handoff reason. Review all fields, select **Review & submit**, inspect the confirmation, then submit.
9. Switch the demo role to **Clinician**, open the newest submitted record, read the source and note, enter `Synthetic note and source reviewed for demo.`, then acknowledge.
10. Show the acknowledged status, clinician actor, timestamp, and timeline. Switch to ASHA and refresh if you want to show both sides.
11. Close by saying this is a synthetic prototype. The hosted database persists referrals; role switching is not production authentication; AI extraction requires a separately configured provider.

## Pitch deck speaker notes

The organizer brief asks for key points in readable words. Put these statements on the slides as text; do not rely on diagrams or screenshots alone.

### Slide 1 — Problem and solution

“An ASHA visit can contain important context that has to reach another healthcare professional. SehatRelay provides a voice-first way to preserve the original narrative, review an editable structured handoff, and track whether the receiving clinician acknowledged it. The prototype keeps a person responsible for verifying the note.”

### Slide 2 — Who it is for

“The first user is a frontline community health worker, such as an ASHA worker, who documents a visit and refers it onward. The second is the receiving clinician who reviews the source and acknowledges the referral. India has a large community health workforce, but we have not validated a market-size estimate in this prototype. We will use official workforce counts and interviews before presenting a numerical total.”

### Slide 3 — Product workflow

“The worker speaks or types a synthetic visit narrative, reviews the original words, fills an editable note, checks missing details with SunoSure, and submits a referral. The clinician reads the same source and note and adds an acknowledgement and follow-up status. The current no-key demo has one predefined Tara-01 note and manual entry for arbitrary narratives.”

### Slide 4 — Voice and AI dependencies

“Wispr Flow is used as an installed text-entry application: its desktop shortcut or mobile keyboard inserts text into a standard editable field. SehatRelay does not invoke Flow or receive audio from it. The optional in-app microphone uses browser speech recognition and needs browser support, microphone permission, and usually a network connection; real hardware and language quality have not been tested here. General AI extraction needs a server-side provider, model, and credential. Without it, the app clearly offers the sample or manual entry. Provider costs and privacy terms must be reviewed before enabling real use.”

### Slide 5 — SunoSure and safety

“SunoSure links proposed fields to excerpts and marks omitted or unclear details for human review. Exact text matching helps inspect provenance; it does not prove a field is clinically correct. The prototype does not diagnose, prescribe, recommend treatment, or make triage decisions. Every referral requires review before submission, and the clinician remains responsible for clinical decisions.”

### Slide 6 — Launch plan

“We would begin with synthetic demonstrations and workflow interviews with ASHA workers and receiving clinicians. Next we would test usability with nonclinical simulations, measure completion and handoff comprehension, and revise with local-language reviewers. Any real-patient pilot would require approved partners, identity and access controls, privacy and retention review for every speech/AI provider, and applicable clinical, legal, and security review. We are not presenting this prototype as certified or ready for clinical deployment.”

### Slide 7 — Ask and close

“We are looking for feedback from frontline workers, clinicians, and hackathon mentors on whether the reviewed handoff is clear and where the workflow adds friction. Our measure of progress is a handoff that the worker can verify and the clinician can acknowledge—not a claim of automated clinical accuracy.”

## Likely judge questions

**Does clicking the Wispr button start Wispr Flow?**  
“No. It focuses the standard narrative field and shows instructions. The user starts the installed Flow app or mobile keyboard using their configured shortcut. We do not detect Flow or access its audio.”

**Does the live site transcribe a brand-new story with AI?**  
“Not in the current deployment. No AI provider key is configured. Tara-01 uses predefined sample fields; other stories use the manual template. The code includes a server-side structured-output adapter, but a live provider and language quality were not tested for this release.”

**Is the in-app microphone the same as Wispr?**  
“No. It uses the browser’s SpeechRecognition API. It requires browser support and permission, may use a browser vendor’s remote service, and has not been validated here for Hindi, Hinglish, or health data.”

**How does SunoSure know a note is right?**  
“It does not establish clinical correctness. Where a field is extracted, the interface shows a source excerpt when available and requires a person to review it. It flags missing or unclear information and supports manual correction.”

**Can this be used with real patients?**  
“This is a hackathon prototype for synthetic information only. It lacks production identity and access controls, and no provider or certification has been approved for health data.”

**Does it run without secrets?**  
“Yes. The app and Tara-01/manual synthetic workflow do not need an AI key. Docker Compose is provided, but this environment did not have Docker Engine, so container startup still needs a local check.”

**Where is referral state stored?**  
“The deployed synthetic demo uses Neon Postgres. The production build applies the schema and runs persistence/concurrency tests. Local Docker uses a file-backed named volume intended for one local process.”

**What if an AI or speech service becomes costly or unavailable?**  
“AI extraction has a manual fallback, and typing remains available. Browser speech is optional; users can use installed Flow text entry or type. Each provider needs a cost and privacy review before real deployment.”

## Submission checklist

- Public source: https://github.com/Avinash-yadav103/SehatRelay
- Optional live link: https://sehatrelay-avinash-yadav103s-projects.vercel.app
- Docker command: `docker compose up --build` (verify locally before saying you tested it).
- Demo video: record the script above under three minutes and publish public or unlisted on YouTube. Recording/upload is not completed by this document.
- Pitch deck: include readable text on problem/solution, users and a validated market estimate, service dependencies/fallback/costs, and launch plan. Export to PDF and confirm its text can be selected/read. This file is the script, not the exported pitch PDF.
- Confirm the portal’s deadline timezone/year and whether this round requires particular evidence of building with Wispr Flow; the supplied brief does not specify these points.
