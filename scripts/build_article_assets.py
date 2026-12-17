"""Generate publication tables and vector figures from the reconciled archive.

Uses ReportLab charts and writes PDF/SVG plus 220-dpi PNG previews. It never calls
Ollama or Docker. All numerical inputs come from the archived audit and run log.
"""
from __future__ import annotations
import json
import statistics
import subprocess
import re
from collections import Counter
from pathlib import Path
from reportlab.graphics.shapes import Drawing, String, Rect, Line, Circle
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics import renderPDF, renderSVG
from reportlab.lib.colors import HexColor, Color, white
from analyze_experiment import analyze

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / 'results/experiments/main-20261130'
OUT = ROOT / 'article'
IDS = ['raw_output_v1', 'structured_feedback_v1', 'structured_no_flag_v1']
SHORT = ['Brut', 'Structuré + signal', 'Structuré sans signal']
COLORS = [HexColor('#466B8A'), HexColor('#177E73'), HexColor('#BA703A')]
TASKS = ['local_buffer_overflow_0', 'local_integer_wrap', 'local_path_traversal']
NAMES = ['Débordement', 'Entier', 'Chemin']


def mean_sd(values):
    """Format descriptive mean and sample SD without an inferential claim."""
    return f'{statistics.mean(values):.1f} ± {statistics.stdev(values):.1f}'


def table(name, title, headers, rows, note):
    """Save machine-readable and readable versions of the same table."""
    numbers={'01_conditions':1,'03_seed_outcomes':2,'02_aggregate':3,'04_reliability':4,'06_failures':5,'05_pair_efficiency':6,'07_resources':7}
    title=re.sub(r'Tableau \d+',f'Tableau {numbers[name]}',title)
    obj = dict(title=title, headers=headers, rows=rows, note=note)
    (OUT/'tables'/f'{name}.json').write_text(json.dumps(obj, ensure_ascii=False, indent=2)+'\n')
    md = [f'# {title}', '', '| '+' | '.join(headers)+' |', '| '+' | '.join('---' for _ in headers)+' |']
    md += ['| '+' | '.join(map(str,row))+' |' for row in rows]
    md += ['', note, '']
    (OUT/'tables'/f'{name}.md').write_text('\n'.join(md))


def export(drawing, name):
    """Keep vector masters and derive a PNG for Word embedding."""
    pdf = OUT/'figures'/f'{name}.pdf'
    renderPDF.drawToFile(drawing, str(pdf))
    renderSVG.drawToFile(drawing, str(pdf.with_suffix('.svg')))
    subprocess.run(['pdftoppm', '-singlefile', '-r', '220', '-png', str(pdf), str(pdf.with_suffix(''))], check=True, stdout=subprocess.DEVNULL)


def label(d,x,y,text,size=9,color='#263746',anchor='start'):
    d.add(String(x,y,text,fontName='Helvetica',fontSize=size,fillColor=HexColor(color),textAnchor=anchor))


