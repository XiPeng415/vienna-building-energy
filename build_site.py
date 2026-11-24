# Vienna v79 increment: verified immutable base + verified static-map overlay.
import io, re, shutil, sys

def verify_v79(package_root):
 import hashlib,json,stat,zipfile
 from pathlib import PurePosixPath
 manifest=json.loads((package_root/'v79-manifest.json').read_text(encoding='utf-8'))
 assert manifest['format']==1 and manifest['release']=='vienna-energy-map-v79-20261120'
 buffer=io.BytesIO()
 for part in manifest['parts']:
  assert re.fullmatch(r'v79-\d{3}\.bin',part['file'])
  data=(package_root/part['file']).read_bytes()
  assert len(data)==part['bytes'] and hashlib.sha256(data).hexdigest()==part['sha256'],part['file']
  buffer.write(data)
 assert buffer.tell()==manifest['archive_bytes']<50_000_000
 assert hashlib.sha256(buffer.getbuffer()).hexdigest()==manifest['archive_sha256']
 expected={entry['path']:entry for entry in manifest['files']}
 assert len(expected)==manifest['overlay_files']==133
 assert sum(entry['bytes'] for entry in expected.values())==manifest['overlay_bytes']<60_000_000
 buffer.seek(0)
 archive=zipfile.ZipFile(buffer)
 names=archive.namelist()
 assert len(names)==len(set(names))==len(expected) and set(names)==set(expected)
 for info in archive.infolist():
  path=PurePosixPath(info.filename)
  assert not path.is_absolute() and '..' not in path.parts and '\\' not in info.filename
  assert not stat.S_ISLNK(info.external_attr>>16)
  allowed=info.filename in {'index.html','file-view/main.js','user-data/config.json','vienna-energy-citywide.html'} or re.fullmatch(r'file-view/energy-data-v79/(?:index|\d{3})\.js',info.filename)
  assert allowed,info.filename
  entry=expected[info.filename]
  assert info.file_size==entry['bytes']
  data=archive.read(info)
  assert hashlib.sha256(data).hexdigest()==entry['sha256'],info.filename
 return manifest,buffer,archive

if '--verify-v79-only' in sys.argv:
 from pathlib import Path
 m,b,z=verify_v79(Path(__file__).resolve().parent)
 print('Verified v79 increment:',m['overlay_files'],'files;',m['overlay_bytes'],'uncompressed bytes;',m['archive_bytes'],'compressed bytes')
 z.close();b.close()
 raise SystemExit(0)

from pathlib import Path
import hashlib,json,zipfile,stat
root=Path(__file__).resolve().parent
meta=json.loads((root/'site-manifest.json').read_text())
archive=root/'site.zip'
whole=hashlib.sha256()
with archive.open('wb') as target:
 for part in meta['parts']:
  data=(root/part['file']).read_bytes()
  assert len(data)==part['bytes'] and hashlib.sha256(data).hexdigest()==part['sha256'],part['file']
  target.write(data);whole.update(data)
assert whole.hexdigest()==meta['archive_sha256']
dest=root/'_site';dest.mkdir(exist_ok=True)
with zipfile.ZipFile(archive) as z:
 assert sum(i.file_size for i in z.infolist())==meta['site_bytes']<1_000_000_000
 for i in z.infolist():
  out=(dest/i.filename).resolve()
  assert out.is_relative_to(dest.resolve()) and not stat.S_ISLNK(i.external_attr>>16)
 z.extractall(dest)
for entry in meta['files']:
 p=dest/entry['path']
 assert p.stat().st_size==entry['bytes']
 assert hashlib.sha256(p.read_bytes()).hexdigest()==entry['sha256'],entry['path']
assert (dest/'index.html').is_file()
print('Verified',meta['site_files'],'static files;',meta['site_bytes'],'bytes')

# Presentation-only update after verifying the immutable building-data snapshot.
# Remove the About navigation, modal markup, content and event handlers.
index=dest/'index.html'
html=index.read_text(encoding='utf-8')
about_link='            <a href="#" id="about-link">About</a>\n'
assert html.count(about_link)==1, 'Expected one About navigation link'
html=html.replace(about_link,'')
modal_start=html.index('        <div id="overlay" class="overlay"></div>')
modal_end=html.index('    <!-- BEGIN VIENNA STARTUP SCREEN -->',modal_start)
assert 'id="popup"' in html[modal_start:modal_end]
html=html[:modal_start]+html[modal_end:]

