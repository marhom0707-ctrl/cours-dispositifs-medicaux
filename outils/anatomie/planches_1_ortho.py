CARPE = "scaphoid_bone lunate_bone triquetrum_bone pisiform_bone trapezium_bone trapezoid_bone capitate_bone hamate_bone"
META = "/skeletal.*metacarpal_bone_l$/"
PHAL = "/skeletal.*phalanx.*of_hand_l$/"
TARSE = "talus calcaneus navicular_bone cuboid_bone medial_cuneiform_bone intermediate_cuneiform_bone lateral_cuneiform_bone"
METAT = "/skeletal.*metatarsal_bone_l$/"
PHALP = "/skeletal.*phalanx.*of_foot_l$/ sesamoid_bones_of_foot"
RACHISB = "sacrum coccyx vertebra_l5"

# --- genou
P("ligamentoplastie-genou_w3", "Le genou de face, patella retirée : LCA et LCP se croisent entre les deux condyles", [0.02,-0.22,1],
  [("femur tibia fibula", OS), ("medial_meniscus lateral_meniscus", MEN), ("anterior_cruciate_ligament", O1), ("posterior_cruciate_ligament", O2),
   ("fibular_collateral_ligament superficial_part_of_tibial_collateral_ligament", LIG)],
  [("femur","Fémur"),("tibia","Tibia"),("fibula","Fibula"),("medial_meniscus","Ménisque médial"),("lateral_meniscus","Ménisque latéral"),
   ("anterior_cruciate_ligament","LCA",L("ligament croisé antérieur",hot=1)),("posterior_cruciate_ligament","LCP",L("ligament croisé postérieur",side="r")),
   ("fibular_collateral_ligament","Ligament collatéral latéral"),("superficial_part_of_tibial_collateral_ligament","Ligament collatéral médial")],
  fit=["medial_meniscus","lateral_meniscus"], zoom=.62, note="Genou gauche. Le milieu du corps est à gauche de l’image.")
P("ligamentoplastie-genou_w4", "Les greffes viennent des tendons voisins : patte d’oie, tendon patellaire, tendon quadricipital", [-0.62,0.1,1],
  [("femur tibia fibula patella", OS), ("meniscopatellar_ligament", TEN), ("rectus_femoris_muscle vastus_medialis_muscle vastus_lateralis_muscle", MUS), ("gracilis_muscle", O3), ("semitendinosus_muscle", O1), ("sartorius_muscle", O2),
   ("medial_meniscus lateral_meniscus", MEN), ("/patellar_ligament_l$/", TEN), ("superficial_part_of_tibial_collateral_ligament", LIG)],
  [("semitendinosus_muscle","Semi-tendineux",L("ST : prélevé pour DT4 ou DIDT",hot=1)),("gracilis_muscle","Gracile",L("ou droit interne : DIDT",hot=1)),("sartorius_muscle","Sartorius"),("patella","Patella"),
   ("tibia","Tibia"),("rectus_femoris_muscle","Droit fémoral",L("tendon quadricipital")),("vastus_medialis_muscle","Vaste médial"),("vastus_lateralis_muscle","Vaste latéral")],
  box=[[20,340,-40],[150,560,80]], h=470, note="Genou gauche, vu de face et du côté médial.")
P("menisque_w2", "Les ménisques vus d’en haut, fémur retiré : le médial en C ouvert, le latéral presque fermé", [0,1,0.02],
  [("tibia fibula", OS), ("medial_meniscus lateral_meniscus", MEN), ("anterior_cruciate_ligament", O1), ("posterior_cruciate_ligament", O2), ("transverse_ligament_of_knee", LIG),
   ("/meniscotibial_ligament.*_l$/", O4), ("deep_part_of_tibial_collateral_ligament superficial_part_of_tibial_collateral_ligament fibular_collateral_ligament", LIG)],
  [("medial_meniscus","Ménisque médial",L("en C, peu mobile",hot=1)),("lateral_meniscus","Ménisque latéral",L("presque circulaire, plus mobile",hot=1)),
   ("anterior_cruciate_ligament","LCA (coupé)"),("posterior_cruciate_ligament","LCP (coupé)"),("transverse_ligament_of_knee","Ligament transverse du genou",L("relie les cornes antérieures")),
   ("posterior_meniscotibial_ligament_medial_meniscus","Racine postérieure du ménisque médial"),("posterior_meniscotibial_ligament_lateral_meniscus","Racine postérieure du ménisque latéral"),
   ("fibular_collateral_ligament","Ligament collatéral latéral"),("superficial_part_of_tibial_collateral_ligament","Ligament collatéral médial")],
  fit=["medial_meniscus","lateral_meniscus"], zoom=.82, up=[0,0,-1], clip=[([0,-1,0],[0,442,0])], h=360, note="Genou gauche, avant en bas de l’image.")
