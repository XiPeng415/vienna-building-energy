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
