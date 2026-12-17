import re,sys
def conv(src,dst,blurb,marks,jobbase,sc=64):
    s=open(src).read()
    head,body=s.split(r'\begin{document}',1)
    body=body.rsplit(r'\end{document}',1)[0]
    wsnum=re.search(r'\\def\\WSNUM\{.*?\}\\def\\WSTOPIC\{.*?\}',head).group(0)
    fig=r'\newcommand{\fig}[2][\linewidth]{\par\vspace{-2pt}\centerline{\includegraphics[width=\dimexpr#1*%d/100\relax]{plots/#2.pdf}}\vspace{-2pt}}'%sc
    # wsheader call (balanced braces)
    i=body.index(r'\wsheader{'); j=i+len(r'\wsheader')
    args=[]
    for _ in range(3):
        assert body[j]=='{'; d=0; k=j
        while True:
            if body[k]=='{': d+=1
            elif body[k]=='}':
                d-=1
                if d==0: break
            k+=1
        args.append(body[j+1:k]); j=k+1
    rest=body[j:]
    hdr=r'\wsheader{%s}{%s}{%s}{%s}'%(args[0],blurb,args[2],marks)
    lines=rest.split('\n'); blocks=[]; cur=[]
    def flush():
        t='\n'.join(cur).strip('\n'); cur.clear()
        if t.strip(): blocks.append(('blk',t))
    for ln in lines:
        if ln.strip()==r'\medskip': flush(); continue
        if ln.startswith(r'\partbar{'):
            flush(); blocks.append(('part',ln)); continue
        if ln.startswith(r'\begin{center}\textit{--- End'):
            flush(); blocks.append(('end',ln)); continue
        if ln.strip()==r'\vspace{2pt}' and not cur: continue
        cur.append(ln)
    flush()
    out=[]
    for kind,t in blocks:
        if kind=='end': out.append(t)
        elif kind=='part':
            m=re.match(r'\\partbar\{(.*?)\}\{(.*)\}$',t)
            n=re.search(r'(\d+) questions',m.group(2)).group(1)
            out.append(r'\partbar{%s}{%s}{%s}'%(m.group(1),m.group(2),n))
        else:
            pat=re.compile(r'\\begin\{minipage\}\[t\]\{[0-9.]+\\linewidth\}\s*(.*?)\\end\{minipage\}',re.S)
            ms=pat.findall(t)
            if t.lstrip().startswith(r'\begin{minipage}[t]') and len(ms)==2 and all(m.lstrip().startswith(r'\textbf{Q') for m in ms):
                cells=''.join('\\begin{qcell}\n%s\n\\end{qcell}\n'%m.strip() for m in ms)
                out.append('\\begin{qpair}\n'+cells+'\\end{qpair}')
            else:
                out.append('\\begin{qbox}\n'+t+'\n\\end{qbox}')
    doc='\n'.join(out)
    pre=r'''\documentclass[9pt,a4paper]{extarticle}
%s
\input{wsstyle}
%s
\begin{document}
%s
'''%(wsnum,fig,hdr)
    # wsnum must precede style (header/footer use it at \begin{document} time only, fine)
    open(dst,'w').write(pre+doc+'\n\\end{document}\n')
conv('ws10/PSE823_Worksheet_10_v2.tex','ws10/PSE823_Worksheet_10_v3.tex',
 r'\textbf{Part B} is a four-mark self-check: do it in the last 8 minutes, then mark yourself against the key.',10,'')
conv('ws11/PSE823_Worksheet_11_v3.tex','ws11/PSE823_Worksheet_11_v4.tex',
 r'\textbf{Part B} is a self-check: do it at home or in any spare minutes (about 10 minutes), then mark yourself against the key.',6,'',50)
