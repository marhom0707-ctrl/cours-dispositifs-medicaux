EPAULE = [("scapula humerus clavicle", OS)]
P("ancres_w4", "La coiffe de face : le subscapulaire devant, le supra-épineux au-dessus", [0.15,0.12,1],
  EPAULE + [("subscapularis_muscle", O1), ("supraspinatus_muscle", O3), ("long_head_of_biceps_brachii", O2), ("coracohumeral_ligament", LIG), ("coraco_acromial_ligament", LIG)],
  [("supraspinatus_muscle","Supra-épineux",L("le tendon le plus souvent rompu",hot=1)),("subscapularis_muscle","Subscapulaire",L("sur le trochin (petit tubercule)")),("long_head_of_biceps_brachii","Long biceps",L("dans sa gouttière")),("scapula","Acromion",dict(at=[262,95],side="r")),
   ("humerus","Humérus",dict(at=[300,360])),("clavicle","Clavicule"),("coraco_acromial_ligament","Ligament coraco-acromial")],
  box=[[60,1290,-50],[190,1430,60]], h=400, note="Épaule gauche de face, deltoïde retiré.")
P("ancres_w5", "La coiffe de dos : infra-épineux et petit rond s’insèrent sur le trochiter", [0.1,0.25,-1],
  EPAULE + [("supraspinatus_muscle", O3), ("infraspinatus_muscle", O4), ("teres_minor_muscle", O5), ("teres_major_muscle", MUS)],
  [("supraspinatus_muscle","Supra-épineux",dict(hot=1)),("infraspinatus_muscle","Infra-épineux"),("teres_minor_muscle","Petit rond"),("teres_major_muscle","Grand rond",L("hors coiffe")),("humerus","Humérus",dict(at=[45,300])),
   ("scapula","Épine de la scapula",dict(at=[250,110]))],
  box=[[55,1250,-60],[190,1425,50]], h=430, note="Épaule gauche vue de dos, deltoïde retiré.")
P("epaule-instabilite-ac_w3", "La glène de face, humérus retiré : le labrum et les ligaments à retendre", [1,0,0.42],
  [("scapula clavicle", OS), ("glenoid_labrum", O1), ("superior_glenohumeral_ligament middle_glenohumeral_ligament", LIG), ("inferior_glenohumeral_ligament", O3), ("long_head_of_biceps_brachii", O2), ("coraco_acromial_ligament", LIG)],
  [("glenoid_labrum","Labrum glénoïdien",L("arraché en avant et en bas : lésion de Bankart",hot=1)),("inferior_glenohumeral_ligament","Ligament gléno-huméral inférieur",L("principal frein à la luxation antérieure")),("middle_glenohumeral_ligament","Ligament gléno-huméral moyen"),("superior_glenohumeral_ligament","Ligament gléno-huméral supérieur"),
   ("long_head_of_biceps_brachii","Long biceps",L("s’ancre en haut du labrum : lésion SLAP")),("scapula","Glène",dict(at=[195,180],side="r")),("coraco_acromial_ligament","Ligament coraco-acromial"),("scapula","Acromion",dict(at=[260,75],side="r"))],
  box=[[120,1325,-30],[160,1415,50]], h=430, clip=[([0,1,0],[0,1300,0])], note="Épaule gauche vue de côté. L’avant est à gauche.")
P("epaule-instabilite-ac_w4", "Trois ligaments tiennent la clavicule : l’acromio-claviculaire et les deux coraco-claviculaires", [0.12,0.1,1],
  EPAULE + [("acromioclavicular_ligament", O4), ("conoid_ligament", O1), ("trapezoid_ligament", O2), ("coraco_acromial_ligament", LIG), ("articular_disc_of_acromioclavicular_joint", CART), ("superior_transverse_scapular_ligament", LIG)],
  [("clavicle","Clavicule"),("acromioclavicular_ligament","Ligament acromio-claviculaire"),("conoid_ligament","Ligament conoïde",L("coraco-claviculaire médial",hot=1)),("trapezoid_ligament","Ligament trapézoïde",L("coraco-claviculaire latéral",hot=1)),("scapula","Coracoïde",L("appui du bouton inférieur",at=[190,190])),
   ("coraco_acromial_ligament","Ligament coraco-acromial"),("humerus","Tête de l’humérus")],
  box=[[90,1340,-30],[180,1425,55]], h=380, note="Épaule gauche de face.")
