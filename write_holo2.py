tail = r'''
object BlueprintsExtra {
    fun heart(): String = """
{"title":"Human Heart","root":[
{"id":"ra","name":"Right Atrium","x":0.10,"y":0.30,"w":0.30,"h":0.25,"desc":"Deoxygenated blood receive karta.","children":[
{"id":"ra_w","name":"Wall","x":0.10,"y":0.10,"w":0.80,"h":0.15,"desc":"Muscular wall"},
{"id":"ra_v","name":"Tricuspid Valve","x":0.30,"y":0.55,"w":0.40,"h":0.20,"desc":"RV me blood jaata hai"}
]},
{"id":"rv","name":"Right Ventricle","x":0.10,"y":0.58,"w":0.30,"h":0.30,"desc":"Blood lungs ko pump.","children":[
{"id":"rv_w","name":"Myocardium","x":0.10,"y":0.05,"w":0.80,"h":0.18,"desc":"Muscle layer"},
{"id":"rv_pv","name":"Pulmonary Valve","x":0.30,"y":0.55,"w":0.40,"h":0.20,"desc":"Lungs valve"}
]},
{"id":"la","name":"Left Atrium","x":0.60,"y":0.30,"w":0.30,"h":0.25,"desc":"Oxygenated blood lungs se.","children":[
{"id":"la_w","name":"Wall","x":0.10,"y":0.10,"w":0.80,"h":0.15,"desc":"Muscular wall"},
{"id":"la_v","name":"Mitral Valve","x":0.30,"y":0.55,"w":0.40,"h":0.20,"desc":"LV me blood"}
]},
{"id":"lv","name":"Left Ventricle","x":0.60,"y":0.58,"w":0.30,"h":0.30,"desc":"Sabse thick - body me pump.","children":[
{"id":"lv_w","name":"Myocardium","x":0.10,"y":0.05,"w":0.80,"h":0.20,"desc":"Thick muscle"},
{"id":"lv_av","name":"Aortic Valve","x":0.30,"y":0.55,"w":0.40,"h":0.20,"desc":"Aorta me blood"},
{"id":"lv_pm","name":"Papillary Muscles","x":0.30,"y":0.80,"w":0.40,"h":0.15,"desc":"Valve anchor"}
]},
{"id":"aorta","name":"Aorta","x":0.35,"y":0.04,"w":0.30,"h":0.20,"desc":"Main artery.","children":[
{"id":"a_arch","name":"Arch","x":0.10,"y":0.10,"w":0.80,"h":0.30,"desc":"Arch shape"},
{"id":"a_desc","name":"Descending","x":0.30,"y":0.55,"w":0.40,"h":0.35,"desc":"Downward"}
]},
{"id":"pa","name":"Pulmonary Artery","x":0.15,"y":0.10,"w":0.30,"h":0.18,"desc":"RV se lungs ko.","children":[
{"id":"pa_t","name":"Trunk","x":0.30,"y":0.10,"w":0.40,"h":0.30,"desc":"Main trunk"},
{"id":"pa_b","name":"L/R Branches","x":0.10,"y":0.50,"w":0.80,"h":0.30,"desc":"Dono lungs"}
]},
{"id":"vc","name":"Vena Cava","x":0.60,"y":0.10,"w":0.30,"h":0.18,"desc":"Body se RA me blood.","children":[
{"id":"svc","name":"Superior VC","x":0.30,"y":0.10,"w":0.40,"h":0.30,"desc":"Upar se"},
{"id":"ivc","name":"Inferior VC","x":0.30,"y":0.55,"w":0.40,"h":0.35,"desc":"Neeche se"}
]}
]}
"""

    fun gear(): String = """
{"title":"Gear & Pulley Mechanism","root":[
{"id":"driver","name":"Driver Gear (Large)","x":0.10,"y":0.20,"w":0.45,"h":0.30,"desc":"Input gear.","children":[
{"id":"d_teeth","name":"Teeth (12)","x":0.20,"y":0.10,"w":0.60,"h":0.20,"desc":"Spur teeth"},
{"id":"d_shaft","name":"Shaft","x":0.40,"y":0.50,"w":0.20,"h":0.35,"desc":"Axis"},
{"id":"d_hub","name":"Hub","x":0.35,"y":0.85,"w":0.30,"h":0.10,"desc":"Center hub"}
]},
{"id":"driven","name":"Driven Gear (Small)","x":0.45,"y":0.55,"w":0.35,"h":0.25,"desc":"Output gear, opposite direction.","children":[
{"id":"dr_teeth","name":"Teeth (8)","x":0.20,"y":0.10,"w":0.60,"h":0.20,"desc":"Spur teeth"},
{"id":"dr_shaft","name":"Shaft","x":0.40,"y":0.50,"w":0.20,"h":0.35,"desc":"Axis"},
{"id":"dr_ratio","name":"Ratio 1.5:1","x":0.30,"y":0.85,"w":0.40,"h":0.10,"desc":"Speed 1.5x"}
]},
{"id":"bearing","name":"Bearing","x":0.75,"y":0.20,"w":0.20,"h":0.20,"desc":"Smooth rotation.","children":[
{"id":"b_ball","name":"Ball","x":0.10,"y":0.10,"w":0.30,"h":0.30,"desc":"Ball bearing"},
{"id":"b_race","name":"Race","x":0.55,"y":0.10,"w":0.35,"h":0.35,"desc":"Inner/outer race"}
]},
{"id":"belt","name":"Belt","x":0.15,"y":0.50,"w":0.50,"h":0.10,"desc":"Pulley drive transfer.","children":[
{"id":"belt_i","name":"Inner Surface","x":0.10,"y":0.20,"w":0.80,"h":0.25,"desc":"Grip"},
{"id":"belt_o","name":"Outer Surface","x":0.10,"y":0.55,"w":0.80,"h":0.25,"desc":"Back side"}
]}
]}
"""
}
'''
with open("app/src/main/java/com/smilespreader05/jarvis/Blueprints.kt", "a", encoding="utf-8") as f:
    f.write(tail)
print("appended BlueprintsExtra")
