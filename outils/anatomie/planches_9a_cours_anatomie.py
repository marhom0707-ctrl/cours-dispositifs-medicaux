# Planches propres aux cours d'anatomie (anat-*)
def B(*n): return "/\\.(" + "|".join(n) + ")(_[lr])?$/"      # les deux côtés (ou structure impaire)
def G(*n): return "/\\.(" + "|".join(n) + ")(_l)?$/"          # côté gauche seulement (ou impaire)
COTES = "/skeletal.(first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|eleventh|twelfth)_rib_[lr]$/"
CARTC = "/skeletal.costal_cartilage_of_.*_rib_[lr]$/"
COTESG = "/skeletal.(first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|eleventh|twelfth)_rib_l$/"
CERV, THOR, LOMB = "/skeletal.(atlas_c1|axis_c2|vertebra_c[3-7])$/", "/skeletal.vertebra_t[0-9]+$/", "/skeletal.vertebra_l[1-5]$/"
DISQ = "/joints.intervertebral_disc_/"
STERN = "manubrium_of_sternum body_of_sternum xiphoid_process"
CERVEAU = "Modèle 3D : Z-Anatomy et Brain for Blender (A. M. Winkler, CC BY-SA 3.0), adaptés. CC BY-SA 4.0."
REINC = "Modèle 3D : Z-Anatomy, d’après BodyParts3D ; reins et uretères : Human Reference Atlas (CC BY 4.0), adaptés. CC BY-SA 4.0."
GAUCHE = "Vu de face. La droite du patient est à gauche."

# --- rachis
P("anat-rachis_w1", "Trois courbures mobiles et un socle : le rachis est un ressort, pas une colonne droite", LAT,
  [(CERV, O3), (THOR, O4), (LOMB, O1), ("sacrum", O2), ("coccyx", O5), (DISQ, CART)],
  [("vertebra_c5","Rachis cervical",L("7 vertèbres, lordose")),("vertebra_t7","Rachis thoracique",L("12 vertèbres, cyphose")),("vertebra_l3","Rachis lombaire",L("5 vertèbres, lordose",hot=1)),("sacrum","Sacrum",L("5 vertèbres soudées")),("coccyx","Coccyx"),
   ("atlas_c1","Atlas (C1)",dict(side="r")),("axis_c2","Axis (C2)",dict(side="r")),("vertebra_c7","C7",L("épineuse saillante sous la peau",side="r")),("vertebra_l4","L4",L("au niveau des crêtes iliaques : repère de la ponction lombaire",side="r",hot=1)),("/joints.intervertebral_disc_l2_l3/","Disque intervertébral")],
  w=250, h=640, note="Vu du côté gauche. L’avant est à gauche.")
P("anat-rachis_w2", "Une vertèbre type : le corps porte, l’arc protège la moelle", [0,1,-0.35],
  [("vertebra_l3", OS)],
  [("vertebra_l3","Corps vertébral",L("porte la charge",at=[215,80],side="l")),("vertebra_l3","Processus transverse",L("ou costiforme",at=[60,215],side="l")),("vertebra_l3","Processus épineux",dict(at=[215,340],side="r")),("vertebra_l3","Pédicule",L("trajet de la vis pédiculaire",at=[285,190],side="r",hot=1)),("vertebra_l3","Processus articulaire",dict(at=[290,245],side="r")),("vertebra_l3","Lame",L("retirée dans la laminectomie",at=[180,285],side="l"))],
  up=[0,0,1], h=390, note="Vertèbre L3 vue d’en haut et de l’arrière. Le trou central est le foramen vertébral. Le ventre est en haut.")
P("anat-rachis_w3", "Entre deux vertèbres : le disque devant, la racine nerveuse derrière lui", [1,0.05,-0.25],
  [("vertebra_l2 vertebra_l3 vertebra_l4 vertebra_l5 sacrum", OS), ("/joints.intervertebral_disc_(l|sacr)/", CART), ("spinal_dura", "#a9c1e0"), ("/nervous.spinal_ganglion_l$/ /nervous.(anterior|posterior)_root_of_spinal_nerve_l$/ roots_of_brachial_plexus".split()[:2], NERF, dict(open=True)), ("supraspinous_ligament", O3), ("interspinous_ligaments", LIG), ("anterior_longitudinal_ligament", TEN)],
  [("vertebra_l3","Corps de L3"),("/joints.intervertebral_disc_l3_l4/","Disque L3-L4",L("une hernie part vers l’arrière",hot=1)),("spinal_ganglion","Racine et ganglion spinal",L("dans le foramen intervertébral",hot=1)),("supraspinous_ligament","Ligament supra-épineux"),("interspinous_ligaments","Ligament interépineux"),("anterior_longitudinal_ligament","Ligament longitudinal antérieur"),("sacrum","Sacrum")],
  box=[[-10,900,-60],[70,1090,75]], h=470, note="Rachis lombaire vu de côté et un peu de l’arrière. L’avant est à gauche.")
