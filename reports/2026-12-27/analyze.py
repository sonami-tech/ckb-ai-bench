import argparse
import collections
import csv
import gzip
import hashlib
import json
import statistics
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ARMS = ('B', 'C')
BINDINGS = ('task_content_sha256', 'budget', 'trial_challenge_sha256', 'chain_profile_sha256', 'execution_source', 'model_profile_sha256')


def load_rows(name):
    rows = json.loads(gzip.decompress((ROOT / 'data' / name).read_bytes()))
    assert len(rows) == len({r['attempt_id'] for r in rows}), 'duplicate attempt ID'
    return rows


def digest(document):
    return hashlib.sha256((json.dumps(document, sort_keys=True, separators=(',', ':'), ensure_ascii=True, allow_nan=False) + '\n').encode('ascii')).hexdigest()


def scored(r):
    return bool(r.get('correctness_eligible')) and r['grade']['status'] in ('passed', 'failed')


def complete_tokens(r):
    u = r['usage']
    return u['token_usage_status'] == 'complete' and all(type(u.get(k)) is int and u[k] >= 0 for k in ('prompt_tokens', 'completion_tokens', 'total_tokens')) and u['prompt_tokens'] + u['completion_tokens'] == u['total_tokens']


def mean(values):
    return statistics.mean(values) if values else None


def reduction(b, c):
    return 100 * (b - c) / b if b and c is not None else None


def pair_rows(rows):
    groups = collections.defaultdict(dict)
    for r in rows:
        if not scored(r):
            continue
        i = r['identity']
        key = (i['campaign_id'], i['task_id'], i['trial_id'], i['model_profile_sha256'])
        assert i['arm'] not in groups[key], 'multiple scored outcomes for an arm require explicit resolution'
        groups[key][i['arm']] = r
    pairs = [v for v in groups.values() if set(v) == set(ARMS)]
    for pair in pairs:
        for field in BINDINGS:
            assert pair['B']['identity'][field] == pair['C']['identity'][field], field
    return pairs


def summarize(rows):
    pairs = pair_rows(rows)
    token_pairs = [p for p in pairs if complete_tokens(p['B']) and complete_tokens(p['C'])]
    result = {'records': len(rows), 'outcomes': dict(collections.Counter(r['outcome'] for r in rows)), 'matched_pairs': len(pairs), 'token_complete_pairs': len(token_pairs)}
    for arm in ARMS:
        ar = [p[arm] for p in pairs]
        tr = [p[arm] for p in token_pairs]
        passed = sum(r['outcome'] == 'pass' for r in tr)
        u = {k: sum(r['usage'][k] for r in tr) for k in ('prompt_tokens', 'completion_tokens', 'total_tokens')}
        result[arm] = {'passes': sum(r['outcome'] == 'pass' for r in ar), 'pass_rate': mean([r['outcome'] == 'pass' for r in ar]), 'mean_agent_seconds': mean([r['timings']['agent_seconds'] for r in ar]), 'mean_model_calls': mean([r['usage']['model_calls'] for r in ar]), 'token_totals': u, 'mean_input_tokens': u['prompt_tokens'] / len(tr) if tr else None, 'mean_output_tokens': u['completion_tokens'] / len(tr) if tr else None, 'mean_total_tokens': u['total_tokens'] / len(tr) if tr else None, 'tokens_per_verified_pass': u['total_tokens'] / passed if passed else None, 'token_measured_passes': passed}
    b, c = result['B'], result['C']
    result['delta'] = {'pass_percentage_points': 100 * (c['pass_rate'] - b['pass_rate']) if pairs else None, 'total_token_reduction_percent': reduction(b['mean_total_tokens'], c['mean_total_tokens']), 'tokens_per_pass_reduction_percent': reduction(b['tokens_per_verified_pass'], c['tokens_per_verified_pass']), 'agent_time_reduction_percent': reduction(b['mean_agent_seconds'], c['mean_agent_seconds'])}
    result['paired_outcomes'] = dict(collections.Counter(('both_pass' if p['B']['outcome'] == p['C']['outcome'] == 'pass' else 'mcp_only_pass' if p['C']['outcome'] == 'pass' else 'baseline_only_pass' if p['B']['outcome'] == 'pass' else 'neither_pass') for p in pairs))
    return result


def family(model):
    return 'gpt-' + model.split('-')[1] if model.startswith('gpt-') else model


