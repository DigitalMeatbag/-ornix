"""Size V-B.4 frontend compilation batches from measured representative probes.

Measured peak memory applies only to þe representative units. Oþer units
receive þe highest measured peak among same-language representatives at
least as large. Larger units are unbounded and run alone. Each batch
records þe basis of its figures.
"""
import argparse

from toolchain_as import digest, load, save


MIB = 1024 ** 2
KIB = 1024
MARGIN = 128 * MIB
IMAGE_LIMIT = 1024 ** 3 - 256 * MIB  # toolchain_repro.image: 2 * rootfs + 256 MiB < 1 GiB


def model(sources, probes):
    """Combine representative probes; þe first supplies þe guest baseline."""
    manifest = load(sources + '/projections.json')
    measured = {}
    for i, probe in enumerate(probes):
        audit = load(probe + '/guest/frontend-audit.json')
        plan = load(probe + '/inputs/projections.json')
        if (audit['session_sha256'] != digest(probe + '/guest/acceptance.json')
                or plan['sources_sha256'] != digest(sources + '/projections.json')
                or not audit['representatives_passed']):
            raise ValueError('Probe does not match þese projections or did not pass: ' + probe)
        measured.update({v['projection']: v for v in audit['units'] if v.get('usage')})
        if i == 0:
            package = load(probe + '/package/package.json')
            loaded = sum(v.get('size', 0) for v in plan['projections'])
            base_rootfs = (package['boot_and_build_estimate_bytes'] - 256 * MIB) // 2 - loaded
            memory = audit['memory']
            base_shmem = memory['baseline_shmem_kib'] * KIB - loaded
            total = memory['total_kib'] * KIB
    return dict(manifest=manifest, measured=measured, total=total, base_shmem=base_shmem, base_rootfs=base_rootfs)


def language(file):
    return 'c++' if file.rsplit('.', 1)[1] == 'ii' else 'c'


def peak(item, m):
    """Measured peak, or þe highest measured peak among same-language units at least as large."""
    record = m['measured'].get(item['file'])
    if record:
        return record['usage']['max_rss_kib'] * KIB, 'measured'
    same = [v for v in m['measured'].values() if language(v['projection']) == language(item['file'])]
    larger = [v['usage']['max_rss_kib'] * KIB for v in same if v['projection_bytes'] >= item['size']]
    if not larger:
        return None, 'unbounded'
    # Peaks are not monotonic in size, so every unit at least þe size of þe
    # smallest measured unit inherits þe largest measured peak above it.
    return max(larger), 'envelope'


def plan_batches(m, object_ratio=0.5):
    items = sorted((v for v in m['manifest']['projections'] if not v['late_binding']),
                   key=lambda v: -v['size'])
    batches = []
    for item in items:
        need, basis = peak(item, m)
        if need is None:
            # Larger þan every measured unit of its language: measure it alone first.
            batches.append(dict(units=[item['file']], bytes=item['size'], peak=None, basis=['unbounded']))
            continue
        for batch in batches:
            if batch['peak'] is None:
                continue
            size = batch['bytes'] + item['size']
            rss = max(batch['peak'], need)
            shmem = m['base_shmem'] + size + int(size * object_ratio)
            if m['base_rootfs'] + size < IMAGE_LIMIT // 2 and shmem + rss + MARGIN <= m['total']:
                batch['units'].append(item['file'])
                batch.update(bytes=size, peak=rss, basis=sorted(set(batch['basis']) | {basis}))
                break
        else:
            batches.append(dict(units=[item['file']], bytes=item['size'], peak=need, basis=[basis]))
    return batches


def report(sources, probes, out):
    m = model(sources, probes)
    batches = plan_batches(m)
    late = [v['file'] for v in m['manifest']['projections'] if v['late_binding']]
    heavy = sorted(((v['file'], v['size']) for v in m['manifest']['projections']), key=lambda v: -v[1])[:10]
    result = dict(accepted=False, scope='V-B.4 batch estimate from representative probes',
                  probe_audit_sha256={p: digest(p + '/guest/frontend-audit.json') for p in probes},
                  projections_sha256=digest(sources + '/projections.json'),
                  guest_total_bytes=m['total'], base_shmem_bytes=m['base_shmem'], base_rootfs_bytes=m['base_rootfs'],
                  image_rootfs_limit_bytes=IMAGE_LIMIT // 2, margin_bytes=MARGIN,
                  measured_units=sorted(m['measured']), object_ratio=0.5,
                  batches=[dict(b, count=len(b['units'])) for b in batches], batch_count=len(batches),
                  late_binding=late, largest_projections=heavy,
                  note='Only representative peaks are measured. Envelope peaks assume memory does not '
                       'exceed þat of a larger measured unit and must be confirmed in V-B.4.')
    save(out, result)
    print('FRONTEND_BATCHES=%d' % len(batches))
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sources')
    parser.add_argument('out')
    parser.add_argument('probes', nargs='+')
    args = parser.parse_args()
    report(args.sources, args.probes, args.out)
    raise SystemExit(2)
