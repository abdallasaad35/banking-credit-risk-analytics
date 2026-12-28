import json,pathlib,uuid
def save(file,data):
 f=pathlib.Path(file);f.parent.mkdir(exist_ok=True,parents=True);f.write_text(json.dumps(data,indent=2),encoding='utf8')
save('Portfolio.pbip',dict(version='1.0',artifacts=[dict(report=dict(path='Portfolio.Report'))],settings=dict(enableAutoRecovery=True)))
save('Portfolio.Report/definition.pbir',dict(version='1.0',datasetReference=dict(byPath=dict(path='../Portfolio.SemanticModel'))))
save('Portfolio.SemanticModel/definition.pbism',dict(version='1.0',settings={}))
import csv
tables=[]


number='#,0'
annual=dict()
def add(name,strings,defs):
    rows=list(csv.reader(open('outputs/'+name+'.csv',encoding='utf8')))
    cols=[dict(name=('N_'+n if n!='segment' else n),sourceColumn=n,dataType='string' if n in strings else 'int64',summarizeBy='none',isHidden=n not in strings) for n in rows[0]]
    defs={k:(expr.replace(name,chr(39)+name+chr(39)),fmt) for k,(expr,fmt) in defs.items()}
    ms=[dict(name=k,expression=e,formatString=f) for k,(e,f) in defs.items()]
    annual[name]=defs
    expr='#table({'+','.join(map(json.dumps,rows[0]))+'},{'+','.join('{'+','.join(json.dumps(x) if k in strings else x or 'null' for k,x in zip(rows[0],r))+'}' for r in rows[1:])+'})'
    types = ','.join('{"'+n+'",'+('type text' if n in strings else 'Int64.Type')+'}' for n in rows[0])
    expr='Table.TransformColumnTypes('+expr+',{'+types+'},"en-US")'
    tables.append(dict(name=name,columns=cols,measures=ms,partitions=[dict(name=name,mode='import',source=dict(type='m',expression=expr))]))

for name in ['Status','Transition','Frequency']:
    add(name,['segment'],{
        'Clients '+name:('SUM('+name+'[N_clients])',number),
        'Defaults '+name:('SUM('+name+'[N_defaults])',number),
        'Rate '+name:('DIVIDE(SUM('+name+'[N_defaults]),SUM('+name+'[N_clients]))','0.00%'),
        'Share '+name:('DIVIDE(SUM('+name+'[N_defaults]),CALCULATE(SUM('+name+'[N_defaults]),ALL('+name+')))','0.00%'),
        'Limits '+name:('SUM('+name+'[N_limits_ntd])',number),
        'Limit share '+name:('DIVIDE(SUM('+name+'[N_flagged_ntd]),SUM('+name+'[N_limits_ntd]))','0.00%')})
