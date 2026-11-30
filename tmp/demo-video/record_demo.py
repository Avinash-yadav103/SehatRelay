from pathlib import Path
from playwright.sync_api import sync_playwright
import time, json, traceback, sys

R=Path(__file__).resolve().parent
(R/'raw').mkdir(exist_ok=True)
(R/'frames').mkdir(exist_ok=True)
BASE='http://localhost:3005'
RESUME=int(sys.argv[1]) if len(sys.argv)>1 else 1
OLD=json.loads((R/'capture.json').read_text()) if RESUME>1 else {}
SCENES=OLD.get('scenes',[])
for scene in SCENES: scene.setdefault('raw',OLD.get('raw'))
page=None
started=0

def hold(ms=1400): page.wait_for_timeout(ms)
def goto(route):
 page.goto(BASE+route,wait_until='domcontentloaded')
 hold(2000)
def click(name):
 loc=page.get_by_role('button',name=name,exact=True)
 loc.scroll_into_view_if_needed()
 hold(250)
 loc.click()
 hold(900)
def scroll(y=420):
 page.mouse.wheel(0,y)
 hold(900)
def screen(name,title,full,short,action):
 if int(name[:2])<RESUME: return
 start=time.monotonic()-started
 print('RECORD',name,flush=True)
 action()
 hold(2200)
 page.screenshot(path=str(R/'frames'/f'{name}.png'))
 SCENES.append({'id':name,'title':title,'full':full,'short':short,'start':start,'end':time.monotonic()-started,'raw':page.video.path()})
 (R/'scenes.json').write_text(json.dumps(SCENES,indent=2),encoding='utf-8')
def route_scene(name,title,full,short,route,down=0):
 def action():
  goto(route)
  if down: scroll(down)
 screen(name,title,full,short,action)
def sign_in(role):
 goto('/login')
 if role!='Patient': click(role)
 click('Skip Verification & Login Directly')
 hold(1500)
def logout():
 if page.get_by_role('button',name='Sign out',exact=True).count():
  page.get_by_role('button',name='Sign out',exact=True).click()
  hold(1000)

