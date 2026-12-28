// Run from the repository root with @oai/artifact-tool available to Node.
import {Workbook, SpreadsheetFile, FileBlob} from '@oai/artifact-tool'
import fs from 'node:fs/promises'
import assert from 'node:assert/strict'

const source = JSON.parse(await fs.readFile('evidence/finance.json','utf8'))
const out = 'outputs/pricing-22632'
await fs.mkdir(out,{recursive:true})
const wb = Workbook.create()
const names = ['Summary','Assumptions','Calculations','Evidence']
const [s,a,b,e] = names.map(name=>wb.worksheets.add(name))
const cell=(sheet,address)=>sheet.getRange(address)
const put=(sheet,address,value)=>{cell(sheet,address).values=[[value]]}
const fx=(sheet,address,expr,fmt)=>{
  const r=cell(sheet,address)
  r.formulas=[['='+expr]]
  r.format.font.color=expr.includes('!')?'#08734D':'#101820'
  if(fmt) r.setNumberFormat(fmt)
}
const gbp='"£"#,##0.00;("£"#,##0.00);"£0.00"', pct='0.0%;(0.0%);0.0%', num='#,##0'
const price='"£"0.000', navy='#15394A', teal='#136C66'
const band=(sh,n,text)=>{
  const r=cell(sh,'B'+n+':G'+n)
  r.format.fill=navy
  r.format.font={name:'Calibri',size:10,color:'#FFFFFF',bold:true}
  put(sh,'B'+n,text)
}
const header=(sh,n,values)=>{
  const r=cell(sh,'B'+n+':G'+n)
  r.values=[values]
  r.format.fill='#DFEBEF'
  r.format.font.bold=true
  r.format.horizontalAlignment='center'
}
function input(sh,addr,v,fmt){
  const r=cell(sh,addr)
  put(sh,addr,v)
  r.format.fill='#E4F0FF'
  r.format.font.color='#154DB1'
  if(fmt) r.setNumberFormat(fmt)
}
function warn(sh,addr,condition){
  cell(sh,addr).conditionalFormats.addCustom(condition,{fill:'#FBE2DC',font:{bold:true,color:'#942F18'}})
}
const cases=['Base','Downside','Upside']
for(const [i,sh] of [s,a,b,e].entries()){
  sh.showGridLines=false
  const area=cell(sh,'A1:G31')
  area.format.font={name:'Calibri',size:10,color:navy}
  area.format.rowHeight=19
  area.format.verticalAlignment='center'
  ;[23,236,132,126,133,145,145].forEach((w,k)=>sh.getCell(0,k).format.columnWidthPx=w)
  put(sh,'B2',['Pricing decisions','Scenario assumptions','Contribution model','Historical evidence'][i])
  cell(sh,'B2').format.font={size:16,bold:true,color:teal,name:'Calibri'}
  cell(sh,'B2').format.rowHeight=30
  if(i<3){
    put(sh,'B3','Case selected')
    if(i===0){
      input(sh,'C3',cases[0])
      cell(sh,'C3').dataValidation={rule:{type:'list',values:cases}}
    }else fx(sh,'C3','Summary!$C$3')
    cell(sh,'C3').format.horizontalAlignment='center'
    cell(sh,'C3').format.borders={preset:'outside',style:'dashed',color:teal}
  }
}
put(e,'B3','Online Retail II  /  UK orders  •  Aggregate inputs from evidence/finance.json')
band(e,5,'01    Hand warmer   /   SKU 22632')
put(e,'B6','September 2010 – May 2011   •   Only purchases with a supported price gap enter the model.')
const sku=source.sku22632
;[['Units','units'],['Product sales','sales'],['Peer gap','gap'],['Accounts','accounts'],['Invoices','invoices'],
  ['Flat comparison, all small orders','flat'],['Gap after daily volume exclusion','daily_gap']].forEach(([name,key],i)=>{
    put(e,'B'+(7+i),name)
    put(e,'C'+(7+i),sku[key])
    cell(e,'C'+(7+i)).setNumberFormat([0,3,4].includes(i)?num:gbp)
  })
band(e,15,'02    Account review   /   20 products')
put(e,'B16','June – October 2011 selections   •   Five months pooled. Each row is a separate strategy.')
header(e,17,['Strategy and monthly cap','Reviews','Gap (GBP)','','',''])
;['pricing_5','discount_5','pricing_6','pricing_10'].forEach((key,i)=>{
  const n=18+i
  cell(e,'B'+n+':D'+n).values=[[key.replace('_','  /  '),...source.queue[key]]]
  cell(e,'D'+n).setNumberFormat(gbp)
})
put(e,'B23','Source   •   Daqing Chen, Online Retail II, UCI, CC BY 4.0. The account study excludes SKU 22632.')
put(e,'B24','The daily exclusion removes purchases when one buyer takes over 24 units of the SKU on a date.')

