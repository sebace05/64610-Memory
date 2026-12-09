"""qasper-v2-budget-pilot-v2: offline preparation, guarded execution and audits."""
import argparse
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import shutil
import time
import uuid
import zipfile

from . import evaluation_io as io
from . import longbench_qasper as q
from . import model_runtime as runtime
from . import paper_memory as paper
from . import qasper_pilot_sample as sample

VERSION = 'qasper-v2-budget-pilot-v2'


@dataclass(frozen=True)
class PilotConfig:
    version: str = VERSION
    budgets: tuple = (2048, 4096, 8192)
    source_chunk_tokens: int = 2048
    writer_output_tokens: int = 10240
    reader_output_tokens: int = 128
    context_tokens: int = 65536
    model_id: str = runtime.MODEL_ID
    model_revision: str = runtime.REVISION
    tokenizer_revision: str = runtime.REVISION
    gpu: str = 'NVIDIA A10'
    dtype: str = 'float16'
    seed: int = 0
    do_sample: bool = False
    num_beams: int = 1
    batch_size: int = 1
    writer_prompt: str = paper.WRITER_PROMPT_VERSION
    reader_prompt: str = q.READER_VERSION
    renderer: str = sample.RENDERER
    eligibility_policy: str = 'original-single-span-body-v2'
    questions_per_article: int = sample.QUESTIONS_PER_ARTICLE
    question_selection: str = sample.QUESTION_SELECTION
    bootstrap_resamples: int = 10000
    bootstrap_seed: int = 0


CONFIG = PilotConfig()
LIMITS = q.ExecutionLimits(None, CONFIG.context_tokens, CONFIG.writer_output_tokens,
                          CONFIG.reader_output_tokens, CONFIG.source_chunk_tokens)


def settings():
    # JSON round trip fixes the immutable tuple's on-disk representation.
    return json.loads(json.dumps(asdict(CONFIG)))


def jobs(contexts, questions, namespace):
    result = []
    prefix = q.text_sha(namespace)[:16]
    for position, (key, group) in enumerate(sorted(contexts.items(), key=lambda item:min(item[1]['row_indices']))):
        article = group['article_id']
        order = (8192, 4096, 2048)
        rotate = position % 3
        order = order[rotate:]+order[:rotate]
        formats = ('prose', 'json') if position % 2 == 0 else ('json', 'prose')
        for budget in order:
            for fmt in formats:
                for index in range(len(group['chunks'])):
                    result.append(dict(kind='writer', context_key=key, article_id=article,
                        format=fmt, budget=budget, chunk_index=index, parent_sweep=namespace,
                        unit_id=f'{prefix}-{article}-{budget}-{fmt}-w{index:03}'))
            for index in group['row_indices']:
                for condition in (*formats, 'recent_text'):
                    result.append(dict(kind='reader', context_key=key, article_id=article,
                        condition=condition, budget=budget, question_index=index, parent_sweep=namespace,
                        unit_id=f'{prefix}-{article}-{budget}-{condition}-r{index:03}'))
        for index in group['row_indices']:
            for condition in ('full_article', 'no_context'):
                result.append(dict(kind='reader', context_key=key, article_id=article,
                    condition=condition, question_index=index, parent_sweep=namespace,
                    unit_id=f'{prefix}-{article}-shared-{condition}-r{index:03}'))
    return result


