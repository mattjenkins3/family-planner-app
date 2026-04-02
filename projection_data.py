"""Stored assumptions and source notes for the family cost projection app."""

from statistics import mean

AGE_BAND_REQUESTS = [
    {"label": "Years 0-1", "start": 0, "end": 1},
    {"label": "Years 2-3", "start": 2, "end": 3},
    {"label": "Years 4-6", "start": 4, "end": 6},
    {"label": "Years 7-11", "start": 7, "end": 11},
    {"label": "Years 12-15", "start": 12, "end": 15},
    {"label": "Years 16-18", "start": 16, "end": 18},
    {"label": "Years 18-22", "start": 18, "end": 22},
    {"label": "Years 22-30", "start": 22, "end": 30},
]

SOURCE_LIBRARY = [
    {
        "title": "MIT Living Wage Calculator county-level expense tables",
        "url": "https://livingwage.mit.edu/",
        "applies_to": "food, medical insurance, childcare/preschool defaults, adult support, local cost multipliers",
        "note": "Used the 2026 county expense tables for Denver, Summit, Cook, Travis, Hennepin, and Pulaski counties.",
    },
    {
        "title": "Care.com babysitter cost guides",
        "url": "https://www.care.com/cost/babysitters/denver-co",
        "applies_to": "babysitter defaults",
        "note": "Used city-specific April/March 2026 starting hourly rates for Denver, Breckenridge, Chicago, Austin, Minneapolis, and North Little Rock.",
    },
    {
        "title": "Care.com night nanny cost guides",
        "url": "https://www.care.com/cost/night-nannies/denver-co",
        "applies_to": "night nurse / night nanny defaults",
        "note": "Used city-specific 2026 night nanny rates where available; Summit County and Little Rock are inferred from nearby/state market relationships.",
    },
    {
        "title": "Care.com house cleaning cost guides",
        "url": "https://www.care.com/cost/house-cleaning/denver-co",
        "applies_to": "house cleaning defaults",
        "note": "Used March 2026 local house-cleaning hourly rates as the anchor and blended the missing locations using nearby market relationships.",
    },
    {
        "title": "Care.com mother's helper cost guides",
        "url": "https://www.care.com/cost/mothers-helpers/denver-co",
        "applies_to": "family assistant / mother's helper defaults",
        "note": "Used March 2026 local mother's-helper hourly rates where available and aligned the remaining locations to nearby market relationships.",
    },
    {
        "title": "College Board state public tuition table (via Florida Board of Governors PDF)",
        "url": "https://www.flbog.edu/wp-content/uploads/2025/11/College-Board-Charts-2025-26-in-state-table.pdf",
        "applies_to": "public university tuition defaults",
        "note": "Used 2025-26 resident public four-year tuition averages for Colorado, Illinois, Texas, Minnesota, and Arkansas.",
    },
    {
        "title": "CollegeTuitionCompare public 4-year college averages",
        "url": "https://www.collegetuitioncompare.com/statistics/cost-of-attendance/?level=4-year-colleges&type=public",
        "applies_to": "undergrad housing defaults and graduate-school anchor",
        "note": "Used the 2025 public four-year room-and-board average and public graduate tuition average.",
    },
    {
        "title": "CollegeTuitionCompare private 4-year college averages",
        "url": "https://www.collegetuitioncompare.com/statistics/cost-of-attendance/?level=4-year-colleges&type=private",
        "applies_to": "private university and graduate-school defaults",
        "note": "Used the 2025 private four-year tuition average, private room-and-board average, and private graduate tuition average.",
    },
    {
        "title": "Bankrate teen-driver insurance averages by state",
        "url": "https://www.bankrate.com/insurance/car/16-year-old/",
        "applies_to": "teen car insurance defaults",
        "note": "Used January 13, 2026 article values based on November 2025 rate data for a 16-year-old added to a parent policy.",
    },
    {
        "title": "Green Diaper Babies subscription packages",
        "url": "https://www.greendiaperbabies.com/",
        "applies_to": "cloth diaper service defaults",
        "note": "Anchored the cloth-diaper-service default to current Chicago-market full-service pricing and scaled by local cost multipliers.",
    },
    {
        "title": "Parents.com disposable diaper and cloth diaper estimates",
        "url": "https://www.parents.com/parenting/money/saving/save-money-and-build-a-diaper-stockpile/",
        "applies_to": "disposable diaper defaults",
        "note": "Used the 2,500-3,000 diaper first-year estimate and the article's annual cost range to anchor the disposable baseline.",
    },
    {
        "title": "BabyCenter baby costs and gear planning guide",
        "url": "https://www.babycenter.com/pregnancy/your-life/how-much-does-a-baby-cost_10399706",
        "applies_to": "child furniture and equipment defaults",
        "note": "Used current one-time gear guidance as the anchor, then added later furniture replacement assumptions for youth and teen beds.",
    },
    {
        "title": "EducationData average medical school cost",
        "url": "https://educationdata.org/average-cost-of-medical-school",
        "applies_to": "medical school defaults",
        "note": "Used the 2024-25 average medical school tuition, fees, and insurance figure.",
    },
    {
        "title": "CompareLawSchools 2025 tuition statistics",
        "url": "https://blog.comparelawschools.com/2025/05/2025-law-school-tuition-and-financial-aid.html",
        "applies_to": "law school defaults",
        "note": "Used the 2024-25 overall average annual law school tuition.",
    },
    {
        "title": "CollegeTuitionCompare 2025 tuition statistics",
        "url": "https://www.collegetuitioncompare.com/statistics/private/4-years-or-high/",
        "applies_to": "general graduate school defaults",
        "note": "Used public and private graduate tuition averages to anchor a blended annual graduate-school assumption.",
    },
    {
        "title": "ADA/Becker's Dental Review 2024-25 dental tuition summary",
        "url": "https://www.beckersdental.com/benchmarking/average-tuition-for-70-dental-schools-in-the-us/",
        "applies_to": "dental school defaults",
        "note": "Anchored the dental-school default to recent ADA-reported four-year tuition ranges and converted to an annual planning estimate.",
    },
    {
        "title": "The Diaper Society service pricing",
        "url": "https://thediapersociety.com/",
        "applies_to": "cloth diaper service cross-check",
        "note": "Used as a second market check for weekly full-service diaper pricing.",
    },
]