bundle=dest/'file-view/main.js'
script=bundle.read_text(encoding='utf-8')
about_start=script.index('var ege=`')
about_end=script.index('var tP1=[];',about_start)
removed=script[about_start:about_end]
assert 'About the Buildings.city Platform' in removed
assert 'document.getElementById("about-link")' in removed
script=script[:about_start]+script[about_end:]
assert 'about-link' not in script and 'About the Buildings.city Platform' not in script
bundle.write_text(script,encoding='utf-8',newline='\n')

# Refresh the bundle URL so returning visitors load the revised interface.
previous='./file-view/main.js?v=936cb37d5a4a'
assert html.count(previous)==1
html=html.replace(previous,'./file-view/main.js?v='+hashlib.sha256(script.encode('utf-8')).hexdigest()[:12])
assert 'about-link' not in html and 'id="popup"' not in html
index.write_text(html,encoding='utf-8',newline='\n')
print('Removed Vienna About navigation and modal; building data unchanged')

# Apply the v79 browser payload only after all original snapshot checks/cleanup.
v79,overlay_buffer,overlay_zip=verify_v79(root)
assert meta['archive_sha256']==v79['base_archive_sha256']
assert meta['site_files']==v79['base_site_files']
for entry in v79['required_unchanged_files']:
 path=dest/entry['path']
 assert path.stat().st_size==entry['bytes'] and hashlib.sha256(path.read_bytes()).hexdigest()==entry['sha256'],entry['path']
for entry in v79['files']:
 target=(dest/entry['path']).resolve()
 assert target.is_relative_to(dest.resolve())
 target.parent.mkdir(parents=True,exist_ok=True)
 with overlay_zip.open(entry['path']) as source,target.open('wb') as output:
  shutil.copyfileobj(source,output,length=1024*1024)
 assert target.stat().st_size==entry['bytes'] and hashlib.sha256(target.read_bytes()).hexdigest()==entry['sha256'],entry['path']
overlay_zip.close();overlay_buffer.close()
assert 'window.__VIENNA_STATIC__=true' in (dest/'index.html').read_text(encoding='utf-8')
assert 'vienna-energy-map-v79-20261120' in (dest/'file-view/main.js').read_text(encoding='utf-8')
print('Applied verified Vienna v79 original Buildings.city static-map increment:',v79['overlay_files'],'files')

# Public presentation layer only. Research payloads remain unchanged.
import hashlib
import posixpath
import re
from urllib.parse import urlsplit

RESULT_PAGES = {'index.html', 'vienna-city-analysis.html', 'vienna-energy-citywide.html'}
PROCESS_PAGES = {
    'archetype-prediction.html', 'energy-simulation.html', 'review_map/index.html',
    'user-data/analysis/citywide_audit_20261020/vienna-citywide-data-audit.html',
    'user-data/analysis/energy_indicators_v1_20261020/METHODOLOGY.html',
    'user-data/analysis/energy_indicators_v1_20261020/vienna-energy-indicators.html',
    'vienna-energy-indicators.html', 'vienna-energy-pilot.html',
    'vienna-energy-reference.html', 'vienna-energy-surrogate.html',
}
DISPLAY_RELEASE = 'vienna-v79-results-display-20261124'
ATTRIBUTION = ('© OpenStreetMap contributors · ODbL 1.0 · '
               'GlobalBuildingAtlas heights: CC BY-NC 4.0 · '
               'Datenquelle: Stadt Wien – data.wien.gv.at · CC BY 4.0 · EUBUCCO v0.2')


def replace_once(text, old, new):
    assert text.count(old) == 1, ('Expected one presentation anchor', old[:100], text.count(old))
    return text.replace(old, new, 1)


def replace_pattern_once(text, pattern, replacement, flags=0):
    text, count = re.subn(pattern, lambda match: replacement, text, flags=flags)
    assert count == 1, ('Expected one presentation pattern', pattern, count)
    return text


