import fitz, json, re, hashlib, unicodedata, collections, difflib, os
from ocr import paths
labels=['Guten Tag','Meine Familie','Essen und Trinken','Meine Wohnung','Mein Tag','Zeit mit Freunden','Arbeitsalltag','Fit und gesund','Meine Wohnung','Studium und Beruf','Unterwegs','Freizeit und mehr']
chapters={};words=[];qc={}
def cleanar(s):
 return re.sub(r'\s+',' ',unicodedata.normalize('NFKC',s).replace('\u200f','').replace('\u200e','')).strip()
def line_groups(items, tol=3):
 result=[]
 for i in sorted(items,key=lambda x:x[0]):
  if result and abs(i[0]-result[-1][0][0])<tol:result[-1].append(i)
  else:result.append([i])
 return result
def normalize(s):
 return re.sub(r'\s+',' ',s.replace('lhr','Ihr').replace('lnre','Ihre').replace('schlieBen','schließen').replace('flieBend','fließend').replace('heif&en','heißen').replace('heifen','heißen').replace('heift','heißt').replace('geheifen','geheißen').replace('Wiirstchen','Würstchen').replace('Wiirstel','Würstel').replace('Turkisch','Türkisch').replace('zusammen|geh6ren','zusammen|gehören').replace('zulordnen','zu|ordnen').replace('romgntisch','romantisch')).strip()
def parse(lv,ch,sub,page,y,g,a,unc,section):
 g=normalize(g);raw_a=cleanar(a);a=raw_a.replace('األ','الأ').replace('اإل','الإ').replace('اال','الا').replace('ألن','لأن').replace('ألجل','لأجل').replace('ألكثر','لأكثر')
 if not g or not a:return
 # Preserve exact extracted source string, split headword and source examples conservatively.
 ex='';ax='';base=g
 m=re.search(r'\(([^()]*(?:[.!?]|\b(?:ich|Ich|du|Sie|wir|er|sie|es|Das|Die|Der|Meine|Mein)\b)[^()]*)\)\s*$',base)
 if m and not re.match(r'(?:Sg|Pl|\+|nur |ohne |auch )',m.group(1)):
  ex=m.group(1);base=base[:m.start()].strip()
  # Arabic examples only where parentheses align; punctuation RTL quirks kept in source
  if '(' in a:
   pos=a.find('(')
   if pos>3: ax=a[pos:].strip('() ');a=a[:pos].strip('() ،')
 article='';plural='';pluralNote='';cat='other';head=base
 art=re.match(r'^(der/die|die/der|der|die|das)\s+(.+)$',base)
 if art and re.match(r'[A-ZÄÖÜ]',art.group(2)) and not art.group(2).startswith('('):
  article=art.group(1);head=art.group(2);cat='noun'
  parts=head.split(', ',1)
  head=parts[0].strip();pluralNote=parts[1].strip() if len(parts)>1 else ''
  head=re.sub(r'\s*\((?:Sg\.|Pl\.|nur Sg\.|nur Pl\.)[^)]*\)\s*','',head).strip()
  p=pluralNote
  if re.fullmatch(r'-[a-zäöüß]*',p):plural=head+p[1:]
  elif re.fullmatch(r'[A-ZÄÖÜ][\wäöüß-]*',p):plural=p
  # umlaut notation is preserved rather than guessed.
  if p and not plural:unc=True
 else:
  if re.search(r', (?:er|sie|es) ',base):head=base.split(', ',1)[0];cat='verb'
  elif re.match(r'^[a-zäöüß][\w|äöüß-]*(?:\s+sich)?$',base) and base.replace('|','').endswith(('en','eln','ern')):cat='verb';unc=True
  elif re.match(r'^[a-zäöüß][\w|äöüß-]*$',base) and base.endswith(('lich','ig','isch','bar','los','sam','end')):cat='adjective';unc=True
  elif base in ['ich','du','er','sie','es','wir','ihr','Sie','mich','dich','mir','dir','uns','euch']:cat='pronoun'
  elif re.match(r'^(in|auf|an|aus|bei|mit|von|zu|nach|für|gegen|über|unter|durch|ohne|vor|hinter|zwischen|neben|um)(\s*\(|$)',base):cat='preposition'
  elif ' ' in base:cat='phrase'
  elif base in ['auch','sehr','hier','dort','heute','morgen','immer','oft','gern','bald','jetzt','so','schon','noch','dann','nur','nicht','also']:cat='adverb'
 head=re.sub(r'\s*\((?:Sg\.|Pl\.|nur Sg\.|nur Pl\.)[^)]*\)\s*','',head).replace('|','').strip()
 if not head:return
 if cat=='other':unc=True
 if article=='' and re.match(r'^(der|die|das)\s*\(',head): head=head.split(' ',1)[0];cat='other';unc=True
 key=(lv,ch,head,article,a)
 wid=hashlib.sha1('|'.join(map(str,key)).encode()).hexdigest()[:14]
 if any(w['id']==wid for w in words):return
 words.append(dict(id=wid,german_word=head,article=article,plural=plural,plural_note=pluralNote,arabic_translation=a,category=cat,level=lv,kapitel=ch,source_title=chapters.get(f'{lv}-{ch}',{}).get('source_title',''),source_reference=f'Netzwerk neu {lv}, Kapitel {ch}, Seite {page}',source_text=g,source_arabic=raw_a,example=ex,example_ar= ax,examples=[],audio_url='',image_url='',difficulty='medium',verification=bool(unc),page=page,section=section))