fx(a,'D3','IF(C3="Base",1,IF(C3="Downside",2,IF(C3="Upside",3,0)))')
put(a,'E3','Case number')
cell(a,'D3:D29').format.horizontalAlignment='center'
put(a,'B4','Blue cells are illustrative. Finance owns costs, Sales owns recovery and Analytics owns volume and yield.')
const drivers=[
  ['Price gap recovered',pct,[.6,.2,1],1,'Share of the £0.25 difference passed through to price.'],
  ['Change in units',pct,[-.05,-.15,0],null,'Expected unit change relative to the original 108 units.'],
  ['Variable cost per unit',gbp,[1,1.25,.85],null,'Same unit cost before and after the change.'],
  ['Review cost per account',gbp,[5,10,2],null,'Charge once per account review in each study.'],
  ['Portfolio yield',pct,[.25,0,.5],1,'Contribution per pound of gap before review costs.']
]
drivers.forEach(([label,fmt,values,max,note],i)=>{
  const n=6+i*5
  cell(a,'B'+n+':G'+n).format.fill='#DFEBEF'
  cell(a,'B'+n+':G'+n).format.font.bold=true
  put(a,'B'+n,label)
  fx(a,'C'+n,'CHOOSE($D$3,C'+(n+1)+',C'+(n+2)+',C'+(n+3)+')',fmt)
  put(a,'E'+n,'Active selection')
  put(a,'E'+(n+1),note)
  cases.forEach((name,j)=>{
    const row=n+j+1,ref='C'+row
    put(a,'B'+row,name)
    input(a,ref,values[j],fmt)
    fx(a,'D'+row,'IF(AND(ISNUMBER('+ref+'),'+ref+'>='+(i===1?-1:0)+(max?', '+ref+'<=1':'')+'),"Ready","Check input")')
  })
  fx(a,'D'+n,'IF(D3=0,"Check input",CHOOSE($D$3,D'+(n+1)+',D'+(n+2)+',D'+(n+3)+'))')
  warn(a,'D'+n+':D'+(n+3),'D'+n+'="Check input"')
})
band(b,5,'01    Hand warmer   /   GBP')
fx(b,'C5','IF(AND(COUNT(Evidence!C7:C10)=4,MIN(Evidence!C7:C10)>=0,Evidence!C7>0,Evidence!C10>0,Assumptions!D6="Ready",Assumptions!D11="Ready",Assumptions!D16="Ready",Assumptions!D21="Ready"),"Ready","Check input")')
const pilot=[
 ['Original unit price','Evidence!C8/Evidence!C7',price],
 ['Maximum uplift per unit','Evidence!C9/Evidence!C7',price],
 ['Modelled unit price','C6+C7*Assumptions!$C$6',price],
 ['Expected units','Evidence!C7*(1+Assumptions!$C$11)','0.0'],
 ['Modelled revenue','C8*C9',gbp],
 ['Original contribution','Evidence!C8-Evidence!C7*Assumptions!$C$16',gbp],
 ['Contribution before review','C10-C9*Assumptions!$C$16',gbp],
 ['Review expense','Evidence!C10*Assumptions!$C$21',gbp],
 ['Incremental contribution','C12-C13-C11',gbp],
 ['Break-even units','IF(C8>Assumptions!$C$16,MAX(0,ROUNDUP(ROUND((C11+C13)/(C8-Assumptions!$C$16),9),0)),"n.a.")',num],
 ['Revenue change','C10-Evidence!C8',gbp]
]
pilot.forEach(([label,expr,fmt],i)=>{
  put(b,'B'+(6+i),label)
  fx(b,'C'+(6+i),'IF($C$5="Ready",'+expr+',"n.a.")',fmt)
})
put(b,'E9','Fractional units represent expected demand.')
put(b,'E15','Minimum whole units at positive unit margin.')
band(b,18,'02    Review alternatives   /   GBP')
fx(b,'C18','IF(AND(COUNT(Evidence!C18:D21)=8,MIN(Evidence!C18:D21)>=0,Assumptions!D21="Ready",Assumptions!D26="Ready"),"Ready","Check input")')
header(b,19,['Decision','Extra reviews','Gap change','At yield','Review cost','Net change'])
;[['Start at five',18,0],['Switch from discount at five',18,19],['Five to six',20,18],['Six to ten',21,20],['Five to ten',21,18]].forEach(([label,to,from],i)=>{
  const n=20+i
  put(b,'B'+n,label)
  const diff=c=>'Evidence!'+c+to+(from?'-Evidence!'+c+from:'')
  ;[diff('C'),diff('D'),'D'+n+'*Assumptions!$C$26','C'+n+'*Assumptions!$C$21','E'+n+'-F'+n].forEach((expr,k)=>{
    fx(b,'CDEFG'[k]+n,'IF($C$18="Ready",'+expr+',"n.a.")',k?gbp:num)
  })
})
put(b,'B26','Review cost uses the change in workload. Switching has no extra reviews and excludes implementation costs.')
put(b,'B27','The five-to-ten comparison includes both intermediate steps. Do not add these alternatives together.')
for(const row of [5,18]){
  cell(b,'C'+row).format.font.color='#FFFFFF'
  warn(b,'C'+row,'C'+row+'="Check input"')
}