def validate(data):
    if data.get('version') != VERSION or data.get('settings') != settings():
        raise io.AuditError('pilot version/settings differ')
    if not data.get('namespace', '').startswith(VERSION+'/'):
        raise io.AuditError('fresh parent pilot namespace required')
    if data.get('training_sha256') != runtime.TRAIN_SHA:
        raise io.AuditError('verified real training identity required')
    if data.get('stage') == 'technical':
        from .qasper_pilot_execution import validate_technical
        validate_technical(data)
        return
    if data['jobs'] != jobs(data['contexts'], data['questions'], data['namespace']):
        raise io.AuditError('frozen paired scheduling/coverage differs')
    if len(data['contexts']) != 8 or len(data['questions']) != 8*CONFIG.questions_per_article:
        raise io.AuditError('exact 8 article / 16 question pilot required')
    counts = {}
    if len({x['id'] for x in data['questions']}) != 8*CONFIG.questions_per_article:
        raise io.AuditError('duplicate original question identities')
    for key, group in data['contexts'].items():
        if (q.text_sha(group['context']) != key or ''.join(group['chunks']) != group['context']
                or group['source_sha256'] != key or len(group['row_indices']) != CONFIG.questions_per_article):
            raise io.AuditError('source bytes/chunks/question coverage differ')
        lo, hi = map(int, group['stratum'].split('-'))
        if not lo <= group['source_tokens'] <= hi:
            raise io.AuditError('source length stratum differs')
        counts[group['stratum']] = counts.get(group['stratum'], 0)+1
        for i in group['row_indices']:
            if data['questions'][i]['context_key'] != key:
                raise io.AuditError('question/article alignment differs')
        for budget in CONFIG.budgets:
            tail = group['tails'][str(budget)]
            if group['context'][tail['start']:] != tail['text'] or tail['tokens'] > budget:
                raise io.AuditError('contiguous budget suffix differs')
    if counts != {f'{lo}-{hi}':n for lo,hi,n in sample.STRATA}:
        raise io.AuditError('fixed length strata differ')


def build_data(selection, count, template, *, namespace=None):
    if (selection.get('questions_per_article') != CONFIG.questions_per_article
            or selection.get('question_selection') != CONFIG.question_selection):
        raise io.AuditError('frozen question selection policy differs')
    if selection['shortage']:
        raise ValueError('sample eligibility shortage: '+json.dumps(selection['shortage'], sort_keys=True))
    contexts, questions = {}, []
    for identity in selection['selected_ids']:
        item = selection['eligible_pool'][identity]
        key = item['source_sha256']
        indices = list(range(len(questions), len(questions)+CONFIG.questions_per_article))
        contexts[key] = {k:item[k] for k in ('article_id', 'context', 'source_sha256', 'source_tokens', 'chunks', 'stratum')}
        contexts[key].update(row_indices=indices,
            tails={str(b):q.recent_tail(item['context'], count, b) for b in CONFIG.budgets})
        for question in item['questions']:
            # Aliases and evidence remain in sample.json, never in inference payload.
            questions.append(dict(id=question['id'], input=question['input'], context_key=key))
    namespace = namespace or VERSION+'/'+uuid.uuid4().hex
    data = dict(version=VERSION, settings=settings(), namespace=namespace,
        training_sha256=runtime.TRAIN_SHA, contexts=contexts, questions=questions, template=template,
        jobs=jobs(contexts, questions, namespace))
    validate(data)
    return data


def preflight(data, tok):
    count = lambda text:len(tok.encode(text, add_special_tokens=False))
    checks = []
    for key, group in data['contexts'].items():
        for budget in CONFIG.budgets:
            for fmt, cls in paper.WRITERS.items():
                writer = cls()
                for index, chunk in enumerate(group['chunks']):
                    n = paper.prompt_tokens(tok, writer._messages(writer.empty(), chunk, budget))
                    # Conservative tokenizer preflight envelope, not an actual-A10 fit gate.
                    bound = n+3*budget+2*CONFIG.writer_output_tokens+512
                    checks.append(dict(context_key=key, format=fmt, budget=budget,
                        chunk_index=index, empty_prompt_tokens=n, reserved_bound=bound))
        for i in group['row_indices']:
            question = data['questions'][i]['input']
            for condition, text in [('full_article', group['context']), ('no_context', '')]+[
                    (f'recent_text/{b}', group['tails'][str(b)]['text']) for b in CONFIG.budgets]:
                n = paper.prompt_tokens(tok, q.reader_messages(data['template'], text, question))
                checks.append(dict(question_index=i, condition=condition, input_tokens=n,
                                   reserved_bound=n+CONFIG.reader_output_tokens))
            n = paper.prompt_tokens(tok, q.reader_messages(data['template'], '', question))
            checks.append(dict(question_index=i, condition='largest_final_notebook',
                               reserved_bound=n+3*8192+512+CONFIG.reader_output_tokens))
    if any(c['reserved_bound'] > CONFIG.context_tokens for c in checks):
        raise ValueError('pilot preflight context envelope exceeded')
    c = sum(len(g['chunks']) for g in data['contexts'].values())
    reader_calls = len(data['questions'])*(3*len(CONFIG.budgets)+2)
    return dict(checks=checks, total_source_chunks=c, writer_updates=6*c,
                maximum_repairs=6*c, reader_calls=reader_calls, shared_reference_calls=2*len(data['questions']),
                main_calls=6*c+reader_calls, maximum_calls=12*c+reader_calls, technical_calls_separate=True,
                technical_gates_passed=False)