def result_bundle(text):
    # Keep a real placeholder node: asynchronous popup code replaces this node.
    begin = text.index('function gB(e,t){')
    end = text.index('var s5={version:"vienna-energy-map-v79-20261120"', begin)
    assert 'Citywide data audit' in text[begin:end]
    text = text[:begin] + 'function gB(){return document.createElement("span")}' + text[end:]
    begin = text.index('let n1=t1.use_classification,f1=document.getElementById("vienna-use-summary");')
    end = text.index('};async function X(t1=!1){', begin)
    text = text[:begin] + text[end:]
    text = replace_once(text, r' \xB7 Original dataset review: ${t1.review_flagged.toLocaleString()} buildings', '')
    begin = text.index('n.use_review_group&&h.splice(5,0,')
    end = text.index('let d=document.createElement("dl");', begin)
    text = text[:begin] + text[end:]
    begin = text.index('let g=document.createElement("details"),_=document.createElement("summary");_.textContent="View use classification evidence";')
    end = text.index('let E=document.createElement("details"),I=document.createElement("summary");', begin)
    text = text[:begin] + text[end:]
    for pair in [
        '["Use review flags",n.building_use_review_flags?.length?n.building_use_review_flags.join(", "):"None recorded"]',
        '["Original archetype library",n.building_archetype&&n.building_archetype!=="unknown"?n.building_archetype:"No library template; energy scenario evidence is shown separately"]',
        '["Original height review flags",n.review_flags?.length?n.review_flags.join(", "):"None recorded"]',
        '["GBA match method",n.match_method]',
    ]:
        text = replace_once(text, ',' + pair, '')
    text = replace_once(text, ',["V79 added estimates",Ys(s5.coverage.additional_estimates)]', '')
    for pair in [
        '["Energy status",bu(fe.status)]', '["Energy method",bu(fe.energy_method)]',
        '["Embodied carbon method",bu(fe.carbon_method)]',
        '["Material quantity basis",bu(fe.carbon_quantity_basis)]',
    ]:
        text = replace_once(text, ',' + pair, '')
    text = replace_once(text,
        'Estimates cover material production. See the citywide report for the release method and limits.',
        'Estimates cover material production.')
    for phrase in ['Citywide data audit', 'Open full citywide audit report',
                   'V79 added estimates', 'All Vienna audit:', 'Research: reviewed',
                   'View use classification evidence', 'Use review flags',
                   'Original archetype library', 'Original height review flags']:
        assert phrase not in text, phrase
    return text


