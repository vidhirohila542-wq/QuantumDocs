import os,re,math
from collections import Counter
from flask import Flask,render_template,request
import fitz
app=Flask(__name__)
app.config["MAX_CONTENT_LENGTH"]=20*1024*1024
STOP=set("a an the and or but if then than so because as at by for from in into of on to up with is am are was were be been being have has had do does did can could should would may might will this that these those it its they them their he she his her we our you your i me my not no also very more most much many some any each every such other another about over under between within without across through during before after which who whom where when why how what all both few own same just only".split())
def words(s): return [w.lower() for w in re.findall(r"[A-Za-z][A-Za-z'-]{2,}",s) if w.lower() not in STOP]
def sentences(s): return [x.strip() for x in re.split(r'(?<=[.!?])\\s+(?=[A-Z0-9“"(])',s) if len(x.split())>=7]
def rank(s,n=8):
 ss=sentences(s)
 if not ss:return []
 f=Counter(words(s)); m=max(f.values(),default=1); scored=[]
 for i,x in enumerate(ss):
  ts=words(x)
  if ts:
   v=sum(f[t]/m for t in ts)/math.sqrt(len(ts))
   if 12<=len(ts)<=35:v*=1.12
   scored.append((v,i,x))
 return [x for _,_,x in sorted(sorted(scored,reverse=True)[:n],key=lambda a:a[1])]
def svg_chart(vals):
 if not vals:return ""
 mx=max(vals) or 1; n=len(vals); w=700; gap=6; bw=max(5,(640-gap*(n-1))/n); bars=[]
 for i,v in enumerate(vals):
  x=30+i*(bw+gap); h=max(3,v/mx*120); y=145-h
  bars.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{h:.1f}" rx="4" fill="url(#g)"><title>Page {i+1}: {v} characters</title></rect>')
  if n<=18 or i%(max(1,n//12))==0:bars.append(f'<text x="{x+bw/2:.1f}" y="165" text-anchor="middle" fill="#999" font-size="10">{i+1}</text>')
 return '<svg viewBox="0 0 700 180"><defs><linearGradient id="g"><stop stop-color="#a879ff"/><stop offset="1" stop-color="#42d9ef"/></linearGradient></defs><line x1="20" y1="145" x2="690" y2="145" stroke="#444"/>'+''.join(bars)+'</svg>'
def svg_map(topics):
 pos=[(350,42),(525,95),(515,255),(350,300),(185,255),(175,95),(350,175),(600,175)]
 colors=["#a879ff","#42d9ef","#ff65b8","#ffbd68","#75e2ae","#7e9cff","#e78cff","#5ee1cf"]
 edges=[]; nodes=[]
 for i,t in enumerate(topics[:8]):
  x,y=pos[i]; c=colors[i]
  edges.append(f'<line x1="350" y1="175" x2="{x}" y2="{y}" stroke="{c}" stroke-opacity=".4" stroke-width="2"/>')
  nodes.append(f'<circle cx="{x}" cy="{y}" r="30" fill="{c}" fill-opacity=".14" stroke="{c}"/><text x="{x}" y="{y+4}" text-anchor="middle" fill="white" font-size="11">{t["word"][:12]}</text>')
 return '<svg viewBox="0 0 700 350">'+''.join(edges)+'<circle cx="350" cy="175" r="55" fill="#a879ff22" stroke="#a879ff"/><text x="350" y="171" fill="white" text-anchor="middle" font-size="15">PDF</text><text x="350" y="189" fill="#bbb" text-anchor="middle" font-size="10">INSIGHTS</text>'+''.join(nodes)+'</svg>'
@app.route("/",methods=["GET","POST"])
def home():
 result=None; error=None
 if request.method=="POST":
  f=request.files.get("pdf_file")
  if not f or not f.filename:error="Please choose a PDF first."
  elif not f.filename.lower().endswith(".pdf"):error="Only PDF files are supported."
  else:
   try:
    doc=fitz.open(stream=f.read(),filetype="pdf"); pages=[re.sub(r"\\s+"," ",p.get_text()).strip() for p in doc]
    text=" ".join(p for p in pages if p); doc.close()
    if len(text)<80:raise ValueError("Very little selectable text found. This may be a scanned PDF; OCR is not included.")
    topics=[{"word":w,"count":c} for w,c in Counter(words(text)).most_common(8)]
    chosen=rank(text,min(14,max(5,len(sentences(text))//5)))
    summary=[" ".join(chosen[i:i+3]) for i in range(0,len(chosen),3)]
    count=min(4,max(1,len(pages))); sections=[]
    for i in range(count):
     a=i*len(pages)//count;b=(i+1)*len(pages)//count; chunk=" ".join(pages[a:b])
     if chunk:sections.append({"title":f"Section {i+1} · Pages {a+1}–{b}","summary":" ".join(rank(chunk,3)) or "Not enough readable text."})
    result={"filename":f.filename,"pages":len(pages),"words":len(words(text)),"chars":len(text),"topics":topics,"summary":summary,"takeaways":rank(text,6),"sections":sections,"chart":svg_chart([len(p) for p in pages]),"map":svg_map(topics)}
   except ValueError as e:error=str(e)
   except Exception:error="We couldn't read this PDF. Please try another text-based PDF."
 return render_template("index.html",result=result,error=error)
if __name__=="__main__":app.run(host="0.0.0.0",port=int(os.environ.get("PORT",5000)))
