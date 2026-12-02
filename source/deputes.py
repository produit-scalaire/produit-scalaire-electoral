# Votes nominatifs des députés en fonction, pour les questions adossées à un scrutin public des 16e et 17e législatures.
# Source : données ouvertes de l'Assemblée nationale (Licence Ouverte 2.0), via la mise en forme du projet « Je vote qui ? »
# (https://github.com/Fasterious/jevotequi, dossier web/public/data).
# Usage : python3 deputes.py CHEMIN/jevotequi/web/public/data   -> écrit deputes_votes.json, puis lancer build.py
import json, os, re, sys, glob
here = os.path.dirname(os.path.abspath(__file__))
src = sys.argv[1]
d = json.load(open(os.path.join(here, 'questions.json')))
V = json.load(open(os.path.join(here, 'votes_groupes.json')))
sys.path.insert(0, here)
GROUPES = {'RE':'REN','EPR':'REN','RN':'RN','LFI-NUPES':'LFI','LFI-NFP':'LFI','LR':'LR','DR':'LR','DEM':'MODEM',
           'SOC':'PS','SOC-A':'PS','HOR':'HOR','ECOLO':'ECO','ECOS':'ECO','LIOT':'LIOT','GDR':'PCF','GDR-NUPES':'PCF','UDR':'UDR'}
FAM = {'REN':'REN','DEM':'MODEM','SOC':'PS','ECO':'ECO','LFI':'LFI','GDR':'PCF','LIOT':'LIOT','HOR':'HOR','LR':'LR','UDR':'UDR','RN':'RN','NI':'NI'}
deps = json.load(open(os.path.join(src, 'deputes.json')))
cur = [x for x in deps if '17' in x['legs'] and not x['legs']['17'].get('to')]
cur.sort(key=lambda x: (x['nom'], x['prenom']))
details = {}
for f in glob.glob(os.path.join(src, 'details', '*.json')):
    leg = os.path.basename(f).split('-')[0]
    for num, s in json.load(open(f)).items(): details[(leg, int(num))] = s
out = {'deputes': [[f"{x['prenom']} {x['nom']}", FAM.get(x['legs']['17']['fam'], 'NI'), x['legs']['17'].get('dept', '')] for x in cur], 'votes': {}}
skipped = []
for q in d['questions']:
    if len(q['options']) != 2 or q['id'] not in V: continue
    m = None
    for s in q['sources']:
        m = re.search(r'datan\.fr/votes/legislature-(1[67])/vote_(\d+)', s['url'])
        if m: break
    if not m: continue
    leg, num = m.group(1), int(m.group(2))
    s = details.get((leg, num))
    if not s: skipped.append((q['id'], 'scrutin absent', num)); continue
    v = {GROUPES[g]: c for g, c in V[q['id']].items() if g in GROUPES}
    pour_opt = set()
    for p, pos in q['positions'].items():
        c = v.get(p)
        if not c or sum(c) == 0 or c[2] >= max(c[0], c[1]): continue
        pour_opt.add(pos if c[0] > c[1] else 1 - pos)
    if len(pour_opt) != 1: skipped.append((q['id'], 'sens incertain')); continue
    po = pour_opt.pop()
    # contrôle : les totaux du scrutin doivent correspondre au relevé utilisé pour la question
    tot = s['tot'][:3]
    vg = [sum(c[0] for c in V[q['id']].values()), sum(c[1] for c in V[q['id']].values()), sum(c[2] for c in V[q['id']].values())]
    if abs(tot[0]-vg[0]) > 12 or abs(tot[1]-vg[1]) > 12:
        skipped.append((q['id'], 'totaux différents', tot, vg)); continue
    vs = s['v']; line = []
    for x in cur:
        L = x['legs'].get(leg); c = vs[L['i']] if L and L['i'] < len(vs) else '.'
        line.append({'P': 'P', 'C': 'C'}.get(c, '.'))
    out['votes'][q['id']] = [po, ''.join(line)]
json.dump(out, open(os.path.join(here, 'deputes_votes.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(cur), 'députés,', len(out['votes']), 'questions'); [print(' ignorée :', *k) for k in skipped]
