import base64,sys
t=open('style_lab_template.html').read()
g=base64.b64encode(open('../phalanx_all.glb','rb').read()).decode()
x=base64.b64encode(open('texture.png','rb').read()).decode()
open('../style_lab.html','w').write(t.replace('__GLB__',g).replace('__TEX__',x))
