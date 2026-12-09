"""Bounded A10 teacher checkpoint and one backward pass without an optimizer."""
import gc
import importlib
import os
from pathlib import Path
import time

from game_memory import evaluation_io as io, model_runtime as runtime
from game_memory import qasper_reader_finetune as reader
from offset_checkpoint import training_tokens


def teacher_generator(settings, deadline):
    import torch
    from huggingface_hub import snapshot_download
    from transformers import AutoModelForCausalLM, AutoTokenizer, StoppingCriteria, StoppingCriteriaList

    cached = Path("/cache/huggingface/hub")/f"models--{settings['model'].replace('/', '--')}"/"snapshots"/settings["revision"]
    snapshot = cached if (cached/"model.safetensors.index.json").is_file() else snapshot_download(
        repo_id=settings["model"], revision=settings["revision"], cache_dir="/tmp/checkpoint-hub",
        allow_patterns=["*.safetensors","*.json","*.txt","*.jinja"])
    tok = AutoTokenizer.from_pretrained(str(snapshot), local_files_only=True, trust_remote_code=False)
    model = AutoModelForCausalLM.from_pretrained(str(snapshot), local_files_only=True,trust_remote_code=False,
                                  dtype=torch.bfloat16,attn_implementation="sdpa").to("cuda").eval()
    torch.manual_seed(settings["seed"])
    torch.cuda.manual_seed_all(settings["seed"])

    class Deadline(StoppingCriteria):
        def __call__(self, input_ids, scores, **kwargs):
            return time.monotonic()>=deadline

    def generate(messages):
        if time.monotonic() >= deadline:
            raise TimeoutError("teacher stage reached the deadline reserved for the smoke test")
        batch = tok.apply_chat_template(messages, tokenize=True,add_generation_prompt=True,
                                        enable_thinking=False,return_tensors="pt",return_dict=True)
        length=batch["input_ids"].shape[-1]
        if length>settings["max_input_tokens"]:
            raise io.AuditError("teacher prompt exceeds the frozen input cap")
        batch=batch.to("cuda")
        started=time.perf_counter()
        with torch.inference_mode():
            sampling=dict(do_sample=True,temperature=settings["temperature"],top_p=settings["top_p"],
                          top_k=settings["top_k"]) if settings.get("do_sample",True) else dict(do_sample=False)
            seq=model.generate(**batch,**sampling,max_new_tokens=settings["max_new_tokens"],
                  stopping_criteria=StoppingCriteriaList([Deadline()]))
        tokens=seq[0,length:].tolist()
        return tok.decode(tokens,skip_special_tokens=True),dict(input_tokens=length,
                   output_tokens=len(tokens),generation_seconds=time.perf_counter()-started,
                   finish="eos" if tokens and tokens[-1]==tok.eos_token_id else "limit_or_deadline")

    return generate


