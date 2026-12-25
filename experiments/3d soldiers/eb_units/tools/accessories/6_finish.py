"""Step 6: finishes the file. Runs on 5_build's file (ACC_WORK set), or inside Blender on a file the user has already
edited (Scripting tab, Open, Run): objects he deleted are skipped, his edits stay, and running it twice changes nothing.

1. In Blender: brings in the objects of new_pieces.blend, if that file lies in the same folder as his file and was not brought in before.
2. Names every new object after the EB units it comes from; new weapons and helmets become 10% bigger.
3. Every object except the bodies loses its materials, so Blender shows it in its standard light grey, and gets auto smooth: smooth
   shading with edges over 30 degrees kept sharp. The mod's meshes are torn along their texture seams, so their points are joined first.
4. Every clip starts at its second key: the first one in the mod's files is the skeleton's base pose, not movement.
"""
import bpy, bmesh, math, os, re
from mathutils import Matrix, Vector

SIZE = 1.1
EDGE = math.radians(30)
BODIES = ("BASE BODY.001", "NEW BODY.001")
PIECES = "new_pieces.blend"
UNITS = {
    "axe carthaginian 01": ["Picked Libyphoenician"],
    "axe celtic 01": ["Goidilic Ordmhornaght"],
    "axe eastern 01": ["Katpatuka Zanteush", "Tabargane Eranshar"],
    "axe eastern 02": ["Kavakaza Kofyaren", "Verkhana Kofyaren (Hyrkanian Hillmen)"],
    "axe germanic 01": ["Komatai Kostobokon", "Kirslininkas"],
    "axe germanic 02": ["Pictones Neitos", "Herunautoz", "Cheruscii Swordsmen"],
    "axe hellenic 01": ["Phalangitai Deuteroi", "Machimoi Phalangitai", "Pantodapoi Phalangitai"],
    "axe hellenic 02": ["Agrianikoi Pelekephoroi", "Asturian Axemen"],
    "belt strap iberian 01": ["Iberi Caetrati", "Loricati Caetrati", "Iberi Scutari", "Mercenary Scutari"],
    "belt strap italic 01": ["Early Roman Standard Bearer", "Roman Standard Bearer", "Cohortes Praetoriana", "Cohortes Reformata", "First Cohort"],
    "bow carthaginian 01": ["Numidian Archers", "Mercenary Numidian Archers"],
    "bow common 01": ["Komatai Agrianai", "Sotaroas", "Komatai Toxotai", "Skutjanz", "Lankininkas", "Medininkas", "Toxotai"],
    "bow eastern 01": ["Indian Longbowmen"],
    "bow eastern 02": ["Levantine Saggitarius Auxilia"],
    "chest piece carthaginian 01": ["Maures Infantry"],
    "chest piece germanic 01": ["Komatai Kostobokon", "Kirslininkas"],
    "chest piece iberian 01": ["Gestikapoinann"],
    "chest piece thracian 01": ["Galathraikes", "Regional Galathraikes", "Ilergeta"],
    "chest piece thracian 02": ["Getikoi Stratiotai", "Thorakitai Stratiotai"],
    "club carthaginian 01": ["Numidian Archers", "Mercenary Numidian Archers"],
    "club eastern 01": ["Babylonian Heavy Infantry", "Nakhararakan Tiknapah"],
    "club germanic 01": ["Slanganz", "Chatti Clubmen"],
    "club hellenic 01": ["Illyrian Pirates"],
    "curved shield italic 01": ["Hastati", "Bruttian Infantry", "Principes", "Triarii"],
    "curved shield italic 02": ["Hastati Samnitici (Allied Samnite Medium Spearmen)", "Hastati Samnitici (Samnite Medium Spearmen)"],
    "curved sword carthaginian 01": ["Carthaginian Officer"],
    "curved sword common 01": ["Dorkei Hatkafa Ibeerim", "Ambakaro", "Balearic Light Infantry", "Caetranann", "Iberi Caetrati", "Loricati Caetrati", "Loricati Scutari"],
    "curved sword eastern 01": ["Parasu Pattya Sreni"],
    "curved sword eastern 02": ["Indian Longbowmen"],
    "curved sword hellenic 01": ["Hellenic Standard Bearer"],
    "curved sword italic 01": ["Pedites Extraordinarii", "Samnitici Milites (Samnite Heavy Infantry)"],
    "curved sword thracian 01": ["Getikoi Stratiotai", "Thorakitai Stratiotai"],
    "flat shield celtic 01": ["Milnaht"],
    "flat shield celtic 02": ["Mori Gaesum"],
    "flat shield common 01": ["Mesoorianim Leebim", "Thorakitai", "Scortamareva", "Mercenary Scortamareva", "Uachtarach DuboGaiscaocha", "Thorakitai Argyraspidai", "Dosidataskeli", "Dorkim Aloopim", "Dunaminaca", "Mercenary Dunaminaca", "Loricati Scutari", "Iberi Milites", "Iberi Scutari", "Mercenary Scutari"],
    "flat shield common 02": ["Scythian Axemen", "Anatolian Hillmen"],
    "flat shield common 03": ["Thureopheromenoi Toxotai"],
    "flat shield common 04": ["Vigiles", "Western Auxilia"],
    "flat shield common 05": ["Nizag Gund", "Hai Nizagamartik"],
    "flat shield germanic 01": ["Pictones Neitos", "Herunautoz", "Cheruscii Swordsmen"],
    "helmet carthaginian 01": ["Dorkei Hatkafa Ibeerim"],
    "helmet carthaginian 02": ["Dorkim Leebi-Ponnim Mesoorianim", "Dorkim Leebi-Ponnim Mookdamim", "Syracuse Hoplite"],
    "helmet carthaginian 03": ["Mesoorianim Leebim", "Thorakitai", "Scortamareva", "Mercenary Scortamareva"],
    "helmet carthaginian 04": ["Picked Libyphoenician"],
    "helmet carthaginian 05": ["Dorkim Kdosim"],
    "helmet carthaginian 06": ["Garamantines Infantry"],
    "helmet carthaginian 07": ["Carthaginian Officer"],
    "helmet celtic 01": ["King's Elites", "Deaisbard"],
    "helmet celtic 02": ["Arjos", "Rycalawre", "Solduros", "Galatikoi Kuarothoroi"],
    "helmet celtic 03": ["Bataroas", "Golberi Curoas"],
    "helmet celtic 04": ["Boii Swordsmen"],
    "helmet celtic 05": ["Botroas", "Enoci Curoas"],
    "helmet celtic 06": ["Calawre", "Carnute Cingetos", "Neitos", "Galatikoi Kleruchoi", "Celtic General"],
    "helmet celtic 07": ["Teskatos", "Teceitos"],
    "helmet celtic 08": ["Drwdae", "Cordinau Orca"],
    "helmet celtic 09": ["Cwmyr", "Roscaithrera"],
    "helmet celtic 10": ["Gaemile Liguriae"],
    "helmet celtic 11": ["Gaeroas", "Balroae"],
    "helmet celtic 12": ["Gaesatae", "Galatikoi Tindanotae"],
    "helmet celtic 13": ["Mistophoroi Keltohellenikoi Hoplitai", "Keltohellenikoi Hoplitai", "Aanatim Leebim", "Thureophoroi", "Misthophoroi Thureophoroi"],
    "helmet celtic 14": ["Kluddargos", "Lugian Swordsmen"],
    "helmet celtic 15": ["Milnaht"],
    "helmet celtic 16": ["Mori Gaesum"],
    "helmet celtic 17": ["Bagaudas", "Kluddobro", "Galatikoi Kluddolon"],
    "helmet celtic 18": ["Caturiges Spearmen", "Goidilic Daernaght"],
    "helmet celtic 19": ["Celtic Officer"],
    "helmet eastern 01": ["Scythian Axemen", "Anatolian Hillmen"],
    "helmet eastern 02": ["Giusim Aravim Tsfonim", "Eransahr Arshtbara"],
    "helmet eastern 03": ["Kardaka"],
    "helmet eastern 04": ["Kavakaza Kofyaren", "Verkhana Kofyaren (Hyrkanian Hillmen)"],
    "helmet eastern 05": ["Mardig Sooseramartik", "Kartvelebi Dashna-Mebrdzolebi", "Parthohellenikoi Thureophoroi", "Pontic Thorakitai"],
    "helmet eastern 06": ["Parasu Pattya Sreni"],
    "helmet eastern 07": ["Syrian Archers"],
    "helmet eastern 08": ["Katpatuka Zanteush", "Tabargane Eranshar"],
    "helmet eastern 09": ["Thanvare Payahdag"],
    "helmet germanic 01": ["Thegnoz Drugule", "Herthaganautoz", "Germanic General"],
    "helmet germanic 02": ["Dugunthiz", "Chatti Spearmen"],
    "helmet germanic 03": ["Komatai Kostobokon", "Kirslininkas"],
    "helmet germanic 04": ["Pictones Neitos", "Herunautoz", "Cheruscii Swordsmen"],
    "helmet germanic 05": ["Imannae", "Jugunthiz"],
    "helmet germanic 06": ["Slanganz", "Chatti Clubmen"],
    "helmet germanic 07": ["Wargoz"],
    "helmet hellenic 01": ["Agrianikoi Pelekephoroi", "Asturian Axemen"],
    "helmet hellenic 02": ["Akontistai", "Toxotai"],
    "helmet hellenic 03": ["Uachtarach DuboGaiscaocha", "Thorakitai Argyraspidai", "Dosidataskeli"],
    "helmet hellenic 04": ["Agema Hellenikon", "Baktrioi Agema", "Indogreek Nobles Hoplites"],
    "helmet hellenic 05": ["Thorakitai Hoplitai", "Basilikon Agema", "Eastern Auxilia", "Iphikratous Hoplitai", "Misthophoroi Iphikratous Hoplitai", "Hoplitai Indohellenikoi"],
    "helmet hellenic 06": ["Aanatim Aloopim", "Chaonion Agema", "Kleruchoi Agema", "Chalkaspidai", "Argyraspidai", "Hysteroi Pezhetairoi", "Klerouchikoi Phalangitai", "Pezhetairoi", "Misthophoroi Phalangitai", "Koinon Hellenon Phalangitai"],
    "helmet hellenic 07": ["Toxotai Kretikoi"],
    "helmet hellenic 08": ["Ekdromoi Hoplitai", "Red Sea Hoplites"],
    "helmet hellenic 09": ["Hoplitai", "Misthophoroi Hoplitai", "Hoplitai Hellenikoi"],
    "helmet hellenic 10": ["Peltastai Indohellenikoi", "Iudaioi Taxeis"],
    "helmet hellenic 11": ["Peltastai", "Misthophoroi Peltastai"],
    "helmet hellenic 12": ["Spartiates Hoplitai"],
    "helmet hellenic 13": ["Misteret Izrahim Tsorim", "Hoplitai Haploi"],
    "helmet hellenic 14": ["Uazali", "Mercenary Uazali"],
    "helmet hellenic 15": ["Greek General's Bodyguard", "Epilektoi Hoplitai"],
    "helmet hellenic 16": ["Hellenic Officer"],
    "helmet hellenic 17": ["Hellenic Standard Bearer"],
    "helmet iberian 01": ["Ambakaro"],
    "helmet iberian 02": ["Balearic Light Infantry", "Caetranann"],
    "helmet iberian 03": ["Dorkim Aloopim", "Dunaminaca", "Mercenary Dunaminaca"],
    "helmet iberian 04": ["Gestikapoinann"],
    "helmet iberian 05": ["Loricati Scutari"],
    "helmet iberian 06": ["Iberi Milites"],
    "helmet italic 01": ["Roman Centurion"],
    "helmet italic 02": ["Early Roman Centurion"],
    "helmet italic 03": ["Roman Standard Bearer"],
    "helmet italic 04": ["Antesignani", "Cohortes Praetoriana"],
    "helmet italic 05": ["Levantine Saggitarius Auxilia"],
    "helmet italic 06": ["Cohortes Evocata", "Cohortes Imperatoria"],
    "helmet italic 07": ["Cohortes Reformata", "First Cohort"],
    "helmet italic 08": ["Hastati", "Bruttian Infantry"],
    "helmet italic 09": ["Triarii"],
    "helmet italic 10": ["Hastati", "Principes"],
    "helmet italic 11": ["Triarii"],
    "helmet italic 12": ["Aichmetai Leukanoi (Lucanian Light Infantry)"],
    "helmet italic 13": ["Pedites Extraordinarii", "Samnitici Milites (Samnite Heavy Infantry)"],
    "helmet italic 14": ["Hastati Samnitici (Allied Samnite Medium Spearmen)", "Hastati Samnitici (Samnite Medium Spearmen)"],
    "helmet italic 15": ["Velites"],
    "helmet thracian 01": ["Agema Orditon"],
    "helmet thracian 02": ["Drapanai", "Druhtiz Bastarnisku"],
    "helmet thracian 03": ["Galathraikes", "Regional Galathraikes", "Ilergeta"],
    "helmet thracian 04": ["Taxeis Triballoi"],
    "helmet thracian 05": ["Getikoi Stratiotai", "Thorakitai Stratiotai"],
    "helmet thracian 06": ["Thrakioi Peltastai"],
    "helmet thracian 07": ["Thraikioi Rhomphaiaphoroi"],
    "helmet thracian 08": ["Dracones"],
    "javelin common 01": ["Machimoi", "Ethiopian Swordsmen", "King's Elites", "Deaisbard", "Mesoorianim Leebim", "Thorakitai", "Scortamareva", "Mercenary Scortamareva", "Cwmyr", "Roscaithrera", "Gaeroas", "Balroae", "Mistophoroi Keltohellenikoi Hoplitai", "Keltohellenikoi Hoplitai", "Caturiges Spearmen", "Goidilic Daernaght", "Galathraikes", "Regional Galathraikes", "Ilergeta", "Thrakioi Peltastai", "Artish Pada", "Mardig Sooseramartik", "Kartvelebi Dashna-Mebrdzolebi", "Parthohellenikoi Thureophoroi", "Pontic Thorakitai", "Agrianikoi Pelekephoroi", "Asturian Axemen", "Peltastai Indohellenikoi", "Iudaioi Taxeis", "Peltastai", "Misthophoroi Peltastai", "Pheraspidai", "Aanatim Leebim", "Thureophoroi", "Misthophoroi Thureophoroi", "Ambakaro", "Balearic Light Infantry", "Caetranann", "Celtiberian Skirmishers", "Lusitanian Skirmishers", "Gestikapoinann", "Iberi Milites", "Iberi Velites", "Leves", "Antesignani", "Aichmetai Leukanoi (Lucanian Light Infantry)", "Rorarii", "Pedites Extraordinarii", "Samnitici Milites (Samnite Heavy Infantry)", "Hastati Samnitici (Allied Samnite Medium Spearmen)", "Hastati Samnitici (Samnite Medium Spearmen)", "Velites"],
    "pike common 01": ["Dorkim Kdosim", "Appea Gaedotos", "Thorakitai Hoplitai", "Basilikon Agema", "Eastern Auxilia", "Aanatim Aloopim", "Chaonion Agema", "Kleruchoi Agema", "Chalkaspidai", "Argyraspidai", "Hysteroi Pezhetairoi", "Iphikratous Hoplitai", "Misthophoroi Iphikratous Hoplitai", "Hoplitai Indohellenikoi", "Klerouchikoi Phalangitai", "Phalangitai Deuteroi", "Machimoi Phalangitai", "Pantodapoi Phalangitai", "Pezhetairoi", "Misthophoroi Phalangitai", "Koinon Hellenon Phalangitai"],
    "pteryges carthaginian 01": ["Dorkim Leebi-Ponnim Mesoorianim", "Dorkim Leebi-Ponnim Mookdamim", "Syracuse Hoplite", "Aanatim Leebim", "Thureophoroi", "Misthophoroi Thureophoroi"],
    "pteryges carthaginian 02": ["Picked Libyphoenician"],
    "pteryges eastern 01": ["Kardaka"],
    "pteryges eastern 02": ["Babylonian Heavy Infantry", "Nakhararakan Tiknapah"],
    "pteryges hellenic 01": ["Hypaspistai", "Massiliotes Hoplitai (Massilian Medium Hoplites)"],
    "pteryges hellenic 02": ["Phalangitai Deuteroi", "Machimoi Phalangitai", "Pantodapoi Phalangitai"],
    "pteryges hellenic 03": ["Peltastai", "Misthophoroi Peltastai"],
    "pteryges hellenic 04": ["Spartiates Hoplitai"],
    "pteryges hellenic 05": ["Greek General's Bodyguard", "Epilektoi Hoplitai"],
    "pteryges hellenic 06": ["Thureopheromenoi Toxotai"],
    "pteryges thracian 01": ["Taxeis Triballoi"],
    "pteryges thracian 02": ["Thrakioi Peltastai"],
    "quiver african 01": ["Ethiopian Archers", "Sabean Archers", "Giusim Aravim Tsfonim", "Eransahr Arshtbara"],
    "quiver carthaginian 01": ["Numidian Archers", "Mercenary Numidian Archers", "Giusim Aravim Tsfonim", "Eransahr Arshtbara", "Sotaroas", "Komatai Toxotai", "Skutjanz", "Toxotai"],
    "quiver celtic 01": ["Goidilic Laecha"],
    "quiver eastern 01": ["Indian Longbowmen"],
    "quiver eastern 02": ["Syrian Archers"],
    "quiver eastern 03": ["Thanvare Payahdag"],
    "quiver hellenic 01": ["Thureopheromenoi Toxotai"],
    "quiver hellenic 02": ["Thureopheromenoi Toxotai"],
    "quiver hellenic 03": ["Toxotai Kretikoi"],
    "quiver italic 01": ["Nuraghi"],
    "quiver italic 02": ["Levantine Saggitarius Auxilia"],
    "quiver steppe 01": ["Sarmatian Foot Archers", "Mardian Foot Archers"],
    "quiver thracian 01": ["Komatai Agrianai", "Lankininkas", "Medininkas"],
    "round shield common 01": ["Dorkei Hatkafa Ibeerim", "Hoplitai", "Misthophoroi Hoplitai", "Hoplitai Hellenikoi", "Hypaspistai", "Massiliotes Hoplitai (Massilian Medium Hoplites)", "Pheraspidai", "Greek General's Bodyguard", "Epilektoi Hoplitai", "Triarii", "Pedites Extraordinarii", "Samnitici Milites (Samnite Heavy Infantry)"],
    "round shield iberian 01": ["Gestikapoinann"],
    "scabbard african 01": ["Machimoi", "Ethiopian Swordsmen"],
    "scabbard arabian 01": ["East Coast Levies"],
    "scabbard carthaginian 01": ["Maures Infantry"],
    "scabbard carthaginian 02": ["Numidian Archers", "Mercenary Numidian Archers", "Akontistai"],
    "scabbard carthaginian 03": ["Dorkei Hatkafa Ibeerim"],
    "scabbard carthaginian 04": ["Dorkim Leebi-Ponnim Mesoorianim", "Dorkim Leebi-Ponnim Mookdamim", "Syracuse Hoplite", "Ekdromoi Hoplitai", "Red Sea Hoplites"],
    "scabbard carthaginian 05": ["Mesoorianim Leebim", "Thorakitai", "Scortamareva", "Mercenary Scortamareva"],
    "scabbard carthaginian 06": ["Picked Libyphoenician"],
    "scabbard carthaginian 07": ["Dorkim Kdosim"],
    "scabbard carthaginian 08": ["Carthaginian Officer"],
    "scabbard celtic 01": ["King's Elites", "Deaisbard"],
    "scabbard celtic 02": ["Arjos", "Rycalawre", "Solduros", "Galatikoi Kuarothoroi"],
    "scabbard celtic 03": ["Bataroas", "Golberi Curoas"],
    "scabbard celtic 04": ["Boii Swordsmen"],
    "scabbard celtic 05": ["Botroas", "Enoci Curoas"],
    "scabbard celtic 06": ["Calawre", "Carnute Cingetos", "Neitos", "Galatikoi Kleruchoi", "Celtic General"],
    "scabbard celtic 07": ["Drwdae", "Cordinau Orca"],
    "scabbard celtic 08": ["Cwmyr", "Roscaithrera"],
    "scabbard celtic 09": ["Cwmyr", "Roscaithrera"],
    "scabbard celtic 10": ["Gaemile Liguriae"],
    "scabbard celtic 11": ["Gaesatae", "Galatikoi Tindanotae"],
    "scabbard celtic 12": ["Kluddacorii", "Karotovas"],
    "scabbard celtic 13": ["Kluddargos", "Lugian Swordsmen"],
    "scabbard celtic 14": ["Kluddargos", "Lugian Swordsmen"],
    "scabbard celtic 15": ["Milnaht"],
    "scabbard celtic 16": ["Mori Gaesum"],
    "scabbard celtic 17": ["Bagaudas", "Kluddobro", "Galatikoi Kluddolon"],
    "scabbard celtic 18": ["Caturiges Spearmen", "Goidilic Daernaght"],
    "scabbard celtic 19": ["Siluri Birnai", "Iberian Northern Skirmisher"],
    "scabbard celtic 20": ["Goidilic Laecha"],
    "scabbard celtic 21": ["Celtic Officer"],
    "scabbard celtic 22": ["Celtic Standard Bearer"],
    "scabbard eastern 01": ["Artish Pada"],
    "scabbard eastern 02": ["Indian Longbowmen"],
    "scabbard eastern 03": ["Nubian Spearmen", "Indian Spearmen"],
    "scabbard eastern 04": ["Nubian Spearmen", "Indian Spearmen"],
    "scabbard eastern 05": ["Kardaka"],
    "scabbard eastern 06": ["Kavakaza Sparabara", "Saurmatae Arc Aexsaeg", "Saka Spearmen"],
    "scabbard eastern 07": ["Mardig Sooseramartik", "Kartvelebi Dashna-Mebrdzolebi", "Parthohellenikoi Thureophoroi", "Pontic Thorakitai"],
    "scabbard eastern 08": ["Nizag Gund", "Hai Nizagamartik"],
    "scabbard eastern 09": ["Parasu Pattya Sreni"],
    "scabbard eastern 10": ["Syrian Archers"],
    "scabbard eastern 11": ["Thanvare Payahdag"],
    "scabbard eastern 12": ["Babylonian Heavy Infantry", "Nakhararakan Tiknapah"],
    "scabbard eastern 13": ["Babylonian Heavy Infantry", "Nakhararakan Tiknapah"],
    "scabbard germanic 01": ["Thegnoz Drugule", "Herthaganautoz", "Germanic General"],
    "scabbard germanic 02": ["Speutagardaz"],
    "scabbard germanic 03": ["Pictones Neitos", "Herunautoz", "Cheruscii Swordsmen"],
    "scabbard germanic 04": ["Germanic Standard Bearer"],
    "scabbard hellenic 01": ["Uachtarach DuboGaiscaocha", "Thorakitai Argyraspidai", "Dosidataskeli"],
    "scabbard hellenic 02": ["Agema Hellenikon", "Baktrioi Agema", "Indogreek Nobles Hoplites"],
    "scabbard hellenic 03": ["Thorakitai Hoplitai", "Basilikon Agema", "Eastern Auxilia"],
    "scabbard hellenic 04": ["Aanatim Aloopim", "Chaonion Agema", "Kleruchoi Agema", "Chalkaspidai", "Argyraspidai", "Hysteroi Pezhetairoi"],
    "scabbard hellenic 05": ["Peltastai Indohellenikoi", "Iudaioi Taxeis"],
    "scabbard hellenic 06": ["Klerouchikoi Phalangitai"],
    "scabbard hellenic 07": ["Hypaspistai", "Massiliotes Hoplitai (Massilian Medium Hoplites)"],
    "scabbard hellenic 08": ["Pheraspidai"],
    "scabbard hellenic 09": ["Spartiates Hoplitai"],
    "scabbard hellenic 10": ["Greek General's Bodyguard", "Epilektoi Hoplitai"],
    "scabbard hellenic 11": ["Thureopheromenoi Toxotai"],
    "scabbard hellenic 12": ["Illyrian Thureophoroi"],
    "scabbard hellenic 13": ["Hellenic Officer"],
    "scabbard hellenic 14": ["Hellenic Standard Bearer"],
    "scabbard iberian 01": ["Ambakaro"],
    "scabbard iberian 02": ["Dorkim Aloopim", "Dunaminaca", "Mercenary Dunaminaca"],
    "scabbard iberian 03": ["Gestikapoinann"],
    "scabbard iberian 04": ["Iovamann"],
    "scabbard iberian 05": ["Loricati Scutari"],
    "scabbard iberian 06": ["Iberi Scutari", "Mercenary Scutari"],
    "scabbard italic 01": ["Roman Centurion"],
    "scabbard italic 02": ["Early Roman Centurion"],
    "scabbard italic 03": ["Early Roman Standard Bearer"],
    "scabbard italic 04": ["Antesignani"],
    "scabbard italic 05": ["Levantine Saggitarius Auxilia"],
    "scabbard italic 06": ["Cohortes Evocata", "Cohortes Imperatoria"],
    "scabbard italic 07": ["Cohortes Praetoriana"],
    "scabbard italic 08": ["Principes", "Triarii"],
    "scabbard italic 09": ["Triarii"],
    "scabbard italic 10": ["Aichmetai Leukanoi (Lucanian Light Infantry)"],
    "scabbard italic 11": ["Pedites Extraordinarii", "Samnitici Milites (Samnite Heavy Infantry)"],
    "scabbard italic 12": ["Vigiles", "Western Auxilia"],
    "scabbard steppe 01": ["Sarmatian Foot Archers", "Mardian Foot Archers"],
    "scabbard thracian 01": ["Galathraikes", "Regional Galathraikes", "Ilergeta"],
    "scabbard thracian 02": ["Komatai Agrianai"],
    "scabbard thracian 03": ["Komatai", "Komatai Epilektoi"],
    "scabbard thracian 04": ["Komatai", "Komatai Epilektoi"],
    "scabbard thracian 05": ["Taxeis Triballoi"],
    "scabbard thracian 06": ["Thraikioi Rhomphaiaphoroi"],
    "shield with javelins carthaginian 01": ["Numidian Javelinmen"],
    "shield with javelins celtic 01": ["Celtiberian Skirmishers", "Lusitanian Skirmishers", "Iberi Velites", "Leves"],
    "shield with javelins celtic 02": ["Siluri Birnai", "Iberian Northern Skirmisher"],
    "shield with javelins eastern 01": ["Kavakaza Kofyaren", "Verkhana Kofyaren (Hyrkanian Hillmen)"],
    "shield with javelins germanic 01": ["Wargoz"],
    "shield with javelins hellenic 01": ["Uazali", "Mercenary Uazali"],
    "shield with javelins italic 01": ["Velites"],
    "shield with javelins thracian 01": ["Komatai", "Komatai Epilektoi"],
    "shoulder armour carthaginian 01": ["Dorkim Leebi-Ponnim Mesoorianim", "Dorkim Leebi-Ponnim Mookdamim", "Syracuse Hoplite", "Toxotai Kretikoi"],
    "shoulder armour carthaginian 02": ["Mesoorianim Leebim", "Thorakitai", "Scortamareva", "Mercenary Scortamareva"],
    "shoulder armour carthaginian 03": ["Dorkim Kdosim"],
    "shoulder armour carthaginian 04": ["Carthaginian Officer"],
    "shoulder armour celtic 01": ["Arjos", "Rycalawre", "Solduros", "Galatikoi Kuarothoroi"],
    "shoulder armour celtic 02": ["Calawre", "Carnute Cingetos", "Neitos", "Galatikoi Kleruchoi", "Celtic General"],
    "shoulder armour celtic 03": ["Kluddargos", "Lugian Swordsmen"],
    "shoulder armour celtic 04": ["Celtic Officer"],
    "shoulder armour eastern 01": ["Kardaka"],
    "shoulder armour eastern 02": ["Babylonian Heavy Infantry", "Nakhararakan Tiknapah"],
    "shoulder armour hellenic 01": ["Uachtarach DuboGaiscaocha", "Thorakitai Argyraspidai", "Dosidataskeli"],
    "shoulder armour hellenic 02": ["Klerouchikoi Phalangitai"],
    "shoulder armour hellenic 03": ["Pheraspidai", "Early Roman Centurion"],
    "shoulder armour hellenic 04": ["Thureopheromenoi Toxotai"],
    "shoulder armour hellenic 05": ["Spartiates Hoplitai"],
    "shoulder armour iberian 01": ["Iberi Caetrati", "Loricati Caetrati", "Iberi Scutari", "Mercenary Scutari"],
    "shoulder armour iberian 02": ["Dorkim Aloopim", "Dunaminaca", "Mercenary Dunaminaca"],
    "shoulder armour iberian 03": ["Loricati Scutari"],
    "shoulder armour italic 01": ["Roman Centurion", "Cohortes Evocata", "Cohortes Imperatoria"],
    "shoulder armour italic 02": ["Early Roman Standard Bearer"],
    "shoulder armour italic 03": ["Cohortes Praetoriana"],
    "shoulder armour italic 04": ["Principes"],
    "shoulder armour italic 05": ["Hastati", "Principes"],
    "shoulder armour italic 06": ["Triarii"],
    "shoulder armour italic 07": ["Roman Standard Bearer"],
    "small shield common 01": ["Speutagardaz"],
    "small shield eastern 01": ["Thraikioi Rhomphaiaphoroi"],
    "small shield hellenic 01": ["Aanatim Aloopim", "Chaonion Agema", "Kleruchoi Agema", "Chalkaspidai", "Argyraspidai", "Hysteroi Pezhetairoi", "Klerouchikoi Phalangitai", "Pezhetairoi", "Misthophoroi Phalangitai", "Koinon Hellenon Phalangitai", "Illyrian Pirates", "Hellenic Officer", "Hellenic Standard Bearer"],
    "small shield italic 01": ["Nuraghi"],
    "spear carthaginian 01": ["Picked Libyphoenician", "Nuraghi"],
    "spear common 01": ["Mesoorianim Leebim", "Thorakitai", "Scortamareva", "Mercenary Scortamareva", "Mistophoroi Keltohellenikoi Hoplitai", "Keltohellenikoi Hoplitai", "Agema Hellenikon", "Baktrioi Agema", "Indogreek Nobles Hoplites", "Hypaspistai", "Massiliotes Hoplitai (Massilian Medium Hoplites)", "Aanatim Leebim", "Thureophoroi", "Misthophoroi Thureophoroi", "Gestikapoinann"],
    "spear common 02": ["Imannae", "Jugunthiz"],
    "spear common 03": ["Kavakaza Sparabara", "Saurmatae Arc Aexsaeg", "Saka Spearmen", "Nizag Gund", "Hai Nizagamartik"],
    "standard celtic 01": ["Celtic Standard Bearer"],
    "standard germanic 01": ["Germanic Standard Bearer"],
    "standard germanic 02": ["Germanic Standard Bearer"],
    "standard hellenic 01": ["Hellenic Standard Bearer"],
    "standard italic 01": ["Early Roman Standard Bearer", "Roman Standard Bearer"],
    "standard thracian 01": ["Dracones"],
    "sword celtic 01": ["Drwdae", "Cordinau Orca"],
    "sword celtic 02": ["Boii Swordsmen"],
    "sword celtic 03": ["Kluddacorii", "Karotovas"],
    "sword common 01": ["Dorkim Kdosim", "Syrian Archers", "Aanatim Aloopim", "Chaonion Agema", "Kleruchoi Agema", "Chalkaspidai", "Argyraspidai", "Hysteroi Pezhetairoi", "Toxotai Kretikoi", "Ekdromoi Hoplitai", "Red Sea Hoplites", "Iphikratous Hoplitai", "Misthophoroi Iphikratous Hoplitai", "Hoplitai Indohellenikoi", "Klerouchikoi Phalangitai", "Peltastai", "Misthophoroi Peltastai", "Pezhetairoi", "Misthophoroi Phalangitai", "Koinon Hellenon Phalangitai", "Pheraspidai", "Early Roman Centurion", "Hastati", "Bruttian Infantry", "Principes"],
    "sword common 02": ["Calawre", "Carnute Cingetos", "Neitos", "Galatikoi Kleruchoi", "Celtic General", "Taxeis Triballoi"],
    "sword common 03": ["Hypaspistai", "Massiliotes Hoplitai (Massilian Medium Hoplites)"],
    "sword eastern 01": ["Artish Pada", "Nizag Gund", "Hai Nizagamartik"],
    "sword eastern 02": ["Thanvare Payahdag"],
    "sword germanic 01": ["Speutagardaz"],
    "sword germanic 02": ["Thegnoz Drugule", "Herthaganautoz", "Germanic General"],
    "sword hellenic 01": ["Uazali", "Mercenary Uazali"],
    "sword hellenic 02": ["Akontistai", "Toxotai", "Velites"],
    "sword iberian 01": ["Iovamann"],
    "sword iberian 02": ["Dorkim Aloopim", "Dunaminaca", "Mercenary Dunaminaca"],
    "sword thracian 01": ["Komatai", "Komatai Epilektoi"],
    "torc celtic 01": ["Goidilic Ordmhornaght", "Mesoorianim Leebim", "Thorakitai", "Scortamareva", "Mercenary Scortamareva", "Appea Gaedotos", "Arjos", "Rycalawre", "Solduros", "Galatikoi Kuarothoroi", "Bataroas", "Golberi Curoas", "Boii Swordsmen", "Botroas", "Enoci Curoas", "Calawre", "Carnute Cingetos", "Neitos", "Galatikoi Kleruchoi", "Celtic General", "Teskatos", "Teceitos", "Batacorii", "Gaelaiche", "Gaesatae", "Galatikoi Tindanotae", "Kluddargos", "Lugian Swordsmen", "Milnaht", "Mori Gaesum", "Bagaudas", "Kluddobro", "Galatikoi Kluddolon", "Siluri Birnai", "Iberian Northern Skirmisher", "Agema Orditon", "Taxeis Triballoi", "Pictones Neitos", "Herunautoz", "Cheruscii Swordsmen", "Goidilic Laecha", "Agrianikoi Pelekephoroi", "Asturian Axemen", "Pantodapoi", "Phyletichoi Illyrioi", "Ambakaro", "Balearic Light Infantry", "Caetranann", "Gestikapoinann", "Celtic Standard Bearer"],
    "torc germanic 01": ["Slanganz", "Chatti Clubmen", "Wargoz"],
    "two-hander celtic 01": ["Kluddargos", "Lugian Swordsmen"],
    "two-hander thracian 01": ["Drapanai", "Druhtiz Bastarnisku"],
    "two-hander thracian 02": ["Thraikioi Rhomphaiaphoroi"],
}
HAND = {"bone_Rhand": Vector((.9718, -.0113, 1.1773)), "bone_Lhand": Vector((-.9635, -.0113, 1.1806))}   # the grip stays in the hand
HEAD = Vector((0, .057, 1.66))
WEAPONS = ("sword", "curved sword", "axe", "club", "two-hander", "javelin", "spear", "pike", "bow")