P("anat-rachis_w4", "Les muscles érecteurs : trois colonnes de chaque côté des épineuses", DOS,
  [(["/skeletal.(occipital_bone|sacrum|axis_c2|atlas_c1)$/", B("hip_bone","scapula","parietal_bone","temporal_bone"), THOR, LOMB, CERV, COTES], OS), (B("iliocostalis_lumborum_muscle","iliocostalis_thoracis_muscle","iliocostalis_colli_muscle"), O1), (B("longissimus_thoracis_muscle","longissimus_colli_muscle","longissimus_capitis_muscle"), O4), (B("spinalis_thoracis_muscle","spinalis_colli_muscle"), O2), (B("splenius_capitis_muscle","splenius_colli_muscle"), O3), (G("quadratus_lumborum_muscle"), MUS)],
  [("longissimus_thoracis_muscle_r","Longissime",dict(side="r")),("iliocostalis_lumborum_muscle_r","Ilio-costal",dict(side="r")),("spinalis_thoracis_muscle","Épineux",dict(side="l")),("splenius_capitis_muscle_r","Splénius de la tête"),("scapula","Scapula",dict(side="l")),("hip_bone","Crête iliaque",dict(side="l")),("sacrum","Sacrum",dict(side="r")),("quadratus_lumborum_muscle","Carré des lombes",dict(side="l"))],
  box=[[-190,860,-140],[190,1600,40]], w=360, h=600, note="Vu de dos. La droite du patient est à droite.")

# --- paroi du thorax
P("anat-paroi-thorax_w1", "Douze paires de côtes : sept vraies, trois fausses, deux flottantes", FACE,
  [([THOR, B("clavicle")], OS2), ("/skeletal.(first|second|third|fourth|fifth|sixth|seventh)_rib_[lr]$/", OS), ("/skeletal.(eighth|ninth|tenth)_rib_[lr]$/", O4), ("/skeletal.(eleventh|twelfth)_rib_[lr]$/", O1), (CARTC, CART), ("manubrium_of_sternum", O3), ("body_of_sternum", "#8cc7ae"), ("xiphoid_process", O2)],
  [("manubrium_of_sternum","Manubrium"),("body_of_sternum","Corps du sternum",L("scié en long dans la sternotomie",hot=1)),("xiphoid_process","Processus xiphoïde"),("clavicle_r","Clavicule"),("second_rib_r","2e côte",L("face à l’angle sternal : on compte à partir d’elle",hot=1)),("costal_cartilage_of_fifth_rib","Cartilage costal"),("eighth_rib","Fausses côtes",L("8 à 10 : reliées au cartilage de la 7e",side="r")),("eleventh_rib_r","Côtes flottantes",L("11 et 12 : extrémité libre")),("fifth_rib_r","Vraies côtes",L("1 à 7 : cartilage propre jusqu’au sternum"))],
  w=390, h=440, note=GAUCHE)
P("anat-paroi-thorax_w2", "Le diaphragme et ses trois passages : veine cave, œsophage, aorte", [0,0.95,0.32],
  [("diaphragm", MUS), ([THOR, STERN.split()[2]], OS), (COTES, OS, dict(opacity=.35)), ("inferior_vena_cava_thoracic_part", VEI), ("oesophagus", O4), ("thoracic_aorta", ART), ("azygos_vein", "#7fa0d8")],
  [("diaphragm","Coupole droite",L("plus haute, posée sur le foie",at=[120,170])),("diaphragm","Coupole gauche",dict(at=[320,170],side="r")),("inferior_vena_cava_thoracic_part","Veine cave inférieure",L("niveau T8-T9",hot=1)),("oesophagus","Œsophage",L("niveau T10 : siège de la hernie hiatale",hot=1)),("thoracic_aorta","Aorte",L("niveau T12",hot=1)),("vertebra_t9","Rachis",dict(side="l")),("xiphoid_process","Processus xiphoïde")],
  clip=[([0,-1,0],[0,1262,0])], h=400, note="Vu d’en haut, le reste du thorax retiré. L’avant est en bas.")
