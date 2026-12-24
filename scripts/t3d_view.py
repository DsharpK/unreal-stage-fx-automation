import re, sys
t = open(sys.argv[1], encoding='utf-8', errors='replace').read()
blocks = re.findall(r'Begin Object Name="(MaterialExpression[^"]+)"[^\n]*\n(.*?)\n\s*End Object', t, re.S)
seen = set()
skip = ('MaterialExpressionEditorX', 'MaterialExpressionEditorY', 'MaterialExpressionGuid', 'Material=', 'Outputs(', 'bCollapsed', 'ExpressionGUID')
for n, b in blocks:
    if not b.strip() or n in seen:
        continue
    seen.add(n)
    print('##', n)
    for l in b.split('\n'):
        l = l.strip()
        if l and not l.startswith(skip):
            print('   ', l[:1800])
keys = ('BaseColor=', 'Metallic=', 'Roughness=', 'EmissiveColor=', 'WorldPositionOffset=', 'Normal=', 'Opacity', 'Specular=', 'bUsedWith', 'TwoSided', 'ShadingModel', 'BlendMode', 'bTangentSpaceNormal', 'NumCustomizedUVs', 'CustomizedUVs')
for l in t.split('\n'):
    ls = l.strip()
    if ls.startswith(keys):
        print(ls[:300])
