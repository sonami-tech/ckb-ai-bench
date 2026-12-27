import json
import re
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT/'data/metrics.json').read_text())
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'medium','svg.hashsalt':'ckb-benchmark-2026-12-27'})
BLUE = '#2563A6'
GRAY = '#8793A1'
RED = '#B54B45'


def label(model):
    return model.replace('claude-','Claude ').replace('-5-5',' 5.5').replace('-5-2',' 5.2').replace('gpt-','GPT ').replace('-',' ').title().replace('Gpt','GPT')


def task_label(task):
    labels = {
        'task-01-tip': 'Tip Retrieval', 'task-04-send-tx': 'Transaction Submission',
        'task-05-hashlock': 'Hashlock Contract', 'task-06-sudt-script': 'sUDT Script',
        'task-08-type-id-data-cell': 'Type-ID Data Cell', 'task-09-since-lock': 'Since Lock',
        'task-10-data-guard': 'Data Guard', 'task-11-token-conservation': 'Token Conservation',
        'task-acp-deposit': 'ACP Deposit', 'task-ccc-transaction-builder-repair': 'CCC Transaction-Builder Repair',
        'task-dao-withdrawal-planner': 'DAO Withdrawal Planner', 'task-javascript-state-transition': 'JavaScript State Transition',
        'task-type-id-upgrade': 'Type-ID Upgrade', 'task-xudt-issuance': 'xUDT Issuance', 'task-xudt-transfer': 'xUDT Transfer',
    }
    return labels.get(task, task.removeprefix('task-').replace('-', ' ').title())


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
fig.text(.125,.01,'Matched observations for each model; task and cohort coverage varies across rows.',fontsize=9,color='#46515C')
save(fig,'model-pass-rates')
fig,ax=plt.subplots(figsize=(9,8))
values=[DATA['models'][m]['delta']['tokens_per_pass_reduction_percent'] for m in models]
ax.barh(y,values,color=[BLUE if v>=0 else RED for v in values]);ax.set_yticks(y,[label(m) for m in models]);ax.invert_yaxis();ax.axvline(0,color='#46515C',linewidth=.8)
ax.set_xlabel('Token reduction per verified pass (%) · positive means fewer tokens with MCP')
ax.set_title('Recorded tokens per successful task, including failed work',loc='left',pad=15);ax.xaxis.grid(True,color='#E5E9ED');ax.set_axisbelow(True)
fig.text(.125,.01,'Recorded token usage. Claude input/cache accounting limitations are documented in the report.',fontsize=9,color='#46515C')
save(fig,'tokens-per-pass')
tasks=list(DATA['tasks']);values=[DATA['tasks'][t]['difference_pp'] for t in tasks]
fig,ax=plt.subplots(figsize=(10,9.8));y=np.arange(len(tasks))
ax.barh(y,values,color=[BLUE if v>=0 else RED for v in values]);ax.set_yticks(y,[task_label(t) for t in tasks]);ax.invert_yaxis();ax.axvline(0,color='#46515C',linewidth=.8)
ax.set_xlabel('MCP pass-rate difference (percentage points)');ax.set_title('Task-level effect · equal model weight within each task',loc='left',pad=15)
ax.xaxis.grid(True,color='#E5E9ED');ax.set_axisbelow(True)
fig.text(.125,.01,'Evaluated model sets differ by task. Positive and negative outcomes are retained.',fontsize=9,color='#46515C')
save(fig,'task-effects')
fig, ax = plt.subplots(figsize=(10, 9.2))
models = list(DATA['sweep_series'])
for row, model in enumerate(models):
    items = DATA['sweep_series'][model]
    offsets = np.linspace(-0.32, 0.32, len(items))
    for offset, item in zip(offsets, items):
        value = item['summary']['delta']['pass_percentage_points']
        ax.scatter(value, row + offset, s=32, color=BLUE if value >= 0 else RED, zorder=3)
        ax.annotate(str(item['sweep']), (value, row + offset), xytext=(5, 0), textcoords='offset points', fontsize=8, va='center')
ax.set_yticks(np.arange(len(models)), [label(m) for m in models])
ax.invert_yaxis()
ax.axvline(0, color='#46515C', linewidth=.8)
ax.set_xlabel('MCP correctness effect per completed sweep (percentage points)')
ax.set_title('Observed variation across completed sweeps', loc='left', pad=15)
ax.xaxis.grid(True, color='#E5E9ED')
fig.text(.125, .01, 'Numbers identify chronological sweeps; earlier split-run provenance is retained in the data.', fontsize=9, color='#46515C')
save(fig, 'sweep-effects')

fig, axes = plt.subplots(1, 2, figsize=(10, 4.7))
versions = ['First report', 'New completed sweeps', 'Version 2']
summaries = [DATA['previous_release'], DATA['added_completed_sweeps'], DATA['benchmark']]
y = np.arange(len(versions))
for offset, arm, color, name in ((-.17, 'B', GRAY, 'Without MCP'), (.17, 'C', BLUE, 'With MCP')):
    values = [100 * summary[arm]['pass_rate'] for summary in summaries]
    axes[0].barh(y + offset, values, height=.3, color=color, label=name)
    for at, value in zip(y + offset, values):
        axes[0].text(value + .5, at, f'{value:.1f}%', va='center', fontsize=9)
axes[0].set_yticks(y, versions)
axes[0].invert_yaxis()
axes[0].set_xlim(0, 80)
axes[0].set_xlabel('Verified correctness (%)')
handles, legend_labels = axes[0].get_legend_handles_labels()
fig.legend(handles, legend_labels, frameon=False, loc='upper center', bbox_to_anchor=(.5, .92), ncol=2, fontsize=9)
values = [summary['delta']['tokens_per_pass_reduction_percent'] for summary in summaries]
axes[1].barh(y, values, height=.5, color=BLUE)
axes[1].set_yticks(y, versions)
axes[1].invert_yaxis()
axes[1].set_xlim(0, max(values) * 1.3)
for at, value in zip(y, values):
    axes[1].text(value + .3, at, f'{value:.1f}%', va='center', fontsize=9)
axes[1].set_xlabel('MCP token reduction per verified pass (%)')
for ax in axes:
    ax.xaxis.grid(True, color='#E5E9ED')
    ax.set_axisbelow(True)
fig.suptitle('Report-version comparison', x=.125, ha='left', fontsize=13, fontweight='medium')
fig.tight_layout(rect=(0, .04, 1, .84))
save(fig, 'release-comparison')
print('Generated five PNG/SVG figures from the audited metrics.')
