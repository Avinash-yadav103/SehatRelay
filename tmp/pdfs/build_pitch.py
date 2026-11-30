from pathlib import Path
import json
import sys
from xml.sax.saxutils import escape

sys.path.insert(0, str(Path(__file__).resolve().parent / 'deps'))

from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from PIL import Image, ImageOps, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'output' / 'pdf'
WORK = ROOT / 'tmp' / 'pdfs'
OUT.mkdir(parents=True, exist_ok=True)
WORK.mkdir(parents=True, exist_ok=True)
PDF = OUT / 'SehatRelay_Pitch_Deck.pdf'
W, H = 1280, 720
CREAM, TEAL, INK = '#F6F2EA', '#163F3C', '#222F2E'
MUTED, LAVENDER, SAGE = '#5B6A65', '#D4CAE8', '#BCD0BF'
FONTDIR = Path('C:/Windows/Fonts')
for name, file in [('Segoe','segoeui.ttf'), ('SegoeBold','segoeuib.ttf'), ('SegoeLight','segoeuil.ttf')]:
    pdfmetrics.registerFont(TTFont(name, str(FONTDIR / file)))

c = canvas.Canvas(str(PDF), pagesize=(W,H), pageCompression=1)
c.setTitle('SehatRelay | CareFolio | Hackathon Pitch')
c.setAuthor('SehatRelay')
c.setSubject('Voice visit documentation, source review and clinician referral acknowledgement')
c.setCreator('SehatRelay submission deck')
TEXT_BOXES = []
PAGE = 0
REPO = 'https://github.com/Avinash-yadav103/SehatRelay'
DEMO = 'https://sehatrelay-avinash-yadav103s-projects.vercel.app'

def box(text, x, y, width, size=26, color=INK, font='Segoe', leading=None):
    """Top-left coordinates, measured paragraph flow, with hard bounds checks."""
    style = ParagraphStyle('p', fontName=font, fontSize=size,
        leading=leading or size*1.32, textColor=HexColor(color), spaceAfter=0)
    text = escape(text).replace('\n','<br/>')
    p = Paragraph(text,style)
    _, height = p.wrap(width,H)
    assert x >= 0 and x+width <= W and y >= 0 and y+height <= H, (PAGE,text,y,height)
    p.drawOn(c,x,H-y-height)
    TEXT_BOXES.append({'page': PAGE, 'text':text, 'bbox':[x,y,x+width,y+height]})
    return height

def line(x,y,width,color=SAGE):
    c.setStrokeColor(HexColor(color)); c.setLineWidth(1)
    c.line(x,H-y,x+width,H-y)

def start(section, dark=False):
    global PAGE
    PAGE += 1
    bg = TEAL if dark else CREAM
    c.setFillColor(HexColor(bg)); c.rect(0,0,W,H,fill=1,stroke=0)
    fg = CREAM if dark else TEAL
    box('CareFolio / SehatRelay',58,32,500,16,fg,'SegoeBold')
    box(f'{PAGE:02d}   {section}',870,33,350,15,fg)
    return fg

def title(text, width=1160, dark=False):
    return box(text,58,94,width,47,CREAM if dark else TEAL,'SegoeBold',54)

def foot(text, url=None, dark=False):
    col = SAGE if dark else MUTED
    box(text,58,668,1160,13,col)
    if url: c.linkURL(url,(58,20,1220,54),relative=0,thickness=0)

def end(): c.showPage()

# 01 - minimal cover, with a conceptual editorial illustration when available.
start('Submission pitch', True)
box('SehatRelay',58,143,720,79,CREAM,'SegoeBold',88)
box('A clearer handoff\nfrom visit to clinician',62,260,680,43,CREAM,'SegoeLight',54)
box('Voice visit documentation and human review\ninside CareFolio',64,417,655,25,SAGE,leading=35)
art = WORK / 'handoff-illustration.png'
if art.exists():
    c.drawImage(ImageReader(str(art)),755,169,width=470,height=350,mask='auto',preserveAspectRatio=True,anchor='c')
else:
    box('The original story.\nA reviewed note.\nAn acknowledged referral.',811,252,375,29,LAVENDER,'SegoeLight',43)
