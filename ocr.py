import fitz,os,subprocess,json,concurrent.futures
base=os.environ.get('LERNOVIK_GLOSSARY_DIR','upload')
paths={'A1':base+'/NWn_A1_Glossar_Deutsch-Arabisch.pdf','A2':base+'/A2 GLOSSAR_ARABISCH.pdf'}
os.makedirs('/tmp/lernovik-ocr',exist_ok=True)
def run(task):
 lv,n=task; d=fitz.open(paths[lv]);p=d[n]; fname=f'/tmp/lernovik-ocr/{lv}-{n+1}'
 # recognize only German column, including header and section titles
 box=fitz.Rect(69,103 if n==0 else 65,320,780)
 z=3.5;p.get_pixmap(matrix=fitz.Matrix(z,z),clip=box).save(fname+'.png')
 r=subprocess.run(['tesseract',fname+'.png','stdout','--psm','6','tsv'],capture_output=True,text=True)
 lines={}
 for ln in r.stdout.splitlines()[1:]:
  a=ln.split('\t')
  if len(a)<12 or a[0]!='5' or not a[11].strip():continue
  k=tuple(a[1:5]);lines.setdefault(k,[]).append((float(a[6])/z+box.x0,float(a[7])/z+box.y0,float(a[8])/z,float(a[9])/z,a[11],float(a[10])))
 with open(fname+'.json','w') as f:json.dump(list(lines.values()),f,ensure_ascii=False)
 return lv,n
if __name__=='__main__':
 with concurrent.futures.ProcessPoolExecutor(max_workers=6) as ex:
  for t in ex.map(run,[(lv,n) for lv in paths for n in range(len(fitz.open(paths[lv])))]):print(t,flush=True)