P("protheses-genou_w3", "Trois compartiments à remplacer ou à garder : médial, latéral et fémoro-patellaire", [-1,0.05,0.12],
  [("femur tibia fibula", OS), ("patella", OS2), ("medial_meniscus lateral_meniscus", MEN), ("anterior_cruciate_ligament", O1), ("posterior_cruciate_ligament", O2),
   ("superficial_part_of_tibial_collateral_ligament", LIG), ("/patellar_ligament_l$/", TEN), ("infrapatellar_fat_pad", O4), ("suprapatellar_bursa", CART)],
  [("femur","Fémur",L("condyle médial")),("patella","Patella",L("compartiment fémoro-patellaire")),("tibia","Tibia",L("plateau médial")),("medial_meniscus","Ménisque médial",L("retiré avec la prothèse",hot=1)),
   ("superficial_part_of_tibial_collateral_ligament","Ligament collatéral médial",L("doit rester stable pour une prothèse à glissement")),("infrapatellar_fat_pad","Corps adipeux infrapatellaire"),("suprapatellar_bursa","Bourse suprapatellaire")],
  fit=["medial_meniscus","patella"], zoom=.6, note="Genou gauche, vu par sa face médiale. L’avant est à droite.")
# --- hanche, bassin, os longs
P("reprise-hanche_w3", "L’acétabulum réunit trois os : le toit porte la charge, les deux colonnes portent le cotyle", [1,-0.12,0.42],
  [("hip_bone", OS), ("sacrum coccyx", OS2), ("acetabular_labrum", O1), ("transverse_acetabular_ligament", LIG), ("ligament_of_head_of_femur", O2), ("obturator_membrane", CART), ("sacrospinous_ligament sacrotuberous_ligament", LIG)],
  [("hip_bone","Aile iliaque",L("os spongieux, siège de greffes",at=[250,90])),("hip_bone","Toit de l’acétabulum",L("zone portante",at=[235,222],hot=1)),("acetabular_labrum","Labrum acétabulaire"),
   ("hip_bone","Colonne antérieure",L("vers le pubis",at=[150,235],side="l")),("hip_bone","Colonne postérieure",L("vers l’ischion",at=[262,262],side="r")),("obturator_membrane","Membrane obturatrice",L("ferme le foramen obturé")),
   ("sacrum","Sacrum"),("sacrotuberous_ligament","Ligament sacro-tubéral"),("transverse_acetabular_ligament","Ligament transverse de l’acétabulum",L("repère de l’implantation"))],
  fit=["hip_bone"], note="Os coxal gauche, fémur retiré.")
P("ortho-mise-en-oeuvre_w5", "La hanche : la tête du fémur roule dans l’acétabulum, sous des fessiers puissants", [0.15,0,1],
  [("hip_bone femur", OS), ("sacrum vertebra_l5", OS2), ("acetabular_labrum", O1), ("gluteus_medius_muscle", MUS, dict(opacity=.35)), ("gluteus_minimus_muscle", MUS2), ("psoas_major iliacus_muscle", MUS, dict(opacity=.3)), 
   ("femoral_artery external_iliac_artery deep_femoral_artery", ART), ("femoral_vein external_iliac_vein", VEI), ("femoral_nerve", NERF)],
  [("hip_bone","Os coxal"),("femur","Tête du fémur",L("remplacée par la tête prothétique",at=[215,215],hot=1)),("femur","Grand trochanter",L("insertion des fessiers",at=[330,215])),("femur","Diaphyse",L("reçoit la tige",at=[290,400])),
   ("gluteus_minimus_muscle","Petit fessier"),("femoral_nerve","Nerf fémoral"),("femoral_artery","Artère fémorale"),("femoral_vein","Veine fémorale"),("acetabular_labrum","Labrum")],
  box=[[0,760,-30],[190,1010,90]], h=460, note="Hanche gauche de face. Moyen fessier et ilio-psoas en transparence.")