def validate_evidence(allrows):
    by_id = {r['attempt_id']: r for r in allrows}
    checked = collections.Counter()
    retry_links = []
    with tarfile.open(ROOT / 'provenance' / 'public-evidence.tar.gz') as archive:
        docs = {}
        for member in archive.getmembers():
            assert not member.name.startswith('/') and '..' not in Path(member.name).parts
            assert member.isfile()
            docs[member.name] = json.load(archive.extractfile(member))
        for aid, row in by_id.items():
            prefix = 'campaigns/' + row['identity']['campaign_id'] + '/attempts/' + aid + '/'
            assert docs[prefix + 'result.json'] == row
            intent = docs.get(prefix + 'intent.json')
            assert intent is not None
            assert intent['identity'] == row['identity']
            assert digest(intent) == row['intent_sha256']
            checked['intent_bindings'] += 1
            campaign = docs['campaigns/' + row['identity']['campaign_id'] + '/campaign.json']
            assert digest(campaign) == row['identity']['campaign_manifest_sha256']
            checked['manifest_bindings'] += 1
            evidence = docs.get(prefix + 'preflight-evidence.json')
            if evidence is not None:
                assert digest(evidence) == row['preflight']['evidence_sha256']
                checked['preflight_bindings'] += 1
            if intent.get('retry_ordinal', 0):
                predecessor = intent['retry']['predecessor_attempt_id']
                assert predecessor in by_id
                assert by_id[predecessor]['outcome'] == 'infra_fail'
                retry_links.append({'attempt_id': aid, 'predecessor_attempt_id': predecessor, 'task_id': row['identity']['task_id'], 'arm': row['identity']['arm']})
    return {'checks': dict(checked), 'retry_links': retry_links}


def enrich(result, allrows, selected, selection):
    previous_ids = set(selection['previous_selected_attempt_ids'])
    added = [r for r in selected if r['attempt_id'] not in previous_ids]
    previous = [r for r in selected if r['attempt_id'] in previous_ids]
    result['previous_release'] = summarize(previous)
    result['added_completed_sweeps'] = summarize(added)
    result['previous_models'] = {m: summarize([r for r in previous if r['identity']['requested_model'] == m]) for m in result['models']}
    result['previous_families'] = {m: summarize([r for r in previous if family(r['identity']['requested_model']) == m]) for m in result['families']}
    result['sweep_series'] = {}
    for item in result['coverage']:
        ids = set(item['campaign_ids'])
        rows = [r for r in allrows if r['identity']['campaign_id'] in ids]
        result['sweep_series'].setdefault(item['model'], []).append({'campaign_ids': sorted(ids), 'completed_utc': max(r['created_utc'] for r in rows), 'kind': item.get('kind', item.get('coverage_kind', 'split_core_and_funded_testnet')), 'summary': summarize(rows)})
    for items in result['sweep_series'].values():
        items.sort(key=lambda item: (item['completed_utc'], item['campaign_ids']))
        for index, item in enumerate(items, 1):
            item['sweep'] = index
    completed_ids = {cid for item in result['coverage'] for cid in item['campaign_ids']}
    full = [r for r in selected if r['identity']['campaign_id'] in completed_ids]
    result['all_full_sweeps'] = summarize(full)
    result['full_sweep_models'] = {m: summarize([r for r in full if r['identity']['requested_model'] == m]) for m in result['models'] if any(r['identity']['requested_model'] == m for r in full)}
    result['sweep_counts'] = {m: len(items) for m, items in result['sweep_series'].items()}
    result['task_budgets'] = {}
    for r in added:
        identity = r['identity']
        task = identity['task_id']
        value = {'step_limit': identity['budget']['step_limit'], 'provider_call_limit': identity['budget']['provider_call_limit'], 'wall_time_limit_seconds': identity['budget']['wall_time_limit_seconds'], 'chain_track': identity['chain_track'], 'task_content_sha256': identity['task_content_sha256']}
        if task in result['task_budgets']:
            assert result['task_budgets'][task] == value
        result['task_budgets'][task] = value
    result['failure_details'] = {'by_arm': {}, 'by_model': {}, 'infrastructure': []}
    for arm in ARMS:
        rows = [r for r in selected if r['identity']['arm'] == arm]
        result['failure_details']['by_arm'][arm] = {'outcomes': dict(collections.Counter(r['outcome'] for r in rows)), 'agent_exits': dict(collections.Counter(r['agent_exit_status'] for r in rows if r['outcome'] == 'agent_fail'))}
    for model in result['models']:
        rows = [r for r in selected if r['identity']['requested_model'] == model]
        result['failure_details']['by_model'][model] = {'outcomes': dict(collections.Counter(r['outcome'] for r in rows)), 'agent_exits': dict(collections.Counter(r['agent_exit_status'] for r in rows if r['outcome'] == 'agent_fail'))}
    for r in selected:
        if r['outcome'] == 'infra_fail':
            result['failure_details']['infrastructure'].append({'attempt_id': r['attempt_id'], 'campaign_id': r['identity']['campaign_id'], 'model': r['identity']['requested_model'], 'task': r['identity']['task_id'], 'arm': r['identity']['arm'], 'failure_stage': r.get('failure_stage'), 'failure_category': r.get('failure_category')})
    result['resource_accounting'] = {
        'recorded_token_totals': {key: sum(r['usage'].get(key) or 0 for r in selected) for key in ('prompt_tokens', 'completion_tokens', 'total_tokens')},
        'complete_usage_records': sum(complete_tokens(r) for r in selected),
        'measured_cost_records': sum(r['usage'].get('provider_reported_cost_usd') is not None for r in selected),
        'raw_agent_seconds': sum(r['timings'].get('agent_seconds') or 0 for r in selected),
        'raw_model_calls': sum(r['usage'].get('model_calls') or 0 for r in selected),
    }
    result['model_standardized'] = {arm: mean([summary[arm]['pass_rate'] for summary in result['models'].values()]) for arm in ARMS}
    result['paired_task_model_cells'] = []
    for model in result['models']:
        for task in result['tasks']:
            rows = [r for r in selected if r['identity']['requested_model'] == model and r['identity']['task_id'] == task]
            summary = summarize(rows)
            if summary['matched_pairs']:
                result['paired_task_model_cells'].append({'model': model, 'task': task, 'summary': summary})