def result_html(path, text, bundle_hash):
    if path in PROCESS_PAGES:
        target = posixpath.relpath('index.html', posixpath.dirname(path) or '.')
        target += '?scope=city&amp;metric=eui&amp;boundary=whole'
        return ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
                '<meta name="viewport" content="width=device-width,initial-scale=1">'
                '<title>Vienna interactive map</title><meta http-equiv="refresh" content="0;url='
                + target + '"></head><body><a href="' + target
                + '">Open the Vienna interactive map</a></body></html>')
    assert path in RESULT_PAGES, path
    text = re.sub(r'<aside\b[^>]*\bid=["\']web-download-note["\'][^>]*>.*?</aside>', '', text, flags=re.S | re.I)

    def keep_result_link(match):
        markup = match.group(0)
        href_match = re.search(r'\bhref=["\']([^"\']*)["\']', markup)
        if 'data-local-archive=' in markup:
            return ''
        if not href_match:
            return markup
        href = urlsplit(href_match.group(1))
        if href.scheme or href.netloc:
            return markup
        target = posixpath.normpath(posixpath.join(posixpath.dirname(path), href.path))
        return '' if target in PROCESS_PAGES or href.fragment == 'web-download-note' else markup

    text = re.sub(r'<a\b[^>]*>.*?</a>', keep_result_link, text, flags=re.S | re.I)
    if path == 'index.html':
        for identifier in ['vienna-use-summary', 'vienna-evidence-summary', 'vienna-audit-summary']:
            text = replace_pattern_once(text, r'<p\b[^>]*\bid="' + identifier + r'"[^>]*>.*?</p>', '', re.S)
        text = re.sub(r'<option\b[^>]*\bvalue="(?:review|status)"[^>]*>.*?</option>', '', text, flags=re.S)
        text = re.sub(r'<a\b[^>]*\bclass="(?:visit-example-btn|report-issues-btn)"[^>]*>.*?</a>', '', text, flags=re.S)
        note = '<aside class="vienna-data-note">Modelled annual energy · Carbon: material-production estimates<br>' + ATTRIBUTION + '</aside>'
        text = replace_pattern_once(text, r'<aside class="vienna-data-note">.*?</aside>', note, re.S)
        text = text.replace('>Energy report</a>', '>Energy results</a>')
        text = replace_pattern_once(text, r'\./file-view/main\.js\?v=[a-f0-9]{12}', './file-view/main.js?v=' + bundle_hash)
    elif path == 'vienna-city-analysis.html':
        for heading in ['Energy analysis progress', 'Data and audit trail']:
            text = replace_pattern_once(text, r'<section class="panel"><h2>' + re.escape(heading) + r'</h2>.*?</section>', '', re.S)
        text = replace_pattern_once(text, r"\$\('energy-progress'\)\.textContent=[^\r\n]*;", '')
        text = replace_pattern_once(text, r"\$\('footer'\)\.textContent=[^\r\n]*;", '')
        text = replace_pattern_once(text, r"\$\('status'\)\.textContent='Completed[^\r\n]*;",
                                    "$('status').textContent='Vienna building inventory · '+fmt(s.building_count)+' footprints';")
        text = replace_pattern_once(text, r"\$\('scope'\)\.textContent=[^\r\n]*;",
                                    "$('scope').textContent='Building inventory: '+fmt(s.building_count)+' footprints · '+fmt(s.linked_age_count)+' with a construction-period class · '+fmt(s.unresolved_age_count)+' unresolved.';")
        text = replace_once(text, '<footer id="footer"></footer>', '<footer id="footer">' + ATTRIBUTION + '</footer>')
        text = text.replace(' Input availability alone does not make a building simulation-ready.', '')
        text = replace_pattern_once(text, r'<p class="note">A single age class must cover.*?</p>',
                                    '<p class="note">Construction periods describe historical source evidence; unresolved records remain visible.</p>', re.S)
        text = replace_pattern_once(text, r'<p class="note">Each building appears once.*?</p>', '', re.S)
        text = replace_once(text,
            'Existing enriched OSM, GBA and official Vienna values are retained. This analysis introduces no new height imputation.',
            'Height values are drawn from OpenStreetMap, GlobalBuildingAtlas and City of Vienna data.')
    elif path == 'vienna-energy-citywide.html':
        text = replace_pattern_once(text, r'<p class="muted">V79 adds 740.*?</p>', '', re.S)
        text = replace_pattern_once(text, r'<option value="added">Added in V79</option>', '')
        text = replace_pattern_once(text, r'<section class="panel">\s*<details>\s*<summary>Methods, units and release verification</summary>.*?</section>',
            '<section class="panel"><h2>Units and interpretation</h2>'
            '<p>Energy values are modelled annual estimates. Whole-building energy intensity uses modelled gross floor area; lighting-only intensity uses the footprint area and covers lighting alone.</p>'
            '<p>Carbon values describe material-production emissions in kg CO₂e.</p></section>', re.S)
        text = replace_once(text, '<footer><small>Self-contained report. Release data is embedded for offline use.</small></footer>',
                            '<footer><small>' + ATTRIBUTION + '</small></footer>')
        text = replace_pattern_once(text, r"\s*if \(mode === 'added'\) return row\[9\] !== null;", '')
        text = replace_pattern_once(text, r"\s*\['Energy method or status', formattedLabel\(row\[9\] \|\| row\[8\] \|\| row\[10\]\)\],", '')
        text = replace_pattern_once(text, r"\s*\['Carbon method', formattedLabel\(row\[11\]\)\],", '')
    forbidden = ['Energy analysis progress', 'Data and audit trail', 'Web edition downloads',
                 'Methods, units and release verification', 'V79 adds 740', 'Analysis runtime',
                 '500-building surrogate validation', 'Open Archetype Prediction Mode',
                 'Open Building Energy Simulation Mode', 'Open height review map', 'Use evidence records']
    for phrase in forbidden:
        assert phrase not in text, (path, phrase)
    return text.replace('</head>', '<meta name="display-release" content="' + DISPLAY_RELEASE + '"></head>', 1)


def apply_public_display_cleanup(destination):
    bundle = destination / 'file-view/main.js'
    before = bundle.read_text(encoding='utf-8')
    cleaned = result_bundle(before)
    bundle.write_text(cleaned, encoding='utf-8', newline='\n')
    digest = hashlib.sha256(cleaned.encode('utf-8')).hexdigest()[:12]
    changed = []
    html_paths = {p.relative_to(destination).as_posix(): p for p in destination.rglob('*.html')}
    assert set(html_paths) == RESULT_PAGES | PROCESS_PAGES, set(html_paths)
    for relative, path in sorted(html_paths.items()):
        original = path.read_text(encoding='utf-8')
        revised = result_html(relative, original, digest)
        if revised != original:
            path.write_text(revised, encoding='utf-8', newline='\n')
            changed.append(relative)
    print('Applied results-only public presentation:', len(changed), 'HTML pages; bundle', digest)


if __name__ == '__main__' and 'dest' in globals():
    apply_public_display_cleanup(dest)