P("ortho-mise-en-oeuvre_w6", "Vue de dos : le nerf sciatique passe juste derrière la hanche, à protéger en voie postérieure", [0.1,0,-1],
  [("hip_bone femur", OS), ("sacrum coccyx", OS2), ("piriformis_muscle", O3), ("superior_gemellus_muscle inferior_gemellus_muscle obturator_internus", MUS), ("quadratus_femoris_muscle", MUS2), ("sciatic_nerve", NERF), ("gluteus_minimus_muscle", MUS), ("superior_gluteal_artery inferior_gluteal_artery", ART), ("sacrotuberous_ligament", LIG)],
  [("sciatic_nerve","Nerf sciatique",L("le gros risque de la voie postérieure",hot=1)),("piriformis_muscle","Piriforme",L("détaché en voie postérieure")),("obturator_internus","Obturateur interne"),("superior_gemellus_muscle","Jumeau supérieur"),("inferior_gemellus_muscle","Jumeau inférieur"),
   ("quadratus_femoris_muscle","Carré fémoral"),("gluteus_minimus_muscle","Petit fessier"),("femur","Grand trochanter",dict(at=[90,215])),("sacrum","Sacrum")],
  box=[[0,760,-40],[180,1010,70]], h=460, note="Hanche gauche vue de dos, grand et moyen fessiers retirés.")
P("osteo-plaques-inf_w2", "Le bassin : un anneau de trois os, tenu en arrière par les sacro-iliaques et en avant par la symphyse", [0,0.12,1],
  [("/skeletal.hip_bone_[lr]$/", OS), ("sacrum coccyx", OS2), ("vertebra_l5", OS), ("/skeletal.femur_[lr]$/", OS), ("interpubic_disc", O1), ("/joints.anterior_sacro_iliac_ligament_[lr]$/", LIG), ("/joints.iliolumbar_ligament_[lr]$/", LIG),("/joints.(sacrospinous|sacrotuberous)_ligament_[lr]$/", LIG)],
  [("sacrum","Sacrum"),("hip_bone_r","Aile iliaque",dict(at=[70,90])),("hip_bone","Ligne arquée",L("trajet des plaques du détroit supérieur",at=[290,185],side="r")),("interpubic_disc","Symphyse pubienne",L("disque fibro-cartilagineux",hot=1,side="l")),
   ("anterior_sacro_iliac_ligament","Articulation sacro-iliaque",L("ligaments antérieurs")),("femur","Tête et col du fémur",dict(at=[365,250])),("hip_bone","Branche ischio-pubienne",dict(at=[285,330],side="r")),("iliolumbar_ligament","Ligament ilio-lombaire"),("vertebra_l5","Vertèbre L5",dict(side="l"))],
  box=[[-150,780,-40],[150,1040,100]], h=380, note="Bassin de face.")
P("osteo-enclouage_w2", "Les os cloués : une diaphyse creuse, deux extrémités spongieuses", [0,0,1],
  [("femur tibia humerus", OS), ("fibula radius ulna scapula clavicle hip_bone patella talus calcaneus", OS2)],
  [("humerus","Humérus",L("clou par le haut (antérograde) ou par le bas",hot=1,side="r")),("femur","Fémur",L("clou centromédullaire ou cervico-céphalique",hot=1,at=[190,300],side="r")),("tibia","Tibia",L("clou par le haut, sous la patella",hot=1,side="l")),("fibula","Fibula",dict(side="r")),
   ("patella","Patella",dict(side="l")),("calcaneus","Calcanéum",L("clou transplantaire : talus et tibia",side="r")),("talus","Talus",dict(side="l")),("hip_bone","Os coxal"),("scapula","Scapula",dict(side="l")),("clavicle","Clavicule",dict(side="r")),("radius","Radius",dict(side="r")),("ulna","Ulna",dict(side="r"))],
  box=[[0,0,-30],[300,1430,80]], w=330, h=640, note="Squelette gauche, vu de face.")
P("osteo-vis-canulees_w2", "Le col du fémur : des vis canulées parallèles, et une artère dont dépend la tête", [0.9,0.1,0.55],
  [("hip_bone", OS2, dict(opacity=.25)), ("femur", OS), ("medial_circumflex_femoral_artery lateral_circumflex_femoral_artery deep_femoral_artery femoral_artery", ART)],
  [("femur","Tête du fémur",dict(at=[150,90])),("femur","Col du fémur",L("deux ou trois vis canulées parallèles",at=[215,130],hot=1)),("femur","Grand trochanter",dict(at=[300,130])),("femur","Diaphyse",dict(at=[280,340])),
   ("medial_circumflex_femoral_artery","Artère circonflexe médiale",L("nourrit la tête : risque de nécrose")),("lateral_circumflex_femoral_artery","Artère circonflexe latérale"),("deep_femoral_artery","Artère fémorale profonde")],
  box=[[50,760,-20],[150,900,70]], h=400)
