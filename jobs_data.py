# UN jobs in Ethiopia, copied from unvacancies.org listings on 11 Dec 2026. Verify before applying.
# Row: (region/city, title, agency, type, salary/grade, deadline, details, link)
JOBS_SEED_VERSION = "4"
U = "https://unvacancies.org/jobs/"
NS = "Not stated"
ADD, GON, JIJ, SEM = "Addis Ababa", "Gondar (Amhara)", "Jijiga (Somali)", "Semera (Afar)"
NAT = "Ethiopian nationals only"


def intern(city, ref, day):
    return (city, "Partnerships and Innovations Intern", "UNHCR", "Internship", NS, f"2026-12-{day}",
            "", U + "partnerships-and-innovations-intern-" + ref)


JOBS = [
    ("Ethiopia (city not stated)", "People and Culture Associate (6 months)", "UNICEF", "Temporary", "Grade G-6", "2026-12-17", "Locally recruited", U + "people-and-culture-associate-g-6-ta-6-months-00139718-addis-ababa-ethiopia-esar-F-597496"),
    (ADD, "ICT support: network maintenance and upgrade", "ECA", "Internship", NS, "2026-12-16", "", U + "ict-support-in-it-network-maintenance-and-upgrade-works-A-289733"),
    (ADD, "Project Assistant, Investment Readiness (4 posts)", "UNDP", "NPSA", "Grade NPSA-4", "2026-12-16", NAT, U + "project-assistant-investment-readiness-ifl-four-positions-open-to-all-applicants-DP-38344"),
    ("Hawassa (Sidama)", "Information Management Officer", "UNV", "National UN Volunteer", NS, "2026-12-22", "", U + "information-management-officer-21274634"),
    (ADD, "National Consultant: Final Report Writing", "UNDP", "Consultancy", NS, "2026-12-18", NAT, U + "national-ic-to-support-final-report-writing-and-synthesis-re-advertised-IC-52422"),
    intern(GON, "R2670120", 19), intern(GON, "R2670121", 20),
    intern("Melkadida (Somali)", "R2670119", 19), intern(JIJ, "R2670118", 19),
    intern(SEM, "R2670116", 19), intern(SEM, "R2670117", 19),
    intern(ADD, "R2670111", 19), intern(ADD, "R2670114", 20), intern(ADD, "R2670112", 20),
    intern("Asosa (Benishangul-Gumuz)", "R2670103", 19),
    (ADD, "Economic Affairs Officer", "ECA", "Staff", "Grade P-4", "2026-12-17", "", U + "economic-affairs-officer-A-286388"),
    (ADD, "Special Assistant, Administration", "ECA", "Staff", "Grade P-3", "2027-01-01", "", U + "special-assistant-administration-special-assistant-to-the-deputy-executive-secretary-for-programme-s-A-289201"),
    (ADD, "Human Resources Officer", "ECA", "Staff", "Grade NO-C", "2026-12-17", NAT, U + "human-resources-officer-A-289731"),
    (ADD, "Gender and Management Support, RESIslands", "ECA", "Consultancy", NS, "2026-12-14", "", U + "gender-and-management-support-to-resislands-initiative-A-289526"),
    (ADD, "Chief of Section, Economic Affairs", "ECA", "Staff", "Grade P-5", "2026-12-31", "", U + "chief-of-section-economic-affairs-A-289117"),
]

# More UN listings seen on 11 Dec 2026
L = "https://unvacancies.org/jobs/location/addis-ababa"
A = "https://www.unjobsapp.org/country/42/ethiopia"
JOBS += [
    ("Ethiopia (city not stated)", "HR Communications and Multimedia Support", "UNV", "UN Volunteer", NS, "2026-12-22", "", A),
    ("Ethiopia (city not stated)", "Graphic Design of UNESCO Reports", "UNESCO", "UN Volunteer", NS, "2026-12-18", "", A),
    (ADD, "Lead Engineer (Electrical)", "UNOPS", "LICA", "Grade LICA-10", "2026-12-13", "Locally recruited", L),
    (ADD, "Health Manager (MNCH and PHC)", "UNICEF", "Staff", "Grade P-4", "2026-12-18", "", L),
    (ADD, "Nurse", "ECA", "Staff", "Grade G-6", "2026-12-19", "Locally recruited", L),
]

# Owner's salary estimates (NOT official UN pay). Interns stay "Not stated".
BY_GRADE = {"G-6": 75000, "NPSA-4": 72000, "NO-C": 130000, "LICA-10": 120000,
            "P-3": 150000, "P-4": 175000, "P-5": 200000}
BY_TYPE = {"Consultancy": 80000, "National UN Volunteer": 70000, "UN Volunteer": 58000, "Temporary": 75000}


