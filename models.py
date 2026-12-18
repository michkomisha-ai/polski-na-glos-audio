import os,hashlib,subprocess,pathlib
dest=pathlib.Path('voices')
dest.mkdir(exist_ok=True)
for path,hashes in [
 ('pl/pl_PL/darkman/medium/pl_PL-darkman-medium',['cf757ee307e3a7c23d5d8f69934deab51683d01c1c6be376d3e13146020f1530','1208a7d257daba8d0a421e9f55ec8210db009d785cd4f7e0b0c9936b3168f1a0']),
 ('ru/ru_RU/denis/medium/ru_RU-denis-medium',['879bc365cb14d1380e3f5ed6044162ccf54c99f6161871569b7f830aec3ce841','5891b94580ae739a8cdc5d17591db6800333f85164d13599aca893883d99b9eb'])]:
 for ext,sha in zip(['.onnx','.onnx.json'],hashes):
  file=dest/(path.split('/')[-1]+ext)
  if not file.exists() or hashlib.sha256(file.read_bytes()).hexdigest()!=sha:
   subprocess.run(['curl','-fsSL','--retry','4','--max-time','180','https://huggingface.co/rhasspy/piper-voices/resolve/main/'+path+ext,'-o',str(file)],check=True)
  assert hashlib.sha256(file.read_bytes()).hexdigest()==sha,file
