# Real job list. It is loaded into the database ONCE (when JOBS_SEED_VERSION changes).
# After that, add/delete jobs from the admin panel inside the bot.
# Row format: (category, title, company, location, type, salary, details)
# No deadlines and no apply links are stored on purpose: people apply through the bot.
JOBS_SEED_VERSION = "3"

SAL_BANK = "30,000 – 40,000 birr"
SAL_NGO = "45,000 – 60,000 birr"
SAL_TELECOM = "35,000 – 50,000 birr"
NEG = "Negotiable"
ANON = "Confidential employer"


def rows(cat, company, titles, salary, loc="Ethiopia", typ="Full-time", details=""):
    return [(cat, x, company, loc, typ, salary, details) for x in titles]


def ag(cat, title, salary, details, loc="Addis Ababa", typ="Full-time"):
    return (cat, title, ANON, loc, typ, salary, details)


FRESH = "(fresh graduates encouraged)"

JOBS = (
    # ---------------- Telecom ----------------
    rows("Telecom", "Wavelet Engineering PLC", ["Environmental Health and Safety (EHS) Supervisor"], SAL_TELECOM, "Addis Ababa",
         details="B.Sc. in Environmental Science or Occupational Health and Safety · 0–1 year experience " + FRESH)
    + rows("Telecom", "Wavelet Engineering PLC", ["Junior Human Resource Officer"], SAL_TELECOM, "Addis Ababa",
           details="Bachelor's in Management, Human Resource or related field (CGPA above 3.00) · 0–1 year " + FRESH)
    + rows("Telecom", "Wavelet Engineering PLC", ["Junior Accountant"], SAL_TELECOM, "Addis Ababa",
           details="Bachelor's in Accounting (CGPA above 3.00) · 0–1 year " + FRESH)

    # ---------------- Bank ----------------
    + rows("Bank", "VisionFund Microfinance", ["Senior Corporate Customer Relationship Officer",
                                               "Corporate Customer Relationship Officer"], SAL_BANK)
    + rows("Bank", "Hijra Bank", ["Manager, District Operation", "Branch Manager", "Branch Operation Supervisor",
                                  "Senior Customer Service Officer", "Customer Service Officer II"], SAL_BANK,
           details="IFB training certification is an advantage")
    + rows("Bank", "OMO Bank", ["IT Security Officer I", "Application Developer Officer II",
                                "System Administrator Officer II", "Application Developer Officer III",
                                "Senior Application Development Officer"], SAL_BANK)
    + rows("Bank", "Siket Bank", ["Trainee Banker IFB", "Contact Center Officer", "KYC Officer", "Senior Auto Mechanic",
                                  "Senior Electrician", "Digital Banking Officer", "Digital Banking Operation Officer",
                                  "Digital Banking & Interfacing Officer", "Senior Software Developer",
                                  "Senior Computing Infrastructure Engineer"], SAL_BANK)
    + rows("Bank", "Amhara Bank", ["Director, Financial Analysis & Reporting", "Manager, Financial Reporting & Budget Control",
                                   "Manager, Fund Management", "Manager, Regulatory Compliance & ESG", "Branch Manager Grade-I",
                                   "Senior Liquidity and Market Risk Analyst", "Senior IT & Digital Risk Officer",
                                   "Senior Legal Advisor", "IT & Digital Risk Officer", "Liquidity & Market Risk Analyst",
                                   "Regulatory Compliance & ESG Officer", "Administrative Assistant",
                                   "Junior Facility Management Officer", "Junior Contact Center Officer",
                                   "Junior Capital Market & Investor Relations Officer"], SAL_BANK)
    + rows("Bank", "Amhara Bank", ["Customer Service Officer-I", "Information Technology Trainee Officer-I"], SAL_BANK,
           details="Fresh graduates")
    + rows("Bank", "Gadaa Bank", ["Management Trainee", "Trainee Banker", "IT Trainee"], SAL_BANK)
    + rows("Bank", "Awash Bank", ["Manager – Office Engineering Division", "Principal – System Administrator, Online Banking",
                                  "Principal – Social Media and Digital Marketing Officer",
                                  "Senior – System Administrator, Online Banking",
                                  "Senior – Environmental, Social and Governance Officer",
                                  "Senior – Business Intelligence and Analytics Officer"], SAL_BANK)
    + [("Bank", "Branch Manager III", "Standard Insurance S.C.", "Hawassa", "Permanent", SAL_BANK, "Insurance company"),
       ("Bank", "Underwriting Officer II", "Standard Insurance S.C.", "Hawassa", "Permanent", SAL_BANK, "Insurance company"),
       ("Bank", "Secretary Cashier", "Standard Insurance S.C.", "Hawassa & Adama", "Permanent", SAL_BANK, "Insurance company"),
       ("Bank", "Senior Planning Officer", "Standard Insurance S.C.", "Addis Ababa", "Permanent", SAL_BANK, "Insurance company"),
       ("Bank", "Marketing Officer II", "Standard Insurance S.C.", "Addis Ababa", "Permanent", SAL_BANK, "Insurance company")]
    + [("Bank", "Grade I Branch Manager", "Tsedey Bank S.C", "Jigjiga, Modjo, Harar, Assela, Dire Dawa", "Full-time", SAL_BANK,
        "Re-advertised")]
    + rows("Bank", "Tsedey Bank S.C", ["Principal Legal Officer", "Senior Debt Recovery Officer",
                                       "Senior Credit Relationship Management Officer (Corporate)",
                                       "Senior Credit Analysis & Appraisal (Corporate)",
                                       "Senior Performance Management & Reward Officer",
                                       "Senior Training & Development Officer", "Senior Recruitment and Selection Officer",
                                       "Senior HC Administration Officer", "Debt Recovery Officer II",
                                       "General Maintenance Technician II", "Lift & Escalator Engineer I"], SAL_BANK)
    + rows("Bank", "Tsedey Bank S.C", ["Senior Compliance Management Officer", "Senior Risk Management Officer",
                                       "Corporate Credit Relationship Management Officer II", "Compliance Management Officer II",
                                       "Risk Management Officer II", "Electrician"], SAL_BANK, details="Re-advertised")
    + rows("Bank", "Bank (name not shown)", ["Manager – Graphics and Documentation Division"], SAL_BANK, "Addis Ababa",
           details="BA in Graphic Design, Visual Communication, Fine Arts, IT or related · 10+ years experience (3+ in a supervisory role)")
    + rows("Bank", ANON, ["Attorney I"], SAL_BANK, "Addis Ababa")

    # ---------------- NGO ----------------
    + rows("NGO", "German Red Cross (GRC)", ["Head of Office (M/F/D)"], SAL_NGO)
    + rows("NGO", ANON, ["GCR Advisor (Global Compact on Refugees)"], SAL_NGO)
    + rows("NGO", "Mekdim Ethiopia National Association (MENA)", ["Capacity Building Specialist", "Economic Strengthening Specialist"],
           SAL_NGO, "Adama, Oromia", details="SICHRO community HIV project · frequent travel to project sites")
    + rows("NGO", "MSIE Specialty Centre", ["Anesthetist"], SAL_NGO)
    + rows("NGO", "MSI Ethiopia Reproductive Choices", ["Mobile Health and Nutrition Midwifery"], SAL_NGO)
    + rows("NGO", "Norwegian Refugee Council (NRC)", ["Education Project Manager"], SAL_NGO, "Jigjiga, Somali Region",
           details="Strong background in education programme management")
    + [ag("NGO", "NGO Jobs (all fields)", "18,000 – 60,000 birr", "Grade 12/Diploma/Degree · Experience from 0 years · 16 openings"),
       ag("NGO", "NGO Jobs (all fields)", "35,000 – 45,000 birr", "Degree/Diploma · No experience · Male/Female"),
       ag("NGO", "NGO Case Officer", "17,000 birr", "Grade 10–12/Diploma · No experience · Male/Female"),
       ag("NGO", "NGO Case Officer", NEG, "Grade 8 · No experience · Male"),
       ag("NGO", "NGO Receptionist", "15,000 birr", "Grade 12+ with certificate/Diploma/Degree · No experience · 5 openings")]

    # ---------------- Engineering & Construction ----------------
    + [ag("Engineering & Construction", "Engineer (all fields)", "20,000 – 35,000 birr", "Degree/Master's · No experience"),
       ag("Engineering & Construction", "Engineer", "Attractive (negotiable)", "Degree · 3+ years experience · 12 openings"),
       ("Engineering & Construction", "57 positions: engineering, finance, HR, mechanics, machine operators",
        "Kende General Contractor (BKGC)", "Addis Ababa (Gode–Hargele Road Project)", "Full-time", NEG, "Many positions open at once")]
    + rows("Engineering & Construction", "Gutema Firisa Construction",
           ["Tools Keeper", "Tyre Man Assistant", "Quality Assurance Engineer", "Contract Administration Engineer",
            "Contract Administration & Quality Assurance Section", "Tendering Engineer", "Structure Foreman",
            "Earthwork Foreman", "Superintendent", "Senior Tyre Man", "Construction Engineer (Road)", "Office Engineer"], NEG)

    # ---------------- Health ----------------
    + [ag("Health", "Health Officer / Nurse / Laboratory", NEG, "Degree/Diploma · Experience from 0 years"),
       ag("Health", "Nurse (NGO)", "15,000 – 25,000 birr", "Diploma/Degree · 0–2 years · Male/Female · 12 openings"),
       ("Health", "450+ positions (hospital and health roles)", "OASIS General Hospital (Gesan Health Service PLC)",
        "Addis Ababa (Bethel)", "Full-time", "Per hospital scale", "No experience required")]

    # ---------------- Education ----------------
    + [("Education", "109+ positions: Mathematics, Civics, Amharic, Nursing, Computer Science, Engineering, Law, Economics, Accounting and more",
        "Injibara University", "Injibara", "Full-time", "Per university scale", "Bachelor's / Master's / PhD · No experience required"),
       ("Education", "Teachers (several subjects)", "Addis Ababa City Education Bureau", "Addis Ababa", "Full-time",
        "Per government scale", "Schools include Tikur Anbessa and Yekatit 23")]

    # ---------------- Government ----------------
    + [("Government", "29 positions: IT, management, accounting, sport science and more", "Institute of Ethiopian Standards",
        "Ethiopia", "Full-time", "Per government scale", "Experience from 0 to 9 years depending on the position"),
       ("Government", "17 positions", "Addis Ababa City Transport Bureau", "Addis Ababa", "Full-time", "Per government scale", "")]

    # ---------------- Sales & Marketing ----------------
    + [ag("Sales & Marketing", "Marketing Manager / Marketer", "15,000 – 30,000 birr", "Degree/Diploma · 0–3 years"),
       ag("Sales & Marketing", "Marketing Management Officer", "14,000 birr", "Diploma/Degree · No experience · Female"),
       ag("Sales & Marketing", "Real Estate Sales", "15,000 birr + commission", "Degree/Diploma/Grade 10 · No experience · 20 openings"),
       ag("Sales & Marketing", "Sales Worker", "12,000 birr +", "Grade 8+ · Experienced · Male/Female"),
       ag("Sales & Marketing", "Sales (furniture / mobile / boutique)", "8,500 – 10,500 birr", "Grade 10/Diploma · No experience · Male/Female"),
       ag("Sales & Marketing", "Sales – Furniture House", "7,500 birr + commission", "0–1 year experience · Female"),
       ag("Sales & Marketing", "Car Sales & Marketing", "15,000 birr + commission", "Grade 10 to degree · No experience · Male/Female"),
       ag("Sales & Marketing", "Sales on Vehicle", "14,500 birr + commission", "Grade 10/Diploma/Degree · No experience"),
       ag("Sales & Marketing", "Sales / Advertising", "15,000 birr + commission", "Grade 10/12/Diploma · No experience · 4 openings"),
       ag("Sales & Marketing", "Water Sales (on vehicle)", "11,000 birr", "Grade 8+ · No experience"),
       ag("Sales & Marketing", "Water Sales & Vehicle Distribution", "13,000 birr +", "Grade 10/Diploma · No experience · Male/Female")]

    # ---------------- Admin & Office ----------------
    + [ag("Admin & Office", "Case Officer / Messenger", "16,500 birr + transport", "Grade 8+ · No experience · Male/Female · 17 openings"),
       ag("Admin & Office", "Case Officer", "13,500 birr + transport", "Grade 8 · No experience"),
       ag("Admin & Office", "Case Officer (organization / agency)", "13,500 birr", "Grade 8–12 · No experience"),
       ag("Admin & Office", "Secretary", "12,000 – 20,000 birr", "Degree/Diploma/Level · 0–1 year experience"),
       ag("Admin & Office", "Store Keeper / Purchaser", "10,000 – 16,000 birr", "Degree/Diploma · 0–2 years · Male/Female"),
       ag("Admin & Office", "Store Keeper", NEG, "Grade 10/Diploma/Degree · No experience"),
       ag("Admin & Office", "Telephone Operator", "13,000 – 17,000 birr", "Grade 8 · No experience"),
       ag("Admin & Office", "Telephone Operator (organization / agency)", "15,000 birr", "Grade 10–12 · No experience · Male/Female"),
       ag("Admin & Office", "Embassy Operator", "14,500 birr", "Grade 10–12+ · No experience · Male/Female"),
       ag("Admin & Office", "Call Receiver (Call Center)", "14,000 birr", "Grade 10/12 · No experience · Male/Female · 10 openings"),
       ag("Admin & Office", "Registration & Information Management Officer", "17,500 birr", "Diploma/Degree · 0–1 year · Male/Female"),
       ag("Admin & Office", "Accountant", "17,000 birr", "Degree/Diploma · No experience · Male/Female"),
       ag("Admin & Office", "Accounting / Marketing / Management", "15,000 – 30,000 birr", "Diploma/Degree · Experience from 0 years"),
       ag("Admin & Office", "Pure Management Officer", "15,000 birr", "Diploma/Degree · No experience · Male/Female"),
       ag("Admin & Office", "Data Encoder", "13,500 birr", "Grade 12+ with certificate/Diploma/Degree · No experience · Male/Female")]

    # ---------------- Transport & Delivery ----------------
    + [ag("Transport & Delivery", "Motorcycle Rider", "12,000 – 17,000 birr", "Grade 8+ · No experience · Male · 20 openings"),
       ag("Transport & Delivery", "Driver (license level 1–2)", "15,000 – 25,000 birr", "Driving license required · Experience from 0 years"),
       ag("Transport & Delivery", "Bus Ticketer", "12,000 birr", "Grade 8+ · No experience · Male/Female")]

    # ---------------- Hospitality ----------------
    + [ag("Hospitality", "Hostess", "15,000 – 20,000 birr", "Grade 10 to degree · No experience · Female · 12 openings"),
       ag("Hospitality", "Receptionist (hotel / organization)", "14,000 birr", "Male/Female")]

    # ---------------- Factory & General Labor ----------------
    + [ag("Factory & Labor", "Loader / Unloader (factory, supermarket, furniture)", "10,500 birr +", "Grade 8+ · No experience · Male · 20 openings"),
       ag("Factory & Labor", "Garment Factory Worker (sewing)", NEG, "Grade 8+ · Skilled · Male/Female · 30 openings"),
       ag("Factory & Labor", "Factory Multipurpose Worker", "10,500 birr + allowance + service transport", "No education or experience required · Male/Female"),
       ag("Factory & Labor", "Sponge Factory – Packing & Arranging", "13,000 birr +", "Grade 8+ · No experience · Male/Female · 50 openings"),
       ag("Factory & Labor", "Packaging Worker (drinks, beer, paper, paint, plastic, milk, coffee)", "12,000 – 15,000 birr", "Can read and write · No experience"),
       ag("Factory & Labor", "Soft Drink Factory Worker", "15,000 birr", "No education required · No experience"),
       ag("Factory & Labor", "Paint Factory Worker", "14,000 birr +", "Can read and write · No experience"),
       ag("Factory & Labor", "Plastic & Paint Factory Worker", "12,500 birr", "Grade 10+ · No experience · Male/Female"),
       ag("Factory & Labor", "Paper Factory Worker", "15,000 birr", "Grade 12+ with certificate/Diploma/Degree · No experience · 5 openings"),
       ag("Factory & Labor", "Tissue (Soft) Factory Worker", "13,000 birr", "Grade 10–12 · No experience · Male/Female"),
       ag("Factory & Labor", "Sales & Loader / Unloader", "10,000 – 15,000 birr", "Grade 8 · No experience")]

    # ---------------- Other Jobs ----------------
    + [ag("Other Jobs", "Cleaner", "5,000 – 10,000 birr", "Grade 8/10 · 0–2 years experience"),
       ag("Other Jobs", "Furniture Specialist", NEG, "Grade 8+ · Experienced · Male"),
       ag("Other Jobs", "Mechanic / Technician", "10,000 birr +", "Grade 8/10 · 1 year experience"),
       ag("Other Jobs", "Fashion Designer / Sewing", NEG, "No experience needed"),
       ag("Other Jobs", "Multipurpose Worker", "8,500 birr", "Above grade 10 · No experience · Male"),
       ag("Other Jobs", "General Worker (multipurpose)", "12,000 birr", "No education required · No experience")]
)


# ---------- locations ----------
LOC_BANK = "All regions of Ethiopia"
LOC_NGO = "Addis Ababa, Adama, Hawassa, Bahir Dar, Semera"
LOC_AA = "Addis Ababa"


def _fix_location(row):
    cat, title, company, loc, typ, salary, details = row
    if cat == "Bank":                       # bank jobs: all regions
        if loc not in ("Ethiopia", "Addis Ababa"):
            details = " · ".join(x for x in (details, "Branch/office: " + loc) if x)
        loc = LOC_BANK
    elif cat == "NGO":                      # NGO jobs: only these cities (specific project towns are kept)
        if loc in ("Ethiopia", "Addis Ababa"):
            loc = LOC_NGO
    elif loc == "Ethiopia":                 # everything else: Addis Ababa
        loc = LOC_AA
    return (cat, title, company, loc, typ, salary, details)


JOBS = [_fix_location(r) for r in JOBS]
