"""Rebuild the digital controller traces. No third-party Python packages needed."""
import csv
from pathlib import Path
import sys

COLUMNS = ['case_id','reset','enable','input_a','input_b','expected_output']
EXTRA = [('S01','011x','x'), ('S02','011z','x'), ('S03','111x','0')]
NOTES = dict(T04='Enable low with both inputs high', T07='B low',
             T08='Enabled AND', T09='Reset asserted with enable low',
             T16='Reset dominates enabled inputs', S01='Synthetic missing B (X)',
             S02='Synthetic nonbinary B (Z)', S03='Synthetic reset with unknown B')
def parse(rows):
    if not rows or rows[0] != COLUMNS or len(rows)!=17:
        raise ValueError('Expected a header and exactly 16 rows')
    cases=[]
    for i,r in enumerate(rows[1:],1):
        if len(r)!=6 or r[0] != 'T%02d'%i:
            raise ValueError('Missing, extra or misordered fields in row %d'%i)
        if any(v not in ('0','1') for v in r[1:]):
            raise ValueError('Missing or nonbinary value in '+r[0])
        cases.append((r[0], ''.join(r[1:5]), r[5]))
    if len(set(v for _,v,_ in cases)) != 16:
        raise ValueError('Duplicate inputs')
    return cases
def model(bits):
    # Four-state bitwise AND. A controlling zero masks unknown inputs.
    r,en,a,b=bits
    terms=[{'0':'1','1':'0'}.get(r,'x'),en,a,b]
    return '0' if '0' in terms else ('1' if all(t=='1' for t in terms) else 'x')
def main():
    with open('practice-data.csv',newline='',encoding='utf-8-sig') as f:
        rows=list(csv.reader(f))
    cases=parse(rows)+EXTRA
    rejects=[]
    for label,bad in [('M01',''),('M02','2')]:
        trial=[r.copy() for r in rows]
        trial[8][4]=bad
        try: parse(trial)
        except ValueError as e:
            rejects.append((label, 'Synthetic T08 input_b = '+(bad or 'empty'), 'reject', 'reject', 'PASS',str(e)))
        else: raise RuntimeError('Invalid data accepted')
    Path('vectors.mem').write_text(''.join(b+y+'\n' for _,b,y in cases),encoding='ascii')
    values=[model(b) for _,b,_ in cases]
    if '--check-rtl' in sys.argv:
        measured=Path('rtl-results.txt').read_text().splitlines()
        if len(measured)!=len(cases):raise RuntimeError('Incomplete RTL run')
        for i,(_,b,y) in enumerate(cases):
            if measured[i].split()!=[str(i+1),b,y,values[i]]:
                raise RuntimeError('RTL/model mismatch at '+str(i+1))
        print('RTL matched the independent reference for all 19 intervals.')
    trace=['$version Python four-state reference trace $end','$timescale 1ps $end','$scope module controller $end']
    names=['reset','enable','input_a','input_b','expected','output_y']
    ids='abcdef'
    trace += ['$var wire 1 '+c+' '+n+' $end' for c,n in zip(ids,names)]
    trace += ['$upscope $end','$enddefinitions $end']
    report=[];log=[]
    for i,((name,b,want),got) in enumerate(zip(cases,values)):
        if want!=got:raise RuntimeError(name+' mismatch')
        trace+=['#'+str(1000*i)]+[v+c for v,c in zip(b+want+got,ids)]
        log.append(f'{name}  [{i:2d},{i+1:2d}) ns  REAB={b}  expected={want}  observed={got}  PASS')
        report.append((name,NOTES.get(name,'Supplied REAB '+b),want,got,'PASS',f'trace.log line {i+1}, {i} to {i+1} ns'))
    Path('trace.log').write_text('\n'.join(log)+'\n',encoding='ascii')
    Path('reference.vcd').write_text('\n'.join(trace+['#19000'])+'\n',encoding='ascii')
    with open('validation-results.csv','w',newline='',encoding='ascii') as f:
        writer=csv.writer(f)
        writer.writerow(['test_id','test_case','expected','observed','pass_fail','evidence'])
        writer.writerows(report+rejects)
    print('\n'.join(log))
    print('PASS: 16 supplied cases, 3 four-state checks and 2 rejected malformed CSV rows.')
if __name__=='__main__':main()