P("osteo-fixateurs_w2", "La jambe : la face médiale du tibia est sans muscle, c’est là que passent les fiches", [0,-1,0],
  [("tibia fibula", OS), ("tibialis_anterior_muscle extensor_digitorum_longus extensor_hallucis_longus", MUS), ("fibularis_longus_muscle fibularis_brevis_muscle", O4), ("soleus_muscle tibialis_posterior_muscle flexor_digitorum_longus flexor_hallucis_longus lateral_head_of_gastrocnemius medial_head_of_gastrocnemius", MUS2),
   ("anterior_tibial_artery posterior_tibial_artery fibular_artery", ART), ("deep_fibular_nerve tibial_nerve superficial_fibular_nerve", NERF), ("great_saphenous_vein posterior_tibial_veins", VEI), ("interosseous_membrane_of_leg", LIG)],
  [("tibia","Tibia",L("face médiale sous la peau : zone sûre",hot=1)),("fibula","Fibula"),("tibialis_anterior_muscle","Loge antérieure",L("extenseurs")),("fibularis_longus_muscle","Loge latérale",L("fibulaires")),("soleus_muscle","Loge postérieure",L("soléaire et fléchisseurs")),
   ("anterior_tibial_artery","Artère tibiale antérieure"),("posterior_tibial_artery","Artère tibiale postérieure"),("tibial_nerve","Nerf tibial"),("great_saphenous_vein","Grande veine saphène"),("interosseous_membrane_of_leg","Membrane interosseuse")],
  clip=[([0,1,0],[0,250,0]),([0,-1,0],[0,251,0])], up=[0,0,1], box=[[46,250,-62],[134,251,48]], h=470, note="Coupe horizontale au milieu de la jambe gauche, vue d’en bas. L’avant est en haut.")
# --- pied
P("pied-cheville_w3", "Le pied vu de dessus : l’avant-pied et ses cinq rayons, là où se font les ostéotomies", [0,1,0.15],
  [(TARSE, OS), ("tibia fibula", OS2), (METAT, OS), (PHALP, OS2)],
  [("first_metatarsal_bone","Premier métatarsien",L("ostéotomie de l’hallux valgus",hot=1)),("proximal_phalanx_of_first_finger_of_foot","Phalange proximale de l’hallux",L("ostéotomie d’Akin")),("fifth_metatarsal_bone","Cinquième métatarsien"),("medial_cuneiform_bone","Cunéiforme médial"),
   ("navicular_bone","Naviculaire"),("cuboid_bone","Cuboïde"),("talus","Talus"),("calcaneus","Calcanéum"),("lateral_cuneiform_bone","Cunéiforme latéral"),("intermediate_cuneiform_bone","Cunéiforme intermédiaire"),("second_metatarsal_bone","Deuxième métatarsien")],
  up=[0,0,1], clip=[([0,-1,0],[0,95,0])], w=300, h=500, fit=["calcaneus","talus","/metatarsal_bone_l$/","/phalanx.*of_foot_l$/"], note="Pied gauche.")
P("pied-cheville_w4", "Le pied de profil : sinus du tarse, tendon d’Achille et aponévrose plantaire", [1,0.1,0.1],
  [(TARSE, OS), ("tibia fibula", OS2), (METAT, OS), (PHALP, OS2), ("calcaneal_tendon", TEN), ("plantar_aponeurosis", TEN), ("talocalcaneal_interosseous_ligament", O1), ("calcaneofibular_ligament anterior_talofibular_ligament", LIG), ("fibularis_longus_muscle fibularis_brevis_muscle", O4)],
  [("calcaneal_tendon","Tendon d’Achille",L("tendon calcanéen",hot=1)),("calcaneus","Calcanéum"),("talus","Talus"),("talocalcaneal_interosseous_ligament","Sinus du tarse",L("entre talus et calcanéum : loge de l’implant sous-talien",hot=1)),("fibula","Fibula",L("malléole latérale")),
   ("plantar_aponeurosis","Aponévrose plantaire"),("cuboid_bone","Cuboïde"),("fifth_metatarsal_bone","Cinquième métatarsien"),("anterior_talofibular_ligament","Ligament talo-fibulaire antérieur"),("calcaneofibular_ligament","Ligament calcanéo-fibulaire"),("fibularis_longus_muscle","Tendons fibulaires",dict(side="l")),("tibia","Tibia")],
  box=[[50,0,-60],[110,180,190]], w=440, h=340, note="Pied gauche vu par sa face latérale. L’avant est à gauche.")