box('Scaler Hackathon',64,585,650,20,CREAM,'SegoeBold')
foot('Synthetic-data prototype',dark=True)
end()

# 02 - problem hypothesis, no invented market or outcome statistics.
start('Problem')
title('The visit story needs to\nsurvive the handoff')
rows=[('01','Documenting the visit','A worker needs to turn a conversation into a record another professional can review.'),
      ('02','Checking the details','Missing information and unsupported entries need to be visible before submission.'),
      ('03','Knowing it was received','Sending a referral alone does not tell the worker whether a clinician reviewed it.')]
for y,(num,head,body) in zip([263,383,503],rows):
    box(num,58,y,90,36,TEAL,'SegoeLight')
    box(head,170,y,370,27,TEAL,'SegoeBold')
    box(body,576,y,625,24)
    if y<503: line(170,y+95,1032)
foot('Problem hypothesis for workflow interviews. No measured time-saving or clinical outcome claim.')
end()

# 03 - target users and narrow initial scope.
start('Users')
title('One handoff, two accountable users')
box('ASHA / community health worker',58,244,548,31,TEAL,'SegoeBold')
box('Capture the original visit narrative.\nReview each field and unknown detail.\nSubmit a referral and track its status.',58,306,525,27,leading=45)
box('Receiving clinician',700,244,500,31,TEAL,'SegoeBold')
box('Read the narrative alongside the note.\nAdd a review note and acknowledge receipt.\nRecord follow-up or closure.',700,306,520,27,leading=45)
line(58,508,1160)
box('Initial focus',58,540,220,21,MUTED,'SegoeBold')
box('A community visit referred to a primary health centre.',307,535,875,29,TEAL)
foot('The current role selector is for the synthetic demo. Production staff identity is a future requirement.')
end()

# 04 - ordered text keeps the workflow readable without relying on a diagram.
start('Product workflow')
title('A review step before every referral')
steps=[('01','Capture','Speak or type\nthe visit narrative.'),('02','Structure','Use the sample,\nmanual entry or\nconfigured AI.'),('03','Review','Check source text\nand mark every\nfield reviewed.'),('04','Submit','Confirm referral\ndetails and save\nthe handoff.'),('05','Acknowledge','Clinician reviews\nand records\nreceipt.')]
for x,(num,head,body) in zip([58,295,532,769,1006],steps):
    box(num,x,263,210,57,TEAL,'SegoeLight')
    line(x,346,207)
    box(head,x,375,215,26,TEAL,'SegoeBold')
    box(body,x,435,212,24,leading=35)
foot('The original narrative remains available during review and in the clinician referral view.')
end()

# 05 - visible synthetic evidence example, using the exact implemented fixture.
start('SunoSure review')
title('Every proposed detail needs a source')
box('Predefined Tara-01 sample',58,220,620,22,MUTED,'SegoeBold')
sample='Demo patient Tara-01. Aaj pregnancy follow-up visit hai. Patient ne thakan batayi. Pregnancy 24 weeks hai. Clinician review ke liye referral chahiye.'
box(sample,58,275,565,29,TEAL,'SegoeLight',43)
examples=[('Reported concern','Patient ne thakan batayi','Exact excerpt from the narrative'),('Maternal context','Pregnancy 24 weeks hai','Exact excerpt from the narrative'),('Symptom duration','Not provided','Leave unknown and confirm review')]
for y,(label,value,note) in zip([229,355,481],examples):
    box(label,733,y,470,19,MUTED,'SegoeBold')
    box(value,733,y+35,475,28,TEAL,'SegoeBold')
    box(note,733,y+79,475,19,MUTED)
box('SunoSure flags omissions and source mismatches.\nEditing the narrative clears field verification.',58,535,585,21,leading=31)
foot('This exact sample is predefined. Source matching supports review and does not establish clinical correctness.')
end()

# 06 - distinguish available integration paths precisely.
start('Voice and AI')
title('Voice entry and AI extraction are separate')
rows=[('Installed Wispr Flow','Inserts dictated text into the editable field using the user\'s configured shortcut or keyboard.','The app does not invoke Flow or receive its audio.'),
      ('Browser microphone','Uses the browser speech service with a permission prompt and transcript review before insertion.','Browser support and usually network access are needed.'),
      ('Structured extraction','Server adapter accepts a configured provider, model and key. Proposed fields require review.','No live AI key in the documented release. Sample and manual modes work without one.')]
