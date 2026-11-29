import json, glob, sys
for f in sorted(glob.glob(sys.argv[1] if len(sys.argv) > 1 else 'study_*.json')):
    r = json.load(open(f)); e = r['eig']
    K2 = (0.05 * 4.442882938158366) ** 2
    print(f"{f[6:-5]:22s} N={r['N']:7d} G1 {e['G'][1]:.4f} G2 {e['G'][2]:.4f} T {e['G'][3]:.4f} | X0 {e['X'][0]:.4f} X1 {e['X'][1]:.4f} | L0 {e['L'][0]:.4f} W0 {e['W'][0]:.4f} K0 {e['K'][0]:.4f} | a {K2/e['s100_0.05'][0]:.5f}")