def tokenizer_assets(path):
    path = Path(path)
    if path.name != runtime.REVISION or path.parent.name != 'snapshots':
        raise ValueError('cached tokenizer must be the pinned Hugging Face snapshot')
    return {name:io.sha(path/name) for name in ('tokenizer.json', 'tokenizer_config.json')}


def seal(output, data, **extra):
    io.save(output/'inference.json', data)
    manifest = dict(version=VERSION, settings=settings(), **extra,
        files={p.name:io.sha(p) for p in output.iterdir() if p.is_file()})
    manifest['manifest_sha256'] = io.digest(manifest)
    io.save(output/'manifest.json', manifest)
    return manifest


def prepare(training, benchmark, template_path, output, tokenizer_path, *, history=None):
    training_data = sample.load_training(training)
    rows, _ = q.load_release(benchmark)
    template = q.reader_template(template_path)
    assets = tokenizer_assets(tokenizer_path)
    tok = runtime.cached_tokenizer(tokenizer_path)
    excluded, files = sample.prior_development(history if history is not None else sample.history_paths())
    selection = sample.select(training_data, rows,
        lambda text:len(tok.encode(text, add_special_tokens=False)), excluded)
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    io.save(output/'sample.json', selection)
    io.save(output/'source-provenance.json', dict(training_sha256=io.sha(training),
        benchmark_sha256=io.sha(benchmark), history_files=files, tokenizer_files=assets,
        tokenizer_revision=runtime.REVISION, attribution='QASPER v0.3, Dasigi et al. 2021, CC BY 4.0'))
    if selection['shortage']:
        raise ValueError('sample eligibility shortage; preserved sample.json: '+json.dumps(selection['shortage']))
    data = build_data(selection, lambda text:len(tok.encode(text, add_special_tokens=False)), template)
    data['tokenizer_files'] = assets
    checked = preflight(data, tok)
    io.save(output/'preflight.json', checked)
    shutil.copyfile(training, output/'qasper-train-v0.3.json')
    shutil.copyfile(benchmark, output/'qasper-benchmark.jsonl')
    shutil.copyfile(template_path, output/'dataset2prompt.json')
    sources = q._source_files()+['docs/qasper-budget-pilot-v1.md', 'docs/qasper-budget-pilot-v1.schema.json']
    shutil.copyfile('docs/qasper-budget-pilot-v1.schema.json', output/'schemas.json')
    with zipfile.ZipFile(output/'source.zip', 'x', compression=zipfile.ZIP_DEFLATED) as archive:
        for name in sources:
            archive.write(name, name)
    return seal(output, data, source_files={n:io.sha(n) for n in sources},
                tokenizer_files=assets, workload=checked, gates=dict(passed=False))


