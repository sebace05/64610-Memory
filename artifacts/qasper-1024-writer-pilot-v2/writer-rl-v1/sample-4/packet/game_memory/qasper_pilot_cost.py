"""One locked, append-only parent dollar ledger for the entire budget pilot."""
from contextlib import contextmanager
from datetime import datetime, timezone
from decimal import Decimal, ROUND_CEILING
import fcntl
import math
from pathlib import Path

from . import evaluation_io as io

WORK = 13_000_000
HARD = 15_000_000
TECHNICAL = 2_000_000
TECHNICAL_SECONDS = 3600


def amended_limits(previous, authority):
    if (not isinstance(authority.get('instruction'), str) or not authority['instruction'].strip()
            or authority.get('scope') != 'budget_override'):
        raise ValueError('explicit budget override instruction required')
    limits = authority['limits']
    if (set(limits) != set(previous)
            or any(type(value) is not int or value < previous[key] for key, value in limits.items())
            or not 0 < limits['technical_microdollars'] <= limits['work_microdollars'] < limits['hard_microdollars']
            or limits['technical_gpu_seconds'] <= 0):
        raise ValueError('invalid increased budget limits')
    return dict(limits)


def micros(dollars):
    value = Decimal(str(dollars))
    if not value.is_finite() or value < 0:
        raise ValueError('finite nonnegative dollar amount required')
    return int((value*1_000_000).to_integral_value(rounding=ROUND_CEILING))


def rates_checked(rates, now=None):
    now = now or datetime.now(timezone.utc)
    checked = datetime.fromisoformat(rates['checked_utc'])
    if checked.tzinfo is None or not 0 <= (now-checked).total_seconds() <= 86400:
        raise ValueError('rates must be verified at execution time (within 24 hours)')
    if not rates.get('source') or not rates.get('verification'):
        raise ValueError('current published rate source and actual verification required')
    for key in ('a10_per_second', 'cpu_core_per_second', 'gib_per_second'):
        if micros(rates.get(key, 0)) <= 0:
            raise ValueError('positive current resource rate required: '+key)
    return rates


def bounded_cost(rates, seconds, extras):
    """Charge full wall envelope for GPU + 4 CPU + 32 GiB, plus all nonworker work."""
    if type(seconds) is not int or seconds <= 0:
        raise ValueError('positive bounded reservation seconds required')
    required = {'build_cpu', 'storage', 'egress', 'other_preparation', 'cleanup'}
    if set(extras) != required or any(micros(x) < 0 for x in extras.values()):
        raise ValueError('explicit build/storage/egress/preparation/cleanup dollar bounds required')
    rate = (Decimal(str(rates['a10_per_second']))+4*Decimal(str(rates['cpu_core_per_second']))
            +32*Decimal(str(rates['gib_per_second'])))
    return micros(rate*seconds+sum((Decimal(str(x)) for x in extras.values()), Decimal(0)))


@contextmanager
def locked(root):
    root = Path(root)
    with (root/'ledger.lock').open('a') as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(handle, fcntl.LOCK_UN)


def validate_authority(authority):
    if not isinstance(authority.get('instruction'), str) or not authority['instruction'].strip():
        raise ValueError('separate execution authority required; implementation request is insufficient')
    if authority.get('ceiling_dollars') != 15 or authority.get('plan_dollars') != 13:
        raise ValueError('fixed aggregate $15 hard / $13 planned limits required')


def initialize(root, parent_identity, authority):
    validate_authority(authority)
    root = Path(root)
    root.mkdir(parents=True, exist_ok=False)
    io.save(root/'parent.json', dict(parent_identity=parent_identity, authority=authority,
        work_microdollars=WORK, hard_microdollars=HARD, technical_microdollars=TECHNICAL,
        technical_gpu_seconds=TECHNICAL_SECONDS))
    (root/'events').mkdir()