save('Portfolio.SemanticModel/model.bim',dict(name='Portfolio',compatibilityLevel=1600,model=dict(culture='en-US',defaultPowerBIDataSourceVersion='powerBI_V3',tables=tables)))
pathlib.Path('Measures.dax').write_text('\n'.join('// '+name+'\n'+'\n'.join(k+' = '+v[0] for k,v in defs.items()) for name,defs in annual.items()),encoding='utf8')
V=[]
def lit(x):return {'expr':{'Literal':{'Value':x}}}
def color(x):return {'solid':{'color':lit("'#"+x+"'")}}
def visual(kind,title,x,y,w,h,fields,accent='007E78'):
 z=len(V); pos=dict(x=x,y=y,z=z,width=w,height=h,tabOrder=z)
 sel=[];projs={};items=[]
 for i,(role,n) in enumerate(fields):
  typ='Measure' if n in measures else 'Column';ref=current+'.'+n
  sel.append({typ:dict(Expression=dict(SourceRef=dict(Source='c')),Property=n),'Name':ref,'NativeReferenceName':n})
  projs.setdefault(role,[]).append(dict(queryRef=ref))
  items.append(dict(Name=ref,Type=3 if typ=='Measure' else 1))
 q=dict(Version=2,From=[dict(Name='c',Entity=current,Type=0)],Select=sel)
 if kind in ('clusteredColumnChart','barChart','lineChart'):
  q['OrderBy']=[dict(Direction=1,Expression={'Column':sel[0]['Column']})]
 props=dict(title=[dict(properties=dict(show=lit('true'),text=lit("'"+title+"'"),fontColor=color('163856'),fontSize=lit('13D'),bold=lit('true')))],background=[dict(properties=dict(show=lit('true'),color=color('FFFFFF'),transparency=lit('0D')))])
 obj={}
 if kind=='card':obj=dict(labels=[dict(properties=dict(color=color(accent),fontSize=lit('27D'),labelDisplayUnits=lit('1D')))],categoryLabels=[dict(properties=dict(show=lit('false')))])
 elif kind=='tableEx':obj=dict(values=[dict(properties=dict(fontSize=lit('10D')))],columnHeaders=[dict(properties=dict(fontSize=lit('11D')))],grid=[dict(properties=dict(rowPadding=lit('2D')))])
 elif kind!='tableEx':obj=dict(dataPoint=[dict(properties=dict(defaultColor=color(accent)))],labels=[dict(properties=dict(show=lit('true')))],categoryAxis=[dict(properties=dict(axisType=lit("'categorical'")))])
 sv=dict(visualType=kind,projections=projs,prototypeQuery=q,vcObjects=props,objects=obj,drillFilterOtherVisuals=True)
 cfg=dict(name=uuid.uuid5(uuid.NAMESPACE_URL,current+str(z)).hex[:20],layouts=[dict(id=0,position=pos)],singleVisual=sv)
 V.append(dict(**pos,config=json.dumps(cfg),filters='[]'))
def page(name,index):
 return dict(name='ReportSection'+str(index),displayName=name,ordinal=index,width=1280,height=720,displayOption=1,visualContainers=V.copy(),filters='[]',config=json.dumps(dict(objects=dict(background=[dict(properties=dict(color=color('EAF1F4'),transparency=lit('0D')))]))))
pages=[]
def dashboard(idx,title,cards,charts,details,fields):
 global current,measures
 current=list(annual)[idx]
 measures=annual[current]
 V.clear()
 for i,n in enumerate(cards):
  visual('card',{'Rate':'Default rate','Limit share':'Limit share in default'}.get(n.rsplit(' ',1)[0],n.rsplit(' ',1)[0]),16+315*i,10,304,100,[('Values',n)],'026965')
 for i,(kind,t,dim,kpi) in enumerate(charts):
  visual(kind,t,16+i*630,120,618,240,[('Category',dim),('Y',kpi)],'007971' if i==0 else 'B14B29')
 visual('tableEx',details,16,370,1248,340,[('Values',n) for n in fields])
 pages.append(page(title,idx))

for idx,(name,title,dimension) in enumerate([
    ('Status','01   September 2005','September repayment code'),
    ('Transition','02   August to September','Months with code 2+ in August and September'),
    ('Frequency','03   Six-month history','Months with code 2+ from April to September')]):
    c,d,r,s,l,f=[k+' '+name for k in ['Clients','Defaults','Rate','Share','Limits','Limit share']]
    dashboard(idx,title,[c,d,r,f],[
        ('clusteredColumnChart','Next-month default rate within each group','segment',r),
        ('clusteredColumnChart','Share of all 6,636 defaults','segment',s)],
        dimension+'   /   Taiwan  •  limits in NT$, not losses',['segment',c,d,r,s,l,f])
save('Portfolio.Report/report.json',dict(config=json.dumps(dict(version='5.68',themeCollection={},activeSectionIndex=0,settings=dict(useStylableVisualContainerHeader=True))),layoutOptimization=0,resourcePackages=[],sections=pages))