def verify(package, *, source=None):
    package = Path(package)
    manifest = io.read(package/'manifest.json')
    if (manifest['version'] != VERSION or manifest['settings'] != settings()
            or manifest['manifest_sha256'] != io.digest({k:v for k,v in manifest.items() if k!='manifest_sha256'})):
        raise io.AuditError('pilot manifest identity differs')
    if {p.name for p in package.iterdir() if p.is_file()} != set(manifest['files'])|{'manifest.json'}:
        raise io.AuditError('package file coverage differs')
    for name, expected in manifest['files'].items():
        if Path(name).name != name or io.sha(package/name) != expected:
            raise io.AuditError('pilot package bytes differ: '+name)
    with zipfile.ZipFile(package/'source.zip') as archive:
        if len(archive.namelist()) != len(set(archive.namelist())) or set(archive.namelist()) != set(manifest['source_files']):
            raise io.AuditError('source archive coverage differs')
        for name, expected in manifest['source_files'].items():
            if (Path(name).is_absolute() or '..' in Path(name).parts or q.text_sha(archive.read(name).decode()) != expected
                    or source is not None and io.sha(Path(source)/name) != expected):
                raise io.AuditError('pilot source differs: '+name)
    training = sample.load_training(package/'qasper-train-v0.3.json')
    q.load_release(package/'qasper-benchmark.jsonl')
    data = io.read(package/'inference.json')
    validate(data)
    selection = io.read(package/'sample.json')
    if (selection.get('questions_per_article') != CONFIG.questions_per_article
            or selection.get('question_selection') != CONFIG.question_selection):
        raise io.AuditError('frozen question selection policy differs')
    if selection['shortage'] or set(selection['selected_ids']) != {g['article_id'] for g in data['contexts'].values()}:
        raise io.AuditError('frozen sample coverage differs')
    for key, group in data['contexts'].items():
        article = training[group['article_id']]
        source, paragraphs = sample.render_article(article)
        if source != group['context']:
            raise io.AuditError('frozen renderer/source differs from verified original training')
        frozen = selection['eligible_pool'][group['article_id']]
        if frozen['context'] != source or frozen['chunks'] != group['chunks']:
            raise io.AuditError('sample/source alignment differs')
        originals = {x['question_id']:x for x in article['qas']}
        for index, question in zip(group['row_indices'], frozen['questions'], strict=True):
            original = originals[question['id']]
            aliases = list(dict.fromkeys(a['answer']['extractive_spans'][0] for a in original['answers']
                if len(a['answer'].get('extractive_spans', [])) == 1))
            if (question['answers'] != aliases or question['input'] != original['question']
                    or data['questions'][index] != dict(id=question['id'],input=question['input'],context_key=key)):
                raise io.AuditError('original frozen aliases/questions differ')
    data['manifest_sha256'] = manifest['manifest_sha256']
    return manifest, data


def load_model(output):
    return q.load_model(output, limits=LIMITS)


def run_shard(data, output, *, commit=lambda:None, loader=load_model, deadline=None,
              clock=time.monotonic, units_root=None):
    validate(data)
    if loader is load_model:
        if data.get('is_fake'):
            raise ValueError('fixture packages cannot load real weights')
        if not data.get('authorization'):
            raise ValueError('separate inference authorization required before weights')
        if tokenizer_assets(q.cached_model_path()) != data.get('tokenizer_files'):
            raise ValueError('actual cached tokenizer differs from frozen pilot assets')
    return q._run_shard(data, output, commit=commit, loader=loader, deadline=deadline,
                       clock=clock, units_root=units_root, limits=LIMITS)


def audit(data, units, *, count=None, tok=None, real=True):
    validate(data)
    result = q._audit_coverage(data, units, real=real, count=count, tok=tok, limits=LIMITS)
    if real:
        for summary in result[0]:
            check_model(summary)
    return result


def check_model(summary):
    expected = dict(model_id=runtime.MODEL_ID, tokenizer_revision=runtime.REVISION,
                    effective_context_limit=CONFIG.context_tokens, **runtime.RUNTIME)
    if any(summary['model'].get(key) != value for key,value in expected.items()):
        raise io.AuditError('actual pilot stock model/tokenizer/runtime differs')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='action', required=True)
    prep = commands.add_parser('prepare')
    for name in ('training', 'benchmark', 'template', 'output', 'tokenizer_path'):
        prep.add_argument(name, type=Path)
    for action in ('audit', 'report'):
        cmd = commands.add_parser(action)
        cmd.add_argument('package', type=Path); cmd.add_argument('units', type=Path)
        if action == 'report':
            cmd.add_argument('output', type=Path)
            cmd.add_argument('--ledger', type=Path, required=True)
    args = parser.parse_args()
    if args.action == 'prepare':
        result = prepare(args.training, args.benchmark, args.template, args.output, args.tokenizer_path)
    else:
        _, data = verify(args.package)
        if args.action == 'audit':
            summaries, _, responses = audit(data, args.units)
            result = dict(completed=len(summaries), physical_calls=len(responses))
        else:
            from .qasper_pilot_report import report
            result = report(data, io.read(args.package/'sample.json'), args.units, args.output, args.ledger)
    print(json.dumps(result, indent=1))


if __name__ == '__main__':
    main()
