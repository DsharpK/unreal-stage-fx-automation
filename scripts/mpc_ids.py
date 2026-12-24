import re
t = open(r'<WORK_DIR>\MPC_LEDBall.t3d', encoding='utf-8', errors='replace').read()
ids = re.findall(r'Id=([0-9A-F]{32})', t)
names = re.findall(r'ParameterName="([^"]+)"', t)
print(len(ids), len(set(ids)), names)