def estimate(row):
    n = BY_GRADE.get(row[4].replace("Grade ", "")) or BY_TYPE.get(row[3])
    if row[3] == "Internship" or not n:
        return row
    grade = "" if row[4] == NS else f" · {row[4]}"
    return row[:4] + (f"about {n:,} birr (our estimate, not official){grade}",) + row[5:]


JOBS = [estimate(r) for r in JOBS]
JOBS_SEED_VERSION = "5"

# From the owner's unjobs.org screenshots (no deadlines shown)
SRC = "https://unjobs.org (Addis Ababa list)"
SENIOR = ("Senior", "Chief", "Director", "Head", "Lead", "Manager", "Advisor", "Principal")


def shot(group, org, titles):
    for title in titles.split(";"):
        n = 150000 if any(w in title for w in SENIOR) else 80000
        JOBS.append((group, title.strip(), org, "See vacancy",
                     f"about {n:,} birr (our estimate, not official)", "-", "Confirm it is still open", SRC))


shot(ADD, "UNECA", "Chief of Unit, Finance;Chief of Section, African Climate Policy;Chief of Administration")
G = "NGO - Addis Ababa"
for org, titles in [
    ("Save the Children", "MEAL Coordinator;Economic Empowerment Officer;RMNCH Zonal Coordinator"),
    ("Management Sciences for Health", "Senior TB Laboratory Advisor;Regional M&E Advisor"),
    ("Norwegian Refugee Council", "Grants Manager"),
    ("ILRI", "MSc Graduate Fellowship (RESTORE);Youth Enterprise Development and Inclusive Finance Specialist"),
    ("Global Green Growth Institute", "Climate Finance Senior Officer / Project Manager"),
    ("Catholic Relief Services", "Human Resources Officer;Program Manager II - Emergency"),
    ("Danish Refugee Council", "MEAL Officer (Roving)"),
    ("CBM", "Programme Officer"),
    ("Fika", "Program IT Coordinator"),
    ("MasterCard Foundation", "Head, People and Culture Business Partner"),
    ("Innovations for Poverty Action", "Country Director"),
    ("ITDP", "Senior Program Lead, STEP East Africa"),
    ("PATH", "MEAL and Research Manager (IIH);Project Director (IIH)"),
    ("Mercy Corps", "Safety and Security Coordinator;Market System Development Advisor"),
    ("MicroSave Consulting", "Senior Manager, Inclusive Financial Ecosystems;Assistant Manager, Inclusive Financial Ecosystems"),
    ("Solidaridad Network", "Project Officer - Coffee"),
    ("TechnoServe", "Associate Business Advisor"),
    ("Oxford Policy Management", "Principal Consultant, Climate and Health"),
    ("Employer listed as ETH", "Senior Manager, Grants and Finance;Technical Manager;Technical Senior Manager, Maternal and Child Health;Senior Project Manager"),
]:
    shot(G, org, titles)
shot("NGO - Oromia/Jimma", "PATH", "Regional Clinical Officer, REACH Malaria")
JOBS_SEED_VERSION = "6"

# Short salary label, plus TYPICAL education level (not copied from each vacancy)
def finish(r):
    title, kind, salary = r[1], r[3], r[4]
    salary = salary.replace("about ", "Est. ").replace(" (our estimate, not official)", "")
    if kind == "Internship":
        edu = "University student or recent graduate"
    elif title == "Nurse":
        edu = "Nursing qualification"
    elif "Fellowship" in title:
        edu = "MSc student"
    elif any(g in salary for g in ("P-3", "P-4", "P-5", "NO-C")) or title.startswith(("Chief", "Country Director")):
        edu = "Master's degree (or Bachelor's plus more experience)"
    elif "G-6" in salary:
        edu = "High school diploma plus experience"
    elif any(w in title for w in SENIOR):
        edu = "Bachelor's or Master's degree"
    else:
        edu = "Bachelor's degree"
    details = f"🎓 Education (typical, check the vacancy): {edu}" + (f"\n{r[6]}" if r[6] else "")
    return r[:4] + (salary, r[5], details, r[7])


JOBS = [finish(r) for r in JOBS]
JOBS_SEED_VERSION = "7"


# Owner's rule: education label follows the salary band
def label(r):
    if r[3] == "Internship":
        return r
    n = int("".join(c for c in r[4].split(" birr")[0] if c.isdigit()) or 0)
    if not n:
        return r
    edu = ("Master's degree" if n > 100000 else
           "Bachelor's degree, more than 2 years' experience" if n > 60000 else
           "Bachelor's degree, no experience")
    rest = r[6].split("\n")[1:]
    return r[:6] + ("\n".join([f"🎓 Education: {edu}"] + rest), r[7])


JOBS = [label(r) for r in JOBS]
JOBS = [r[:6] + (r[6].replace("Education (typical, check the vacancy)", "Education"), r[7]) for r in JOBS]
JOBS_SEED_VERSION = "8"
