import json
from pathlib import Path
from app import app,model,background,lower,upper,NAMES,display
from flask import render_template
from tree_export import tree_nodes
dest=Path('web')
scaler,forest=model.steps[0][1],model.steps[1][1]
spec=dict(scale=scaler.scale_.tolist(),offset=scaler.min_.tolist(),trees=[tree_nodes(t) for t in forest.estimators_],labels=list(model.classes_),names=list(map(display,model.classes_)),features=NAMES,background=background.tolist(),lower=lower.tolist(),upper=upper.tolist())
(dest/'model.js').write_text('const forest='+json.dumps(spec,separators=(',',':'))+';')
with app.test_request_context('/'):
 html=render_template('index.html',result='-',ranked=[dict(name='-',score=0,image=None)]*3,baseline=0,impacts=[('-',0)]*7,outside=['-'])
html=html.replace('<div id="answer"','<div hidden id="answer"').replace('<form method="post" action="/predict"','<form onsubmit="return false"').replace('answer.focus({preventScroll:true}); answer.scrollIntoView({block:"start"});','')
html=html.replace('<div class="match">','<div class="match"><img class="plant" width="110" height="110" alt="">').replace('  if(answer) answer.hidden=true;','  cancelRun(); if(answer) answer.hidden=true;')
html=html.replace('  if(byId(\'directory\').open)renderList();','  if(byId(\'directory\').open)renderList();\n  if(!answer.hidden)renderScores();')
html=html.replace('<script>\nconst form','<script src="model.js"></script><script src="predict.js"></script><script>\nconst form')
html=html.replace('</body>','<script src="run.js"></script></body>').replace('href="/"','href="./"').replace("location.replace('/')","location.replace('./')")
(dest/'index.html').write_text(html)
