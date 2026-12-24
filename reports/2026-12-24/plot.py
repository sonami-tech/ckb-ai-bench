import json
import re
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT/'data/metrics.json').read_text())
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold','svg.hashsalt':'ckb-benchmark-2026-12-24'})
BLUE = '#2563A6'
GRAY = '#8793A1'
RED = '#B54B45'


def label(model):
    return model.replace('claude-','Claude ').replace('-5-5',' 5.5').replace('-5-2',' 5.2').replace('gpt-','GPT ').replace('-',' ').title().replace('Gpt','GPT')


def save(fig,name):
    fig.savefig(ROOT/'figures'/f'{name}.png',dpi=180,bbox_inches='tight',facecolor='white',metadata={'Software':'Matplotlib'})
    fig.savefig(ROOT/'figures'/f'{name}.svg',bbox_inches='tight',facecolor='white',metadata={'Date':None})
    svg = ROOT/'figures'/f'{name}.svg'
    svg.write_text('\n'.join(line.rstrip() for line in re.sub(r'<!--.*?-->', '', svg.read_text(), flags=re.S).splitlines()).rstrip() + '\n')
    plt.close(fig)


models=list(DATA['models'])
y=np.arange(len(models))
fig,ax=plt.subplots(figsize=(10,8.2))
for offset,arm,color,name in ((-.17,'B',GRAY,'Without MCP'),(.17,'C',BLUE,'With MCP')):
    values=[100*DATA['models'][m][arm]['pass_rate'] for m in models]
    ax.barh(y+offset,values,height=.3,color=color,label=name)
ax.set_yticks(y,[label(m) for m in models]);ax.invert_yaxis();ax.set_xlim(0,100)
ax.set_xlabel('Verified pass rate (%)');ax.set_title('Matched model results',loc='left',pad=15)
ax.legend(frameon=False,loc='lower right');ax.xaxis.grid(True,color='#E5E9ED');ax.set_axisbelow(True)
fig.text(.125,.01,'Different task coverage across models; not a controlled model ranking. No synthetic observations.',fontsize=9,color='#46515C')
save(fig,'model-pass-rates')
fig,ax=plt.subplots(figsize=(9,8))
values=[DATA['models'][m]['delta']['tokens_per_pass_reduction_percent'] for m in models]
ax.barh(y,values,color=[BLUE if v>=0 else RED for v in values]);ax.set_yticks(y,[label(m) for m in models]);ax.invert_yaxis();ax.axvline(0,color='#46515C',linewidth=.8)
ax.set_xlabel('Token reduction per verified pass (%) · positive means fewer tokens with MCP')
ax.set_title('Cost of successful work includes failed attempts',loc='left',pad=15);ax.xaxis.grid(True,color='#E5E9ED');ax.set_axisbelow(True)
fig.text(.125,.01,'Recorded token usage. Claude input/cache accounting limitations are documented in the report.',fontsize=9,color='#46515C')
save(fig,'tokens-per-pass')
tasks=list(DATA['tasks']);values=[DATA['tasks'][t]['difference_pp'] for t in tasks]
fig,ax=plt.subplots(figsize=(10,9.8));y=np.arange(len(tasks))
ax.barh(y,values,color=[BLUE if v>=0 else RED for v in values]);ax.set_yticks(y,[t.removeprefix('task-').replace('-',' ') for t in tasks]);ax.invert_yaxis();ax.axvline(0,color='#46515C',linewidth=.8)
ax.set_xlabel('MCP pass-rate difference (percentage points)');ax.set_title('Task-level effect · equal model weight within each task',loc='left',pad=15)
ax.xaxis.grid(True,color='#E5E9ED');ax.set_axisbelow(True)
fig.text(.125,.01,'Evaluated model sets differ by task. Positive and negative outcomes are retained.',fontsize=9,color='#46515C')
save(fig,'task-effects')
print('Generated three PNG/SVG figures from the audited metrics.')