def padded(ids, labels, length):
    """Extend a row to a memory-test length by repeating its supervised answer."""
    answer=[t for t,label in zip(ids,labels) if label!=-100]
    extra=(answer*(1+max(0,length-len(ids))//len(answer)))[:max(0,length-len(ids))]
    return ids+extra,labels+extra


def smoke(row, tok, snapshot, length=None):
    import torch
    from transformers import AutoModelForCausalLM

    torch.manual_seed(0)
    torch.cuda.manual_seed_all(0)
    device = torch.device("cuda")
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats(device)
    start=time.monotonic()
    model=AutoModelForCausalLM.from_pretrained(str(snapshot),local_files_only=True,trust_remote_code=False,
                                      dtype=torch.bfloat16,attn_implementation="sdpa").to(device)
    model.gradient_checkpointing_enable()
    model.enable_input_require_grads()
    model.config.use_cache=False
    modules=reader.attach_lora(model)
    model.train()
    ids,labels=training_tokens(tok,row)
    if length:
        ids,labels=padded(ids,labels,length)
    params=[(name,p) for name,p in model.named_parameters() if p.requires_grad]
    if not params or any(not name.endswith((".a",".b")) for name,p in params):
        raise io.AuditError("base model weights are not frozen")
    with torch.autocast(device_type="cuda",dtype=torch.bfloat16):
        loss=model(input_ids=torch.tensor([ids],device=device),
                   labels=torch.tensor([labels],device=device),use_cache=False).loss
    if not torch.isfinite(loss).item():
        raise FloatingPointError("smoke loss is nonfinite")
    loss.backward()
    torch.cuda.synchronize(device)
    peak_allocated=torch.cuda.max_memory_allocated(device)
    peak_reserved=torch.cuda.max_memory_reserved(device)
    if any(p.grad is None or not torch.isfinite(p.grad).all().item() for name,p in params):
        raise FloatingPointError("smoke LoRA gradients were missing or nonfinite")
    return dict(device=torch.cuda.get_device_name(),dtype=str(model.dtype),gradient_checkpointing=model.is_gradient_checkpointing,
        base_frozen=True,microbatch=1,optimizer_steps=0,forward_passes=1,backward_passes=1,
        gradient_parameters=len(params),lora_modules=len(modules),tokens=len(ids),
        target_tokens=sum(x!=-100 for x in labels),loss=float(loss.item()),
        peak_allocated_bytes=peak_allocated,peak_reserved_bytes=peak_reserved,seconds=time.monotonic()-start)


def run(packet,out,commit):
    import torch
    import zipfile
    from game_memory import longbench_qasper as qasper

    out.mkdir(exist_ok=False)
    began=time.monotonic()
    plan=io.read(packet/"plan.json")
    outcome=dict(complete=False,task_id=os.environ.get("MODAL_TASK_ID"),
                 region=os.environ.get("MODAL_REGION"),teacher_attempts=0)
    try:
        for name,receipt in plan["payload_sha256"].items():
            if io.sha(packet/name)!=receipt:
                raise io.AuditError("checkpoint payload bytes changed")
        authority=io.read(packet/"authority.json")
        if (authority["plan_sha256"]!=io.sha(packet/"plan.json") or
            authority["scope"]!=plan.get("scope","offset-teacher-checkpoint-only") or
            authority["aggregate_seconds"]!=plan["allocation_seconds"]):
            raise io.AuditError("launch authority does not match the frozen checkpoint")
        gpu=torch.cuda.get_device_name()
        if gpu not in ("NVIDIA A10","NVIDIA A10G") or not torch.cuda.is_bf16_supported():
            raise io.AuditError("checkpoint requires an A10 with BF16 support")
        source=io.read(packet/"source.json")
        tok=runtime.cached_tokenizer(qasper.cached_model_path())
        if io.sha(qasper.cached_model_path()/"tokenizer.json")!=plan["student_tokenizer_sha256"]:
            raise io.AuditError("writer tokenizer differs from the frozen asset")
        io.save(out/"entry.json",dict(device=gpu,teacher=plan["teacher"],task_id=outcome["task_id"]))
        commit()
        make=teacher_generator(plan["teacher"],began+plan["execution_seconds"]-240)
        print("Pinned teacher loaded on A10. Beginning ordered checkpoint updates.",flush=True)
        prompt=(packet/"prompt.txt").read_text()
        execute_step=importlib.import_module(plan.get("step_module","offset_checkpoint")).execute_step
        rows=[]
        for pid in plan["roster"]:
            prior=[]
            for index,chunk in enumerate(source[pid]):
                def generate(request):
                    outcome["teacher_attempts"] += 1
                    if outcome["teacher_attempts"]>plan["max_calls"]:
                        raise io.AuditError("teacher call ceiling reached")
                    io.save(out/f"request-{outcome['teacher_attempts']:02}.json",
                            dict(paper=pid,index=index,messages=request))
                    commit()
                    return make(request)

                def record(event):
                    io.save(out/f"attempt-{pid}-{index+1:02}-{event['attempt']}.json",event)
                    commit()

                result=execute_step(prior,chunk,index,tok,prompt,generate,record)
                io.save(out/f"unit-{pid}-{index+1:02}.json",result)
                commit()
                print(f"Recorded {pid}, chunk {index+1}, {len(result['accepted'])} accepted facts.",flush=True)
                rows.extend(dict(**row,article_id=pid,chunk_index=index) for row in result["rows"])
                prior=result["accepted"]
        del make
        gc.collect()
        torch.cuda.empty_cache()
        if len(rows)!=2*plan["updates"]:
            raise io.AuditError("checkpoint did not produce both targets for all planned updates")
        choice=max(rows,key=lambda row:row["full_sequence_tokens"])
        io.save(out/"smoke-selection.json",choice)
        print(f"Beginning one backward-only smoke pass at {choice['full_sequence_tokens']} tokens.",flush=True)
        length=max(choice["full_sequence_tokens"],plan.get("smoke_tokens",0))
        result=smoke(choice,tok,qasper.cached_model_path(),length)
        if result["tokens"]!=length:
            raise io.AuditError("smoke input length differs from the planned smoke length")
        io.save(out/"smoke.json",result)
        outcome["complete"]=True
    except Exception as trouble:
        outcome["error"]=dict(type=type(trouble).__name__,reason=str(trouble))
        import traceback
        (out/"error.txt").write_text(traceback.format_exc())
    finally:
        io.save(out/"outcome.json",dict(outcome,worker_seconds=time.monotonic()-began))
        with zipfile.ZipFile(out/"bundle.zip","x",zipfile.ZIP_DEFLATED) as bundle:
            for path in sorted(out.iterdir()):
                if path.is_file() and path.name!="bundle.zip":
                    bundle.write(path,path.name)
        commit()
    return io.sha(out/"bundle.zip")
