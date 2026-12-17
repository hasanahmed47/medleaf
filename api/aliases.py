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
}

WORD = re.compile(r"[a-z0-9]+")


def find_medicines(question):
    words = set(WORD.findall(question.lower()))
    found = []
    for medicine, names in ALIASES.items():
        if any(name in words for name in names):
            found.append(medicine)
    return found


def expand_question(question, medicines):
    if not medicines:
        return question
    return f"{question} ({', '.join(medicines)})"