import base64
g=base64.b64encode(open('../phalanx_all.glb','rb').read()).decode()
t=open('body_lab_template.html').read()
open('../body_lab.html','w').write(t.replace('__GLB__',g))