P("protheses-epaule-coude_w3", "L’épaule osseuse : une grosse tête sur une petite glène, d’où l’instabilité", [0.2,0,1],
  EPAULE + [("glenoid_labrum", O1), ("axillary_nerve", NERF), ("axillary_artery brachial_artery anterior_circumflex_humeral_artery posterior_circumflex_humeral_artery", ART)],
  [("humerus","Tête de l’humérus",L("remplacée par la calotte ou la cupule",at=[300,112],hot=1)),("glenoid_labrum","Glène et son labrum",L("reçoit l’implant glénoïdien ou la glénosphère")),("humerus","Diaphyse",L("reçoit la tige",at=[330,380])),("clavicle","Clavicule"),
   ("axillary_nerve","Nerf axillaire",L("commande le deltoïde, indispensable à la prothèse inversée")),("axillary_artery","Artère axillaire"),("posterior_circumflex_humeral_artery","Artère circonflexe postérieure"),("scapula","Scapula",dict(at=[110,280]))],
  box=[[60,1240,-50],[200,1430,60]], h=460, note="Épaule gauche de face.")
P("protheses-epaule-coude_w4", "Le coude réunit trois os et trois articulations, avec le nerf ulnaire tout contre", [0,0,1],
  [("humerus radius ulna", OS), ("annular_ligament_of_radius", O4), ("ulnar_collateral_ligament", O1), ("radial_collateral_ligament", O3), ("ulnar_nerve median_nerve radial_nerve deep_branch_of_radial_nerve", NERF), ("brachial_artery", ART)],
  [("humerus","Humérus",dict(at=[215,90],side="r")),("radius","Tête du radius",L("remplacée par une cupule",at=[264,262])),("ulna","Ulna"),("ulnar_collateral_ligament","Ligament collatéral ulnaire",dict(hot=1)),("radial_collateral_ligament","Ligament collatéral radial"),("annular_ligament_of_radius","Ligament annulaire"),
   ("ulnar_nerve","Nerf ulnaire",L("à repérer avant toute prothèse")),("median_nerve","Nerf médian"),("radial_nerve","Nerf radial"),("brachial_artery","Artère brachiale")],
  box=[[185,1045,-10],[275,1155,60]], h=460, note="Coude gauche de face.")
P("osteo-plaques-sup_w2", "Les os du membre supérieur et les nerfs à éviter en posant une plaque", [0,0,1],
  [("scapula clavicle humerus radius ulna", OS), (CARPE, OS2), (META, OS2), (PHAL, OS2), ("axillary_nerve radial_nerve ulnar_nerve median_nerve posterior_interosseous_nerve_of_forearm deep_branch_of_radial_nerve", NERF)],
  [("clavicle","Clavicule"),("humerus","Humérus proximal",L("plaque sous le trochiter",at=[185,75],side="r",hot=1)),("axillary_nerve","Nerf axillaire"),("radial_nerve","Nerf radial",L("contourne la diaphyse : plaques de l’humérus")),("median_nerve","Nerf médian"),("ulnar_nerve","Nerf ulnaire",L("derrière l’épicondyle médial")),
   ("humerus","Palette humérale",L("deux plaques en cas de fracture complexe",at=[227,314],side="l")),("radius","Radius distal",L("plaque palmaire verrouillée",at=[285,535],side="r",hot=1)),("ulna","Ulna",dict(at=[235,340],side="l"))],
  box=[[60,840,-40],[300,1430,80]], w=380, h=580, note="Membre supérieur gauche de face.")