def extra_outputs(result):
    with (ROOT / 'data' / 'sweep-metrics.csv').open('w', newline='') as output:
        writer = csv.writer(output, lineterminator='\n')
        writer.writerow(('model', 'sweep', 'campaign_ids', 'arm', 'matched_pairs', 'passes', 'pass_rate', 'mean_input_tokens', 'mean_output_tokens', 'mean_total_tokens', 'tokens_per_verified_pass', 'mean_agent_seconds', 'mean_model_calls'))
        for model, sweeps in result['sweep_series'].items():
            for sweep in sweeps:
                for arm in ARMS:
                    summary = sweep['summary']
                    values = summary[arm]
                    writer.writerow((model, sweep['sweep'], ';'.join(sweep['campaign_ids']), arm, summary['matched_pairs'], values['passes'], values['pass_rate'], values['mean_input_tokens'], values['mean_output_tokens'], values['mean_total_tokens'], values['tokens_per_verified_pass'], values['mean_agent_seconds'], values['mean_model_calls']))
    with (ROOT / 'data' / 'task-model-metrics.csv').open('w', newline='') as output:
        writer = csv.writer(output, lineterminator='\n')
        writer.writerow(('model', 'task', 'matched_pairs', 'without_mcp_pass_rate', 'with_mcp_pass_rate', 'difference_pp'))
        for cell in result['paired_task_model_cells']:
            summary = cell['summary']
            writer.writerow((cell['model'], cell['task'], summary['matched_pairs'], summary['B']['pass_rate'], summary['C']['pass_rate'], summary['delta']['pass_percentage_points']))
    (ROOT / 'data' / 'task-budgets.json').write_text(json.dumps(result['task_budgets'], indent=2, sort_keys=True) + '\n')



