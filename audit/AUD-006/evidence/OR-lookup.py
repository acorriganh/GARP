"""Reproduce the AUD-006 regional DartMap, Ensembl and v3.1 lookups.

Create /tmp/aud006-or and run this program first without arguments and then
with --v31-archive. Results are written to that directory. The one timed-out
Ensembl request was retried with the expanded interval recorded in
OR-queries.json. The script retains bounded VCF records for inspection. The
checked-in evidence summarizes the genotype columns of those records.
"""

import bisect
import collections
import concurrent.futures
import json
import sys
import struct
import urllib.request
import zlib
from pathlib import Path

root = Path('/tmp/aud006-or')
archive = '--v31-archive' in sys.argv
variant_path = ('https://1001genomes.org/data/GMI-MPI/releases/v3.1/1001genomes_snp-short-indel_only_ACGTN.vcf.gz' if archive
                else 'https://zenodo.org/records/13382828/files/Dartmap_Dutch_1001G_nuclear.vcf.gz')
ensembl_path = 'https://rest.ensembl.org/overlap/region/arabidopsis_thaliana/'
file_size = 19230910695 if archive else 6089048812
window_bytes = 131072
sites = [(3068928,'A','G'),(7499840,'C','T'),(10851307,'C','T'),(10851347,'T','C'),(24201371,'A','G'),(25339755,'G','A'),(25339756,'G','T'),(25339758,'C','G'),(25339761,'T','C'),(25445743,'A','T'),(28367842,'G','A'),(28714451,'A','T'),(29472346,'A','T')]
regions = [(201,201)]
for position, ref, alt in sites:
    if position > regions[-1][1] + 1:
        regions.append((position - 128, position + 40))
    else:
        regions[-1] = (regions[-1][0], position + 40)


def bgzf_records(raw):
    prefix = b'\x1f\x8b\x08\x04\x00\x00\x00\x00\x00\xff\x06\x00BC\x02\x00'
    offset = raw.find(prefix)
    blocks = []
    if offset < 0:
        raise ValueError('No valid BGZF marker')
    while raw[offset:offset+16] == prefix:
        size = struct.unpack_from('<H', raw, offset + 16)[0] + 1
        if offset + size > len(raw):
            break
        blocks.append(zlib.decompress(raw[offset:offset+size], 31))
        offset += size
    if not blocks:
        raise ValueError('No complete BGZF blocks')
    return b''.join(blocks).split(b'\n')[1:-1]


def coordinate(line):
    chrom, pos, _ = line.split(b'\t', 2)
    rank = {b'Pt':7, b'Mt':6}.get(chrom, chrom)
    return int(rank) * 100000000 + int(pos)


def get_ensembl(position):
    url = ensembl_path + f'1:{position-40}-{position+40}?feature=variation'
    request = urllib.request.Request(url, headers={'Content-Type':'application/json','Accept':'application/json'})
    with urllib.request.urlopen(request, timeout=15) as result:
        payload = result.read(131073)
        if len(payload) > 131072:
            raise ValueError('Ensembl response too large')
        rows = json.loads(payload)
        assert all(row['assembly_name'] == 'TAIR10' and row['seq_region_name'] == '1' for row in rows)
        return {'position':position,'url':url,'status':result.status,'rows':rows}


def search_dartmap():
    cache = {}
    def fetch(offset):
        if offset in cache:
            return cache[offset]
        if len(cache) >= 140:
            raise ValueError('Byte-range request cap reached')
        end = min(offset+window_bytes, file_size)-1
        request = urllib.request.Request(variant_path, headers={'Range':f'bytes={offset}-{end}'})
        for attempt in range(3):
            try:
                with urllib.request.urlopen(request, timeout=15) as response:
                    assert response.status == 206 and response.headers['Content-Range'] == f'bytes {offset}-{end}/{file_size}', (response.status, response.headers['Content-Range'])
                    raw = response.read(window_bytes+1)
                    assert len(raw) == end-offset+1
                break
            except (TimeoutError, urllib.error.URLError):
                if attempt == 2:
                    raise
        lines = [line for line in bgzf_records(raw) if line and not line.startswith(b'#')]
        keys = [coordinate(line) for line in lines]
        assert keys and keys == sorted(keys)
        cache[offset] = (keys,lines)
        return keys,lines

    def find(low_position, high_position):
        low_key = 100000000 + low_position
        high_key = 100000000 + high_position
        offset_lower, offset_upper = 0, file_size-window_bytes
        for offset, (keys, _) in cache.items():
            if keys[-1] < low_key:
                offset_lower = max(offset_lower, offset)
            if keys[0] > high_key:
                offset_upper = min(offset_upper, offset)
        midpoint = offset_lower if low_position == 201 else (offset_lower+offset_upper)//2
        for _ in range(38):
            keys, lines = fetch(midpoint)
            if keys[0] < low_key and keys[-1] > high_key:
                left = bisect.bisect_left(keys,low_key)
                right = bisect.bisect_right(keys,high_key)
                return {'interval':[low_position,high_position],'byte_offset':midpoint,'bracketing_positions':[keys[left-1],keys[right]],'rows':[line.decode() for line in lines[left:right]]}
            if low_position == 201 and midpoint == 0:
                return {'interval':[low_position,high_position],'byte_offset':midpoint,'bracketing_positions':[keys[0],keys[-1]],'rows':[line.decode() for line, key in zip(lines,keys) if key == low_key]}
            if keys[-1] < high_key:
                offset_lower = midpoint
            else:
                offset_upper = midpoint
            midpoint = (offset_lower+offset_upper)//2
        raise ValueError(f'No byte window contained both anchors at {low_position}-{high_position}')

    records = []
    for low, high in regions[1:] if archive else regions:
        try:
            records.append(find(low,high))
        except Exception as exc:
            records.append({'interval':[low,high],'error':str(exc)})
        print(records[-1]['interval'], records[-1].get('error'), len(records[-1].get('rows',[])), 'ranges', len(cache), flush=True)
        (root/('1001-mirror-results.json' if archive else 'dartmap-results.json')).write_text(json.dumps({'url':variant_path,'responses':len(cache),'range_size':window_bytes,'records':records},indent=2))

if __name__ == '__main__' and archive:
    search_dartmap()
elif __name__ == '__main__':
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
        primary = executor.submit(search_dartmap)
        futures = {executor.submit(get_ensembl,p):p for p,_,_ in sites}
        ensembl = []
        for future in concurrent.futures.as_completed(futures):
            try:
                ensembl.append(future.result())
            except Exception as exc:
                ensembl.append({'position':futures[future],'error':str(exc)})
        (root/'ensembl-results.json').write_text(json.dumps(sorted(ensembl,key=lambda result:result['position']),indent=2))
        primary.result()