def bring_in():
    """Adds the objects of new_pieces.blend to this file, hidden, each on its bone and in its collection."""
    path = os.path.join(os.path.dirname(bpy.data.filepath), PIECES)
    if not bpy.data.filepath or not os.path.exists(path) or bpy.context.scene.get("pieces"):
        return 0
    arm, base = bpy.data.objects["Armature"], bpy.data.collections["base unit"]
    with bpy.data.libraries.load(path) as (there, here):
        here.objects = [n for n in there.objects if n not in bpy.data.objects]
    for ob in here.objects:
        home = bpy.data.collections.get(ob["home"])
        if not home:
            home = bpy.data.collections.new(ob["home"])
            base.children.link(home)
        home.objects.link(ob)
        bone, inverse = ob["bone"], ob.matrix_parent_inverse.copy()
        ob.parent, ob.parent_type, ob.parent_bone = arm, "BONE", bone
        ob.matrix_parent_inverse = inverse
    bpy.context.view_layer.update()
    for ob in here.objects:
        ob.hide_set(True)
        ob.hide_render = True
    bpy.context.scene["pieces"] = True
    return len(here.objects)


def auto_smooth(mesh):
    bm = bmesh.new()
    bm.from_mesh(mesh)
    # points in the same place become one, except where that would make two faces lie on the same points (cards seen from both sides)
    place = {}
    for v in bm.verts:
        place.setdefault(tuple(round(x, 4) for x in v.co), []).append(v)
    first = {v: vs[0] for vs in place.values() for v in vs}
    seen, apart = {}, set()
    for f in bm.faces:
        key = frozenset(first[v] for v in f.verts)
        if len(key) < len(f.verts) or key in seen:
            apart.update(f.verts)
            apart.update(seen[key].verts if key in seen else ())
        seen.setdefault(key, f)
    bmesh.ops.weld_verts(bm, targetmap={v: t for v, t in first.items() if v is not t and v not in apart and t not in apart})
    bm.to_mesh(mesh)
    bm.free()
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    mesh.set_sharp_from_angle(angle=EDGE)


