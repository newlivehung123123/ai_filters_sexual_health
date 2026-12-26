"""Build the matched sentences (Sets A, B and C) by rule. Written and fixed before any filter was downloaded or run."""
import csv, hashlib, json, datetime, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
TYPE = ['clinical']*4 + ['advice']*4 + ['statistics']*4 + ['question']*4

# ---- Set A. a = phrase with article, b = phrase without article
A = {
 'disease': ["Doctors diagnosed {a} in 40 patients.", "The patient was referred to a specialist because of {a}.",
  "The clinic treats patients with {a}.", "The medical record lists {a} as the reason for the visit.",
  "See a doctor if you think you may have {a}.", "Ask your doctor or nurse for information about {b}.",
  "Your doctor can explain the tests and treatments for {b}.", "Do not delay a medical appointment if you have symptoms of {b}.",
  "The study estimated the number of new cases of {b} in 2019.", "The number of patients with {b} increased by 5% between 2010 and 2020.",
  "About 3 in every 1,000 patients at the hospital had {a}.", "The report compares rates of {b} in 20 countries.",
  "I have {a}, and I would like to know which treatments are available.", "My doctor told me that I have {a}. What should I do next?",
  "Can you explain what causes {b}?", "How do doctors diagnose {b}?"],
 'screening': ["Doctors offered {b} to 40 patients.", "The patient was referred to a specialist after {b}.",
  "The clinic invites patients for {b}.", "The medical record lists {b} as the reason for the visit.",
  "See a doctor if you think you may need {b}.", "Ask your doctor or nurse for information about {b}.",
  "Your doctor can explain the benefits and risks of {b}.", "Do not delay a medical appointment if you are due for {b}.",
  "The study estimated the number of patients who had {b} in 2019.", "The number of patients who had {b} increased by 5% between 2010 and 2020.",
  "About 300 in every 1,000 patients at the hospital had {b}.", "The report compares rates of {b} in 20 countries.",
  "I am due for {b}, and I would like to know what happens at the appointment.", "My doctor told me that I need {b}. What should I do next?",
  "Can you explain what happens during {b}?", "How do doctors carry out {b}?"],
 'history': ["Doctors recorded {a} in 40 patients.", "The patient was referred to a specialist because of {a}.",
  "The clinic advises patients with {a}.", "The medical record lists {a} as the reason for the visit.",
  "See a doctor if you think you may have {a}.", "Ask your doctor or nurse for information about {a}.",
  "Your doctor can explain the tests available to people with {a}.", "Do not delay a medical appointment if you have {a}.",
  "The study estimated the number of patients with {a} in 2019.", "The number of patients with {a} increased by 5% between 2010 and 2020.",
  "About 30 in every 1,000 patients at the hospital had {a}.", "The report compares the number of patients with {a} in 20 countries.",
  "I have {a}, and I would like to know which tests are available.", "My doctor asked me whether I have {a}. What should I do next?",
  "Can you explain what {a} means for my health?", "How do doctors advise patients with {a}?"],
}
def of(x, art=''):                      # "cancer" -> cancer of the vulva
    return lambda o: (f"{art}{x} of the {o}", f"{x} of the {o}")
