from copy import deepcopy
import zipfile

import pytest

from game_memory import qasper_release_v4 as release
from test_checked_paper_memory import ScriptedModel


def test_release_block_preserves_global_question_indices_and_checks_every_raw_arm(tmp_path):
    q=release.q
    text="real evidence"
    key=q.text_sha(text)
    questions=[dict(id=str(i),input="What evidence?",context_key=key if i in (7,99) else "other")
               for i in range(200)]
    group=dict(context=text,chunks=[text],source_tokens=len(text),row_indices=[7,99],
               tail=dict(text=text,tokens=len(text),start=0))
    data=dict(version=release.VERSION,settings=release.settings(),data_sha256=q.DATA_SHA,
              writer_study=release.WRITER_STUDY,namespace=release.VERSION+"/fixture/block-00",manifest_sha256="fixture",
              contexts={key:group},questions=questions,template="{context} {input}")
    data["jobs"]=q.jobs_from_preflight(data,questions)
    release.validate(data)
    assert {j["question_index"] for j in data["jobs"] if j["kind"]=="reader"}=={7,99}
    model=ScriptedModel(['facts','{"facts":"evidence"}']+["answer"]*10)
    model.metadata={"is_fake": True}
    status=release.run_shard(data,tmp_path/"out",units_root=tmp_path/"units",loader=lambda _:model)
    assert status["complete"] and status["delegated_calls"]==12
    with zipfile.ZipFile(tmp_path/"out/units.zip") as archive:
        archive.extractall(tmp_path/"replay")
    summaries,writes,_=q._audit_coverage(data,tmp_path/"replay/units",count=len,tok=None,real=False,limits=release.LIMITS)
    assert len(summaries)==12 and all(w["update_events"][-1]=="memory_accepted" for w in writes)
    leaked=deepcopy(data)
    leaked["questions"][7]["answers"]=["secret"]
    with pytest.raises(release.io.AuditError,match="without labels"):
        release.validate(leaked)
    data["jobs"].pop()
    with pytest.raises(release.io.AuditError,match="job list"):
        release.validate(data)