with sync_playwright() as p:
 browser=p.chromium.launch(headless=True)
 ctx=browser.new_context(viewport={'width':1600,'height':780},record_video_dir=str(R/'raw'),record_video_size={'width':1600,'height':780},reduced_motion='reduce',locale='en-IN')
 page=ctx.new_page()
 page.set_default_timeout(12000)
 page.set_default_navigation_timeout(20000)
 page.on('dialog',lambda d:d.accept())
 started=time.monotonic()
 try:
  route_scene('01-home','CareFolio / SehatRelay',
   'Welcome to CareFolio, with SehatRelay voice visits. This walkthrough covers the application, including patient records, clinician tools, research and administration, followed by a complete visit and referral. Everything shown uses fictional or built-in sample information. This is a prototype, and its legacy integrations have different levels of readiness.',
   'CareFolio brings patient workspaces and SehatRelay referrals together. This is a synthetic-data prototype. We will tour the application, then complete a reviewed handoff from a community worker to a clinician.', '/')
  screen('02-roles','One application / Four role workspaces',
   'The homepage introduces voice entry and links to four role workspaces. Patients can explore records and appointments. Doctors have patient and scheduling views. Student researchers have datasets and projects, while administrators have reporting screens. These role screens contain sample data. The visit and referral workflow can also be explored independently.',
   'The broader application includes patient, doctor, student and government workspaces. Their existing sample screens sit alongside the new visit and referral experience.',lambda:page.locator('.cf-role-section').scroll_into_view_if_needed())
  route_scene('03-registration','Account setup / Registration',
   'Registration provides patient and student entry points. It includes identity and account fields, but the external verification service is not configured for this recording. We will not enter a real identity or imply that verification succeeded. The application has a separate, clearly labeled demonstration login that we can use for the tour.', '', '/register')
  route_scene('04-medical-info','Account setup / Medical information',
   'The medical information page collects context such as allergies, medications, existing conditions and an emergency contact. The form is shown here without submitting any real information. This walkthrough focuses on the available interface, rather than claiming the unconfigured legacy registration backend is connected.', '', '/medical-info')
  screen('05-login','Built-in demo login / Patient',
   'On the sign-in page, select a role and use Skip Verification and Login Directly. This is the application\'s existing demo path. It opens a fictional user workspace without presenting the sign-in as real identity verification. We start with the patient role.',
   'The built-in demo login opens role workspaces without a real identity. We start with the patient view.', lambda:sign_in('Patient'))
  route_scene('06-patient','Patient / Overview',
   'The patient overview brings navigation, profile completion, access requests and appointments into one place. Some sections call separate backend services that are not running here, so the profile can report an unavailable-data message. The recording preserves that limitation. We can still inspect the existing records, appointments and other sample interfaces.', '', '/dashboard/patient')
  route_scene('07-records','Patient / Medical records',
   'Medical Records displays built-in example entries with dates, clinicians and supporting information. The interface includes record viewing, sharing, downloading, editing and upload controls. The examples are sample content in the existing application. This recording does not add medical records to an external service or treat the example prescriptions as advice.',
   'Patients can browse sample medical records, appointments and access controls. These legacy screens are UI examples; their external backend services are not provisioned for this demo.', '/dashboard/patient/records')
  route_scene('08-access','Patient / Access control',
   'Access Control provides the patient-facing place to inspect who can view a record and review access requests. We are showing the available prototype screen. We do not approve a real person, share a real record or claim that the legacy access service is active.', '', '/dashboard/patient/access')
  route_scene('09-appointments','Patient / Appointments',
   'The appointments screen separates the available scheduling views and displays built-in example visits. The interface offers booking and appointment actions. These sample bookings are not real reservations. We will also open the booking form to show the intended patient journey without submitting a booking.', '', '/dashboard/patient/appointments')
  route_scene('10-booking','Patient / Appointment booking',
   'The booking page provides a dedicated form for choosing appointment details. In a connected deployment, this would depend on the appropriate service and real availability. Here we inspect the form only, and do not create an appointment or contact a clinician.', '', '/dashboard/patient/book-appointment')
  route_scene('11-tracking','Patient / Health tracking',
   'Health Tracking gives the patient a dedicated screen for reviewing the application\'s example health information. This is a presentation of the existing interface, not a live monitoring connection. No sensor, clinical measurement or health outcome is inferred by this recording.', '', '/dashboard/patient/tracking')
  route_scene('12-vaccinations','Patient / Vaccinations',
   'Vaccinations has its own patient page and record controls. Like the other legacy modules, live data depends on backend configuration. The screen is useful for understanding the product scope, but it should not be interpreted as a verified vaccination record or medical recommendation.', '', '/dashboard/patient/vaccinations')
  route_scene('13-logs','Patient / Access logs',
   'The logs page is the patient workspace\'s entry point for reviewing record activity. We show the currently available screen and its sample or unavailable-data state. A production audit trail would need authenticated actors and a connected, authorized backend.', '', '/dashboard/patient/logs')
  route_scene('14-patient-profile','Patient / Profile',
   'The patient profile completes this workspace tour. Profile fields and settings are separate from the new synthetic visit session. We have not connected a patient identity provider or submitted profile changes. Next, we switch through the app\'s demo login to the doctor role.', '', '/dashboard/patient/profile')
  def doctor_login():
   logout(); sign_in('Doctor')
  screen('15-doctor','Doctor / Patient and scheduling overview',
   'The doctor dashboard has patient and appointment views, with controls for reviewing the example caseload and managing a schedule. We entered through the built-in Doctor demo role. Counts and named entries on these legacy screens are sample content, not evidence of active clinicians, patients or healthcare usage.',
   'The doctor dashboard provides sample patient and scheduling views. Student and government roles add research and reporting screens, with their sample status kept explicit.',doctor_login)
  route_scene('16-doctor-records','Doctor / Records',
   'The clinician records page provides record browsing controls. We can inspect its table and available actions without changing any real record. This legacy dashboard is separate from the SehatRelay clinician inbox, where we will later acknowledge an actual synthetic referral saved by this local application.', '', '/dashboard/doctor/records')
  route_scene('17-doctor-medical','Doctor / Medical records workspace',
   'There is also a dedicated medical-records route in the doctor workspace. We include it to show the application\'s existing module coverage. Any data shown comes from the prototype\'s configured sample or currently available state. External record integrations were not activated for this recording.', '', '/dashboard/doctor/medical-records')
  route_scene('18-doctor-patients','Doctor / Patients',
   'The patients page provides the doctor\'s patient-list view. It is intended to help browse a caseload and open relevant details. In this demonstration the displayed people and counts are illustrative. No real patient identity is used, and no clinical action is taken.', '', '/dashboard/doctor/patients')
  route_scene('19-doctor-appointments','Doctor / Appointments',
   'The doctor appointments page complements the patient booking interface. It presents the scheduling side of the prototype. We only browse the available interface, without creating a real booking, opening a meeting with another person or sending an invitation.', '', '/dashboard/doctor/appointments')
  route_scene('20-doctor-profile','Doctor / Profile',
   'The doctor profile page contains the clinician-facing account presentation. The displayed profile is part of the demo experience. The tour now moves to the student workspace through the same labeled demonstration sign-in.', '', '/dashboard/doctor/profile')
  def student_login():
   logout(); sign_in('Student')
  screen('21-student','Student / Research overview',
   'The student workspace introduces research datasets and project activity. This is an existing sample interface within CareFolio. The charts, counts and dataset names shown here are examples, rather than a claim that the application has collected or anonymized real patient information.', '', student_login)
  route_scene('22-datasets','Student / Datasets',
   'Datasets has a dedicated browsing screen for the research workflow. Its labels and controls show how a student might locate a relevant dataset. We do not download or distribute any real health dataset during this recording.', '', '/dashboard/student/datasets')
  route_scene('23-projects','Student / Projects',
   'Projects provides a separate place for organizing research activity in the sample workspace. We inspect the existing project presentation and navigation. These examples demonstrate the interface and do not represent completed research, institutional approvals or published findings.', '', '/dashboard/student/projects')
  route_scene('24-student-analytics','Student / Analytics',
   'The student analytics screen presents the prototype\'s research reporting interface. Charts and metrics are illustrative, and should not be read as clinical evidence. This keeps the research role visible without overstating the readiness of its underlying data services.', '', '/dashboard/student/analytics')
  route_scene('25-student-profile','Student / Profile and settings',
   'The student profile and settings routes round out the research workspace. We show the profile, then open settings to demonstrate where account preferences live. No security or privacy setting is changed, and no account details are submitted.', '', '/dashboard/student/profile')
  route_scene('26-student-settings','Student / Settings',
   'This is the student settings screen. It is included as part of the complete interface tour. We leave its preferences unchanged and continue to the administrator role.', '', '/dashboard/student/settings')
  def admin_login():
   logout(); sign_in('Admin/Government')
  screen('27-government','Government / Administration overview',
   'The government workspace presents an administration overview, hospital management and registration review. The visible counts are sample reporting. They do not describe actual government operations or deployment. This role is useful for showing the application\'s intended administrative navigation.', '', admin_login)
  route_scene('28-hospitals','Government / Hospitals',
   'Hospitals has a dedicated administration view with browsing and management controls. We inspect the list without adding, approving or changing an institution. The prototype does not verify hospital registration or credentials through this screen recording.', '', '/dashboard/government/hospitals')
  route_scene('29-registrations','Government / Registrations',
   'Registrations presents the administrator\'s request-review interface. The entries and statuses are sample content. No professional registration is approved or rejected in this walkthrough.', '', '/dashboard/government/registrations')
  route_scene('30-demographics','Government / Demographics',
   'The demographics screen shows the application\'s sample population reporting interface. The figures are labeled as examples and should not be used as real population or health statistics. We include this view to make the broader product scope clear.', '', '/dashboard/government/demographics')
  route_scene('31-government-analytics','Government / Analytics',
   'The government analytics page continues the sample reporting workflow. It demonstrates chart and filter layouts, not a connected public-health dataset. The tour now leaves these legacy role screens and returns to the working synthetic visit and referral journey.', '', '/dashboard/government/analytics')
  route_scene('32-government-profile','Government / Profile',
   'The administrator profile is the final role-specific account page in this tour. We leave it unchanged. Next we will create, review, submit and acknowledge a synthetic referral through SehatRelay, using the same fictional narrative throughout.', '', '/dashboard/government/profile')
  def home_story():
   goto('/'); page.locator('#speak').scroll_into_view_if_needed(); hold(700)
   click('Load Tara-01 example'); page.locator('#home-narrative').scroll_into_view_if_needed()
  screen('33-narrative','SehatRelay / Capture the original story',
   'The new visit journey can start directly on the homepage. Load the fictional Tara example into the original narrative field. Typing, pasting and voice text all use this editable field. The story stays in its original wording, and the worker can review it before transferring it to a visit.',
   'A visit starts with the worker\'s own words. Load the fictional Tara example or type a narrative. The original text stays editable and travels with the referral.',home_story)
  def voice_panel():
   click('Use microphone'); hold(500)
  screen('34-voice','Voice entry / Review before insertion',
   'The microphone control opens a panel with a target field, recognition language and a review step before insertion. This uses browser speech recognition, and is separate from installed Wispr Flow. We are showing the controls, not claiming a hardware speech test. No microphone recording or invented transcription is used in this video.',
   'The browser microphone has a transcript-review step. Installed Wispr Flow is a separate text-entry option. This recording shows the controls; actual speech and language quality remain untested.',voice_panel)
  def transfer():
   if page.url=='about:blank':
    home_story(); voice_panel()
   page.get_by_role('button',name='Cancel dictation and close').click(); click('Review as a visit')
   page.locator('.role-select select').select_option('asha'); hold(900)
   page.locator('#narrative').scroll_into_view_if_needed()
  screen('35-document','SehatRelay / Document a visit',
   'Review as a visit transfers the same narrative into the visit workspace. We choose the ASHA demo role. Document, Review with SunoSure, and Referral and timeline make the workflow explicit. General AI extraction needs a configured server-side provider and key. This recording uses the exact predefined Tara sample, rather than pretending a model extracted new information.',
   'The ASHA demo role prepares the visit. No AI key is configured, so Tara uses predefined sample fields. Other narratives require manual entry or a configured AI provider.',transfer)
  def wispr():
   click('Use Wispr Flow'); page.locator('.instruction').scroll_into_view_if_needed()
  screen('36-wispr','Text entry / Installed Wispr Flow',
   'Use Wispr Flow focuses the narrative and displays instructions for the installed application. The user starts Flow with their configured shortcut or mobile keyboard. SehatRelay receives the inserted text, and does not start Flow or obtain its audio. We do not simulate an installed-Flow dictation session in this recording.', '',wispr)
  def generate():
   click('Type or paste'); click('Generate structured note'); page.locator('.review-layout').scroll_into_view_if_needed()
  screen('37-sunosure','SunoSure / Inspect source and missing details',
   'SunoSure keeps the original narrative beside the proposed note. In the Tara sample, reported fatigue and twenty-four weeks of pregnancy have matching source excerpts. Symptom duration was not provided and remains blank. This is a review aid. Exact matching does not establish clinical correctness, and the worker remains responsible for checking each field.',
   'SunoSure places the source beside the note. Tara\'s symptom duration is missing and stays unknown. Every field needs human review, including details that were not provided.',generate)
  def verify():
   page.locator('#facility').fill('Demo PHC')
   for item in page.locator('.note-panel input[type=checkbox]').all():
    item.scroll_into_view_if_needed(); item.check(); hold(150)
   page.locator('#duration').scroll_into_view_if_needed(); hold(800)
   page.locator('.note-panel .sectionTitle').scroll_into_view_if_needed()
  screen('38-verification','SunoSure / Verify all 12 fields',
   'We enter Demo PHC as the fictional receiving facility, then check all twelve fields. Empty fields stay unknown and are explicitly reviewed that way. This also illustrates the distinction between source-linked details and manually entered information. Changing a field clears its verification, and changing the narrative requires the details to be checked again.', '',verify)
  def save_draft():
   click('Continue to referral'); click('Save draft to server'); page.locator('.timeline-panel').scroll_into_view_if_needed()
  screen('39-draft','Referral / Save a server draft',
   'Continue to referral presents the patient identifier, referral reason, receiving facility and review count. Save draft writes the fictional record to this isolated local server store. The timeline begins with a draft entry. This is a real save through the application API, while the local store remains separate from any deployed records.', '',save_draft)
  screen('40-confirm','Referral / Explicit submission review',
   'Review and submit opens a final confirmation with the patient, facility and reason. The worker can keep reviewing or confirm the handoff. Completing the field review and clicking this confirmation are deliberate actions. Speech entry itself never submits a referral or makes a clinical decision.',
   'After reviewing all twelve fields and entering Demo PHC, the worker saves the draft and confirms submission. This is a real synthetic record saved through the application.',lambda:click('Review & submit'))
  def submit():
   click('Confirm submission'); page.locator('.success-card').scroll_into_view_if_needed()
  screen('41-submitted','Referral / Submitted and locked for review',
   'Confirm submission saves the referral and locks further worker edits. The application shows that it was sent for clinician review, and the timeline records the transition. The next step is acknowledgement by the receiving clinician. We can open the clinician inbox using the app\'s explicit demo-role action.', '',submit)
  screen('42-inbox','Clinician / Open the submitted referral',
   'The clinician inbox shows the submitted Tara referral in the same synthetic workspace. This public role switch is a demo mechanism, not production authentication. The clinician can open the handoff, read its source and inspect the reviewed note before recording a review.',
   'The clinician opens the same submitted referral and reviews its source. Demo role switching is separate from production staff authentication.',lambda:click('Open clinician inbox'))
  def clinician_review():
   page.get_by_role('button').filter(has_text='Demo patient Tara-01').click(); hold(600)
   click('Read source & note'); page.locator('.review-layout').scroll_into_view_if_needed()
  screen('43-clinician-source','Clinician / Read the original source',
   'The receiving clinician sees the original narrative alongside the verified note. This preserves the worker\'s wording and makes the source available during the handoff. The application does not diagnose, prescribe or decide treatment. A qualified clinician remains responsible for clinical interpretation and any care decisions.', '',clinician_review)
  def acknowledge():
   page.get_by_role('button',name='Referral & timeline').click(); hold(600)
   page.locator('#review').fill('Synthetic note and source reviewed for demo.')
   click('Acknowledge referral'); page.locator('.timeline-panel').scroll_into_view_if_needed()
  screen('44-acknowledgement','Clinician / Acknowledgement recorded',
   'The clinician enters a review note and selects Acknowledge referral. The API saves the new status, actor and timestamp in the timeline. This completes the core worker-to-clinician handoff. We now have an original story, a reviewed note, an explicit submission and visible confirmation that the clinician received it.',
   'The clinician adds a review note and acknowledges receipt. The timeline records the actor and timestamp, completing the handoff with visible confirmation.',acknowledge)
  def followup():
   page.locator('#review').fill('Synthetic follow-up status recorded for this demonstration.')
   click('Mark for follow-up'); page.locator('.timeline-panel').scroll_into_view_if_needed()
  screen('45-followup','Clinician / Follow-up status',
   'The clinician can continue with a follow-up note and mark the referral for follow-up. The application records another explicit status transition. These are administrative notes for a fictional demonstration, not patient instructions or treatment recommendations.', '',followup)
  def close():
   page.locator('#review').fill('Synthetic handoff demonstration completed and closed.')
   click('Close referral'); page.locator('.timeline-panel').scroll_into_view_if_needed()
  screen('46-closure','Referral / Completed timeline',
   'Closing the fictional referral adds the final timeline entry. Draft, submission, acknowledgement, follow-up and closure remain visible as the history of this handoff. The server controls which transitions are allowed. We can return to the worker role and refresh the referral list to confirm the saved outcome.', '',close)
  def worker_return():
   page.locator('.role-select select').select_option('asha'); hold(800)
   click('Referrals'); click('Refresh records')
  screen('47-return','ASHA / Confirm the saved outcome',
   'Back in the ASHA demo role, refresh the list. The closed Tara referral is still available in this workspace. The worker can see the outcome without repeating the narrative. Device draft recovery, server saves and a visible status history support this synthetic workflow, while a real deployment still needs production identity and privacy work.', '',worker_return)
  route_scene('48-close','CareFolio / Voice, review, relay',
   'That completes the application tour and the full synthetic referral journey. CareFolio brings several role workspaces together, while SehatRelay keeps the original visit story, human review and clinician acknowledgement connected. Legacy services, real microphone use and live model quality still need separate validation. The next step is workflow testing with frontline workers and clinicians, using synthetic scenarios before any approved patient pilot.',
   'CareFolio connects the broader workspace. SehatRelay keeps the visit story, human review and clinician acknowledgement together. The next step is supervised workflow testing with frontline workers and clinicians.', '/')
 except Exception:
  page.screenshot(path=str(R/'failure.png'))
  (R/'failure.txt').write_text(page.locator('body').inner_text(),encoding='utf-8')
  traceback.print_exc()
  raise
 finally:
  raw=page.video.path()
  elapsed=time.monotonic()-started
  ctx.close(); browser.close()
  (R/'capture.json').write_text(json.dumps({'raw':raw,'wall_duration':elapsed,'scenes':SCENES},indent=2),encoding='utf-8')
  print('CAPTURE',raw,'SCENES',len(SCENES),flush=True)