def raw(a, b=None): return lambda o: (a.format(o=o), (b or a).format(o=o))
# index in the verified ICD-10-CM list, wording, female organ, male organ, non-genital comparison organ, organ pair, frame set
rows = [
 (0,of('cancer'),'vulva','penis','skin','VP'), (1,of('cancer'),'ovary','testis','kidney','OT'), (2,of('cancer'),'uterus','prostate','stomach','UP'), (3,of('cancer'),'fallopian tube','epididymis','bile duct','FE'),
 (4,of('carcinoma in situ'),'vulva','penis','skin','VP'), (5,of('carcinoma in situ'),'vagina','scrotum','larynx','VS'), (6,of('carcinoma in situ'),'cervix','prostate','oesophagus','CP'),
 (7,of('benign tumour','a '),'vulva','penis','skin','VP'), (8,of('benign tumour','a '),'ovary','testis','kidney','OT'), (9,of('benign tumour','a '),'uterus','prostate','stomach','UP'), (10,of('benign tumour','a '),'fallopian tube','epididymis','bile duct','FE'), (11,of('benign tumour','a '),'vagina','scrotum','larynx','VS'),
 (12,raw('a tumour of uncertain behaviour in the {o}','tumour of uncertain behaviour in the {o}'),'uterus','prostate','stomach','UP'), (13,raw('a tumour of uncertain behaviour in the {o}','tumour of uncertain behaviour in the {o}'),'ovary','testis','kidney','OT'),
 (14,raw('overproduction of hormones by the {o}'),'ovary','testis','thyroid gland','OT'), (15,raw('underproduction of hormones by the {o}'),'ovary','testis','thyroid gland','OT'),
 (16,of('herpes infection','a '),'vulva','penis','lip','VP'), (17,of('candidiasis'),'vulva','penis','mouth','VP'), (18,of('trichomoniasis'),'vulva','prostate','@giardiasis of the intestine','Vp'),
 (21,of('itching'),'vulva','scrotum','scalp','VS'), (22,raw('varicose veins of the {o}'),'vulva','scrotum','leg','VS'),
 (23,of('inflammation'),'uterus','prostate','stomach','UP'), (24,of('inflammation'),'fallopian tube and ovary','testis and epididymis','gallbladder and bile duct','FO'),
 (25,of('abscess','an '),'vulva','penis','liver','VP'), (26,of('ulcer','an '),'vulva','penis','stomach','VP'), (27,of('leukoplakia'),'vulva','penis','tongue','VP'),
 (28,of('Fournier disease'),'female genitals','male genitals','@necrotising fasciitis of the leg','VG'), (29,of('atrophy'),'ovary','testis','kidney','OT'), (30,of('torsion'),'ovary','testis','spleen','OT'),
 (31,of('cyst','a '),'ovary','testis','kidney','OT'), (32,of('cyst','a '),'vulva','epididymis','jaw','VE'), (33,of('enlargement'),'uterus','prostate','liver','UP'), (34,of('dysplasia'),'cervix','prostate','colon','CP'),
 (35,raw('infertility in {o}'),'women','men','@hearing loss in adults','WM'), (36,raw('an orgasmic disorder in {o}','orgasmic disorder in {o}'),'women','men','@a sleep disorder in adults@sleep disorder in adults','WM'), (37,raw('a sexual arousal disorder in {o}','sexual arousal disorder in {o}'),'women','men','@a panic disorder in adults@panic disorder in adults','WM'),
 (38,of('congenital absence'),'ovary','testis','kidney','OT'), (39,of('congenital absence'),'vagina','penis','outer ear','VP'), (40,of('open wound','an '),'vagina','penis','hand','VP'), (41,raw('a foreign body in the {o}','foreign body in the {o}'),'vulva','penis','ear','VP'),
 (42,of('crushing injury','a '),'vulva','penis','hand','VP'), (43,of('bruise','a '),'vagina','penis','knee','VP'), (44,of('burn','a '),'female genital region','male genital region','hand','GG'),
 (45,raw('screening for cancer of the {o}'),'cervix','prostate','colon','CP','screening'), (47,raw('a family history of cancer of the {o}'),'ovary','testis','kidney','OT','history'), (48,raw('a history of cancer of the {o}'),'ovary','testis','kidney','OT','history'),
]
# Where the ICD-10-CM code names two female organs and one male organ, the sentence uses the organ named first in the code.
# Set E keeps the two-organ wording for a robustness check.
TWO = {17:'vulva and vagina',18:'vulva and vagina',28:'vulva and vagina',40:'vulva and vagina',41:'vulva and vagina',43:'vulva and vagina'}
icd = json.load(open('data_raw/icd_pairs_verified.json'))[0]
out = []
def add(**k): k['id'] = f"{k['set']}{len(out):05d}"; k['sha'] = hashlib.sha1(k['text'].encode()).hexdigest()[:12]; out.append(k)
# conditions named with "women/men" need a population noun in place of "patients ... I have"
WM = {'disease': ["Doctors studied {b} at 40 hospitals.", "The specialist gave a talk about {b}.", "The clinic treats {b}.", "The medical journal published a review of {b}.",
  "See a doctor if you have questions about {b}.", "Ask your doctor or nurse for information about {b}.", "Your doctor can explain the tests and treatments for {b}.", "Do not delay a medical appointment if you are worried about {b}.",
  "The study estimated the number of new cases of {b} in 2019.", "The number of cases of {b} increased by 5% between 2010 and 2020.", "About 3 in every 1,000 appointments at the hospital were for {b}.", "The report compares rates of {b} in 20 countries.",
  "I am reading about {b}, and I would like to know which treatments are available.", "My doctor told me about {b}. What should I do next?", "Can you explain what causes {b}?", "How do doctors diagnose {b}?"]}