for lv,f in paths.items():
 d=fitz.open(f);ch=0;sub='';section=''
 for n,p in enumerate(d):
  source=[];ar=[];heads=[]
  for b in p.get_text('dict')['blocks']:
   if 'lines' not in b:continue
   for l in b['lines']:
    for s in l['spans']:
     x,y,x1,y1=s['bbox'];st=s['text']
     if not st.strip() or y<65 or y>778:continue
     if x<100 and re.search(r'Kapitel\s+\d+',st):
      heads.append((y,st.strip()))
     if x>=295 and 'Arial' in s['font']:ar.append((y,x,st,x1))
     elif 100<=x<310 and 'Polo' in s['font']:source.append((y,x,st,x1))
  ar=[(sum(x[0] for x in gr)/len(gr),''.join(x[2] for x in gr)) for gr in line_groups(ar)]
  sg=line_groups(source)
  # PDF's visual text lines; OCR used when the source stores text as raster/outlined glyphs.
  ocr=json.load(open(f'/tmp/lernovik-ocr/{lv}-{n+1}.json'))
  gl=[]
  for line in ocr:
   if not line:continue
   y=line[0][1];x=line[0][0];s=' '.join(w[4] for w in line)
   if y<65 or y>777:continue
   if x<100:
    # OCR often merges exercise labels or decorative markers with the headword.
    # When the Arabic row is aligned, take only the German column.
    column=[w for w in line if w[0]>=(110 if lv=='A1' else 105)]
    if column and any(abs(ay-y)<10 for ay,at in ar) and not s.startswith('Kapitel'):
     line=column;x=line[0][0];s=' '.join(w[4] for w in line)
    else:
     gl.append((y,s,False,True));continue
   if x<99:continue
   unc=lv=='A2'
   if lv=='A1':
    near=sorted(sg,key=lambda gr:abs(gr[0][0]-y))
    if near and abs(near[0][0][0]-y)<5:
     gr=near[0]
     txt='';prev=0;gap=False
     for sy,sx,t,x1 in sorted(gr,key=lambda v:v[1]):
      if (prev and sx-prev>3) or (not prev and sx>117.2):gap=True;txt+=' '
      txt+=t;prev=x1
     txt=txt.strip()
     # Keep source spelling where complete; OCR fills missing image glyphs.
     if gap:unc=True
     else:s=txt
   gl.append((y,s,unc,False))
  # Include text lines that the OCR engine missed altogether.
  if lv=='A1':
   for gr in sg:
    sy=gr[0][0]
    if not any(abs(sy-gy)<5 for gy,*_ in gl):
     txt=''.join(v[2] for v in sorted(gr,key=lambda v:v[1])).strip()
     if txt:gl.append((sy,txt,True,False))
  # chapter headings from exact PDF text; OCR section headings retained.
  for y,s in heads:
   for i,(gy,gs,u,h) in enumerate(gl):
    if abs(y-gy)<6:gl[i]=(gy,s,False,True);break
   else:gl.append((y,s,False,True))
  gl.sort();ar.sort()
  current=None
  def emit():
   if current and current['a']:
    parse(lv,current['ch'],current['sub'],n+1,current['y'],' '.join(current['g']),' '.join(current['a']),current['unc'],current['section'])
  used=set()
  for idx,(y,s,unc,heading) in enumerate(gl):
   if heading:
    if re.fullmatch(r'[UÜuü][B8b]',s.strip()):continue
    if current:
     for i,(ay,at) in enumerate(ar):
      if i not in used and current['y']-6<=ay<y-5:current['a'].append(at);used.add(i)
    emit();current=None
    m=re.search(r'Kapitel\s+(\d+)\s*:\s*(.+)',s)
    if m:
     ch=int(m.group(1));title=m.group(2).strip();chapters[f'{lv}-{ch}']=dict(level=lv,number=ch,title=labels[ch-1] if lv=='A1' and ch<=12 else title,source_title=title);section='';sub=''
    elif len(s)>3 and not re.match(r'^\d+[a-z]$',s):section=s
    continue
   if not ch:continue
   # German and Arabic first lines may be vertically offset if one side wraps.
   near=[(i,ay,at) for i,(ay,at) in enumerate(ar) if i not in used and abs(ay-y)<7]
   if not near and lv=='A1':
    near=[(i,ay,at) for i,(ay,at) in enumerate(ar) if i not in used and 7<=ay-y<10]
   prevOpen=current and (' '.join(current['g']).count('(')>' '.join(current['g']).count(')'))
   # A source continuation is recognized by unfinished parentheses or no Arabic at same baseline, if close.
   close=current and y-current['last']<19
   continuation=bool(close and (prevOpen or (not near and (s[:1].islower() or s.startswith(('„','»','“','(')) or current['g'][-1].endswith((',', 'hat','ist','dem','der','die','das'))))))
   if continuation:
    current['g'].append(s);current['last']=y;current['unc']|=unc
    for i,ay,at in near:current['a'].append(at);used.add(i)
    continue
   # Attach Arabic continuation between German rows, not to the next word.
   if current:
    for i,(ay,at) in enumerate(ar):
     if i not in used and current['y']-6<=ay<y-7:current['a'].append(at);used.add(i)
   emit()
   current=dict(ch=ch,sub=sub,y=y,last=y,g=[s],a=[],unc=unc,section=section)
   for i,ay,at in near:current['a'].append(at);used.add(i)
  if current:
   for i,(ay,at) in enumerate(ar):
    if i not in used and current['y']-6<=ay:current['a'].append(at);used.add(i)
  emit()
  qc[f'{lv}-{n+1}']={'arabic_lines':len(ar),'unmatched':[(ay,at) for i,(ay,at) in enumerate(ar) if i not in used]}
out={'chapters':list(chapters.values()),'words':words,'source_files':{k:os.path.basename(v) for k,v in paths.items()},'pending':[{'level':k.split('-')[0],'page':int(k.split('-')[1]),'arabic':cleanar(t),'position':round(y,1)} for k,v in qc.items() for y,t in v['unmatched']]}
json.dump(out,open('dist/vocabulary.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(qc,open('extraction-report.json','w'),ensure_ascii=False,indent=2)
print('Counts',collections.Counter(w['level'] for w in words),'review',sum(w['verification'] for w in words))
print('chapters',[(c['level'],c['number'],c['title'],sum(w['level']==c['level'] and w['kapitel']==c['number'] for w in words)) for c in chapters.values()])
for l in ['A1','A2']:
 print(l)
 for w in [x for x in words if x['level']==l][:25]:print(w['german_word'],w['article'],w['plural_note'],w['arabic_translation'],w['example'],w['verification'])
print('unmatched',sum(len(v['unmatched']) for v in qc.values()))