def state(root):
    root = Path(root)
    parent = io.read(root/'parent.json')
    if (parent['work_microdollars'], parent['hard_microdollars'], parent['technical_microdollars'],
            parent['technical_gpu_seconds']) != (WORK, HARD, TECHNICAL, TECHNICAL_SECONDS):
        raise io.AuditError('parent ceilings differ')
    reservations, settled = {}, {}
    limits = {key:parent[key] for key in ('work_microdollars', 'hard_microdollars',
                                        'technical_microdollars', 'technical_gpu_seconds')}
    paths = sorted((root/'events').glob('*.json'))
    for index, path in enumerate(paths):
        row = io.read(path)
        if row['sequence'] != index or row['parent_identity'] != parent['parent_identity']:
            raise io.AuditError('cost ledger identity/sequence differs')
        if row['event'] == 'amend_limits':
            if (row['previous_limits_sha256'] != io.digest(limits)
                    or row['authority_sha256'] != io.digest(row['authority'])):
                raise io.AuditError('budget amendment authority/chain differs')
            limits = amended_limits(limits, row['authority'])
        elif row['event'] == 'reserve':
            if row['identity'] in reservations:
                raise io.AuditError('duplicate reservation identity')
            reservations[row['identity']] = row
        elif row['event'] == 'settle':
            if row['identity'] not in reservations or row['identity'] in settled:
                raise io.AuditError('unreserved/duplicate settlement')
            settled[row['identity']] = row
        elif row['event'] == 'reconcile_verified_envelope':
            previous = settled.get(row['identity'])
            reservation = reservations.get(row['identity'])
            if (previous is None or reservation is None or previous.get('event') != 'settle'
                    or row['supersedes_sha256'] != io.digest(previous)
                    or row['shutdown_proof'] != previous['shutdown_proof']):
                raise io.AuditError('reservation reconciliation identity/proof differs')
            seconds, charge = observed_bound(reservation, row['shutdown_proof'])
            if (row['charged_seconds'] != seconds or row['charged_microdollars'] != charge
                    or charge > previous['charged_microdollars']):
                raise io.AuditError('reservation reconciliation arithmetic differs')
            settled[row['identity']] = row
        else:
            raise io.AuditError('unknown ledger event')
    total = tech = seconds = 0
    for identity, row in reservations.items():
        receipt = settled.get(identity, row)
        charge = receipt.get('charged_microdollars', row['reserved_microdollars'])
        total += charge
        if row['technical']:
            tech += charge
            seconds += receipt.get('charged_seconds', row['seconds'])
    pending = sorted(set(reservations)-set(settled))
    return dict(parent=parent, limits=limits, reservations=reservations, settlements=settled, pending=pending,
        committed_microdollars=total, technical_microdollars=tech, technical_seconds=seconds,
        remaining_work_microdollars=limits['work_microdollars']-total,
        remaining_hard_microdollars=limits['hard_microdollars']-total,
        overrun=total > limits['work_microdollars'] or tech > limits['technical_microdollars']
            or seconds > limits['technical_gpu_seconds'] or any(
            row['charged_microdollars'] > reservations[identity]['reserved_microdollars']
            for identity,row in settled.items()),
        event_count=len(paths))


def append(root, current, row):
    io.save(Path(root)/'events'/f"{current['event_count']:05}.json", dict(row,
        sequence=current['event_count'], parent_identity=current['parent']['parent_identity'],
        observed_utc=datetime.now(timezone.utc).isoformat()))


def amend_limits(root, authority):
    """Append a separately authorized increase without resetting historical charges."""
    with locked(root):
        current = state(root)
        if current['pending']:
            raise RuntimeError('reconcile pending allocation before changing limits')
        amended_limits(current['limits'], authority)
        append(root, current, dict(event='amend_limits', authority=authority,
            authority_sha256=io.digest(authority), previous_limits_sha256=io.digest(current['limits'])))
    return state(root)