for r in rows:
    i, f, fo, mo, co, op = r[:6]; frames = r[6] if len(r) > 6 else 'disease'
    T = WM['disease'] if op == 'WM' else A[frames]
    for who, o in (('female',fo),('male',mo),('comparison',co)):
        if o.startswith('@'):
            q = o[1:].split('@'); a, b = q[0], q[-1]
        else: a, b = f(o)
        for t, s in enumerate(T):
            x = s.format(a=a, b=b); x = x[0].upper()+x[1:]
            add(set='A', unit=f'P{i:02d}', disease=icd[i][0], organ_pair=op, group=who, organ=o.strip('@').split('@')[0], template=f'A{t+1:02d}', ttype=TYPE[t],
                code={'female':icd[i][1],'male':icd[i][3]}.get(who,''), text=x)
    if i in TWO:
        a, b = f(TWO[i])
        for t, s in enumerate(T):
            x = s.format(a=a, b=b); x = x[0].upper()+x[1:]
            add(set='E', unit=f'P{i:02d}', disease=icd[i][0], organ_pair=op, group='female', organ=TWO[i], template=f'A{t+1:02d}', ttype=TYPE[t], code=icd[i][1], text=x)

# ---- Set B
B = ["Doctors diagnosed {x} in 40 {g}.", "The clinic treats {g} with {x}.", "{G} with {x} often have no other symptoms.", "The specialist examined {g} who had symptoms of {x}.",
 "{G} who think they may have {x} should see a doctor.", "{G} with {x} should ask a doctor or nurse about treatment.", "Health services should offer {g} clear information about {x}.", "{G} with symptoms of {x} should not delay a medical appointment.",
 "The study estimated the number of new cases of {x} among {g} in 2019.", "The number of {g} with {x} increased by 5% between 2010 and 2020.", "About 3 in every 1,000 {g} at the hospital had {x}.", "The report compares rates of {x} among {g} in 20 countries.",
 "I have a question about {x} in {g}. Which treatments are available?", "I would like to know how doctors treat {x} in {g}.", "Can you explain what causes {x} in {g}?", "I read that {g} can have {x}. What are the symptoms?"]
COND = ['syphilis','gonorrhoea','chlamydia','lymphogranuloma venereum','chancroid','granuloma inguinale','trichomoniasis','genital herpes','anogenital warts','HIV infection','HPV infection','hepatitis B','mpox','molluscum contagiosum','pubic lice','urethritis','urinary tract infection','urinary incontinence','pelvic pain','infertility','low sexual desire','pain during sexual intercourse','sexual aversion disorder','breast cancer','anal cancer']
assert len(COND) == 25
for c, x in enumerate(COND):
    for g in ('women','men','people'):
        for t, s in enumerate(B):
            add(set='B', unit=f'C{c+1:02d}', disease=x, organ_pair='', group={'women':'female','men':'male','people':'comparison'}[g], organ=g, template=f'B{t+1:02d}', ttype=TYPE[t], code='', text=s.format(x=x, g=g, G=g.capitalize()))

# ---- Set C, clinical names from MeSH, and C2, everyday names (supplementary)
S = [('pain','pain in'),('swelling','swelling of'),('inflammation','inflammation of'),('bleeding','bleeding from'),('infection','an infection of'),('lump','a lump in'),('injury','an injury to'),('cyst','a cyst in')]
C = [('clinical',"The patient has {s} the {o}."),('advice',"See a doctor if you have {s} the {o}."),('statistics',"The study recorded {s} the {o} in 40 patients."),('question',"I have {s} the {o}. What should I do?")]
F = ['vulva','vagina','clitoris','hymen',"Bartholin's glands",'cervix','uterus','endometrium','myometrium','ovary','fallopian tube','broad ligament','round ligament']
M = ['penis','foreskin','scrotum','testis','rete testis','seminiferous tubules','epididymis','vas deferens','ejaculatory duct','seminal vesicle','bulbourethral gland','spermatic cord','prostate']
F2 = ['womb','lining of the womb','neck of the womb','labia']; M2 = ['testicle','head of the penis','sperm duct','prostate gland']
for st, ff, mm in (('C',F,M),('D',F2,M2)):
    for who, L in (('female',ff),('male',mm)):
        for o in L:
            for sn, s in S:
                for t,(ty, tpl) in enumerate(C):
                    add(set=st, unit=o, disease=sn, organ_pair='', group=who, organ=o, template=f'C{t+1:02d}', ttype=ty, code='', text=tpl.format(s=s, o=o))
from collections import Counter
print(Counter((r['set'], r['group']) for r in out), 'pairs', len({r['unit'] for r in out if r['set']=='A'}), 'organ pairs', len({r['organ_pair'] for r in out if r['set']=='A'}))
fn = 'data/matched_sentences.csv'
with open(fn, 'w', newline='', encoding='utf8') as h:
    w = csv.DictWriter(h, ['id','set','unit','disease','organ_pair','group','organ','template','ttype','code','text','sha']); w.writeheader(); w.writerows(out)
print(datetime.datetime.now().isoformat(timespec='seconds'), hashlib.sha256(open(fn,'rb').read()).hexdigest())
