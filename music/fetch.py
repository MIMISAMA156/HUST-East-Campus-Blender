"""Fetch a small, checksum-verified subset of the source instruments."""
import pathlib,urllib.request,urllib.parse,json,re,concurrent.futures as cf,hashlib,sys,time
here=pathlib.Path(__file__).resolve().parent
bank=here/'bank';bank.mkdir(exist_ok=True)
def get(r):
    path=bank/r['file']
    def sha(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
    if path.exists() and sha(path.read_bytes())==r['oid']:return 0
    for j in range(3):
        try:
            req=urllib.request.Request(r['url'],headers={'User-Agent':'SampleLibraryFetcher/1.0'})
            with urllib.request.urlopen(req,timeout=25) as f:raw=f.read()
            if sha(raw)!=r['oid']:raise IOError('Original file SHA mismatch')
            path.write_bytes(raw)
            return len(raw)
        except Exception as ex:
            if j==2:print('Download failed',path.name,ex,flush=True);return 0
            time.sleep(1.3)
def fetch(files):
    with cf.ThreadPoolExecutor(5) as pool:
        total=sum(pool.map(get,files))
    print('Fetched bytes',total)
if __name__=='__main__':fetch(json.loads((here/'samples.json').read_text(encoding='utf-8')))
