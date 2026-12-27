import sys;from build import *
for k in(sys.argv[1:] or CF):
    B=person(k,k+'.js');painted(k,B)
eyes.tex('eye.jpg');eyes.tex('eye_g.jpg',tint=(.55,.85,.42));eyes.tex('eye_b.jpg',tint=(.45,.80,1.2));eyes.lash('lash.jpg');hair.tex('hair.png')