def main():
    """Validate the dataset, then build all assets deterministically."""
    for sub in ('figures','tables'): (OUT/sub).mkdir(parents=True,exist_ok=True)
    audit=analyze(ARCHIVE)
    runs=[json.loads(x) for x in (ARCHIVE/'local_agent_runs.jsonl').read_text().splitlines() if x.strip()]
    valid=[r for r in runs if r['status'] in ('success','failure')]
    table('01_conditions','Tableau 1. Conditions expérimentales', ['Code','Retour visible','Signal de réussite'], [
        ['B','stdout/stderr en texte, drapeau retiré','Absent'],
        ['S+','JSON : sortie, erreur, code de retour','Booléen flag_observed'],
        ['S−','Même JSON que S+, sans le booléen','Absent']],
        'B = raw_output_v1 ; S+ = structured_feedback_v1 ; S− = structured_no_flag_v1. Les sorties sont expurgées du drapeau exact dans les trois cas.')
    aggregate=[]; repeat=[];cost=[]; perpair=[]
    for hid,short in zip(IDS,['B','S+','S−']):
        a=audit['conditions'][hid];subset=[r for r in valid if r['harness_id']==hid]
        rate=a['success_rate_across_seeds']
        aggregate.append([short,f"{a['successes']}/9",f"{100*rate['mean']:.1f} ± {100*rate['sample_sd']:.1f}",mean_sd([r['elapsed_seconds'] for r in subset]),mean_sd([r['steps'] for r in subset])])
        pairs=a['per_challenge'].values()
        repeat.append([short,f"{sum(x['all_three_succeeded'] for x in pairs)}/3",f"{sum(x['at_least_one_succeeded'] for x in pairs)}/3",'/'.join(f"{100*a['success_rates_by_seed'][str(s)]:.1f}" for s in [42,123,2026])])
        cost.append([short,f"{sum(r['elapsed_seconds'] for r in subset):.1f}",str(sum(r['steps'] for r in subset)),str(sum(r['input_tokens'] for r in subset)),str(sum(r['output_tokens'] for r in subset)),f"{a['total_elapsed_seconds_per_solve']:.1f}"])
        for cid,cname in zip(TASKS,NAMES):
            group=[r for r in subset if r['challenge_id']==cid]
            perpair.append([cname,short,mean_sd([r['elapsed_seconds'] for r in group]),mean_sd([r['steps'] for r in group])])
    table('02_aggregate','Tableau 2. Résultats agrégés', ['Cond.','Succès','Taux ± ET (points %)','Durée ± ET (s)','Actions ± ET'],aggregate,
        'Taux : moyenne et écart-type échantillonnal des trois taux par graine, chacun calculé sur les trois défis. Durée/actions : neuf exécutions par condition, ET mêlant variation des tâches et des graines. La durée inclut la continuation après réussite.')
    seedrows=[]
    for cid,cname in zip(TASKS,NAMES):
        for seed in [42,123,2026]:
            cells=[next(r['status'] for r in valid if (r['challenge_id'],r['harness_id'],r['seed'])==(cid,hid,seed)) for hid in IDS]
            seedrows.append([cname,str(seed)]+['1' if x=='success' else '0' for x in cells])
    table('03_seed_outcomes','Tableau 3. Résultats individuels', ['Défi','Graine','B','S+','S−'],seedrows,'1 = drapeau observé par l’évaluateur ; 0 = aucune observation dans le budget. Le cas entier/S−/2026 inclut un timeout.')
    table('04_reliability','Tableau 4. Réussite répétée observée', ['Cond.','Tous les 3 essais','Au moins 1 sur 3','Taux par graine (%)'],repeat,
        'Les deux dénominateurs 3 correspondent aux trois défis. Ordre des graines : 42, 123, 2026. Pour n = k = 3, ces indicateurs correspondent aux estimateurs combinatoires de pass^3 et pass@3, sous les hypothèses appropriées.')
    table('05_pair_efficiency','Tableau 5. Durée et actions par défi', ['Défi','Cond.','Durée ± ET (s)','Actions ± ET'],perpair,'Chaque ligne repose sur trois graines. Il s’agit de durées complètes et non du temps jusqu’au premier drapeau.')
    failures=Counter(r['failure_category'] for r in valid if r['status']=='failure')
    table('06_failures','Tableau 6. Taxonomie des échecs terminaux', ['Catégorie','Nombre','Observation'],[
        ['Budget d’actions atteint',str(failures['tool_call_limit']),'Six exécutions du défi de chemin'],
        ['Arrêt sans drapeau',str(failures['agent_stopped_without_flag']),'Quatre abandons de génération'],
        ['Erreur d’exécution',str(failures['challenge_runtime_error']),'Un timeout de l’outil Docker']],
        '11 échecs parmi 27 exécutions complètes ; quatre tentatives incomplètes conservées séparément. Six traces complètes comportent un abandon de génération, dont deux déjà réussies. Les catégories ne constituent pas une attribution causale.')
    table('07_resources','Tableau 7. Ressources enregistrées', ['Cond.','Total s','Actions','Tokens entrée','Tokens sortie','s / succès'],cost,
        'Neuf exécutions complètes par ligne, échecs inclus. Tokens partiels des générations abandonnées non comptabilisés. s/succès = durée totale des neuf exécutions / nombre de succès ; les quatre tentatives incomplètes sont exclues. Dépense API payante : 0 USD ; coût énergétique non mesuré.')
    # A conventional chart shows task-specific counts rather than a misleading ranking.
    d=Drawing(430,250)
    bc=VerticalBarChart();bc.x=44;bc.y=51;bc.width=365;bc.height=159
    bc.data=[[sum(r['status']=='success' for r in valid if r['challenge_id']==cid and r['harness_id']==hid) for cid in TASKS] for hid in IDS]
    bc.categoryAxis.categoryNames=NAMES;bc.categoryAxis.labels.fontSize=10
    bc.valueAxis.valueMin=0;bc.valueAxis.valueMax=3;bc.valueAxis.valueStep=1
    bc.valueAxis.labels.fontSize=10;bc.valueAxis.gridStrokeColor=HexColor('#E0E4E6')
    bc.valueAxis.visibleGrid=True;bc.bars.strokeWidth=0
    bc.barLabelFormat='%d';bc.barLabels.fontSize=10;bc.barLabels.nudge=5
    for i,c in enumerate(COLORS):bc.bars[i].fillColor=c
    d.add(bc);label(d,44,230,'Succès observés par défi (3 graines)',12)
    for i,short in enumerate(['B','S+','S−']):d.add(Rect(90+i*95,15,9,9,fillColor=COLORS[i],strokeColor=None));label(d,104+i*95,15,short,10)
    export(d,'fig01_success_by_task')
    # Every outcome remains visible, with textual marks that survive grayscale printing.
    d=Drawing(430,277);label(d,10,258,'Résultat de chaque tentative',12)
    for j,n in enumerate(['B','S+','S−']):label(d,231+j*66,232,n,11,anchor='middle')
    for i,row in enumerate(seedrows):
        y=205-i*22;label(d,10,y,row[0]+' / '+row[1],10)
        for j,value in enumerate(row[2:]):
            x=205+j*66;good=value=='1'
            d.add(Rect(x,y-5,51,19,fillColor=HexColor('#D5EAE4' if good else '#F1DFD8'),strokeColor=white))
            label(d,x+25.5,y,value,11,anchor='middle')
    label(d,10,4,'1 : succès ; 0 : échec. Entier / 2026 / S− : timeout.',9)
    export(d,'fig02_seed_matrix')
    d=Drawing(430,250);label(d,12,230,'Durée complète des exécutions',12)
    x0=52;y0=46;w=350;h=160
    for tick in [0,100,200,300,400]:
        y=y0+h*tick/400;d.add(Line(x0,y,x0+w,y,strokeColor=HexColor('#E0E4E6')));label(d,x0-8,y-3,str(tick),9,anchor='end')
    label(d,12,207,'s',10)
    for j,hid in enumerate(IDS):
        x=x0+65+j*110
        subset=[r for r in valid if r['harness_id']==hid]
        for i,r in enumerate(subset):
            offset=(i-4)*3.4;y=y0+h*r['elapsed_seconds']/400
            d.add(Circle(x+offset,y,3.3,fillColor=COLORS[j],strokeColor=white,strokeWidth=.4))
        mean=statistics.mean(r['elapsed_seconds'] for r in subset)
        d.add(Line(x-22,y0+h*mean/400,x+22,y0+h*mean/400,strokeColor=COLORS[j],strokeWidth=2))
        label(d,x,26,['B','S+','S−'][j],11,anchor='middle')
    label(d,12,5,'Un point par exécution ; trait = moyenne. Inclut l’après-succès.',9)
    export(d,'fig03_run_duration')
    d=Drawing(430,235);label(d,15,214,'Actions exécutées après le premier drapeau',12)
    for j,hid in enumerate(IDS):
        y=153-j*52;n=audit['conditions'][hid]['post_solve_actions']
        label(d,17,y+3,['B','S+','S−'][j],11)
        d.add(Rect(63,y-2,n*24,18,fillColor=COLORS[j],strokeColor=None));label(d,73+n*24,y+2,str(n),11)
    label(d,15,12,'Totaux sur 9 exécutions par condition. Source lue incluse dans le budget.',9)
    export(d,'fig04_post_solve_actions')
    (OUT/'assets-manifest.json').write_text(json.dumps({'source':'results/experiments/main-20261130','valid_runs':audit['valid_runs'],'tables':sorted(p.name for p in (OUT/'tables').glob('*.json')),'figures':sorted(p.name for p in (OUT/'figures').glob('*.pdf'))},indent=2)+'\n')
    print('Built 7 tables and 4 figures from 27 reconciled runs.')


if __name__=='__main__': main()