for y,(head,body,status) in zip([235,373,511],rows):
    box(head,58,y,305,27,TEAL,'SegoeBold')
    box(body,400,y,465,22,leading=30)
    box(status,919,y,300,20,MUTED,leading=28)
    if y<511: line(58,y+113,1160)
foot('Real microphone, installed Flow and speech-language accuracy were not tested in the release environment.')
end()

# 07 - concrete differentiating handoff behavior.
start('Referral tracking',True)
title('Acknowledgement completes\nthe handoff',dark=True)
states=[('Draft','Worker prepares'),('Submitted','Worker confirms'),('Acknowledged','Clinician reviews'),('Follow-up','Progress recorded'),('Closed','Handoff concluded')]
for x,(head,body) in zip([58,295,532,769,1006],states):
    box(head,x,291,220,25,CREAM,'SegoeBold')
    box(body,x,338,215,20,SAGE)
line(58,409,1160,SAGE)
box('Visible history',58,453,500,29,LAVENDER,'SegoeBold')
box('Each status change records an actor and timestamp.\nClinician acknowledgement requires a review note.',58,509,550,25,CREAM,leading=36)
box('Deliberate actions',700,453,500,29,LAVENDER,'SegoeBold')
box('Submission needs explicit confirmation.\nThe server rejects invalid status transitions.',700,509,515,25,CREAM,leading=36)
foot('Implemented synthetic referral workflow. Acknowledged referrals can also close directly.',dark=True)
end()

# 08 - implemented architecture, not broad legacy feature claims.
start('Technical approach')
title('A persistent record behind the workflow')
layers=[('Browser workspace','Next.js / React interface','Editable narratives, device draft recovery and optional browser dictation.'),
        ('Application server','Validated referral API','Field verification, demo workspace permissions, revision checks and explicit status rules.'),
        ('Hosted persistence','Neon Postgres on Vercel','Atomic record and timeline updates, duplicate submission handling and durable reads.')]
for y,(head,sub,body) in zip([231,367,503],layers):
    box(head,58,y,325,29,TEAL,'SegoeBold')
    box(sub,418,y,775,25,TEAL,'SegoeBold')
    box(body,418,y+46,775,23,leading=31)
    if y<503: line(58,y+110,1160)
foot('Local mode uses a JSON file. Hosted mode requires Postgres. Demo sessions are not production authentication.')
end()

# 09 - distinguish documented verification from untested claims.
start('Build evidence')
title('A working synthetic handoff')
box('11 / 11',58,223,470,76,TEAL,'SegoeLight',88)
box('Local automated tests passed',61,323,505,27,TEAL,'SegoeBold')
box('38 routes',700,223,500,76,TEAL,'SegoeLight',88)
box('Passed live HTTP checks',705,323,500,27,TEAL,'SegoeBold')
line(58,393,1160)
box('Verified in the release record',58,429,555,24,TEAL,'SegoeBold')
box('Referral submission and clinician acknowledgement.\nReal Postgres concurrency and durability checks.\nProduction build and focused TypeScript checks.',58,477,560,23,leading=35)
box('Still to validate',700,429,500,24,TEAL,'SegoeBold')
box('Real voice use, language quality and browser usability.\nLive model extraction and a real-user pilot.\nDocker startup. Legacy repository type errors remain.',700,477,520,22,leading=35)
foot('Source: repository VALIDATION.md, final release dated 28 November 2026.',REPO+'/blob/main/VALIDATION.md')
end()

# 10 - proposed rollout and metrics, clearly labeled no fabricated traction.
start('Pilot plan')
title('Test the workflow before a patient pilot')
phases=[('1','Workflow interviews','Review the handoff with ASHA workers and receiving clinicians. Identify missing steps and unnecessary work.'),
        ('2','Synthetic usability sessions','Observe completion, corrections and clinician understanding using fictional narratives and local-language reviewers.'),
        ('3','Partner readiness review','Add staff identity and access controls. Review retention, provider privacy, security and the clinical deployment process.')]
