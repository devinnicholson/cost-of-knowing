"""Vector PDF figures and data-derived TeX tables for the bounded study."""
from pathlib import Path
import json
import math
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor

ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent/'figures'
DATA=json.loads((ROOT/'summary.json').read_text())
INDEX={(r['study'],r['family'],r['m'],r['method']):r for r in DATA['summary']}
COLORS={'completed':'#17588C','deferred':'#C35A16','raw':'#555555','known_proportions':'#27815B','pooled':'#9A579D'}
TITLES={'homogeneous':'Pure classes','mixed':'Mixed classes','near_threshold':'Near the threshold','all_long':'All long'}


def panel(c,x,y,w,h,title,xs,series,ylim,logx=False):
    left=x+43;bottom=y+34;pw=w-57;ph=h-63
    c.setFont('Helvetica-Bold',11);c.drawString(x+43,y+h-15,title)
    lo,hi=ylim
    xx=lambda v:left+pw*((math.log2(v)-math.log2(min(xs)))/(math.log2(max(xs))-math.log2(min(xs))) if logx else (v-min(xs))/(max(xs)-min(xs)))
    yy=lambda v:bottom+ph*(v-lo)/(hi-lo)
    c.setFont('Helvetica',8)
    for j in range(5):
        v=lo+j*(hi-lo)/4
        c.setStrokeColor(HexColor('#dedede'));c.line(left,yy(v),left+pw,yy(v))
        c.setFillColor(HexColor('#333333'));c.drawRightString(left-5,yy(v)-3,f'{v:.2f}')
    for v in xs:
        c.drawCentredString(xx(v),bottom-13,str(v))
    c.setStrokeColor(HexColor('#555555'));c.line(left,bottom,left+pw,bottom)
    for name,color,vals in series:
        c.setStrokeColor(HexColor(color));c.setFillColor(HexColor(color));c.setLineWidth(1.5)
        c.setDash(4,2) if name=='raw' else c.setDash()
        path=c.beginPath()
        for i,(v,mean,se) in enumerate(vals):
            if i==0:path.moveTo(xx(v),yy(mean))
            else:path.lineTo(xx(v),yy(mean))
        c.drawPath(path)
        for v,mean,se in vals:
            c.line(xx(v),yy(mean-1.96*se),xx(v),yy(mean+1.96*se))
            c.circle(xx(v),yy(mean),2,fill=1,stroke=0)
    c.setDash();c.setFillColor(HexColor('#222222'))


def legend(c,items,y,width):
    x=42
    for label,color in items:
        c.setStrokeColor(HexColor(color));c.setLineWidth(2);c.line(x,y,x+18,y)
        c.setFillColor(HexColor('#222222'));c.setFont('Helvetica',9);c.drawString(x+23,y-3,label)
        x+=width


def main():
    OUT.mkdir(exist_ok=True)
    c=canvas.Canvas(str(OUT/'pilot-cost.pdf'),pagesize=(600,445))
    xs=[1,2,4,8,11,16,32]
    for j,f in enumerate(['homogeneous','mixed','near_threshold','all_long']):
        series=[]
        for v in ['completed','deferred']:
            vals=[(k,INDEX['pilot',f,32,f'{v}_{k}']['normalized']['mean'],INDEX['pilot',f,32,f'{v}_{k}']['normalized']['mcse']) for k in xs]
            series.append((v,COLORS[v],vals))
        for v in ['raw','known_proportions']:
            a=INDEX['pilot',f,32,v]['normalized'];series.append((v,COLORS[v],[(k,a['mean'],a['mcse']) for k in xs]))
        panel(c,(j%2)*300,45+(1-j//2)*195,300,195,TITLES[f],xs,series,(.95,2.1),True)
    legend(c,[('Completed pilots',COLORS['completed']),('Deferred pilots',COLORS['deferred']),('Run raw',COLORS['raw']),('Known proportions',COLORS['known_proportions'])],28,138)
    c.setFont('Helvetica',9);c.drawCentredString(300,10,'Pilot jobs per class (log scale). Vertical axes show cost / clairvoyant lower bound.')
    c.save()
    c=canvas.Canvas(str(OUT/'scaling.pdf'),pagesize=(600,285))
    xs=[16,64,256]
    for j,f in enumerate(['homogeneous','mixed','near_threshold']):
        series=[]
        for key,color in [('completed_4',COLORS['completed']),('deferred_4',COLORS['deferred']),('deferred_theory',COLORS['pooled']),('known_proportions',COLORS['known_proportions'])]:
            vals=[(m,INDEX['scaling',f,m,key]['normalized']['mean'],INDEX['scaling',f,m,key]['normalized']['mcse']) for m in xs]
            series.append((key,color,vals))
        panel(c,j*200,53,200,227,TITLES[f],xs,series,(.98,1.7),True)
    legend(c,[('Completed k=4',COLORS['completed']),('Deferred k=4',COLORS['deferred']),('Deferred growing k',COLORS['pooled']),('Known proportions',COLORS['known_proportions'])],35,138)
    c.setFont('Helvetica',9);c.drawCentredString(300,15,'Jobs per class (log scale), with 16 classes. Cost normalized by clairvoyant lower bound.')
    c.save()
    names=['homogeneous','mixed','near_threshold','balanced','all_long','all_short']
    labels=['Pure classes','Mixed classes','Near threshold','Balanced','All long','All short']
    methods=['raw','known_proportions','pooled_deferred_4','completed_4','deferred_4']
    rows=[]
    for f,label in zip(names,labels):
        vals=[INDEX['pilot',f,32,m]['normalized']['mean'] for m in methods]
        rows.append(label+' & '+' & '.join(f'{v:.3f}' for v in vals)+r' \\')
    (OUT/'results-table.tex').write_text('\n'.join(rows)+'\n')
    rows=[]
    for f,label in zip(names,labels):
        r=next(r for r in DATA['contrasts'] if r['study']=='pilot' and r['family']==f and r['pilot']=='4')['difference']
        rows.append(label+f" & {r['mean']:+.4f} & {r['mcse']:.5f}"+r' \\')
    (OUT/'paired-table.tex').write_text('\n'.join(rows)+'\n')
    print('Figures and tables generated directly from summary.json')


if __name__=='__main__':main()