LOCATION_DATA = {
    "denver_co": {
        "label": "Denver, Colorado",
        "county": "Denver County, Colorado",
        "food_increment": 2112,
        "medical_increment": 2498,
        "housing_increment": 3933,
        "transport_increment": 2138,
        "childcare_annual": 22370,
        "one_adult_food": 4779,
        "one_adult_housing": 19291,
        "one_adult_transport": 7116,
        "one_adult_medical": 3199,
        "babysitter_hourly": 22.82,
        "night_nanny_hourly": 24.36,
        "public_university_tuition": 13711,
        "teen_car_insurance_annual": 6571,
    },
    "summit_co": {
        "label": "Summit County, Colorado",
        "county": "Summit County, Colorado",
        "food_increment": 2448,
        "medical_increment": 3539,
        "housing_increment": 7080,
        "transport_increment": 2973,
        "childcare_annual": 21346,
        "one_adult_food": 5538,
        "one_adult_housing": 20517,
        "one_adult_transport": 9892,
        "one_adult_medical": 3997,
        "babysitter_hourly": 23.96,
        "night_nanny_hourly": 25.58,
        "public_university_tuition": 13711,
        "teen_car_insurance_annual": 6571,
    },
    "chicago_il": {
        "label": "Chicago, Illinois",
        "county": "Cook County, Illinois",
        "food_increment": 2086,
        "medical_increment": 2270,
        "housing_increment": 2352,
        "transport_increment": 2167,
        "childcare_annual": 13145,
        "one_adult_food": 4720,
        "one_adult_housing": 17405,
        "one_adult_transport": 7211,
        "one_adult_medical": 3594,
        "babysitter_hourly": 21.19,
        "night_nanny_hourly": 22.35,
        "public_university_tuition": 15677,
        "teen_car_insurance_annual": 5231,
    },
    "austin_tx": {
        "label": "Austin, Texas",
        "county": "Travis County, Texas",
        "food_increment": 1838,
        "medical_increment": 2532,
        "housing_increment": 3583,
        "transport_increment": 2544,
        "childcare_annual": 12786,
        "one_adult_food": 4159,
        "one_adult_housing": 18213,
        "one_adult_transport": 8465,
        "one_adult_medical": 3075,
        "babysitter_hourly": 21.58,
        "night_nanny_hourly": 24.80,
        "public_university_tuition": 11258,
        "teen_car_insurance_annual": 5269,
    },
    "minneapolis_mn": {
        "label": "Minneapolis, Minnesota",
        "county": "Hennepin County, Minnesota",
        "food_increment": 2292,
        "medical_increment": 2511,
        "housing_increment": 3757,
        "transport_increment": 2390,
        "childcare_annual": 20767,
        "one_adult_food": 5188,
        "one_adult_housing": 15348,
        "one_adult_transport": 7954,
        "one_adult_medical": 3443,
        "babysitter_hourly": 19.76,
        "night_nanny_hourly": 21.10,
        "public_university_tuition": 14728,
        "teen_car_insurance_annual": 5339,
    },
    "little_rock_ar": {
        "label": "Little Rock, Arkansas",
        "county": "Pulaski County, Arkansas",
        "food_increment": 1854,
        "medical_increment": 1429,
        "housing_increment": 1966,
        "transport_increment": 2645,
        "childcare_annual": 10824,
        "one_adult_food": 4195,
        "one_adult_housing": 12239,
        "one_adult_transport": 8802,
        "one_adult_medical": 3241,
        "babysitter_hourly": 16.92,
        "night_nanny_hourly": 18.07,
        "public_university_tuition": 10505,
        "teen_car_insurance_annual": 4753,
    },
}

PUBLIC_UNDERGRAD_ROOM_BOARD = 12704
PRIVATE_UNDERGRAD_TUITION = 31309
PRIVATE_UNDERGRAD_ROOM_BOARD = 12838
AVERAGE_GRADUATE_TUITION = 16623
MEDICAL_SCHOOL_TUITION = 59720
DENTAL_SCHOOL_TUITION = 67000
LAW_SCHOOL_TUITION = 50983
VETERINARY_SCHOOL_TUITION = 48400