for y,(n,head,body) in zip([231,359,487],phases):
    box(n,58,y,85,43,TEAL,'SegoeLight')
    box(head,171,y,370,27,TEAL,'SegoeBold')
    box(body,585,y,625,23,leading=32)
line(58,609,1160)
box('Proposed measures: completion time, correction rate, missing fields and time to acknowledgement.',58,626,1160,19,TEAL)
foot('Proposed next steps. No users, clinical outcomes or pilot results are claimed.')
end()

# 11 - adoption and sustainable delivery as hypotheses.
start('Adoption hypothesis')
title('Start with one referral network')
box('First partner',58,232,335,22,MUTED,'SegoeBold')
box('A primary health centre\nand its community workers',58,285,520,36,TEAL,'SegoeLight',47)
box('Potential sponsor',720,232,470,22,MUTED,'SegoeBold')
box('A health NGO or\nprogramme operator',720,285,490,36,TEAL,'SegoeLight',47)
line(58,421,1160)
box('Adoption path',58,460,280,25,TEAL,'SegoeBold')
box('Synthetic demonstration, supervised workflow trial, then a partner-led decision on a real-data pilot.',400,456,810,26,leading=36)
box('Sustainability',58,552,280,25,TEAL,'SegoeBold')
box('Test programme-level funding for setup, training and support. Pricing and willingness to pay remain unvalidated.',400,548,810,25,leading=35)
foot('Business and adoption hypotheses. No customers, revenue, signed partners or market-size estimate are claimed.')
end()

# 12 - concrete ask and clickable entry points for judges.
start('Try the prototype',True)
box('Keep the visit story\nwith the referral',58,124,1160,66,CREAM,'SegoeBold',78)
box('We are seeking a frontline care partner to test whether the\nreviewed note is clear and the acknowledgement is useful.',62,325,1135,29,CREAM,leading=42)
box('Open the synthetic demo',62,457,800,26,LAVENDER,'SegoeBold')
box('sehatrelay-avinash-yadav103s-projects.vercel.app',62,503,1150,24,CREAM)
c.linkURL(DEMO,(60,177,1205,266),relative=0,thickness=0)
box('Source code: github.com/Avinash-yadav103/SehatRelay',62,576,1150,22,SAGE)
c.linkURL(REPO,(60,111,1200,149),relative=0,thickness=0)
foot('Synthetic data only. Clinical decisions remain with qualified professionals.',dark=True)
end()

c.save()
(WORK/'layout.json').write_text(json.dumps(TEXT_BOXES,indent=2),encoding='utf-8')

# Validate a text-readable PDF and render every slide using MuPDF.
import pymupdf as fitz
doc=fitz.open(PDF)
assert len(doc)==12, len(doc)
extracted=[]
for i,page in enumerate(doc):
    txt=page.get_text()
    assert len(txt)>180, (i,len(txt))
    assert '\ufffd' not in txt
    extracted.append(txt)
    for block in page.get_text('dict')['blocks']:
        if block['type']!=0: continue
        x0,y0,x1,y1=block['bbox']
        assert x0>=0 and y0>=0 and x1<=W+1 and y1<=H+1,(i,block['bbox'])
    pix=page.get_pixmap(matrix=fitz.Matrix(1,1),alpha=False)
    pix.save(WORK/f'slide-{i+1:02d}.png')
text='\n\n'.join(extracted)
assert 'Tara-01' in text and '11 / 11' in text and '38 routes' in text
(WORK/'extracted.txt').write_text(text,encoding='utf-8')

# Contact sheet is a review aid, never part of the deliverable.
thumbs=[]
for i in range(12):
    im=Image.open(WORK/f'slide-{i+1:02d}.png').convert('RGB')
    im.thumbnail((640,360))
    thumbs.append(im)
sheet=Image.new('RGB',(1280,2160),'#dddddd')
for i,im in enumerate(thumbs): sheet.paste(im,((i%2)*640,(i//2)*360))
sheet.save(WORK/'contact-sheet.jpg',quality=90)
print(json.dumps({'file':str(PDF),'slides':len(doc),'bytes':PDF.stat().st_size,'text_characters':len(text),'links':sum(len(p.get_links()) for p in doc),'rendered':12}))