P("osteo-broches-cerclage_w2", "L’olécrâne de dos : le triceps tire sur le fragment, le hauban retourne cette force", [0,0,-1],
  [("humerus radius ulna", OS), ("medial_head_of_triceps_brachii lateral_head_of_triceps_brachii long_head_of_triceps_brachii", MUS), ("anconeus_muscle", MUS2), ("ulnar_nerve", NERF)],
  [("long_head_of_triceps_brachii","Triceps",L("chef long")),("lateral_head_of_triceps_brachii","Triceps",L("chef latéral")),("ulna","Olécrâne",L("broches et cerclage en hauban",hot=1,at=[215,250])),("ulnar_nerve","Nerf ulnaire"),("anconeus_muscle","Anconé"),("radius","Radius"),("humerus","Épicondyle médial",dict(at=[290,215],side="r"))],
  box=[[180,1010,-40],[275,1180,60]], h=440, note="Coude gauche de dos.")
P("main_w4", "Vingt-sept os : huit au carpe, cinq métacarpiens, quatorze phalanges", [0,0,1],
  [("radius ulna", OS2), ("scaphoid_bone", O1), ("lunate_bone", O3), ("triquetrum_bone", O4), ("pisiform_bone", O5), ("trapezium_bone", O2), ("trapezoid_bone", "#7f9fc4"), ("capitate_bone", "#c98f6b"), ("hamate_bone", "#8fb36b"), (META, OS), (PHAL, OS)],
  [("scaphoid_bone","Scaphoïde",dict(hot=1)),("lunate_bone","Lunatum",L("semi-lunaire")),("triquetrum_bone","Triquetrum",L("pyramidal")),("pisiform_bone","Pisiforme"),("trapezium_bone","Trapèze",L("prothèse trapézo-métacarpienne",hot=1)),("trapezoid_bone","Trapézoïde",dict(side="r")),("capitate_bone","Capitatum",L("grand os",side="r")),("hamate_bone","Hamatum",L("os crochu")),
   ("first_metacarpal_bone","Premier métacarpien"),("third_metacarpal_bone","Troisième métacarpien",dict(side="r")),("proximal_phalanx_of_third_finger_of_hand","Phalange proximale (P1)",dict(side="r")),("middle_phalanx_of_third_finger_of_hand","Phalange moyenne (P2)"),("distal_phalanx_of_third_finger_of_hand","Phalange distale (P3)"),("radius","Radius",dict(side="r")),("ulna","Ulna")],
  fit=["scaphoid_bone","/phalanx.*of_hand_l$/","/metacarpal_bone_l$/"], zoom=.88, h=520, note="Main gauche, paume vers nous.")
P("main_w5", "La paume : neuf tendons fléchisseurs et le nerf médian sortent du canal carpien", [0,0,1],
  [("radius ulna", OS2), (CARPE, OS), (META, OS), (PHAL, OS), ("flexor_digitorum_profundus humero_ulnar_head_of_flexor_digitorum_superficialis radial_head_of_flexor_digitorum_superficialis flexor_pollicis_longus", TEN),
   ("median_nerve ulnar_nerve superficial_branch_of_ulnar_nerve /palmar_digital_branches_of_(median|ulnar)_nerve_l$/".split(), NERF), ("ulnar_artery radial_artery superficial_palmar_arch /palmar_digital_arteries_l$/".split(), ART)],
  [("median_nerve","Nerf médian",L("comprimé dans le canal carpien",hot=1)),("radial_artery","Artère radiale"),("ulnar_artery","Artère ulnaire"),("superficial_palmar_arch","Arcade palmaire superficielle"),("flexor_pollicis_longus","Long fléchisseur du pouce"),("humero_ulnar_head_of_flexor_digitorum_superficialis","Fléchisseurs superficiels"),("flexor_digitorum_profundus","Fléchisseurs profonds")],
  fit=["/phalanx.*of_hand_l$/","/metacarpal_bone_l$/","lunate_bone"], zoom=.86, h=540, note="Main gauche, paume vers nous.")
