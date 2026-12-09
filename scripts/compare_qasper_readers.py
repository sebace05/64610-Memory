"""Frozen v4 notebook QA with a SCROLLS-tuned LED and the existing Qwen reader."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import gc
import json
import os
from pathlib import Path
import shutil
from statistics import mean
import sys
import time
import traceback

from game_memory import evaluation_io as io
from game_memory import longbench_qasper as q
from game_memory import longbench_qasper_modal as transport
from game_memory import model_runtime


VERSION = "qasper-frozen-readers-v1"
STUDY = Path("artifacts/qasper-writer-replication/attempt-20261201T2046Z")
PARENT_MANIFEST = "1b15d7a34256d1ef23695728d6d05affec8e27d6c76bd9a6ddc3c7834ad74f3a"
LED = "GiangSon-5/led-base-16384-scrolls-qasper"
REVISION = "a9543db96ff0a0d166b7555df6f75afa1136270f"
WEIGHT_SHA = "7af08ae9a3680e87b107cb34e72fa0255266f85ec8e4747883a414b828b5ed15"
CONDITIONS = ("prose", "json", "annotated_passage", "no_context")
ASSETS = ("config.json", "generation_config.json", "tokenizer_config.json", "tokenizer.json", "model.safetensors")
DECODE = dict(do_sample=False, num_beams=4, no_repeat_ngram_size=3, length_penalty=1.0,
              early_stopping=True, max_new_tokens=128)


def now():
    return datetime.now(timezone.utc).isoformat()


def prepare(root, assets, authority):
    from scripts.analyze_qasper_replication import mentions
    master = io.read(STUDY / "manifest.json")
    if master["manifest_sha256"] != PARENT_MANIFEST or not authority.strip():
        raise ValueError("expected the measured v4 study and a new execution instruction")
    files = [STUDY / "private-sample.json", *(STUDY / "report" / n for n in
             ("chains.json", "questions.json", "metrics.json")), STUDY / "block-03/inputs.json"]
    sample, chains, stock, metrics, block = map(io.read, files)
    if io.sha(files[0]) != master["sample_sha256"] or metrics["manifest_sha256"] != PARENT_MANIFEST:
        raise ValueError("sample identity differs")
    fresh = sorted(metrics["fresh"]["article_f1"])
    selected = {(c["article_id"], c["format"]): c for c in chains if c["article_id"] in fresh}
    records, scoring = [], {}
    for article_id in fresh:
        item = sample["eligible_pool"][article_id]
        source = "".join(item["chunks"])
        if source != item["context"] or q.text_sha(source) != item["source_sha256"]:
            raise ValueError("source/chunk mismatch")
        notes = {}
        for fmt in ("prose", "json"):
            steps = selected[article_id, fmt]["steps"]
            prior = "{}" if fmt == "json" else ""
            end = 0
            for i, (s, chunk) in enumerate(zip(steps, item["chunks"], strict=True)):
                end += len(chunk)
                if s["chunk_index"] != i or s["source_end"] != end or s["tokens"] > 2048:
                    raise ValueError("invalid notebook chain")
                if s["fallback"]:
                    if s["state"] != prior or any(t["valid"] for t in s["checks"]):
                        raise ValueError("invalid fallback")
                elif not s["checks"][-1]["valid"] or s["checks"][-1]["stored_tokens"] != s["tokens"]:
                    raise ValueError("invalid accepted update")
                prior = s["state"]
            notes[fmt] = prior
        for question in item["questions"]:
            k = question["id"]
            ev = question["evidence"]
            passage = source[ev["start"]:ev["end"]]
            for fmt in notes:
                trace = next(row for row in selected[article_id, fmt]["questions"] if row["id"] == k)
                if (trace["evidence"] != passage or trace["reader"] != stock[k][fmt]
                        or trace["final_alias"] != mentions(notes[fmt], fmt, question["answers"])):
                    raise ValueError("question, passage, or notebook alignment differs")
            records.append(dict(id=k, question=question["input"],
                                contexts={**notes, "annotated_passage":passage, "no_context":""}))
            scoring[k] = dict(article=article_id, stratum=item["stratum"], answers=question["answers"],
                              stock={c:stock[k][c] for c in ("prose", "json", "no_context")},
                              literal_alias={fmt:mentions(notes[fmt], fmt, question["answers"]) for fmt in notes})
    if (len(fresh), len(records), len(scoring)) != (40, 80, 80):
        raise ValueError("incomplete comparison")
    asset_hashes = {n:io.sha(assets/n) for n in ASSETS}
    if asset_hashes["model.safetensors"] != WEIGHT_SHA:
        raise ValueError("published LED weight hash differs")
    root.mkdir(parents=True, exist_ok=False)
    packet = root/"packet"
    packet.mkdir()
    src = packet/"source"
    (src/"scripts").mkdir(parents=True)
    shutil.copyfile(__file__, src/"scripts/compare_qasper_readers.py")
    shutil.copytree("game_memory", src/"game_memory", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    io.save(packet/"inputs.json", dict(template=block["template"], records=records))
    io.save(root/"scoring.json", scoring)
    manifest = dict(version=VERSION, parent=PARENT_MANIFEST, authorization=authority,
        source_inputs={str(p):io.sha(p) for p in files}, input_sha256=io.sha(packet/"inputs.json"),
        scoring_sha256=io.sha(root/"scoring.json"), assets=asset_hashes,
        source_files={str(p.relative_to(src)):io.sha(p) for p in sorted(src.rglob("*.py"))},
        model=LED, revision=REVISION, qwen_revision=model_runtime.REVISION, led_decoding=DECODE,
        led_input="verbatim question + two newlines + verbatim context; global BOS and question tokens",
        qwen_prompt=q.READER_VERSION, qwen_dtype="float16", led_dtype="bfloat16", seed=0,
        scope="40 previously measured QASPER training articles; two extractive questions per article",
        conditions=CONDITIONS, primary="LED minus stock Qwen F1 averaged equally over prose and JSON",
        controls="Annotated passage as supplied, including insufficient annotations; empty context",
        intended_new_calls={"led":320,"qwen":80}, reused_qwen_calls=240,
        uncertainty="whole paired articles within the original length strata; 10000 draws, seed 0",
        execution_seconds=1800, startup_seconds=600, gpu="A10", region="eu-west", max_containers=1, retries=0)
    io.save(packet/"manifest.json", manifest)
    io.save(root/"plan.json", dict(run_id=root.name, local_sdk_site_packages=os.environ.get("MODAL_SDK_SITE_PACKAGES",""),
              results_volume="memory-research-results", cache_volume="memory-research-cache",
              manifest_sha256=io.sha(packet/"manifest.json"), prepared_utc=now()))


def validate_packet(packet, expected):
    manifest = io.read(packet/"manifest.json")
    if (io.sha(packet/"manifest.json") != expected or manifest["version"] != VERSION
            or manifest["revision"] != REVISION or manifest["led_decoding"] != DECODE
            or io.sha(packet/"inputs.json") != manifest["input_sha256"]):
        raise ValueError("frozen comparison identity differs")
    for name, digest in manifest["source_files"].items():
        if io.sha(packet/"source"/name) != digest:
            raise ValueError("source changed: "+name)
    return manifest


def led_generate(model, tokenizer, question, context):
    import torch
    prompt = question + "\n\n" + context
    inp = tokenizer(prompt, return_offsets_mapping=True, return_tensors="pt", truncation=False,
                    return_token_type_ids=False)
    offsets = inp.pop("offset_mapping")[0].tolist()
    n = len(offsets)
    if n > model.config.max_encoder_position_embeddings:
        raise ValueError(f"LED encoder overflow: {n} tokens")
    mask = torch.zeros_like(inp["input_ids"])
    mask[0, 0] = 1
    for i, (start, end) in enumerate(offsets[1:], 1):
        if start < end and start < len(question):
            mask[0, i] = 1
    inp["global_attention_mask"] = mask
    device = model.device
    inp = inp.to(device)
    torch.cuda.synchronize()
    started = time.monotonic()
    with torch.inference_mode():
        out = model.generate(**inp, **DECODE)
    torch.cuda.synchronize()
    seconds = time.monotonic() - started
    ids = out[0, 1:].tolist()  # Encoder-decoder output starts with a supplied decoder-start token.
    if out[0, 0].item() != model.config.decoder_start_token_id:
        raise ValueError("unexpected LED decoder start")
    return dict(prediction=tokenizer.decode(ids, skip_special_tokens=True), input_tokens=n,
                output_tokens=len(ids), output_token_ids=ids, generation_seconds=seconds,
                finish_reason="eos" if ids and ids[-1] == model.config.eos_token_id else "length")


def worker(packet, assets, out, expected, commit):
    import torch
    from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
    from game_memory.qasper_tool_pilot import LIMITS
    started = time.monotonic()
    out.mkdir(exist_ok=False, parents=True)
    counter = Counter()
    try:
        manifest = validate_packet(packet, expected)
        if any(io.sha(assets/name) != digest for name,digest in manifest["assets"].items()):
            raise ValueError("serving assets differ from the frozen LED revision")
        runtime = dict(gpu=torch.cuda.get_device_name(0), torch=str(torch.__version__),
                       transformers=model_runtime.RUNTIME["transformers_version"], started_utc=now(),
                       region=os.environ.get("MODAL_REGION"), cloud=os.environ.get("MODAL_CLOUD_PROVIDER"))
        from importlib.metadata import version
        runtime["transformers"] = version("transformers")
        io.save(out/"entry.json",runtime)
        if runtime["gpu"] != q.GPU or not torch.cuda.is_bf16_supported():
            raise RuntimeError(f"expected BF16-capable {q.GPU}; received {runtime['gpu']}")
        data = io.read(packet/"inputs.json")
        commit()
        for reader in ("led","qwen"):
            load_started=time.monotonic()
            if reader == "led":
                torch.manual_seed(0)
                tokenizer=AutoTokenizer.from_pretrained(assets, local_files_only=True, trust_remote_code=False)
                model, info=AutoModelForSeq2SeqLM.from_pretrained(assets, dtype=torch.bfloat16,
                    local_files_only=True, trust_remote_code=False, use_safetensors=True, output_loading_info=True)
                io.save(out/"led-loading.json", info)
                if any(info.get(k) for k in ("missing_keys","unexpected_keys","mismatched_keys","error_msgs")):
                    raise ValueError(f"LED checkpoint did not load cleanly: {info}")
                model.to("cuda").eval()
                conditions=CONDITIONS
            else:
                model=q.load_model(out,limits=LIMITS)
                conditions=("annotated_passage",)
            io.save(out/(reader+"-ready.json"),dict(load_seconds=time.monotonic()-load_started))
            commit()
            with (out/(reader+"-events.jsonl")).open("x",buffering=1) as ledger:
                for row in data["records"]:
                    for condition in conditions:
                        unit=dict(reader=reader,id=row["id"],condition=condition)
                        context=row["contexts"][condition]
                        question=row["question"]
                        messages=q.reader_messages(data["template"],context,question) if reader=="qwen" else ()
                        prompt=messages[0].content if messages else question+"\n\n"+context
                        t=time.monotonic()
                        def persist(event, **fields):
                            ledger.write(json.dumps(dict(event=event,**unit,**fields),ensure_ascii=False)+"\n")
                            ledger.flush()
                            os.fsync(ledger.fileno())
                        persist("request", prompt=prompt, utc=now())
                        commit()
                        try:
                            if reader=="led":
                                result=led_generate(model,tokenizer,question,context)
                            else:
                                gen=model.generate(messages,purpose="reader")
                                result=dict(prediction=gen.text,input_tokens=gen.input_tokens,
                                    output_tokens=gen.output_tokens,generation_seconds=gen.elapsed_seconds,
                                    finish_reason=gen.metadata["finish_reason"])
                        except BaseException:
                            persist("error", traceback=traceback.format_exc())
                            raise
                        persist("response", **result, request_to_response_seconds=time.monotonic()-t)
                        counter[reader]+=1
                    if counter[reader] % 20 == 0:
                        print(f"{reader}: {counter[reader]} responses",flush=True)
            commit()
            del model
            gc.collect()
            torch.cuda.empty_cache()
        if dict(counter) != manifest["intended_new_calls"]:
            raise ValueError("generation coverage differs")
        io.save(out/"outcome.json", dict(complete=True, calls=dict(counter), ended_utc=now(),
                worker_seconds=time.monotonic()-started,manifest_sha256=expected))
    except BaseException:
        io.save(out/"error.json",dict(calls=dict(counter),ended_utc=now(),traceback=traceback.format_exc(),
                                     worker_seconds=time.monotonic()-started))
        raise
    finally:
        commit()


def launch(root, assets):
    plan=io.read(root/"plan.json")
    packet=root/"packet"
    m=validate_packet(packet,plan["manifest_sha256"])
    if any(io.sha(assets/name)!=value for name,value in m["assets"].items()):
        raise ValueError("local model files differ")
    modal=model_runtime.sdk(plan)
    results=modal.Volume.from_name(plan["results_volume"],create_if_missing=False)
    cache=modal.Volume.from_name(plan["cache_volume"],create_if_missing=False)
    image=(modal.Image.from_id(transport.PARENT).env({**model_runtime.ENV,"VIRTUAL_ENV":"/opt/memory/.venv",
           "PATH":"/opt/memory/.venv/bin:/usr/local/bin:/usr/bin:/bin"})
           .add_local_dir(packet,"/opt/reader-comparison",copy=True)
           .add_local_dir(assets,"/opt/led"))
    app=modal.App(plan["run_id"])
    @app.function(image=image, gpu=m["gpu"], region=m["region"], cpu=4, memory=32768,
                  timeout=m["execution_seconds"], startup_timeout=m["startup_seconds"], retries=0,
                  min_containers=0,max_containers=1,single_use_containers=True,scaledown_window=2,
                  volumes={"/cache":cache.read_only(),"/results":results},serialized=True,include_source=False)
    def run(name, expected):
        import sys
        from pathlib import Path
        sys.path[:0]=["/opt/reader-comparison/source","/opt/memory/.venv/lib/python3.12/site-packages"]
        from scripts.compare_qasper_readers import worker
        worker(Path("/opt/reader-comparison"),Path("/opt/led"),Path("/results")/name,expected,results.commit)
        return name
    io.save(root/"reservation.json", dict(utc=now(),limit_seconds=m["execution_seconds"]+m["startup_seconds"],
            max_new_calls=400,authorization=m["authorization"]))
    with modal.enable_output(), app.run(detach=True):
        io.save(root/"app-reference.json",dict(app_id=app.app_id))
        call=run.spawn(plan["run_id"],plan["manifest_sha256"])
        io.save(root/"call-reference.json",dict(call_id=call.object_id,function_id=run.object_id))


def collect(root):
    plan=io.read(root/"plan.json")
    modal=model_runtime.sdk(plan)
    call=modal.FunctionCall.from_id(io.read(root/"call-reference.json")["call_id"])
    try:
        result=call.get()  # A detached worker survives a local observer interruption.
        if result != root.name:
            raise ValueError("unexpected worker identity")
    except (KeyboardInterrupt, SystemExit):
        raise
    except Exception as exc:
        # A transport failure does not establish a terminal worker result.
        graph=call.get_call_graph()
        if not graph or graph[0].status.name not in ("FAILURE","TERMINATED","TIMEOUT","SUCCESS"):
            raise
        io.save(root/"remote-error.json",dict(error=repr(exc),utc=now()))
        transport.shutdown_verified(root)
        transport.collect_namespace(plan,root.name,root/"raw")
        raise
    transport.shutdown_verified(root)
    transport.collect_namespace(plan,root.name,root/"raw")


def report(root):
    from game_memory.qasper_pilot_report import paired_bootstrap
    from scripts.analyze_qasper_replication import rescore_upstream
    packet=root/"packet"
    plan=io.read(root/"plan.json")
    manifest=validate_packet(packet,plan["manifest_sha256"])
    if io.sha(root/"scoring.json") != manifest["scoring_sha256"]:
        raise ValueError("scoring file changed")
    scoring=io.read(root/"scoring.json")
    data=io.read(packet/"inputs.json")
    inputs={row["id"]:row for row in data["records"]}
    raw=root/"raw"
    outcome=io.read(raw/"outcome.json")
    if not outcome["complete"] or outcome["manifest_sha256"]!=plan["manifest_sha256"]:
        raise ValueError("incomplete or mismatched worker outcome")
    if not any(io.read(path).get("tasks")==0 for path in root.glob("shutdown-*/verified.json")):
        raise ValueError("missing shutdown proof")
    scores={k:{"qwen/"+c:dict(**v,reused=True) for c,v in row["stock"].items()} for k,row in scoring.items()}
    reused_stock_calls = sum(len(arms) for arms in scores.values())
    usage=defaultdict(Counter)
    for reader in ("led","qwen"):
        expected={(k,c) for k in scoring for c in (CONDITIONS if reader=="led" else ("annotated_passage",))}
        pending=None
        seen=set()
        for line in (raw/(reader+"-events.jsonl")).read_text().splitlines():
            event=json.loads(line)
            k,c=event["id"],event["condition"]
            if event["reader"]!=reader or (k,c) not in expected or (k,c) in seen:
                raise ValueError("unexpected or duplicate generation")
            if event["event"]=="request" and pending is None:
                row=inputs[k]
                context=row["contexts"][c]
                question=row["question"]
                prompt=(q.reader_messages(data["template"],context,question)[0].content
                        if reader=="qwen" else question+"\n\n"+context)
                if event["prompt"]!=prompt:
                    raise ValueError("raw prompt differs from frozen input")
                pending=(k,c)
            elif event["event"]=="response" and pending==(k,c):
                arm=reader+"/"+c
                answer=event["prediction"]
                scores[k][arm]=dict(prediction=answer,**q.grade(answer,scoring[k]["answers"]),reused=False)
                usage[arm].update(calls=1,input_tokens=event["input_tokens"],output_tokens=event["output_tokens"],
                    generation_seconds=event["generation_seconds"],request_to_response_seconds=event["request_to_response_seconds"],
                    cap_hits=int(event["finish_reason"]=="length"))
                seen.add((k,c))
                pending=None
            else:
                raise ValueError("unpaired request, failure, or response")
        if seen!=expected or pending or len(seen)!=outcome["calls"][reader]:
            raise ValueError("incomplete raw coverage")
    upstream=rescore_upstream(scores,scoring)
    for k,row in scores.items():
        if len(row)!=8 or any(q.grade(v["prediction"],scoring[k]["answers"])["exact_match"]!=v["exact_match"]
                             for v in row.values()):
            raise ValueError("incomplete conditions or inconsistent exact match")
    results={}
    for arm in sorted(next(iter(scores.values()))):
        vals=[r[arm] for r in scores.values()]
        results[arm]=dict(f1=100*mean(x["f1"] for x in vals), em=100*mean(x["exact_match"] for x in vals),
            abstentions=sum(q.normalize_answer(x["prediction"])=="unanswerable" for x in vals), n=len(vals))
    strata={v["article"]:v["stratum"] for v in scoring.values()}
    groups=defaultdict(list)
    for k,v in scoring.items():
        groups[v["article"]].append(k)
    diffs={c:{a:100*mean(scores[k]["led/"+c]["f1"]-scores[k]["qwen/"+c]["f1"] for k in ids)
               for a,ids in groups.items()} for c in CONDITIONS}
    diffs["notebook_mean"]={a:(diffs["prose"][a]+diffs["json"][a])/2 for a in groups}
    intervals=paired_bootstrap(diffs,strata,resamples=10000,seed=0)
    for c,values in diffs.items():
        intervals[c].update(estimate=mean(values.values()),interpretation="conditional on 40 QASPER training papers")
    primary_out=root/"report"
    primary_out.mkdir(exist_ok=False)
    io.save(primary_out/"predictions.json",scores)
    io.save(primary_out/"metrics.json",dict(metrics=results,led_minus_qwen_f1_points=intervals,usage=dict(usage),
        new_calls=outcome["calls"],reused_stock_calls=reused_stock_calls,worker_seconds=outcome["worker_seconds"],upstream=upstream))
    print(json.dumps(dict(metrics=results,primary=intervals["notebook_mean"]),indent=2))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=("prepare","launch","collect","report"))
    p.add_argument("root",type=Path)
    p.add_argument("--assets",type=Path)
    p.add_argument("--authority")
    args=p.parse_args()
    if args.action=="prepare":
        prepare(args.root,args.assets,args.authority or "")
    elif args.action=="launch":
        launch(args.root,args.assets)
    elif args.action=="collect":
        collect(args.root)
    else:
        report(args.root)


if __name__=="__main__":
    main()
