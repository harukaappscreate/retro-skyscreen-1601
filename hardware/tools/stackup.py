# Writes the layers and colours into the three boards.  lamp, skin: polyimide, 12 um of copper, black coverlay.  stand: FR-4, black
import design as d
def stackup(n,copper,core,mat,cover,mask='Black'):
    p=f'../{d.NAME}{n}.kicad_pcb'; s=open(p).read(); er=3.4 if mat=='Polyimide' else 4.5
    k='    (stackup\n      (layer "F.SilkS" (type "Top Silk Screen") (color "White"))\n      (layer "F.Paste" (type "Top Solder Paste"))\n'+f'      (layer "F.Mask" (type "Top Solder Mask") (color "{mask}") (thickness {cover}))\n      (layer "F.Cu" (type "copper") (thickness {copper}))\n      (layer "dielectric 1" (type "core") (thickness {core}) (material "{mat}") (epsilon_r {er}) (loss_tangent 0.02))\n      (layer "B.Cu" (type "copper") (thickness {copper}))\n      (layer "B.Mask" (type "Bottom Solder Mask") (color "{mask}") (thickness {cover}))\n      (layer "B.Paste" (type "Bottom Solder Paste"))\n      (layer "B.SilkS" (type "Bottom Silk Screen") (color "White"))\n      (copper_finish "ENIG")\n      (dielectric_constraints no)\n    )\n'
    assert s.count('  (setup\n')==1
    if '(stackup' not in s: open(p,'w').write(s.replace('  (setup\n','  (setup\n'+k,1))
    print(d.NAME+n,'thickness %.3f'%(2*copper+core+2*cover))
stackup('',.012,.025,'Polyimide',.03); stackup('-skin',.012,.025,'Polyimide',.03); stackup('-stand',.035,1.51,'FR4',.01)
