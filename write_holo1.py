content = r'''package com.smilespreader05.jarvis

object Blueprints {
    fun lung(): String = """
{"title":"Human Lung","root":[
{"id":"trachea","name":"Trachea","x":0.42,"y":0.02,"w":0.16,"h":0.16,"desc":"Windpipe - air ko lungs tak le jaata hai. C-rings cartilage support.","children":[
{"id":"tra_lumen","name":"Lumen","x":0.30,"y":0.18,"w":0.40,"h":0.30,"desc":"Air passage"},
{"id":"tra_rings","name":"C-Rings","x":0.30,"y":0.55,"w":0.40,"h":0.25,"desc":"Cartilage rings"}
]},
{"id":"rlung","name":"Right Lung","x":0.10,"y":0.20,"w":0.34,"h":0.48,"desc":"O2 blood me, CO2 bahar. 3 lobes.","children":[
{"id":"rbronchus","name":"Bronchus","x":0.38,"y":0.03,"w":0.24,"h":0.18,"desc":"Main airway branch"},
{"id":"rbronchioles","name":"Bronchioles","x":0.18,"y":0.24,"w":0.64,"h":0.24,"desc":"Small branching tubes"},
{"id":"ralveoli","name":"Alveoli","x":0.18,"y":0.52,"w":0.64,"h":0.26,"desc":"Air sacs - gas exchange","children":[
{"id":"alv1","name":"Single Alveolus","x":0.30,"y":0.15,"w":0.40,"h":0.40,"desc":"Thin diffusion wall"},
{"id":"o2in","name":"O2 In","x":0.05,"y":0.20,"w":0.22,"h":0.25,"desc":"Oxygen into blood"},
{"id":"co2out","name":"CO2 Out","x":0.73,"y":0.20,"w":0.22,"h":0.25,"desc":"CO2 leaves blood"},
{"id":"cap","name":"Capillary","x":0.20,"y":0.62,"w":0.60,"h":0.18,"desc":"Blood vessel wrap"}
]},
{"id":"rpleura","name":"Pleura","x":0.05,"y":0.80,"w":0.90,"h":0.14,"desc":"Friction-free sac"}
]},
{"id":"llung","name":"Left Lung","x":0.56,"y":0.20,"w":0.34,"h":0.48,"desc":"2 lobes (heart space).","children":[
{"id":"lbronchus","name":"Bronchus","x":0.38,"y":0.03,"w":0.24,"h":0.18,"desc":"Airway"},
{"id":"lbronchioles","name":"Bronchioles","x":0.18,"y":0.24,"w":0.64,"h":0.24,"desc":"Branching tree"},
{"id":"lalveoli","name":"Alveoli","x":0.18,"y":0.52,"w":0.64,"h":0.26,"desc":"Gas exchange","children":[
{"id":"alv2","name":"Single Alveolus","x":0.30,"y":0.15,"w":0.40,"h":0.40,"desc":"Diffusion surface"},
{"id":"o2in2","name":"O2 In","x":0.05,"y":0.20,"w":0.22,"h":0.25,"desc":"Oxygen"},
{"id":"co2out2","name":"CO2 Out","x":0.73,"y":0.20,"w":0.22,"h":0.25,"desc":"CO2"},
{"id":"cap2","name":"Capillary","x":0.20,"y":0.62,"w":0.60,"h":0.18,"desc":"Blood vessel"}
]}
]},
{"id":"diaph","name":"Diaphragm","x":0.15,"y":0.74,"w":0.70,"h":0.14,"desc":"Muscle: down = inhale.","children":[
{"id":"diaph_m","name":"Muscle Fibers","x":0.20,"y":0.20,"w":0.60,"h":0.40,"desc":"Contract karta hai"},
{"id":"diaph_n","name":"Phrenic Nerve","x":0.10,"y":0.65,"w":0.80,"h":0.12,"desc":"Brain signal"}
]},
{"id":"ribs","name":"Rib Cage","x":0.04,"y":0.14,"w":0.92,"h":0.58,"desc":"Protection cage"}
]}
"""

    fun engine(): String = """
{"title":"4-Stroke Car Engine","root":[
{"id":"cyl","name":"Cylinder","x":0.20,"y":0.10,"w":0.60,"h":0.38,"desc":"Main chamber jisme piston moves.","children":[
{"id":"bore","name":"Bore","x":0.20,"y":0.10,"w":0.60,"h":0.60,"desc":"Inner wall - smooth"},
{"id":"wjacket","name":"Water Jacket","x":0.05,"y":0.15,"w":0.14,"h":0.60,"desc":"Coolant flow"},
{"id":"head","name":"Cylinder Head","x":0.20,"y":0.02,"w":0.60,"h":0.12,"desc":"Top - valves + spark"}
]},
{"id":"piston","name":"Piston","x":0.32,"y":0.22,"w":0.36,"h":0.18,"desc":"Up-down motion, compression banata.","children":[
{"id":"crown","name":"Piston Crown","x":0.20,"y":0.10,"w":0.60,"h":0.24,"desc":"Top surface - combustion face"},
{"id":"rings","name":"Piston Rings","x":0.20,"y":0.40,"w":0.60,"h":0.14,"desc":"3 metal rings seal"},
{"id":"wpin","name":"Wrist Pin","x":0.35,"y":0.58,"w":0.30,"h":0.10,"desc":"Rod se joint"},
{"id":"skirt","name":"Skirt","x":0.25,"y":0.72,"w":0.50,"h":0.22,"desc":"Side guide wall"}
]},
{"id":"spark","name":"Spark Plug","x":0.45,"y":0.03,"w":0.10,"h":0.10,"desc":"Electric spark = ignition.","children":[
{"id":"s_tip","name":"Electrode Tip","x":0.35,"y":0.55,"w":0.30,"h":0.20,"desc":"Spark yahan banta hai"},
{"id":"s_cer","name":"Ceramic Insulator","x":0.30,"y":0.15,"w":0.40,"h":0.25,"desc":"High-voltage insulation"}
]},
{"id":"intake","name":"Intake Valve","x":0.28,"y":0.12,"w":0.12,"h":0.08,"desc":"Khulta: air+fuel in.","children":[
{"id":"in_stem","name":"Valve Stem","x":0.40,"y":0.10,"w":0.20,"h":0.30,"desc":"Camshaft push"},
{"id":"in_head","name":"Valve Head","x":0.30,"y":0.55,"w":0.40,"h":0.22,"desc":"Seal karta hai"}
]},
{"id":"exhaust","name":"Exhaust Valve","x":0.60,"y":0.12,"w":0.12,"h":0.08,"desc":"Khulta: burnt gas out.","children":[
{"id":"ex_stem","name":"Valve Stem","x":0.40,"y":0.10,"w":0.20,"h":0.30,"desc":"Push rod"},
{"id":"ex_head","name":"Valve Head","x":0.30,"y":0.55,"w":0.40,"h":0.22,"desc":"Exhaust outlet"}
]},
{"id":"conrod","name":"Connecting Rod","x":0.44,"y":0.40,"w":0.12,"h":0.26,"desc":"Piston to crankshaft link.","children":[
{"id":"r_big","name":"Big End","x":0.30,"y":0.55,"w":0.40,"h":0.20,"desc":"Crank pin par fit"},
{"id":"r_small","name":"Small End","x":0.30,"y":0.10,"w":0.40,"h":0.20,"desc":"Wrist pin par fit"}
]},
{"id":"crank","name":"Crankshaft","x":0.28,"y":0.68,"w":0.44,"h":0.14,"desc":"Up-down ko rotation me badalta.","children":[
{"id":"c_journal","name":"Journal","x":0.30,"y":0.20,"w":0.40,"h":0.30,"desc":"Main bearing surface"},
{"id":"c_pin","name":"Crank Pin","x":0.45,"y":0.55,"w":0.12,"h":0.22,"desc":"Offset pin"},
{"id":"c_web","name":"Web","x":0.10,"y":0.40,"w":0.20,"h":0.40,"desc":"Balance weight"}
]},
{"id":"flywheel","name":"Flywheel","x":0.30,"y":0.84,"w":0.40,"h":0.12,"desc":"Smooth rotation energy store."}
]}
"""
}
'''
open("app/src/main/java/com/smilespreader05/jarvis/Blueprints.kt", "w", encoding="utf-8").write(content)
print("wrote Blueprints.kt part 1")
