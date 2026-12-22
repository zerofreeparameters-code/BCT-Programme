"""resumable job queue: runq.py jobs.json seconds    -- two workers, every job checkpoints every 120 s and at the end of the chunk"""
import sys, json, time, subprocess, os, struct
jobs = json.load(open(sys.argv[1])); tend = time.time() + float(sys.argv[2]); R = '../runs/'
def done(j):
    try:
        with open(R + j['id'] + '.ck', 'rb') as f: h = struct.unpack('4l', f.read(32)); return h[3] if j['engine'] == 'pigs' else struct.unpack('l', f.read(8))[0]
    except (FileNotFoundError, struct.error): return 0
def cmd(j, t): return ['./' + j['engine']] + [f'{k}={v}' for k, v in j.items() if k not in ('id', 'engine', 'cost')] + [f'out={R}{j["id"]}', 'ck=120', f'tlim={t:.0f}']
def progress():
    tot = sum(j['steps'] * j['cost'] for j in jobs); dn = sum(min(done(j), j['steps']) * j['cost'] for j in jobs); nd = sum(done(j) >= j['steps'] for j in jobs)
    with open('../PROGRESS_jobs.md', 'w') as f:
        f.write(f'jobs file {sys.argv[1]}: {nd}/{len(jobs)} finished, {100*dn/tot:.1f} % of the work, {time.ctime()}\n\n| job | steps done | steps wanted |\n|---|---|---|\n')
        for j in jobs: f.write(f"| {j['id']} | {min(done(j), j['steps'])} | {j['steps']} |\n")
    return nd, 100 * dn / tot
run = {}; bad = []
while True:
    for p in list(run):
        if p.poll() is not None:
            j, lf = run.pop(p); lf.close()
            if p.returncode not in (0, 3): bad.append(j['id']); print('FAILED', j['id'], open('../logs/' + j['id'] + '.log').read()[-300:])
    left = tend - time.time(); act = {j['id'] for j, _ in run.values()}
    if left > 8:
        for j in jobs:
            if len(run) >= 2: break
            if j['id'] in act or j['id'] in bad or done(j) >= j['steps']: continue
            lf = open('../logs/' + j['id'] + '.log', 'a'); run[subprocess.Popen(cmd(j, left - 4), stdout=lf, stderr=lf)] = (j, lf); act.add(j['id'])
    if not run: break
    time.sleep(0.3)
nd, pc = progress(); print(f'{nd}/{len(jobs)} jobs finished, {pc:.1f} % of the work, {time.ctime()}', 'FAILED: ' + str(bad) if bad else '')
