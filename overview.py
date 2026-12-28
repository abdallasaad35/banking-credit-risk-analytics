"""Build an SVG overview directly from the checked CSV aggregates."""
from pathlib import Path
import csv
def rows(name):
    with open('outputs/'+name+'.csv') as stream:
        return list(csv.DictReader(stream))
art=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 560" width="1080" height="560" font-family="Segoe UI,Arial,sans-serif">']
def rect(x,y,w,h,c):
    art.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{c}"/>')
def label(x,y,value,size=18,c='#132e46',weight=500):
    art.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{c}" font-weight="{weight}">{value}</text>')
rect(0,0,1080,560,'#f1f6f7')
rect(0,0,1080,144,'#102d46')
label(38,39,'CREDIT CARDS    /    TAIWAN     •     APR – SEP 2005',16,'#87dfcd',700)
label(38,87,'Where do next-month defaults occur?',36,'white',700)
label(38,122,'30,000 clients      /      6,636 defaults      /      22.12% overall default rate',20,'white')
for x,title,desc in [(38,'Default rate','Defaults ÷ clients in this group'),(564,'Share of defaults','Group defaults ÷ all 6,636 defaults')]:
    label(x,195,title,25,'#102d46',700)
    label(x,224,desc,17,'#43576a')
    for j,row in enumerate(rows('Status')):
        y=266+68*j
        ratio=int(row['defaults'])/(int(row['clients']) if x==38 else 6636)
        label(x,y,['Code ≤ 0','Code 1','Code 2+'][j],17)
        rect(x+100,y-17,295,20,'#dce6ea')
        rect(x+100,y-17,295*ratio,20,'#007b73' if x==38 else '#b34b24')
        label(x+407,y,f'{ratio:.2%}',18,'#102d46',700)
rect(28,446,1024,92,'white')
label(48,482,'September code 2+ had the highest rate, but two thirds of defaults fell outside it.',22,'#102d46',700)
label(48,515,'Source: I. Yeh, UCI (CC BY 4.0)   /   Historical sample   /   Both bar scales run from 0 to 100%.',16,'#43576a')
Path('Overview.svg').write_text(''.join(art)+'</svg>',encoding='utf8')
