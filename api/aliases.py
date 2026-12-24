import re

ALIASES = {
    "acetaminophen": ["acetaminophen", "paracetamol", "panadol", "tylenol", "calpol"],
    "ibuprofen": ["ibuprofen", "brufen", "advil", "motrin"],
    "aspirin": ["aspirin", "disprin"],
    "naproxen sodium": ["naproxen", "aleve", "naprosyn"],
    "diclofenac sodium": ["diclofenac", "voltaren"],
    "amoxicillin": ["amoxicillin", "amoxil"],
    "azithromycin": ["azithromycin", "zithromax"],
    "ciprofloxacin": ["ciprofloxacin", "cipro", "ciproxin"],
    "metronidazole": ["metronidazole", "flagyl"],
    "omeprazole": ["omeprazole", "prilosec", "losec"],
    "famotidine": ["famotidine", "pepcid"],
    "cetirizine hydrochloride": ["cetirizine", "zyrtec"],
    "loratadine": ["loratadine", "claritin"],
    "montelukast sodium": ["montelukast", "singulair"],
    "albuterol sulfate": ["albuterol", "salbutamol", "ventolin"],
    "metformin hydrochloride": ["metformin", "glucophage"],
    "amlodipine besylate": ["amlodipine", "norvasc"],
    "losartan potassium": ["losartan", "cozaar"],
    "atorvastatin calcium": ["atorvastatin", "lipitor"],
    "loperamide hydrochloride": ["loperamide", "imodium"],
    "amoxicillin and clavulanate potassium": ["clavulanate", "augmentin", "amoxiclav"],
    "cefixime": ["cefixime", "cefspan", "suprax"],
    "cefuroxime axetil": ["cefuroxime", "zinnat", "ceftin"],
    "cephalexin": ["cephalexin", "keflex"],
    "clarithromycin": ["clarithromycin", "klaricid", "biaxin"],
    "levofloxacin": ["levofloxacin", "levaquin", "tavanic"],
    "doxycycline hyclate": ["doxycycline", "vibramycin"],
    "fluconazole": ["fluconazole", "diflucan"],
    "ivermectin": ["ivermectin", "stromectol"],
    "albendazole": ["albendazole", "zentel"],
    "ketorolac tromethamine": ["ketorolac", "toradol"],
    "mefenamic acid": ["mefenamic", "ponstan"],
    "levocetirizine dihydrochloride": ["levocetirizine", "xyzal"],
    "fexofenadine hydrochloride": ["fexofenadine", "allegra"],
    "chlorpheniramine maleate": ["chlorpheniramine", "chlorphenamine", "piriton"],
    "dextromethorphan hydrobromide": ["dextromethorphan", "benylin"],
    "guaifenesin": ["guaifenesin", "mucinex"],
    "pseudoephedrine hydrochloride": ["pseudoephedrine", "sudafed"],
    "pantoprazole sodium": ["pantoprazole", "protonix", "controloc"],
    "esomeprazole magnesium": ["esomeprazole", "nexium"],
    "lansoprazole": ["lansoprazole", "prevacid"],
    "ondansetron": ["ondansetron", "zofran"],
    "prednisone": ["prednisone", "deltasone"],
    "prednisolone": ["prednisolone", "predsol"],
    "dexamethasone": ["dexamethasone", "decadron"],
    "hydrocortisone": ["hydrocortisone", "cortef"],
    "glimepiride": ["glimepiride", "amaryl"],
    "glipizide": ["glipizide", "glucotrol"],
    "sitagliptin": ["sitagliptin", "januvia"],
    "valsartan": ["valsartan", "diovan"],
    "telmisartan": ["telmisartan", "micardis"],
    "atenolol": ["atenolol", "tenormin"],
    "metoprolol tartrate": ["metoprolol", "lopressor"],
    "bisoprolol fumarate": ["bisoprolol", "concor"],
    "carvedilol": ["carvedilol", "coreg"],
    "lisinopril": ["lisinopril", "zestril", "prinivil"],
    "hydrochlorothiazide": ["hydrochlorothiazide", "hctz"],
    "furosemide": ["furosemide", "lasix"],
    "rosuvastatin calcium": ["rosuvastatin", "crestor"],
    "simvastatin": ["simvastatin", "zocor"],
    "clopidogrel bisulfate": ["clopidogrel", "plavix"],
    "warfarin sodium": ["warfarin", "coumadin"],
    "levothyroxine sodium": ["levothyroxine", "synthroid", "eltroxin"],
    "sertraline hydrochloride": ["sertraline", "zoloft"],
    "escitalopram oxalate": ["escitalopram", "lexapro", "cipralex"],
    "budesonide": ["budesonide", "pulmicort"],
    "benzocaine": ["benzocaine", "cepacol", "anbesol"],
    "phenol": ["phenol", "chloraseptic"],
    "phenylephrine hydrochloride": ["phenylephrine"],
    "diphenhydramine hydrochloride": ["diphenhydramine", "benadryl"],
    "menthol": ["menthol", "halls", "vaporub"],
    "oxymetazoline hydrochloride": ["oxymetazoline", "afrin"],
    "calcium carbonate": ["calcium carbonate", "tums", "rolaids"],
    "magnesium hydroxide": ["magnesium hydroxide", "milk of magnesia", "maalox", "mylanta"],
    "aluminum hydroxide": ["aluminum hydroxide", "aluminium hydroxide", "maalox", "mylanta"],
    "simethicone": ["simethicone", "gas x"],
    "bismuth subsalicylate": ["bismuth subsalicylate", "pepto bismol", "pepto"],
    "bisacodyl": ["bisacodyl", "dulcolax"],
    "sennosides": ["sennosides", "senna", "senokot"],
    "polyethylene glycol 3350": ["polyethylene glycol", "miralax", "peg 3350"],
    "docusate sodium": ["docusate", "colace"],
    "meclizine hydrochloride": ["meclizine", "antivert", "bonine"],
    "dimenhydrinate": ["dimenhydrinate", "dramamine"],
    "lidocaine": ["lidocaine", "lignocaine", "xylocaine"],
    "methyl salicylate": ["methyl salicylate", "salonpas", "bengay"],
    "camphor": ["camphor", "vicks", "vaporub"],
    "capsaicin": ["capsaicin", "zostrix"],
    "cyclobenzaprine hydrochloride": ["cyclobenzaprine", "flexeril"],
    "gabapentin": ["gabapentin", "neurontin"],
    "pregabalin": ["pregabalin", "lyrica"],
    "clotrimazole": ["clotrimazole", "canesten", "lotrimin"],
    "miconazole nitrate": ["miconazole", "daktarin", "monistat"],
    "terbinafine hydrochloride": ["terbinafine", "lamisil"],
    "bacitracin": ["bacitracin"],
    "mupirocin": ["mupirocin", "bactroban"],
    "permethrin": ["permethrin", "lyclear"],
    "tetrahydrozoline hydrochloride": ["tetrahydrozoline", "visine"],
    "ketoconazole": ["ketoconazole", "nizoral"],
    "nystatin": ["nystatin", "mycostatin"],
    "enalapril maleate": ["enalapril", "vasotec", "renitec"],
    "nifedipine": ["nifedipine", "adalat", "procardia"],
    "spironolactone": ["spironolactone", "aldactone"],
    "pioglitazone": ["pioglitazone", "actos"],
    "empagliflozin": ["empagliflozin", "jardiance"],
    "fluoxetine hydrochloride": ["fluoxetine", "prozac"],
    "amitriptyline hydrochloride": ["amitriptyline", "elavil"],
    "tamsulosin hydrochloride": ["tamsulosin", "flomax"],
    "ferrous sulfate": ["ferrous sulfate", "ferrous sulphate"],
    "folic acid": ["folic acid", "folate"],
    "sulfamethoxazole and trimethoprim": ["cotrimoxazole", "co trimoxazole", "septran", "septrin", "bactrim"],
    "nitrofurantoin": ["nitrofurantoin", "macrobid", "furadantin"],
    "tinidazole": ["tinidazole", "tindamax", "fasigyn"],
    "acyclovir": ["acyclovir", "aciclovir", "zovirax"],
    "oseltamivir phosphate": ["oseltamivir", "tamiflu"],
    "mebendazole": ["mebendazole", "vermox", "emverm"],
}

WORD = re.compile(r"[a-z0-9]+")


def normalize(text):
    return " ".join(WORD.findall(text.lower()))


PADDED_NAMES = {
    medicine: [f" {normalize(name)} " for name in names]
    for medicine, names in ALIASES.items()
}


def find_medicines(question):
    padded = f" {normalize(question)} "
    found = []
    for medicine, names in PADDED_NAMES.items():
        if any(name in padded for name in names):
            found.append(medicine)
    return found


def expand_question(question, medicines):
    if not medicines:
        return question
    return f"{question} ({', '.join(medicines)})"