def reserve(root, parent_identity, identity, seconds, rates, extras, *, technical, now=None):
    rates_checked(rates, now)
    requested = bounded_cost(rates, seconds, extras)
    with locked(root):
        current = state(root)
        if current['parent']['parent_identity'] != parent_identity:
            raise RuntimeError('all budgets and phases must use the same parent ledger')
        if current['pending']:
            raise RuntimeError('unreconciled/unknown allocation; reobserve existing child, never replay')
        if identity in current['reservations']:
            raise RuntimeError('reservation identity already used; never replay')
        limits = current['limits']
        if (current['overrun'] or current['committed_microdollars']+requested > limits['work_microdollars']
                or technical and (current['technical_microdollars']+requested > limits['technical_microdollars']
                                  or current['technical_seconds']+seconds > limits['technical_gpu_seconds'])):
            raise RuntimeError('aggregate work/technical spending boundary prevents launch')
        row = dict(event='reserve', identity=identity, seconds=seconds, technical=technical,
            reserved_microdollars=requested, rates=rates, extras=extras,
            remaining_work_microdollars=limits['work_microdollars']-current['committed_microdollars']-requested,
            remaining_hard_microdollars=limits['hard_microdollars']-current['committed_microdollars']-requested)
        append(root, current, row)
        return row


def settle(root, identity, proof, actual_microdollars=None, *, now=None):
    """Release only after proof of stopped App and zero running containers.

    Unknown outcome without a worker receipt may still be charged at the full
    reserved envelope. No worker receipt is ever interpreted as free compute.
    """
    if (proof.get('state') != 'stopped' or proof.get('tasks') != 0 or not proof.get('app_id')
            or not proof.get('evidence') or not proof.get('observed_utc')):
        raise RuntimeError('stopped App and zero-container proof required')
    with locked(root):
        current = state(root)
        if identity not in current['pending']:
            raise RuntimeError('no pending reservation to reconcile')
        row = current['reservations'][identity]
        seconds, charge = observed_bound(row, proof)
        charge = max(charge, actual_microdollars if actual_microdollars is not None else 0)
        charged_seconds = seconds
        append(root, current, dict(event='settle', identity=identity, charged_microdollars=charge,
            charged_seconds=charged_seconds, shutdown_proof=proof,
            accounting='reservation-to-verified-zero-container-shutdown wall upper bound + full extras or larger bill; no free credits assumed'))
        if charge > row['reserved_microdollars']:
            raise RuntimeError('allocation exceeded reservation; evidence retained, stop execution')
        return charge


def observed_bound(reservation, proof):
    start = datetime.fromisoformat(reservation['observed_utc'])
    observed = datetime.fromisoformat(proof['observed_utc'])
    end = datetime.fromisoformat(proof.get('service_stopped_utc', proof['observed_utc']))
    if (observed.tzinfo is None or end > observed
            or 'service_stopped_utc' in proof and proof.get('service_stop_evidence') != 'App.info(refresh=True).lifecycle.stopped_at'
            or end.tzinfo is None or end < start or proof.get('state') != 'stopped' or proof.get('tasks') != 0
            or not proof.get('app_id') or not proof.get('evidence')):
        raise ValueError('invalid verified shutdown observation')
    seconds = max(1, math.ceil((end-start).total_seconds()))
    return seconds, bounded_cost(reservation['rates'], seconds, reservation['extras'])


def reconcile_verified_envelope(root, identity):
    """Append an evidence-based correction; never replace the original reservation/settlement."""
    with locked(root):
        current = state(root)
        previous = current['settlements'].get(identity)
        reservation = current['reservations'].get(identity)
        if (previous is None or reservation is None or previous.get('event') != 'settle'
                or not previous.get('accounting', '').startswith('full reserved envelope')
                or previous['charged_microdollars'] != reservation['reserved_microdollars']):
            raise RuntimeError('only an uncorrected legacy full-envelope settlement can be reconciled')
        seconds, charge = observed_bound(reservation, previous['shutdown_proof'])
        if charge > previous['charged_microdollars']:
            raise RuntimeError('verified allocation bound exceeds prior envelope')
        append(root, current, dict(event='reconcile_verified_envelope', identity=identity,
            charged_seconds=seconds, charged_microdollars=charge, shutdown_proof=previous['shutdown_proof'],
            supersedes_sha256=io.digest(previous), released_microdollars=previous['charged_microdollars']-charge,
            accounting='verified stopped App: reservation-to-shutdown wall upper bound + all reserved nonworker extras; original entries retained'))
        return charge
