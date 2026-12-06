# GNU GPL version 3; https://dimlanguage.wordpress.com
# DIM 1.5 / DIMpl 1.3 development baseline
"""Regenerate published DIM examples and record actual interpreter results."""
import csv
import hashlib
import json
import math
from compiler.dimc import compile_source, VERSION
from interpreter.dim import Machine, __version__ as interpreter_version
from test_support import ROOT, execute_counted

FIELDS = ['program','mode','case','compiler','interpreter','dimensions','populated_cells',
          'spatial_shared_cells','allocated_temporal_reuse_cells','entry_rewritten',
          'executed_instructions','distinct_arrows','inputs','expected','actual','status','error','sha256']

def verify(path, cases, mode, compiler):
    blob = path.read_bytes()
    metadata = dict(line[4:].split(': ',1) for line in blob.decode('utf-8').splitlines()
                    if line.startswith('REM ') and ': ' in line)
    for i, case in enumerate(cases,1):
        m=Machine.load(path)
        initial=m.get((0,)*m.d)
        row=dict(program=path.stem,mode=mode,case=i,compiler=compiler,
                 interpreter=interpreter_version+' (development)',dimensions=m.d,
                 populated_cells=len(m.memory),spatial_shared_cells=metadata.get('Spatial shared cells',''),
                 allocated_temporal_reuse_cells=metadata.get('Temporal reused cells',''),
                 inputs=json.dumps(case['inputs'],separators=(',',':')),
                 expected=json.dumps(case['expected'],separators=(',',':')),
                 sha256=hashlib.sha256(blob).hexdigest(),status='FAIL',error='')
        try:
            actual,steps,arrows=execute_counted(m,case['inputs'])
            expected=case['expected']
            row.update(actual=json.dumps(actual,separators=(',',':')),executed_instructions=steps,
                       distinct_arrows=arrows,entry_rewritten=m.get((0,)*m.d)!=initial)
            if len(actual)!=len(expected) or not all(math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-12) for a,b in zip(actual,expected)):
                raise AssertionError('Numerical output differs from expected')
            row['status']='PASS'
        except Exception as e:
            row['error']=f'{type(e).__name__}: {e}'
        print(f'{path.stem} mode {mode} case {i}: {row["status"]}',flush=True)
        yield row

def main():
    rows=[]
    for src in sorted((ROOT/'examples/dimpl').glob('*.dimpl')):
        cases=json.loads(src.with_suffix('.tests.json').read_text(encoding='utf-8'))['cases']
        for mode in range(1,5):
            path=ROOT/'examples/dim/generated'/f'mode-{mode}'/f'{src.stem}.dim'
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(compile_source(src.read_text(encoding='utf-8'),mode,src.name).encode('utf-8'))
            rows.extend(verify(path,cases,mode,VERSION+' (development)'))
    for path in sorted((ROOT/'examples/dim/handwritten').glob('*.dim')):
        cases=json.loads(path.with_suffix('.tests.json').read_text(encoding='utf-8'))['cases']
        rows.extend(verify(path,cases,'handwritten',''))
    with (ROOT/'tests/results.csv').open('w',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=FIELDS,lineterminator='\n')
        writer.writeheader();writer.writerows(rows)
    print(f'{sum(r["status"]=="PASS" for r in rows)}/{len(rows)} executions passed')
    return int(any(r['status']!='PASS' for r in rows))

if __name__=='__main__':
    raise SystemExit(main())