FOOD_STAGE_MULTIPLIERS = [
    (0, 2, 0.80),
    (2, 4, 0.92),
    (4, 7, 1.00),
    (7, 12, 1.16),
    (12, 16, 1.32),
    (16, 19, 1.48),
    (19, 23, 1.28),
    (23, 31, 0.72),
]

MEDICAL_STAGE_MULTIPLIERS = [
    (0, 2, 1.12),
    (2, 12, 1.00),
    (12, 19, 1.05),
    (19, 27, 1.18),
    (27, 31, 1.28),
]

CLOTHING_STAGE_AMOUNTS = [
    (0, 2, 350),
    (2, 4, 420),
    (4, 7, 520),
    (7, 12, 650),
    (12, 16, 820),
    (16, 19, 980),
    (19, 23, 880),
]

TOY_STAGE_AMOUNTS = [
    (0, 2, 400),
    (2, 4, 650),
    (4, 7, 700),
    (7, 12, 520),
    (12, 16, 250),
    (16, 19, 75),
]


def _average(field: str) -> float:
    return mean(location[field] for location in LOCATION_DATA.values())


AVG_FOOD_INCREMENT = _average("food_increment")
AVG_HOUSING_INCREMENT = _average("housing_increment")


def build_location_defaults(location_key: str) -> dict:
    """Return derived defaults tailored to a selected location."""

    location = LOCATION_DATA[location_key]
    consumer_multiplier = (
        (location["food_increment"] / AVG_FOOD_INCREMENT)
        + (location["housing_increment"] / AVG_HOUSING_INCREMENT)
    ) / 2

    cloth_service_weekly = round(max(35.0, 40.0 * consumer_multiplier), 2)
    disposable_monthly = round((700.0 * consumer_multiplier) / 12.0, 2)
    travel_cost_per_trip = round(900.0 * consumer_multiplier, 0)
    sports_annual = round(1200.0 * consumer_multiplier, 0)
    hobby_annual = round(3000.0 * consumer_multiplier, 0)
    house_cleaning_hourly = round(location["babysitter_hourly"] + 1.25, 2)
    family_assistant_hourly = round(location["babysitter_hourly"] + 0.25, 2)
    pregnancy_birth_cost = round(5500.0 * consumer_multiplier, 0)
    formula_monthly = round(225.0 * consumer_multiplier, 0)
    school_supplies_annual = round(450.0 * consumer_multiplier, 0)
    phone_annual = round(900.0 * consumer_multiplier, 0)
    camps_annual = round(1800.0 * consumer_multiplier, 0)
    tutoring_annual = round(3000.0 * consumer_multiplier, 0)
    test_prep_annual = round(2000.0 * consumer_multiplier, 0)
    child_furniture_equipment_cost = round(2400.0 * consumer_multiplier, 0)
    adult_housing_support = round(location["one_adult_housing"] / 12.0, 0)
    adult_stipend = round(
        (location["one_adult_food"] + (0.5 * location["one_adult_transport"])) / 12.0,
        0,
    )

    return {
        "consumer_multiplier": consumer_multiplier,
        "cloth_service_weekly": cloth_service_weekly,
        "disposable_monthly": disposable_monthly,
        "food_annual": location["food_increment"],
        "medical_annual": location["medical_increment"],
        "preschool_annual": location["childcare_annual"],
        "pregnancy_birth_cost": pregnancy_birth_cost,
        "formula_monthly": formula_monthly,
        "child_furniture_equipment_cost": child_furniture_equipment_cost,
        "babysitter_hourly": location["babysitter_hourly"],
        "house_cleaning_hourly": house_cleaning_hourly,
        "family_assistant_hourly": family_assistant_hourly,
        "night_nanny_hourly": location["night_nanny_hourly"],
        "public_university_tuition": location["public_university_tuition"],
        "private_university_tuition": PRIVATE_UNDERGRAD_TUITION,
        "undergrad_room_board": PUBLIC_UNDERGRAD_ROOM_BOARD,
        "teen_car_insurance_annual": location["teen_car_insurance_annual"],
        "graduate_school_annual": AVERAGE_GRADUATE_TUITION,
        "medical_school_annual": MEDICAL_SCHOOL_TUITION,
        "dental_school_annual": DENTAL_SCHOOL_TUITION,
        "law_school_annual": LAW_SCHOOL_TUITION,
        "veterinary_school_annual": VETERINARY_SCHOOL_TUITION,
        "adult_housing_support_monthly": adult_housing_support,
        "adult_stipend_monthly": adult_stipend,
        "travel_cost_per_trip": travel_cost_per_trip,
        "sports_annual": sports_annual,
        "hobby_annual": hobby_annual,
        "school_supplies_annual": school_supplies_annual,
        "phone_annual": phone_annual,
        "camps_annual": camps_annual,
        "tutoring_annual": tutoring_annual,
        "test_prep_annual": test_prep_annual,
    }