put(s,'D3','   Choose a case here. Edit the blue values on Assumptions.')
band(s,5,'01    Hand warmer   /   SKU 22632')
put(s,'B6','September 2010 – May 2011   •   Confirm the volume agreement before changing the price.')
header(s,7,['Measure','Current','Scenario','Change','',''])
for(const [i,label,base,model,delta,fmt] of [
  [8,'Unit price','Calculations!C6','Calculations!C8','D8-C8',price],
  [9,'Expected units','Evidence!C7','Calculations!C9','D9-C9','0.0'],
  [10,'Product sales','Evidence!C8','Calculations!C10','Calculations!C16',gbp],
  [11,'Contribution after review','Calculations!C11','Calculations!C12-Calculations!C13','Calculations!C14',gbp]
]){
  put(s,'B'+i,label)
  ;[base,model,delta].forEach((expr,k)=>fx(s,'CDE'[k]+i,'IF(Calculations!$C$5="Ready",'+expr+',"n.a.")',fmt))
}
cell(s,'B11:E11').format.fill='#DBEDE9'
cell(s,'B11:E11').format.font.bold=true
put(s,'B13','Break-even units')
fx(s,'C13','Calculations!C15',num)
put(s,'E13','Whole units needed to preserve contribution.')
put(s,'B14','Scenario result')
fx(s,'C14','IF(ISNUMBER(E11),IF(ROUND(E11,2)>0,"Gain",IF(ROUND(E11,2)<0,"Loss","Break even")),"Check input")')
warn(s,'C14','OR(C14="Loss",C14="Check input")')
put(s,'D14','   The 17 invoices came from one buyer over two days. Demand response is unknown.')
band(s,16,'02    Review capacity   /   GBP')
put(s,'B17','20 other products   •   June – October 2011 selections. Compare one alternative at a time.')
header(s,18,['Monthly review decision','Extra reviews','Gap change','At yield','Review cost','Net change'])
for(let n=19;n<=23;n++){
  for(const col of 'BCDEFG') fx(s,col+n,'Calculations!'+col+(n+1),col==='B'?null:col==='C'?num:gbp)
}
warn(s,'G19:G23','G19<0')
warn(s,'G19:G23','G19="n.a."')
put(s,'B25','The product scenario uses unit margins. The review alternatives use effective yield. Keep the two results separate.')
put(s,'B26','If inputs are missing, check the selected assumptions and the historical data on Evidence.')
for(const row of [6,17,25,26])cell(s,'B'+row).format.font.italic=true

wb.recalculate()
const file=out+'/Pricing-scenarios.xlsx'
await (await SpreadsheetFile.exportXlsx(wb)).save(file)
const saved=await SpreadsheetFile.importXlsx(await FileBlob.load(file))
const summary=saved.worksheets.getItem('Summary')
assert.equal(summary.getRange('C3').values[0][0],'Base')
assert(Math.abs(summary.getRange('E11').values[0][0]-5.8)<1e-8)
console.log((await saved.inspect({kind:'table',range:'Summary!B8:E11',include:'values,formulas',tableMaxRows:4,tableMaxCols:4,maxChars:650})).ndjson)
console.log((await saved.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!',options:{useRegex:true,maxResults:5}})).ndjson)
if(process.argv.includes('--preview')){
  for(const [i,sheetName] of names.entries()){
    const png=await wb.render({sheetName,range:'A1:G'+[27,30,28,25][i],scale:.80,format:'png'})
    await fs.writeFile(out+'/'+sheetName+'.png',new Uint8Array(await png.arrayBuffer()))
  }
}