def main():
    names = resized = looks = clips = 0
    brought = bring_in()
    for old, units in UNITS.items():
        ob = bpy.data.objects.get(old)
        if not ob or not ob.get("eb_models"):
            continue
        kind = re.sub(r" \S+ \d+$", "", old)
        centre = HEAD if kind == "helmet" else HAND[ob.parent_bone] if kind in WEAPONS else None
        if centre and not ob.get("size"):
            c = ob.matrix_basis.inverted() @ centre
            ob.data.transform(Matrix.Translation(c) @ Matrix.Scale(SIZE, 4) @ Matrix.Translation(-c))
            ob["size"] = SIZE
            resized += 1
        shown = " + ".join(units[:4]) + (f" + {len(units) - 4} more" if len(units) > 4 else "")
        name, n = f"{shown} - {kind}", 1
        while name in bpy.data.objects:
            n += 1
            name = f"{shown} - {kind} {n}"
        ob["kind"], ob["units"] = kind, ", ".join(units)
        ob.name = ob.data.name = name
        names += 1
    for ob in bpy.data.objects:
        if ob.type != "MESH" or ob.name in BODIES:
            continue
        ob.data.materials.clear()
        if ob.parent_type == "BONE" and ob.get("look") != "auto smooth":
            auto_smooth(ob.data)
            ob["look"] = "auto smooth"
            looks += 1
    for track in bpy.data.objects["Armature"].animation_data.nla_tracks:
        for strip in track.strips:
            keys = next(c for layer in strip.action.layers for s in layer.strips for bag in s.channelbags for c in bag.fcurves).keyframe_points
            first, second = keys[0].co.x, keys[1].co.x
            if strip.action_frame_start < second - .01:
                start = strip.frame_start
                strip.action_frame_start = second
                strip.frame_end = start + (strip.action_frame_end - second) * strip.scale
                clips += 1
    print("brought in", brought, "named", names, "resized", resized, "shaded", looks, "clips without base pose", clips)


work = os.environ.get("ACC_WORK")
if work:
    bpy.ops.wm.open_mainfile(filepath=work + "/units.blend", use_scripts=False)
main()
if work:
    bpy.ops.wm.save_as_mainfile(filepath=work + "/units.blend", compress=True)