def build():
    allrows = load_rows('all-attempts.json.gz')
    selected = load_rows('selected-attempts.json.gz')
    by_id = {r['attempt_id']: r for r in allrows}
    selection = json.loads((ROOT / 'data' / 'selection.json').read_text())
    assert set(selection['selected_attempt_ids']) == {r['attempt_id'] for r in selected}
    assert all(by_id[r['attempt_id']] == r for r in selected)
    assert len(allrows) == selection['expected_archive_records'] and len(selected) == selection['expected_selected_records']
    assert collections.Counter(r['outcome'] for r in selected) == selection['expected_selected_outcomes']
    for r in allrows:
        assert r['outcome'] != 'infra_fail' or not scored(r)
        if r['outcome'] == 'pass':
            assert r['grade']['status'] == 'passed'
        if r['usage'].get('token_usage_status') == 'complete':
            assert complete_tokens(r)
    previous_root = ROOT.parent / '2026-12-24'
    previous_rows = json.loads(gzip.decompress((previous_root / 'data/selected-attempts.json.gz').read_bytes()))
    assert set(selection['previous_selected_attempt_ids']) == {r['attempt_id'] for r in previous_rows}
    assert all(by_id[r['attempt_id']] == r for r in previous_rows)
    added_ids = set(selection['selected_attempt_ids']) - set(selection['previous_selected_attempt_ids'])
    added_rows = [r for r in selected if r['attempt_id'] in added_ids]
    campaign_ids = {x['campaign_id'] for x in selection['added_completed_campaigns']}
    assert campaign_ids == {r['identity']['campaign_id'] for r in added_rows}
    for cid in campaign_ids:
        rr = [r for r in added_rows if r['identity']['campaign_id'] == cid]
        assert len({(r['identity']['task_id'], r['identity']['arm']) for r in rr if scored(r)}) == 50
        assert len(pair_rows(rr)) == 25
    evidence = validate_evidence(allrows)
    cohorts = collections.defaultdict(list)
    for r in selected:
        cohorts[(r['identity']['requested_model'], r['identity']['campaign_id'])].append(r)
    latest = {}
    for (model, cid), rr in cohorts.items():
        slots = {(r['identity']['task_id'], r['identity']['trial_id'], r['identity']['arm']) for r in rr}
        if len(slots) == 50 and len({r['identity']['task_id'] for r in rr}) == 25:
            when = max(r['created_utc'] for r in rr)
            if model not in latest or when > latest[model][0]:
                latest[model] = (when, cid, rr)
    fullrows = [r for _, _, rr in latest.values() for r in rr]
    models = {m: summarize([r for r in selected if r['identity']['requested_model'] == m]) for m in sorted({r['identity']['requested_model'] for r in selected})}
    families = {f: summarize([r for r in selected if family(r['identity']['requested_model']) == f]) for f in sorted({family(r['identity']['requested_model']) for r in selected})}
    tasks = {}
    for task in sorted({r['identity']['task_id'] for r in selected}):
        ps = pair_rows([r for r in selected if r['identity']['task_id'] == task])
        ms = sorted({p['B']['identity']['requested_model'] for p in ps})
        rates = {a: mean([mean([p[a]['outcome'] == 'pass' for p in ps if p[a]['identity']['requested_model'] == m]) for m in ms]) for a in ARMS}
        tasks[task] = {'models': len(ms), 'matched_pairs': len(ps), 'B': rates['B'], 'C': rates['C'], 'difference_pp': 100 * (rates['C'] - rates['B'])}
    campaign_metrics = {cid: {'model': model, **summarize(rr)} for (model, cid), rr in sorted(cohorts.items())}
    coverage = []
    for (model, cid), rr in cohorts.items():
        slots = {(r['identity']['task_id'], r['identity']['trial_id'], r['identity']['arm']) for r in rr}
        if len(slots) == 50 and len({r['identity']['task_id'] for r in rr}) == 25:
            coverage.append({'model': model, 'campaign_ids': [cid], 'recorded_attempts': len(rr), 'distinct_slots': len(slots), 'kind': 'single_campaign', 'outcomes': dict(collections.Counter(r['outcome'] for r in rr))})
    historical = json.loads((ROOT / 'data' / 'coverage.json').read_text())
    coverage.extend(x for x in historical['historical_split_runs'])
    result = {'captured_utc': selection['captured_utc'], 'all_records': len(allrows), 'selected_records': len(selected), 'historical_only_records': len(allrows) - len(selected), 'all_outcomes': dict(collections.Counter(r['outcome'] for r in allrows)), 'benchmark': summarize(selected), 'models': models, 'families': families, 'tasks': tasks, 'campaigns': campaign_metrics, 'latest_full_sweeps': {m: {'campaign_id': cid, **summarize(rr)} for m, (_, cid, rr) in sorted(latest.items())}, 'full_suite_sensitivity': summarize(fullrows), 'coverage': coverage, 'evidence_audit': evidence, 'source_revisions': dict(collections.Counter(r['identity']['execution_source']['repository_revision'] for r in selected)), 'historical_diagnostics': summarize([r for r in allrows if r['attempt_id'] not in {x['attempt_id'] for x in selected}]), 'token_statuses': dict(collections.Counter(r['usage']['token_usage_status'] for r in selected)), 'failure_categories': dict(collections.Counter(r.get('failure_category') or 'none' for r in selected))}
    enrich(result, allrows, selected, selection)
    return result, allrows, selected


