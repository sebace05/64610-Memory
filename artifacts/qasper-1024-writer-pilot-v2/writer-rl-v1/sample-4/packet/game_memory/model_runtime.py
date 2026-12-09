"""Pinned offline model assets and optional Modal SDK access; no launch on import."""
from pathlib import Path
import sys

from .evaluation_io import read, sha

REVISION = "cdbee75f17c01a7cc42f958dc650907174af0554"
MODEL_ID = "Qwen/Qwen3-4B-Instruct-2507"
TRAIN_SHA = "9458bfe76074a8fa8d1685af02bcc73537aa6d338ad20591dfaff1946bc88bf4"
RUNTIME = dict(python_version='3.12.10', torch_version='2.8.0', transformers_version='4.57.6',
               tokenizers_version='0.22.1', safetensors_version='0.6.2',
               huggingface_hub_version='0.36.0', cuda_version='12.8')
ENV = dict(HF_HOME='/cache/huggingface', HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1',
           HF_HUB_DISABLE_TELEMETRY='1')

def runtime_and_cache(tm, config, cache):
    runtime = tm.runtime_metadata(config)
    if any(runtime.get(k)!=v for k,v in RUNTIME.items()) or runtime.get('gpu') not in ('NVIDIA A10', 'NVIDIA A10G'):
        raise RuntimeError('pinned runtime differs')
    cache = Path(cache)
    cfg = read(cache/'config.json')
    if cfg.get('model_type')!='qwen3' or cfg.get('max_position_embeddings',0)<8192 or type(cfg.get('vocab_size')) is not int or cfg['vocab_size']<1:
        raise ValueError('incompatible cached model configuration')
    names = ['config.json','tokenizer.json','tokenizer_config.json']
    index = cache/'model.safetensors.index.json'
    weights = sorted(set(read(index)['weight_map'].values())) if index.exists() else ['model.safetensors']
    if not weights:
        raise ValueError('empty weight inventory')
    inventory = {}
    for n in names+weights:
        if Path(n).name!=n or not (cache/n).is_file() or (cache/n).stat().st_size<=0:
            raise ValueError('missing cached asset: '+n)
        inventory[n] = dict(bytes=(cache/n).stat().st_size, resolved_path=str((cache/n).resolve()))
    return dict(runtime=runtime, executable=sys.executable, package_environment='/opt/memory/.venv', cache_path=str(cache), revision=REVISION,
                config_sha256=sha(cache/'config.json'), inventory=inventory), cfg


def cached_tokenizer(cache):
    from transformers import AutoTokenizer
    return AutoTokenizer.from_pretrained(str(cache), local_files_only=True, trust_remote_code=False)


def sdk(plan):
    try:
        import modal
    except ModuleNotFoundError:
        if not plan.get('local_sdk_site_packages'):
            raise RuntimeError('Install requirements-modal.txt in the active environment') from None
        sys.path.append(plan['local_sdk_site_packages'])
        import modal
    if modal.__version__!='1.6.4':
        raise RuntimeError('reviewed SDK 1.6.4 required')
    return modal