P("anat-paroi-thorax_w3", "Les muscles entre les côtes et ceux qui les aident à respirer", [0.75,0,1],
  [([THOR, CERV], OS2), (COTESG, OS), ("/skeletal.costal_cartilage_of_.*_rib_l$/", CART), (STERN, OS), ("external_intercostal_muscles_l", MUS), ("internal_intercostal_muscles_l", O4), ("scalenus_anterior_muscle scalenus_medius_muscle", O2), ("sternocleidomastoid_muscle", O3), ("serratus_anterior_muscle", MUS2, dict(opacity=0))][:-1],
  [("external_intercostal_muscles_l","Intercostaux externes",L("élèvent les côtes : inspiration",hot=1)),("internal_intercostal_muscles_l","Intercostaux internes",L("abaissent les côtes : expiration forcée")),("scalenus_medius_muscle","Scalènes",L("tirent les deux premières côtes vers le haut")),("tenth_rib","10e côte"),("body_of_sternum","Sternum",dict(side="l"))],
  box=[[0,1020,-120],[150,1420,110]], h=470, note="Hémithorax gauche, vu de face et de côté.")

# --- médiastin
P("anat-mediastin_w1", "Le médiastin de face, cœur retiré : la trachée devant l’œsophage, l’aorte en travers", FACE,
  [([THOR], OS2, dict(opacity=.5)), ("aortic_arch ascending_aorta brachiocephalic_trunk left_common_carotid_artery left_subclavian_artery right_common_carotid_artery right_subclavian_artery", ART), ("superior_vena_cava", VEI, dict(opacity=.45)), ("left_brachiocephalic_vein right_brachiocephalic_vein azygos_vein", VEI), ("trachea", CART), (B("left_main_bronchus","right_main_bronchus"), "#8fb8d6"), ("oesophagus", O4), ("thoracic_aorta", ART), ],
  [("trachea","Trachée"),("right_main_bronchus","Bronche droite",L("courte et presque verticale : trajet des corps étrangers",hot=1)),("left_main_bronchus","Bronche gauche",L("plus longue, plus horizontale")),("aortic_arch","Arc aortique"),("brachiocephalic_trunk","Tronc brachio-céphalique"),("left_common_carotid_artery","Carotide commune gauche"),("left_subclavian_artery","Artère subclavière gauche"),("superior_vena_cava","Veine cave supérieure",L("pointe du cathéter central",hot=1)),("left_brachiocephalic_vein","Tronc veineux brachio-céphalique gauche"),("oesophagus","Œsophage",dict(at=[215,380])),("thoracic_aorta","Aorte descendante")],
  box=[[-90,1195,-70],[90,1450,80]], h=480, note=GAUCHE + " Veine cave supérieure en transparence.")
P("anat-mediastin_w2", "Le médiastin de dos, rachis retiré : l’œsophage entre l’aorte et la veine azygos", DOS,
  [("left_atrium", "#c9807a"), (B("left_superior_pulmonary_vein","left_inferior_pulmonary_vein","right_superior_pulmonary_vein","right_inferior_pulmonary_vein"), "#d98f86"), ("left_ventricle right_ventricle right_atrium", "#b5665f"), ("trachea", CART), (B("left_main_bronchus","right_main_bronchus"), "#8fb8d6"), ("aortic_arch thoracic_aorta left_subclavian_artery left_common_carotid_artery brachiocephalic_trunk", ART), ("azygos_vein hemi_azygos_vein accessory_hemi_azygos_vein superior_vena_cava", VEI), ("oesophagus", O4), (B("vagus_nerve_x"), NERF)],
  [("oesophagus","Œsophage",L("contre l’oreillette gauche : fenêtre de l’échographie trans-œsophagienne",hot=1)),("thoracic_aorta","Aorte thoracique",L("à gauche du rachis, puis devant lui")),("azygos_vein","Veine azygos",L("se jette dans la cave supérieure")),("trachea","Trachée"),("left_atrium","Oreillette gauche"),("hemi_azygos_vein","Veine hémi-azygos"),("right_main_bronchus","Bronche droite"),("left_main_bronchus","Bronche gauche")],
  box=[[-90,1195,-90],[90,1450,60]], h=480, note="Vu de dos, vertèbres et côtes retirées. La gauche du patient est à gauche.")