def write_outputs(result, allrows, selected):
    coverage_input = json.loads((ROOT / 'data' / 'coverage.json').read_text())
    counts = collections.Counter(x['model'] for x in result['coverage'])
    coverage_input['completed_full_sweeps_by_model'] = dict(sorted(counts.items()))
    family_counts = collections.Counter()
    for model, count in counts.items():
        family_counts[family(model)] += count
    coverage_input['completed_full_sweeps_by_family'] = dict(sorted(family_counts.items()))
    coverage_input['coverage_units'] = result['coverage']
    (ROOT / 'data' / 'coverage.json').write_text(json.dumps(coverage_input, indent=2, sort_keys=True) + '\n')
    (ROOT / 'data' / 'metrics.json').write_text(json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + '\n')
    ids = {r['attempt_id'] for r in selected}
    columns = ('attempt_id', 'population', 'model', 'family', 'campaign_id', 'task_id', 'trial_id', 'arm', 'created_utc', 'outcome', 'grade_status', 'correctness_eligible', 'agent_exit_status', 'failure_category', 'failure_stage', 'input_tokens', 'output_tokens', 'total_tokens', 'token_usage_status', 'agent_seconds', 'grading_seconds', 'model_calls', 'provider_attempts', 'provider_retry_count', 'mcp_calls', 'provider_reported_cost_usd', 'source_revision', 'suite_freeze_sha256', 'trial_challenge_sha256', 'model_profile_sha256', 'step_limit', 'wall_time_limit_seconds')
    with (ROOT / 'data' / 'attempts.csv').open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=columns, lineterminator="\n")
        w.writeheader()
        for r in sorted(allrows, key=lambda r:r['attempt_id']):
            i, u, t = r['identity'], r['usage'], r['timings']
            w.writerow({'attempt_id':r['attempt_id'], 'population':'benchmark' if r['attempt_id'] in ids else 'historical_only', 'model':i['requested_model'], 'family':family(i['requested_model']), 'campaign_id':i['campaign_id'], 'task_id':i['task_id'], 'trial_id':i['trial_id'], 'arm':i['arm'], 'created_utc':r['created_utc'], 'outcome':r['outcome'], 'grade_status':r['grade']['status'], 'correctness_eligible':r['correctness_eligible'], 'agent_exit_status':r['agent_exit_status'], 'failure_category':r.get('failure_category'), 'failure_stage':r.get('failure_stage'), 'input_tokens':u.get('prompt_tokens'), 'output_tokens':u.get('completion_tokens'), 'total_tokens':u.get('total_tokens'), 'token_usage_status':u['token_usage_status'], 'agent_seconds':t.get('agent_seconds'), 'grading_seconds':t.get('grading_seconds'), 'model_calls':u.get('model_calls'), 'provider_attempts':u.get('provider_attempts'), 'provider_retry_count':u.get('provider_retry_count'), 'mcp_calls':None, 'provider_reported_cost_usd':u.get('provider_reported_cost_usd'), 'source_revision':i['execution_source']['repository_revision'], 'suite_freeze_sha256':i['suite_freeze_sha256'], 'trial_challenge_sha256':i['trial_challenge_sha256'], 'model_profile_sha256':i['model_profile_sha256'], 'step_limit':i['budget'].get('step_limit'), 'wall_time_limit_seconds':i['budget'].get('wall_time_limit_seconds')})
    with (ROOT / 'data' / 'model-metrics.csv').open('w', newline='') as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(('model','matched_pairs','arm','pass_rate','mean_agent_seconds','mean_input_tokens','mean_output_tokens','mean_total_tokens','tokens_per_verified_pass','token_complete_pairs'))
        for model, summary in result['models'].items():
            for arm in ARMS:
                a = summary[arm]
                w.writerow((model,summary['matched_pairs'],arm,a['pass_rate'],a['mean_agent_seconds'],a['mean_input_tokens'],a['mean_output_tokens'],a['mean_total_tokens'],a['tokens_per_verified_pass'],summary['token_complete_pairs']))
    extra_outputs(result)
    checksums = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for folder in ('data','provenance') for p in sorted((ROOT/folder).iterdir()) if p.is_file() and p.name != 'checksums.json'}
    (ROOT/'data/checksums.json').write_text(json.dumps(checksums,indent=2,sort_keys=True)+'\n')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    result, allrows, selected = build()
    if args.check:
        assert result == json.loads((ROOT/'data/metrics.json').read_text()), 'regenerated metrics differ'
        for name, expected in json.loads((ROOT/'data/checksums.json').read_text()).items():
            assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == expected, name
    else:
        write_outputs(result,allrows,selected)
    print(json.dumps({'selected_records':result['selected_records'],'archive_records':result['all_records'],'matched_pairs':result['benchmark']['matched_pairs'],'token_complete_pairs':result['benchmark']['token_complete_pairs'],'evidence_checks':result['evidence_audit']['checks']}))


if __name__ == '__main__':
    main()
