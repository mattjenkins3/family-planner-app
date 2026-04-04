"""Streamlit app for projecting the long-term cost of adding children to a family."""

from collections import OrderedDict

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from projection_data import (
    AGE_BAND_REQUESTS,
    CLOTHING_STAGE_AMOUNTS,
    FOOD_STAGE_MULTIPLIERS,
    LOCATION_DATA,
    MEDICAL_STAGE_MULTIPLIERS,
    PRIVATE_UNDERGRAD_ROOM_BOARD,
    SOURCE_LIBRARY,
    TOY_STAGE_AMOUNTS,
    build_location_defaults,
)

APP_TITLE = "Family Cost Projection Studio"
PER_CHILD_HORIZON = 31  # Ages 0-30 inclusive.
TIP_JAR_ETH_ADDRESS = "0xc0ffee1234beefbabe56789abcdef01234567890"
ACTIVE_PRESET_SESSION_KEY = "active_preset_name"
SETUP_WIDGET_KEYS = {
    "location_key": "setup_location_key",
    "children_count": "setup_children_count",
    "spacing_years": "setup_spacing_years",
    "inflation_rate_percent": "setup_inflation_rate_percent",
    "education_premium_percent": "setup_education_premium_percent",
    "display_mode": "setup_display_mode",
}
CHART_TEXT_COLOR = "#e5edf6"
CHART_GRID_COLOR = "rgba(148, 163, 184, 0.18)"
CHART_COLOR_SEQUENCE = [
    "#2dd4bf",
    "#38bdf8",
    "#f59e0b",
    "#f97316",
    "#ef4444",
    "#84cc16",
    "#14b8a6",
    "#eab308",
]

CATEGORY_GROUPS = OrderedDict(
    {
        "Early care": [
            "pregnancy_birth",
            "child_furniture_equipment",
            "formula_feeding",
            "diapers_cloth_service",
            "diapers_disposable",
            "babysitter",
            "family_assistant",
            "night_nurse",
            "preschool_kindergarten",
        ],
        "School years": [
            "school_supplies_tech",
            "phones",
            "camps",
            "tutoring",
            "test_prep",
        ],
        "Transportation and college": [
            "used_car",
            "car_insurance",
            "public_university",
            "private_university",
            "undergrad_housing",
        ],
        "Graduate school and launch": [
            "graduate_school_2",
            "graduate_school_4",
            "medical_school",
            "dental_school",
            "law_school",
            "veterinary_school",
            "adult_support",
        ],
        "Everyday life": [
            "food",
            "clothing",
            "toys",
            "house_cleaning",
            "travel",
            "orthodontics",
            "expensive_hobbies",
            "medical_insurance",
            "after_school_sports",
        ],
    }
)

CATEGORY_META = {
    "pregnancy_birth": {
        "label": "Pregnancy and birth out-of-pocket costs",
        "description": "One-time pregnancy, delivery, and early medical out-of-pocket spending.",
        "default_selected": False,
    },
    "child_furniture_equipment": {
        "label": "Child furniture and equipment (crib, car seats, youth and teen bed)",
        "description": "One-time at-birth planning bucket for major child-related furniture and gear, with reuse controls for later children.",
        "default_selected": False,
    },
    "formula_feeding": {
        "label": "Formula / feeding supplies",
        "description": "Formula, bottles, and feeding gear during the infant stage.",
        "default_selected": False,
    },
    "diapers_cloth_service": {
        "label": "Diapers, cloth with washing service",
        "description": "Full-service cloth diaper pickup and washing.",
        "default_selected": False,
    },
    "diapers_disposable": {
        "label": "Diapers, disposable",
        "description": "Monthly disposable diaper budget through potty training.",
        "default_selected": True,
    },
    "babysitter": {
        "label": "Babysitter",
        "description": "Flexible babysitting support priced from local Care.com market rates.",
        "default_selected": False,
    },
    "family_assistant": {
        "label": "Family assistant (momma's helper)",
        "description": "Flexible household helper support for laundry, tidying, errands, meal prep, and general family logistics.",
        "default_selected": False,
    },
    "night_nurse": {
        "label": "Night nurse sitter",
        "description": "Overnight newborn help based on local night nanny rates.",
        "default_selected": False,
    },
    "preschool_kindergarten": {
        "label": "Preschool and kindergarten",
        "description": "Defaults use local childcare/pre-K style benchmarks from MIT Living Wage data.",
        "default_selected": True,
    },
    "school_supplies_tech": {
        "label": "School supplies and tech",
        "description": "Annual school materials, classroom fees, backpacks, and student tech budget.",
        "default_selected": False,
    },
    "phones": {
        "label": "Phones",
        "description": "Phone hardware and service plan costs once the child starts carrying a device.",
        "default_selected": False,
    },
    "camps": {
        "label": "Camps",
        "description": "Summer and school-break camp spending.",
        "default_selected": False,
    },
    "tutoring": {
        "label": "Tutoring",
        "description": "Private tutoring, learning support, or academic coaching.",
        "default_selected": False,
    },
    "test_prep": {
        "label": "Test prep",
        "description": "SAT, ACT, AP, or admissions test preparation support.",
        "default_selected": False,
    },
    "used_car": {
        "label": "Used car for child (at age 16)",
        "description": "One-time first car purchase.",
        "default_selected": False,
    },
    "car_insurance": {
        "label": "Car insurance",
        "description": "Teen-driver full-coverage state averages from Bankrate.",
        "default_selected": False,
    },
    "public_university": {
        "label": "Public university (ages 18-23)",
        "description": "State-specific in-state public four-year tuition.",
        "default_selected": False,
    },
    "private_university": {
        "label": "Private university (ages 18-23)",
        "description": "National private nonprofit tuition benchmark.",
        "default_selected": False,
    },
    "undergrad_housing": {
        "label": "Housing during undergrad (ages 18-23)",
        "description": "Room and board support while in college.",
        "default_selected": False,
    },
    "graduate_school_2": {
        "label": "Graduate school, 2 year degree",
        "description": "Generic master's-style graduate program support.",
        "default_selected": False,
    },
    "graduate_school_4": {
        "label": "Graduate school, 4 year degree",
        "description": "Long-form graduate/professional study outside the named school tracks below.",
        "default_selected": False,
    },
    "medical_school": {
        "label": "Medical school",
        "description": "Uses recent national med-school cost averages.",
        "default_selected": False,
    },
    "dental_school": {
        "label": "Dental school",
        "description": "Uses recent ADA-reported dental school cost ranges.",
        "default_selected": False,
    },
    "law_school": {
        "label": "Law school",
        "description": "Uses recent national average annual law-school tuition.",
        "default_selected": False,
    },
    "veterinary_school": {
        "label": "Veterinary school",
        "description": "Uses a blended national veterinary-school tuition estimate.",
        "default_selected": False,
    },
    "adult_support": {
        "label": "Start of life housing and stipend support (ages 24-30)",
        "description": "Monthly housing support plus a living stipend for launch years.",
        "default_selected": False,
    },
    "food": {
        "label": "Food cost",
        "description": "Local food-cost deltas from MIT Living Wage, scaled by age.",
        "default_selected": True,
    },
    "clothing": {
        "label": "Clothing",
        "description": "Age-based clothing schedule with local consumer-cost scaling.",
        "default_selected": True,
    },
    "toys": {
        "label": "Toys",
        "description": "Higher in the early years, then tapers over time.",
        "default_selected": True,
    },
    "house_cleaning": {
        "label": "House cleaning",
        "description": "Recurring home cleaning support, modeled as a family service you can attribute to one or more children as needed.",
        "default_selected": False,
    },
    "travel": {
        "label": "Travel (1-2 family vacations per year)",
        "description": "Extra cost attributable to the child per trip.",
        "default_selected": False,
    },
    "orthodontics": {
        "label": "Orthodontal work",
        "description": "One-time orthodontia / braces style expense.",
        "default_selected": False,
    },
    "expensive_hobbies": {
        "label": "Expensive hobbies/activities (skiing, figure skating, gymnastics, cello, dressage, etc.)",
        "description": "Premium hobby budget for activities that are much pricier than baseline youth sports.",
        "default_selected": False,
    },
    "medical_insurance": {
        "label": "Medical insurance",
        "description": "Local medical-cost delta from MIT Living Wage, with an age curve and coverage-end control.",
        "default_selected": True,
    },
    "after_school_sports": {
        "label": "After school sports and activities during middle and high school (soccer, etc.)",
        "description": "Structured extracurricular budget during middle and high school years.",
        "default_selected": False,
    },
}

CATEGORY_SHORT_LABELS = {
    "pregnancy_birth": "Pregnancy/Birth",
    "child_furniture_equipment": "Furniture",
    "formula_feeding": "Formula",
    "diapers_cloth_service": "Cloth Diapers",
    "diapers_disposable": "Disposable Diapers",
    "babysitter": "Babysitter",
    "family_assistant": "Family Assistant",
    "night_nurse": "Night Nurse",
    "preschool_kindergarten": "Preschool",
    "school_supplies_tech": "School Supplies",
    "phones": "Phones",
    "camps": "Camps",
    "tutoring": "Tutoring",
    "test_prep": "Test Prep",
    "used_car": "Used Car",
    "car_insurance": "Car Insurance",
    "public_university": "Public College",
    "private_university": "Private College",
    "undergrad_housing": "College Housing",
    "graduate_school_2": "Grad School (2y)",
    "graduate_school_4": "Grad School (4y)",
    "medical_school": "Medical School",
    "dental_school": "Dental School",
    "law_school": "Law School",
    "veterinary_school": "Vet School",
    "adult_support": "Launch Support",
    "food": "Food",
    "clothing": "Clothing",
    "toys": "Toys",
    "house_cleaning": "House Cleaning",
    "travel": "Travel",
    "orthodontics": "Orthodontics",
    "expensive_hobbies": "Premium Hobbies",
    "medical_insurance": "Medical Insurance",
    "after_school_sports": "Sports/Activities",
}

ORDINAL_WORDS = ["First", "Second", "Third", "Fourth"]

CHILD_ASSIGNABLE_CATEGORIES = {
    "family_assistant",
    "phones",
    "camps",
    "tutoring",
    "test_prep",
    "child_furniture_equipment",
    "house_cleaning",
    "used_car",
    "car_insurance",
    "public_university",
    "private_university",
    "undergrad_housing",
    "graduate_school_2",
    "graduate_school_4",
    "medical_school",
    "dental_school",
    "law_school",
    "veterinary_school",
    "adult_support",
}

FIRST_CHILD_DEFAULT_CATEGORIES = {
    "family_assistant",
    "graduate_school_2",
    "graduate_school_4",
    "medical_school",
    "dental_school",
    "law_school",
    "veterinary_school",
    "house_cleaning",
    "tutoring",
    "test_prep",
}

CATEGORY_MULTI_CHILD_RULES = {
    "babysitter": {
        "mode": "shared_service",
        "default_additional_child_cost": 0.20,
    },
    "family_assistant": {
        "mode": "shared_service",
        "default_additional_child_cost": 0.15,
    },
    "house_cleaning": {
        "mode": "shared_service",
        "default_additional_child_cost": 0.10,
    },
    "clothing": {
        "mode": "handoff",
        "default_reuse_rate": 0.35,
        "full_reuse_spacing_years": 2.0,
    },
    "toys": {
        "mode": "handoff",
        "default_reuse_rate": 0.30,
        "full_reuse_spacing_years": 2.0,
    },
    "child_furniture_equipment": {
        "mode": "handoff",
        "default_reuse_rate": 0.55,
        "full_reuse_spacing_years": 4.0,
    },
}


def format_currency(value: float) -> str:
    return f"${value:,.0f}"


def format_currency_compact(value: float) -> str:
    if abs(value) >= 1_000_000:
        return f"${value / 1_000_000:.2f}M"
    if abs(value) >= 1_000:
        return f"${value / 1_000:.1f}k"
    return f"${value:,.0f}"


def render_metric_card(title: str, value: str, note: str) -> None:
    st.markdown(
        f"""
        <div class="metric-card">
          <div class="metric-label">{title}</div>
          <div class="metric-value">{value}</div>
          <div class="metric-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def child_label(child_index: int) -> str:
    ordinal = ORDINAL_WORDS[child_index] if child_index < len(ORDINAL_WORDS) else f"Child {child_index + 1}"
    return f"{ordinal} child"


def short_category_label(category_key: str) -> str:
    return CATEGORY_SHORT_LABELS.get(category_key, CATEGORY_META[category_key]["label"])


def snap_to_step(value: float, step: float, minimum: float | None = None, maximum: float | None = None) -> int | float:
    snapped = round(value / step) * step
    if minimum is not None:
        snapped = max(minimum, snapped)
    if maximum is not None:
        snapped = min(maximum, snapped)

    if isinstance(step, int):
        return int(round(snapped))

    return round(snapped, 2)


def category_widget_key(location_key: str, category_key: str, suffix: str) -> str:
    return f"{location_key}_{category_key}_{suffix}"


def build_preset_configs() -> OrderedDict:
    little_rock_defaults = build_location_defaults("little_rock_ar")
    denver_defaults = build_location_defaults("denver_co")
    austin_defaults = build_location_defaults("austin_tx")
    summit_defaults = build_location_defaults("summit_co")
    chicago_defaults = build_location_defaults("chicago_il")

    return OrderedDict(
        {
            "Porch Swing Penny Pinchers": {
                "description": "A lower-key Little Rock plan with practical spending, one public college path, and no matching cashmere stroller blankets.",
                "setup": {
                    "location_key": "little_rock_ar",
                    "children_count": 1,
                    "spacing_years": 3,
                    "inflation_rate_percent": 2.2,
                    "education_premium_percent": 0.8,
                    "display_mode": "Today's dollars",
                },
                "selected_categories": [
                    "pregnancy_birth",
                    "diapers_disposable",
                    "food",
                    "clothing",
                    "toys",
                    "preschool_kindergarten",
                    "school_supplies_tech",
                    "medical_insurance",
                    "after_school_sports",
                    "public_university",
                ],
                "category_values": {
                    "pregnancy_birth": {
                        "total_cost": snap_to_step(little_rock_defaults["pregnancy_birth_cost"] * 0.8, 250, 0, 25000),
                    },
                    "diapers_disposable": {
                        "monthly_budget": snap_to_step(little_rock_defaults["disposable_monthly"] * 0.9, 5.0, 35.0, 160.0),
                        "years_needed": 2.5,
                    },
                    "food": {
                        "spending_multiplier": 0.85,
                        "end_age": 18,
                    },
                    "clothing": {
                        "spending_multiplier": 0.75,
                        "end_age": 18,
                    },
                    "toys": {
                        "spending_multiplier": 0.65,
                        "end_age": 11,
                    },
                    "preschool_kindergarten": {
                        "annual_tuition": snap_to_step(little_rock_defaults["preschool_annual"] * 0.8, 250, 3000, 35000),
                        "start_age": 4,
                        "years_needed": 2.0,
                    },
                    "school_supplies_tech": {
                        "annual_budget": snap_to_step(little_rock_defaults["school_supplies_annual"] * 0.85, 50, 100, 5000),
                        "start_age": 5,
                        "years_needed": 13.0,
                    },
                    "medical_insurance": {
                        "coverage_multiplier": 0.85,
                        "end_age": 18,
                    },
                    "after_school_sports": {
                        "annual_cost": snap_to_step(little_rock_defaults["sports_annual"] * 0.75, 50, 200, 10000),
                        "start_age": 9,
                        "years_needed": 6.0,
                    },
                    "public_university": {
                        "annual_tuition": snap_to_step(little_rock_defaults["public_university_tuition"], 250, 4000, 30000),
                        "start_age": 18,
                        "years_needed": 4.0,
                    },
                },
            },
            "Cul-de-Sac Champagne Club": {
                "description": "Two Denver kids, premium convenience, private college assumptions, and enough support services to keep the laundry mountain from declaring sovereignty.",
                "setup": {
                    "location_key": "denver_co",
                    "children_count": 2,
                    "spacing_years": 3,
                    "inflation_rate_percent": 2.7,
                    "education_premium_percent": 1.4,
                    "display_mode": "Nominal future dollars",
                },
                "selected_categories": [
                    "pregnancy_birth",
                    "child_furniture_equipment",
                    "diapers_disposable",
                    "night_nurse",
                    "family_assistant",
                    "house_cleaning",
                    "preschool_kindergarten",
                    "food",
                    "clothing",
                    "toys",
                    "camps",
                    "phones",
                    "travel",
                    "after_school_sports",
                    "medical_insurance",
                    "private_university",
                    "undergrad_housing",
                    "used_car",
                    "car_insurance",
                ],
                "category_values": {
                    "pregnancy_birth": {
                        "total_cost": snap_to_step(denver_defaults["pregnancy_birth_cost"] * 1.35, 250, 0, 25000),
                    },
                    "child_furniture_equipment": {
                        "total_cost": snap_to_step(denver_defaults["child_furniture_equipment_cost"] * 1.4, 100, 500, 8000),
                        "reuse_rate": 25,
                    },
                    "diapers_disposable": {
                        "monthly_budget": snap_to_step(denver_defaults["disposable_monthly"] * 1.2, 5.0, 35.0, 160.0),
                        "years_needed": 2.75,
                    },
                    "night_nurse": {
                        "hourly_rate": snap_to_step(denver_defaults["night_nanny_hourly"] * 1.1, 0.5, 12.0, 60.0),
                        "hours_per_night": 10,
                        "nights_per_week": 5,
                        "months_needed": 4.0,
                    },
                    "family_assistant": {
                        "hourly_rate": snap_to_step(denver_defaults["family_assistant_hourly"] * 1.15, 0.5, 10.0, 50.0),
                        "hours_per_week": 14,
                        "weeks_per_year": 50,
                        "start_age": 0,
                        "years_needed": 8.0,
                        "additional_child_cost": 35,
                        "target_scope": "All modeled children",
                    },
                    "house_cleaning": {
                        "hourly_rate": snap_to_step(denver_defaults["house_cleaning_hourly"] * 1.1, 0.5, 10.0, 60.0),
                        "hours_per_visit": 4.5,
                        "cleanings_per_month": 3.0,
                        "start_age": 0,
                        "years_needed": 10.0,
                        "additional_child_cost": 25,
                    },
                    "preschool_kindergarten": {
                        "annual_tuition": snap_to_step(denver_defaults["preschool_annual"] * 1.25, 250, 3000, 35000),
                        "start_age": 3,
                        "years_needed": 3.5,
                    },
                    "food": {
                        "spending_multiplier": 1.2,
                        "end_age": 22,
                    },
                    "clothing": {
                        "spending_multiplier": 1.25,
                        "end_age": 23,
                        "reuse_rate": 25,
                    },
                    "toys": {
                        "spending_multiplier": 1.3,
                        "end_age": 16,
                        "reuse_rate": 20,
                    },
                    "camps": {
                        "annual_budget": snap_to_step(denver_defaults["camps_annual"] * 1.5, 50, 0, 10000),
                        "start_age": 6,
                        "years_needed": 10.0,
                        "target_scope": "All modeled children",
                    },
                    "phones": {
                        "annual_budget": snap_to_step(denver_defaults["phone_annual"] * 1.4, 50, 200, 3000),
                        "start_age": 11,
                        "years_needed": 10.0,
                        "target_scope": "All modeled children",
                    },
                    "travel": {
                        "vacations_per_year": 2.0,
                        "cost_per_trip": snap_to_step(denver_defaults["travel_cost_per_trip"] * 1.7, 50, 100, 4000),
                        "end_age": 22,
                    },
                    "after_school_sports": {
                        "annual_cost": snap_to_step(denver_defaults["sports_annual"] * 1.6, 50, 200, 10000),
                        "start_age": 8,
                        "years_needed": 10.0,
                    },
                    "medical_insurance": {
                        "coverage_multiplier": 1.15,
                        "end_age": 26,
                    },
                    "private_university": {
                        "annual_tuition": snap_to_step(denver_defaults["private_university_tuition"] * 1.55, 500, 15000, 90000),
                        "start_age": 18,
                        "years_needed": 4.0,
                        "target_scope": "All modeled children",
                    },
                    "undergrad_housing": {
                        "annual_room_board": snap_to_step(denver_defaults["undergrad_room_board"] * 1.35, 250, 6000, 35000),
                        "start_age": 18,
                        "years_needed": 4.0,
                        "target_scope": "All modeled children",
                    },
                    "used_car": {
                        "car_price": 24000,
                        "purchase_age": 16,
                        "target_scope": "Choose specific children",
                        "target_children": [child_label(0)],
                    },
                    "car_insurance": {
                        "annual_premium": snap_to_step(denver_defaults["teen_car_insurance_annual"] * 1.2, 100, 1500, 12000),
                        "start_age": 16,
                        "years_needed": 6.0,
                        "target_scope": "Choose specific children",
                        "target_children": [child_label(0)],
                    },
                },
            },
            "Stroller Stampede": {
                "description": "Four Austin kids in rapid succession. Great for testing overlap, reuse, and whether your spreadsheet needs a hydration break.",
                "setup": {
                    "location_key": "austin_tx",
                    "children_count": 4,
                    "spacing_years": 1,
                    "inflation_rate_percent": 2.6,
                    "education_premium_percent": 1.1,
                    "display_mode": "Today's dollars",
                },
                "selected_categories": [
                    "child_furniture_equipment",
                    "diapers_disposable",
                    "family_assistant",
                    "house_cleaning",
                    "food",
                    "clothing",
                    "toys",
                    "preschool_kindergarten",
                    "school_supplies_tech",
                    "medical_insurance",
                    "after_school_sports",
                    "public_university",
                ],
                "category_values": {
                    "child_furniture_equipment": {
                        "total_cost": snap_to_step(austin_defaults["child_furniture_equipment_cost"] * 0.95, 100, 500, 8000),
                        "reuse_rate": 60,
                    },
                    "diapers_disposable": {
                        "monthly_budget": snap_to_step(austin_defaults["disposable_monthly"], 5.0, 35.0, 160.0),
                        "years_needed": 3.0,
                    },
                    "family_assistant": {
                        "hourly_rate": snap_to_step(austin_defaults["family_assistant_hourly"], 0.5, 10.0, 50.0),
                        "hours_per_week": 10,
                        "weeks_per_year": 46,
                        "start_age": 0,
                        "years_needed": 5.0,
                        "additional_child_cost": 25,
                        "target_scope": "All modeled children",
                    },
                    "house_cleaning": {
                        "hourly_rate": snap_to_step(austin_defaults["house_cleaning_hourly"], 0.5, 10.0, 60.0),
                        "hours_per_visit": 3.0,
                        "cleanings_per_month": 2.0,
                        "start_age": 0,
                        "years_needed": 12.0,
                        "additional_child_cost": 15,
                    },
                    "food": {
                        "spending_multiplier": 1.05,
                        "end_age": 20,
                    },
                    "clothing": {
                        "spending_multiplier": 0.9,
                        "end_age": 18,
                        "reuse_rate": 55,
                    },
                    "toys": {
                        "spending_multiplier": 0.85,
                        "end_age": 12,
                        "reuse_rate": 65,
                    },
                    "preschool_kindergarten": {
                        "annual_tuition": snap_to_step(austin_defaults["preschool_annual"] * 0.95, 250, 3000, 35000),
                        "start_age": 3,
                        "years_needed": 2.5,
                    },
                    "school_supplies_tech": {
                        "annual_budget": snap_to_step(austin_defaults["school_supplies_annual"] * 0.95, 50, 100, 5000),
                        "start_age": 5,
                        "years_needed": 14.0,
                    },
                    "medical_insurance": {
                        "coverage_multiplier": 1.0,
                        "end_age": 21,
                    },
                    "after_school_sports": {
                        "annual_cost": snap_to_step(austin_defaults["sports_annual"] * 0.85, 50, 200, 10000),
                        "start_age": 8,
                        "years_needed": 8.0,
                    },
                    "public_university": {
                        "annual_tuition": snap_to_step(austin_defaults["public_university_tuition"], 250, 4000, 30000),
                        "start_age": 18,
                        "years_needed": 4.0,
                        "target_scope": "All modeled children",
                    },
                },
            },
            "Powder-Day Dynasty": {
                "description": "Two Summit County kids where lift tickets, mountain-town prices, and optimistic vacation energy all become honest budget line items.",
                "setup": {
                    "location_key": "summit_co",
                    "children_count": 2,
                    "spacing_years": 2,
                    "inflation_rate_percent": 2.8,
                    "education_premium_percent": 1.2,
                    "display_mode": "Nominal future dollars",
                },
                "selected_categories": [
                    "pregnancy_birth",
                    "child_furniture_equipment",
                    "diapers_disposable",
                    "family_assistant",
                    "preschool_kindergarten",
                    "food",
                    "clothing",
                    "toys",
                    "medical_insurance",
                    "travel",
                    "expensive_hobbies",
                    "after_school_sports",
                    "phones",
                    "public_university",
                    "undergrad_housing",
                ],
                "category_values": {
                    "pregnancy_birth": {
                        "total_cost": snap_to_step(summit_defaults["pregnancy_birth_cost"] * 1.15, 250, 0, 25000),
                    },
                    "child_furniture_equipment": {
                        "total_cost": snap_to_step(summit_defaults["child_furniture_equipment_cost"] * 1.2, 100, 500, 8000),
                        "reuse_rate": 35,
                    },
                    "diapers_disposable": {
                        "monthly_budget": snap_to_step(summit_defaults["disposable_monthly"] * 1.1, 5.0, 35.0, 160.0),
                        "years_needed": 2.75,
                    },
                    "family_assistant": {
                        "hourly_rate": snap_to_step(summit_defaults["family_assistant_hourly"] * 1.05, 0.5, 10.0, 50.0),
                        "hours_per_week": 8,
                        "weeks_per_year": 36,
                        "start_age": 0,
                        "years_needed": 5.0,
                        "additional_child_cost": 25,
                        "target_scope": "All modeled children",
                    },
                    "preschool_kindergarten": {
                        "annual_tuition": snap_to_step(summit_defaults["preschool_annual"] * 1.15, 250, 3000, 35000),
                        "start_age": 3,
                        "years_needed": 3.0,
                    },
                    "food": {
                        "spending_multiplier": 1.15,
                        "end_age": 22,
                    },
                    "clothing": {
                        "spending_multiplier": 1.1,
                        "end_age": 22,
                        "reuse_rate": 35,
                    },
                    "toys": {
                        "spending_multiplier": 1.05,
                        "end_age": 14,
                        "reuse_rate": 30,
                    },
                    "medical_insurance": {
                        "coverage_multiplier": 1.1,
                        "end_age": 26,
                    },
                    "travel": {
                        "vacations_per_year": 2.5,
                        "cost_per_trip": snap_to_step(summit_defaults["travel_cost_per_trip"] * 2.0, 50, 100, 4000),
                        "end_age": 23,
                    },
                    "expensive_hobbies": {
                        "annual_cost": snap_to_step(summit_defaults["hobby_annual"] * 2.1, 100, 500, 25000),
                        "start_age": 5,
                        "years_needed": 13.0,
                    },
                    "after_school_sports": {
                        "annual_cost": snap_to_step(summit_defaults["sports_annual"] * 1.4, 50, 200, 10000),
                        "start_age": 7,
                        "years_needed": 10.0,
                    },
                    "phones": {
                        "annual_budget": snap_to_step(summit_defaults["phone_annual"] * 1.2, 50, 200, 3000),
                        "start_age": 11,
                        "years_needed": 10.0,
                        "target_scope": "All modeled children",
                    },
                    "public_university": {
                        "annual_tuition": snap_to_step(summit_defaults["public_university_tuition"] * 1.1, 250, 4000, 30000),
                        "start_age": 18,
                        "years_needed": 4.0,
                        "target_scope": "All modeled children",
                    },
                    "undergrad_housing": {
                        "annual_room_board": snap_to_step(summit_defaults["undergrad_room_board"] * 1.35, 250, 6000, 35000),
                        "start_age": 18,
                        "years_needed": 4.0,
                        "target_scope": "All modeled children",
                    },
                },
            },
            "Lab Coat Launch Sequence": {
                "description": "One Chicago kid on the long academic runway: enrichment now, med school later, and enough launch support to keep the ramen years from becoming folklore.",
                "setup": {
                    "location_key": "chicago_il",
                    "children_count": 1,
                    "spacing_years": 3,
                    "inflation_rate_percent": 2.4,
                    "education_premium_percent": 1.6,
                    "display_mode": "Nominal future dollars",
                },
                "selected_categories": [
                    "pregnancy_birth",
                    "diapers_disposable",
                    "food",
                    "clothing",
                    "toys",
                    "preschool_kindergarten",
                    "school_supplies_tech",
                    "phones",
                    "tutoring",
                    "test_prep",
                    "public_university",
                    "undergrad_housing",
                    "medical_school",
                    "adult_support",
                    "medical_insurance",
                ],
                "category_values": {
                    "pregnancy_birth": {
                        "total_cost": snap_to_step(chicago_defaults["pregnancy_birth_cost"], 250, 0, 25000),
                    },
                    "diapers_disposable": {
                        "monthly_budget": snap_to_step(chicago_defaults["disposable_monthly"], 5.0, 35.0, 160.0),
                        "years_needed": 2.5,
                    },
                    "food": {
                        "spending_multiplier": 1.05,
                        "end_age": 23,
                    },
                    "clothing": {
                        "spending_multiplier": 0.95,
                        "end_age": 22,
                    },
                    "toys": {
                        "spending_multiplier": 0.8,
                        "end_age": 12,
                    },
                    "preschool_kindergarten": {
                        "annual_tuition": snap_to_step(chicago_defaults["preschool_annual"] * 1.1, 250, 3000, 35000),
                        "start_age": 3,
                        "years_needed": 3.0,
                    },
                    "school_supplies_tech": {
                        "annual_budget": snap_to_step(chicago_defaults["school_supplies_annual"] * 1.2, 50, 100, 5000),
                        "start_age": 5,
                        "years_needed": 13.0,
                    },
                    "phones": {
                        "annual_budget": snap_to_step(chicago_defaults["phone_annual"] * 1.1, 50, 200, 3000),
                        "start_age": 12,
                        "years_needed": 9.0,
                    },
                    "tutoring": {
                        "annual_budget": snap_to_step(chicago_defaults["tutoring_annual"] * 1.35, 100, 0, 15000),
                        "start_age": 13,
                        "years_needed": 5.0,
                    },
                    "test_prep": {
                        "annual_budget": snap_to_step(chicago_defaults["test_prep_annual"] * 1.25, 100, 0, 10000),
                        "start_age": 16,
                        "years_needed": 2.0,
                    },
                    "public_university": {
                        "annual_tuition": snap_to_step(chicago_defaults["public_university_tuition"] * 1.15, 250, 4000, 30000),
                        "start_age": 18,
                        "years_needed": 4.0,
                    },
                    "undergrad_housing": {
                        "annual_room_board": snap_to_step(chicago_defaults["undergrad_room_board"] * 1.15, 250, 6000, 35000),
                        "start_age": 18,
                        "years_needed": 4.0,
                    },
                    "medical_school": {
                        "annual_tuition": snap_to_step(chicago_defaults["medical_school_annual"], 500, 20000, 100000),
                        "start_age": 22,
                        "years_needed": 4.0,
                    },
                    "adult_support": {
                        "monthly_housing": snap_to_step(chicago_defaults["adult_housing_support_monthly"] * 1.2, 50, 0, 5000),
                        "monthly_stipend": snap_to_step(chicago_defaults["adult_stipend_monthly"] * 1.1, 50, 0, 4000),
                        "start_age": 26,
                        "years_needed": 4.0,
                    },
                    "medical_insurance": {
                        "coverage_multiplier": 1.1,
                        "end_age": 26,
                    },
                },
            },
        }
    )


def apply_preset_config(preset_name: str, preset_config: dict) -> None:
    location_key = preset_config["setup"]["location_key"]

    for setup_key, session_key in SETUP_WIDGET_KEYS.items():
        st.session_state[session_key] = preset_config["setup"][setup_key]

    for category_key in CATEGORY_META:
        st.session_state[f"select_{category_key}"] = category_key in preset_config["selected_categories"]

    for category_key, widget_values in preset_config["category_values"].items():
        for suffix, value in widget_values.items():
            st.session_state[category_widget_key(location_key, category_key, suffix)] = value

    st.session_state[ACTIVE_PRESET_SESSION_KEY] = preset_name


def format_preset_meta(preset_config: dict) -> str:
    setup = preset_config["setup"]
    location_label = LOCATION_DATA[setup["location_key"]]["label"]
    children_count = setup["children_count"]
    child_phrase = "1 child" if children_count == 1 else f"{children_count} children"
    spacing_phrase = "manual spacing" if children_count == 1 else f"{setup['spacing_years']}-year spacing"
    return f"{location_label} | {child_phrase} | {spacing_phrase}"


def render_preset_picker(preset_configs: OrderedDict) -> None:
    st.subheader("Optional quick-start presets")
    st.caption(
        "Manual mode is still the default. These are just goofy launch buttons for exploring the model quickly, and you can change every single thing afterward."
    )

    active_preset = st.session_state.get(ACTIVE_PRESET_SESSION_KEY)
    active_label = active_preset if active_preset else "Manual custom setup"
    st.caption(f"Current starting point: {active_label}")

    preset_columns = st.columns(3)
    for index, (preset_name, preset_config) in enumerate(preset_configs.items()):
        card_classes = "preset-card preset-card-active" if active_preset == preset_name else "preset-card"
        with preset_columns[index % 3]:
            st.markdown(
                f"""
                <div class="{card_classes}">
                  <div class="preset-kicker">Quick-start scenario</div>
                  <h4>{preset_name}</h4>
                  <p>{preset_config["description"]}</p>
                  <div class="preset-meta">{format_preset_meta(preset_config)}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button(f"Load {preset_name}", key=f"load_preset_{index}", use_container_width=True):
                apply_preset_config(preset_name, preset_config)
                st.rerun()


def average_series(series_collection: list[list[float]]) -> list[float]:
    if not series_collection:
        return [0.0] * PER_CHILD_HORIZON

    return [
        sum(series[age] for series in series_collection) / len(series_collection)
        for age in range(PER_CHILD_HORIZON)
    ]


def get_multi_child_rule(category_key: str) -> dict | None:
    return CATEGORY_MULTI_CHILD_RULES.get(category_key)


def shift_series(base_series: list[float], offset: int, total_horizon: int) -> list[float]:
    shifted = [0.0] * total_horizon
    for age, value in enumerate(base_series):
        year = offset + age
        if 0 <= year < total_horizon:
            shifted[year] = value
    return shifted


def add_allocated_value(
    per_child_real_totals: list[list[float]],
    per_child_nominal_totals: list[list[float]],
    child_index: int,
    age: int,
    value: float,
    annual_rate: float,
    year: int,
) -> None:
    per_child_real_totals[child_index][age] += value
    per_child_nominal_totals[child_index][age] += value * ((1 + annual_rate) ** year)


def get_handoff_scale(rule: dict, spacing_years: int) -> float:
    full_reuse_spacing_years = rule.get("full_reuse_spacing_years", 1.0)
    if full_reuse_spacing_years <= 0:
        return 1.0
    return min(1.0, spacing_years / full_reuse_spacing_years)


def render_child_target_selector(category_key: str, children_count: int, prefix: str) -> list[int]:
    if children_count <= 1 or category_key not in CHILD_ASSIGNABLE_CATEGORIES:
        return list(range(children_count))

    labels = [child_label(index) for index in range(children_count)]
    default_index = 1 if category_key in FIRST_CHILD_DEFAULT_CATEGORIES else 0
    scope = st.radio(
        "Who should this category apply to?",
        options=["All modeled children", "Choose specific children"],
        index=default_index,
        horizontal=True,
        key=f"{prefix}{category_key}_target_scope",
    )

    if scope == "All modeled children":
        return list(range(children_count))

    default_labels = [labels[0]] if category_key in FIRST_CHILD_DEFAULT_CATEGORIES else labels
    selected_labels = st.multiselect(
        "Select child / children",
        options=labels,
        default=default_labels,
        key=f"{prefix}{category_key}_target_children",
    )

    if not selected_labels:
        st.caption("No children are selected for this category yet, so it currently contributes $0.")

    return [labels.index(label) for label in selected_labels]


def add_span(series: list[float], annual_amount: float, start_age: float, duration_years: float) -> list[float]:
    start = max(0.0, start_age)
    end = min(float(len(series)), start + max(0.0, duration_years))

    for year in range(len(series)):
        overlap = max(0.0, min(year + 1, end) - max(year, start))
        if overlap > 0:
            series[year] += annual_amount * overlap
    return series


def add_one_time(series: list[float], amount: float, age: float) -> list[float]:
    year = int(max(0, min(len(series) - 1, age)))
    series[year] += amount
    return series


def add_stage_multipliers(
    series: list[float],
    base_amount: float,
    stages: list[tuple[int, int, float]],
    scale: float,
    end_age_inclusive: int,
) -> list[float]:
    end_exclusive = min(len(series), end_age_inclusive + 1)
    for start, end, multiplier in stages:
        for year in range(start, min(end, end_exclusive)):
            series[year] += base_amount * multiplier * scale
    return series


def add_stage_amounts(
    series: list[float],
    stages: list[tuple[int, int, float]],
    scale: float,
    end_age_inclusive: int,
) -> list[float]:
    end_exclusive = min(len(series), end_age_inclusive + 1)
    for start, end, amount in stages:
        for year in range(start, min(end, end_exclusive)):
            series[year] += amount * scale
    return series


def build_category_series(category_key: str, params: dict, defaults: dict) -> tuple[list[float], str]:
    series = [0.0] * PER_CHILD_HORIZON
    inflation_group = "general"

    if category_key == "pregnancy_birth":
        return add_one_time(series, params["total_cost"], 0), inflation_group

    if category_key == "child_furniture_equipment":
        return add_one_time(series, params["total_cost"], 0), inflation_group

    if category_key == "formula_feeding":
        annual = params["monthly_budget"] * 12
        return add_span(series, annual, 0, params["months_needed"] / 12), inflation_group

    if category_key == "diapers_cloth_service":
        annual = params["weekly_service_cost"] * 52
        return add_span(series, annual, 0, params["years_needed"]), inflation_group

    if category_key == "diapers_disposable":
        annual = params["monthly_budget"] * 12
        return add_span(series, annual, 0, params["years_needed"]), inflation_group

    if category_key == "babysitter":
        annual = params["hours_per_week"] * params["hourly_rate"] * params["weeks_per_year"]
        return add_span(series, annual, params["start_age"], params["years_needed"]), inflation_group

    if category_key == "family_assistant":
        annual = params["hours_per_week"] * params["hourly_rate"] * params["weeks_per_year"]
        return add_span(series, annual, params["start_age"], params["years_needed"]), inflation_group

    if category_key == "night_nurse":
        annualized = params["hourly_rate"] * params["hours_per_night"] * params["nights_per_week"] * 52
        return add_span(series, annualized, 0, params["months_needed"] / 12), inflation_group

    if category_key == "preschool_kindergarten":
        annual = params["annual_tuition"]
        return add_span(series, annual, params["start_age"], params["years_needed"]), inflation_group

    if category_key == "school_supplies_tech":
        annual = params["annual_budget"]
        return add_span(series, annual, params["start_age"], params["years_needed"]), inflation_group

    if category_key == "phones":
        annual = params["annual_budget"]
        return add_span(series, annual, params["start_age"], params["years_needed"]), inflation_group

    if category_key == "camps":
        annual = params["annual_budget"]
        return add_span(series, annual, params["start_age"], params["years_needed"]), inflation_group

    if category_key == "tutoring":
        annual = params["annual_budget"]
        return add_span(series, annual, params["start_age"], params["years_needed"]), inflation_group

    if category_key == "test_prep":
        annual = params["annual_budget"]
        return add_span(series, annual, params["start_age"], params["years_needed"]), inflation_group

    if category_key == "used_car":
        return add_one_time(series, params["car_price"], params["purchase_age"]), inflation_group

    if category_key == "car_insurance":
        annual = params["annual_premium"]
        return add_span(series, annual, params["start_age"], params["years_needed"]), inflation_group

    if category_key == "public_university":
        inflation_group = "education"
        annual = params["annual_tuition"]
        return add_span(series, annual, params["start_age"], params["years_needed"]), inflation_group

    if category_key == "private_university":
        inflation_group = "education"
        annual = params["annual_tuition"]
        return add_span(series, annual, params["start_age"], params["years_needed"]), inflation_group

    if category_key == "undergrad_housing":
        inflation_group = "education"
        annual = params["annual_room_board"]
        return add_span(series, annual, params["start_age"], params["years_needed"]), inflation_group

    if category_key == "graduate_school_2":
        inflation_group = "education"
        annual = params["annual_tuition"]
        return add_span(series, annual, params["start_age"], 2.0), inflation_group

    if category_key == "graduate_school_4":
        inflation_group = "education"
        annual = params["annual_tuition"]
        return add_span(series, annual, params["start_age"], 4.0), inflation_group

    if category_key == "medical_school":
        inflation_group = "education"
        annual = params["annual_tuition"]
        return add_span(series, annual, params["start_age"], params["years_needed"]), inflation_group

    if category_key == "dental_school":
        inflation_group = "education"
        annual = params["annual_tuition"]
        return add_span(series, annual, params["start_age"], params["years_needed"]), inflation_group

    if category_key == "law_school":
        inflation_group = "education"
        annual = params["annual_tuition"]
        return add_span(series, annual, params["start_age"], params["years_needed"]), inflation_group

    if category_key == "veterinary_school":
        inflation_group = "education"
        annual = params["annual_tuition"]
        return add_span(series, annual, params["start_age"], params["years_needed"]), inflation_group

    if category_key == "adult_support":
        annual = (params["monthly_housing"] + params["monthly_stipend"]) * 12
        return add_span(series, annual, params["start_age"], params["years_needed"]), inflation_group

    if category_key == "food":
        return add_stage_multipliers(
            series,
            defaults["food_annual"],
            FOOD_STAGE_MULTIPLIERS,
            params["spending_multiplier"],
            params["end_age"],
        ), inflation_group

    if category_key == "clothing":
        return add_stage_amounts(
            series,
            CLOTHING_STAGE_AMOUNTS,
            params["spending_multiplier"] * defaults["consumer_multiplier"],
            params["end_age"],
        ), inflation_group

    if category_key == "toys":
        return add_stage_amounts(
            series,
            TOY_STAGE_AMOUNTS,
            params["spending_multiplier"] * defaults["consumer_multiplier"],
            params["end_age"],
        ), inflation_group

    if category_key == "house_cleaning":
        annual = (
            params["hourly_rate"]
            * params["hours_per_visit"]
            * params["cleanings_per_month"]
            * 12
        )
        return add_span(series, annual, params["start_age"], params["years_needed"]), inflation_group

    if category_key == "travel":
        annual = params["vacations_per_year"] * params["cost_per_trip"]
        return add_span(series, annual, 0, params["end_age"] + 1), inflation_group

    if category_key == "orthodontics":
        return add_one_time(series, params["treatment_cost"], params["start_age"]), inflation_group

    if category_key == "expensive_hobbies":
        annual = params["annual_cost"]
        return add_span(series, annual, params["start_age"], params["years_needed"]), inflation_group

    if category_key == "medical_insurance":
        return add_stage_multipliers(
            series,
            defaults["medical_annual"],
            MEDICAL_STAGE_MULTIPLIERS,
            params["coverage_multiplier"],
            params["end_age"],
        ), inflation_group

    if category_key == "after_school_sports":
        annual = params["annual_cost"]
        return add_span(series, annual, params["start_age"], params["years_needed"]), inflation_group

    return series, inflation_group


def build_family_projection(
    selected_categories: list[str],
    category_params: dict,
    defaults: dict,
    children_count: int,
    spacing_years: int,
    inflation_rate: float,
    education_premium: float,
) -> dict:
    total_horizon = PER_CHILD_HORIZON + ((children_count - 1) * spacing_years)
    per_category_real = {key: [0.0] * total_horizon for key in selected_categories}
    per_category_nominal = {key: [0.0] * total_horizon for key in selected_categories}
    per_child_real_totals = [[0.0] * PER_CHILD_HORIZON for _ in range(children_count)]
    per_child_nominal_totals = [[0.0] * PER_CHILD_HORIZON for _ in range(children_count)]

    for category_key in selected_categories:
        child_series, inflation_group = build_category_series(
            category_key,
            category_params[category_key],
            defaults,
        )
        annual_rate = inflation_rate + (education_premium if inflation_group == "education" else 0.0)
        target_children = sorted(category_params[category_key].get("target_children", list(range(children_count))))
        rule = get_multi_child_rule(category_key)

        if rule and children_count > 1 and len(target_children) > 1:
            shifted_series_by_child = {
                child_index: shift_series(child_series, child_index * spacing_years, total_horizon)
                for child_index in target_children
            }

            if rule["mode"] == "shared_service":
                additional_child_cost = category_params[category_key]["additional_child_cost"]
                for year in range(total_horizon):
                    active_children = []
                    for child_index in target_children:
                        offset = child_index * spacing_years
                        age = year - offset
                        if 0 <= age < PER_CHILD_HORIZON:
                            child_value = shifted_series_by_child[child_index][year]
                            if child_value > 0:
                                active_children.append((child_index, age, child_value))

                    if not active_children:
                        continue

                    base_value = max(value for _, _, value in active_children)
                    household_value = base_value * (1 + (len(active_children) - 1) * additional_child_cost)
                    allocated_value = household_value / len(active_children)
                    nominal_household_value = household_value * ((1 + annual_rate) ** year)

                    per_category_real[category_key][year] += household_value
                    per_category_nominal[category_key][year] += nominal_household_value

                    for child_index, age, _ in active_children:
                        add_allocated_value(
                            per_child_real_totals,
                            per_child_nominal_totals,
                            child_index,
                            age,
                            allocated_value,
                            annual_rate,
                            year,
                        )
                continue

            if rule["mode"] == "handoff":
                reuse_rate = category_params[category_key]["reuse_rate"]
                spacing_scale = get_handoff_scale(rule, spacing_years)
                effective_reuse_rate = reuse_rate * spacing_scale

                for position, child_index in enumerate(target_children):
                    reuse_factor = 1.0 if position == 0 else max(0.0, 1.0 - effective_reuse_rate)
                    offset = child_index * spacing_years
                    for age, value in enumerate(child_series):
                        adjusted_value = value * reuse_factor
                        year = offset + age
                        nominal_value = adjusted_value * ((1 + annual_rate) ** year)
                        per_category_real[category_key][year] += adjusted_value
                        per_category_nominal[category_key][year] += nominal_value
                        add_allocated_value(
                            per_child_real_totals,
                            per_child_nominal_totals,
                            child_index,
                            age,
                            adjusted_value,
                            annual_rate,
                            year,
                        )
                continue

        for child_index in target_children:
            offset = child_index * spacing_years
            for age, value in enumerate(child_series):
                year = offset + age
                nominal_value = value * ((1 + annual_rate) ** year)
                per_category_real[category_key][year] += value
                per_category_nominal[category_key][year] += nominal_value
                add_allocated_value(
                    per_child_real_totals,
                    per_child_nominal_totals,
                    child_index,
                    age,
                    value,
                    annual_rate,
                    year,
                )

    household_real = [sum(per_category_real[key][year] for key in selected_categories) for year in range(total_horizon)]
    household_nominal = [
        sum(per_category_nominal[key][year] for key in selected_categories) for year in range(total_horizon)
    ]

    active_children = []
    for year in range(total_horizon):
        active_children.append(
            sum(1 for child_index in range(children_count) if (child_index * spacing_years) <= year < ((child_index * spacing_years) + PER_CHILD_HORIZON))
        )

    average_per_active_child_real = [
        (household_real[year] / active_children[year]) if active_children[year] else 0.0
        for year in range(total_horizon)
    ]
    average_per_active_child_nominal = [
        (household_nominal[year] / active_children[year]) if active_children[year] else 0.0
        for year in range(total_horizon)
    ]

    return {
        "household_real": household_real,
        "household_nominal": household_nominal,
        "per_category_real": per_category_real,
        "per_category_nominal": per_category_nominal,
        "per_child_real_totals": per_child_real_totals,
        "per_child_nominal_totals": per_child_nominal_totals,
        "average_per_active_child_real": average_per_active_child_real,
        "average_per_active_child_nominal": average_per_active_child_nominal,
        "active_children": active_children,
        "total_horizon": total_horizon,
    }


def build_age_band_summary(series: list[float]) -> pd.DataFrame:
    records = []
    for band in AGE_BAND_REQUESTS:
        slice_values = series[band["start"] : band["end"] + 1]
        total_cost = sum(slice_values)
        year_count = len(slice_values)
        average_annual = total_cost / year_count
        records.append(
            {
                "Age band": band["label"],
                "Total cost": total_cost,
                "Average per year": average_annual,
                "Average per month": average_annual / 12,
            }
        )

    records.append(
        {
            "Age band": "Years 0-30 total",
            "Total cost": sum(series),
            "Average per year": sum(series) / len(series),
            "Average per month": (sum(series) / len(series)) / 12,
        }
    )
    return pd.DataFrame(records)


def get_category_params(
    location_key: str,
    selected_categories: list[str],
    defaults: dict,
    children_count: int,
) -> dict:
    params = {}
    prefix = f"{location_key}_"

    for category_key in selected_categories:
        label = CATEGORY_META[category_key]["label"]
        with st.expander(label, expanded=category_key in {"food", "preschool_kindergarten", "medical_insurance"}):
            st.caption(CATEGORY_META[category_key]["description"])

            if category_key == "pregnancy_birth":
                params[category_key] = {
                    "total_cost": st.slider(
                        "Total out-of-pocket pregnancy and birth cost",
                        min_value=0,
                        max_value=25000,
                        value=int(defaults["pregnancy_birth_cost"]),
                        step=250,
                        format="$%d",
                        key=f"{prefix}{category_key}_total_cost",
                    ),
                }

            elif category_key == "child_furniture_equipment":
                params[category_key] = {
                    "total_cost": st.slider(
                        "Total child furniture and equipment cost at birth",
                        min_value=500,
                        max_value=8000,
                        value=int(defaults["child_furniture_equipment_cost"]),
                        step=100,
                        format="$%d",
                        key=f"{prefix}{category_key}_total_cost",
                    ),
                }

            elif category_key == "formula_feeding":
                params[category_key] = {
                    "monthly_budget": st.slider(
                        "Monthly formula / feeding budget",
                        min_value=0,
                        max_value=700,
                        value=int(defaults["formula_monthly"]),
                        step=25,
                        format="$%d",
                        key=f"{prefix}{category_key}_monthly_budget",
                    ),
                    "months_needed": st.slider(
                        "Months needed",
                        min_value=1.0,
                        max_value=24.0,
                        value=12.0,
                        step=1.0,
                        key=f"{prefix}{category_key}_months_needed",
                    ),
                }

            elif category_key == "diapers_cloth_service":
                params[category_key] = {
                    "weekly_service_cost": st.slider(
                        "Weekly diaper service cost",
                        min_value=20.0,
                        max_value=90.0,
                        value=float(defaults["cloth_service_weekly"]),
                        step=1.0,
                        format="$%.0f",
                        key=f"{prefix}{category_key}_weekly_service_cost",
                    ),
                    "years_needed": st.slider(
                        "Years needed",
                        min_value=0.5,
                        max_value=3.5,
                        value=2.5,
                        step=0.25,
                        key=f"{prefix}{category_key}_years_needed",
                    ),
                }

            elif category_key == "diapers_disposable":
                params[category_key] = {
                    "monthly_budget": st.slider(
                        "Monthly diaper budget",
                        min_value=35.0,
                        max_value=160.0,
                        value=float(defaults["disposable_monthly"]),
                        step=5.0,
                        format="$%.0f",
                        key=f"{prefix}{category_key}_monthly_budget",
                    ),
                    "years_needed": st.slider(
                        "Years needed",
                        min_value=0.5,
                        max_value=4.0,
                        value=2.5,
                        step=0.25,
                        key=f"{prefix}{category_key}_years_needed",
                    ),
                }

            elif category_key == "babysitter":
                params[category_key] = {
                    "hourly_rate": st.slider(
                        "Hourly babysitter rate",
                        min_value=10.0,
                        max_value=50.0,
                        value=float(defaults["babysitter_hourly"]),
                        step=0.5,
                        format="$%.2f",
                        key=f"{prefix}{category_key}_hourly_rate",
                    ),
                    "hours_per_week": st.slider(
                        "Hours per week",
                        min_value=1,
                        max_value=40,
                        value=6,
                        step=1,
                        key=f"{prefix}{category_key}_hours_per_week",
                    ),
                    "weeks_per_year": st.slider(
                        "Weeks per year",
                        min_value=4,
                        max_value=52,
                        value=45,
                        step=1,
                        key=f"{prefix}{category_key}_weeks_per_year",
                    ),
                    "start_age": st.slider(
                        "Child age when this starts",
                        min_value=0,
                        max_value=18,
                        value=0,
                        step=1,
                        key=f"{prefix}{category_key}_start_age",
                    ),
                    "years_needed": st.slider(
                        "Years of babysitting support",
                        min_value=0.5,
                        max_value=18.0,
                        value=5.0,
                        step=0.5,
                        key=f"{prefix}{category_key}_years_needed",
                    ),
                }

            elif category_key == "family_assistant":
                params[category_key] = {
                    "hourly_rate": st.slider(
                        "Hourly family assistant rate",
                        min_value=10.0,
                        max_value=50.0,
                        value=float(defaults["family_assistant_hourly"]),
                        step=0.5,
                        format="$%.2f",
                        key=f"{prefix}{category_key}_hourly_rate",
                    ),
                    "hours_per_week": st.slider(
                        "Hours per week",
                        min_value=1,
                        max_value=40,
                        value=8,
                        step=1,
                        key=f"{prefix}{category_key}_hours_per_week",
                    ),
                    "weeks_per_year": st.slider(
                        "Weeks per year",
                        min_value=4,
                        max_value=52,
                        value=48,
                        step=1,
                        key=f"{prefix}{category_key}_weeks_per_year",
                    ),
                    "start_age": st.slider(
                        "Child age when this starts",
                        min_value=0,
                        max_value=18,
                        value=0,
                        step=1,
                        key=f"{prefix}{category_key}_start_age",
                    ),
                    "years_needed": st.slider(
                        "Years of family assistant support",
                        min_value=0.5,
                        max_value=18.0,
                        value=6.0,
                        step=0.5,
                        key=f"{prefix}{category_key}_years_needed",
                    ),
                }

            elif category_key == "night_nurse":
                params[category_key] = {
                    "hourly_rate": st.slider(
                        "Hourly night nurse / night nanny rate",
                        min_value=12.0,
                        max_value=60.0,
                        value=float(defaults["night_nanny_hourly"]),
                        step=0.5,
                        format="$%.2f",
                        key=f"{prefix}{category_key}_hourly_rate",
                    ),
                    "hours_per_night": st.slider(
                        "Hours per night",
                        min_value=4,
                        max_value=12,
                        value=8,
                        step=1,
                        key=f"{prefix}{category_key}_hours_per_night",
                    ),
                    "nights_per_week": st.slider(
                        "Nights per week",
                        min_value=1,
                        max_value=7,
                        value=4,
                        step=1,
                        key=f"{prefix}{category_key}_nights_per_week",
                    ),
                    "months_needed": st.slider(
                        "Months of support",
                        min_value=1.0,
                        max_value=12.0,
                        value=3.0,
                        step=0.5,
                        key=f"{prefix}{category_key}_months_needed",
                    ),
                }

            elif category_key == "preschool_kindergarten":
                params[category_key] = {
                    "annual_tuition": st.slider(
                        "Annual preschool / kindergarten cost",
                        min_value=3000,
                        max_value=35000,
                        value=int(defaults["preschool_annual"]),
                        step=250,
                        format="$%d",
                        key=f"{prefix}{category_key}_annual_tuition",
                    ),
                    "start_age": st.slider(
                        "Start age",
                        min_value=2,
                        max_value=6,
                        value=3,
                        step=1,
                        key=f"{prefix}{category_key}_start_age",
                    ),
                    "years_needed": st.slider(
                        "Years of preschool / kindergarten",
                        min_value=1.0,
                        max_value=4.0,
                        value=3.0,
                        step=0.5,
                        key=f"{prefix}{category_key}_years_needed",
                    ),
                }

            elif category_key == "school_supplies_tech":
                params[category_key] = {
                    "annual_budget": st.slider(
                        "Annual school supplies and tech budget",
                        min_value=100,
                        max_value=5000,
                        value=int(defaults["school_supplies_annual"]),
                        step=50,
                        format="$%d",
                        key=f"{prefix}{category_key}_annual_budget",
                    ),
                    "start_age": st.slider(
                        "Start age",
                        min_value=4,
                        max_value=18,
                        value=5,
                        step=1,
                        key=f"{prefix}{category_key}_start_age",
                    ),
                    "years_needed": st.slider(
                        "Years of support",
                        min_value=1.0,
                        max_value=20.0,
                        value=14.0,
                        step=0.5,
                        key=f"{prefix}{category_key}_years_needed",
                    ),
                }

            elif category_key == "phones":
                params[category_key] = {
                    "annual_budget": st.slider(
                        "Annual phone cost",
                        min_value=200,
                        max_value=3000,
                        value=int(defaults["phone_annual"]),
                        step=50,
                        format="$%d",
                        key=f"{prefix}{category_key}_annual_budget",
                    ),
                    "start_age": st.slider(
                        "Phone starts at age",
                        min_value=8,
                        max_value=20,
                        value=12,
                        step=1,
                        key=f"{prefix}{category_key}_start_age",
                    ),
                    "years_needed": st.slider(
                        "Years with a phone",
                        min_value=1.0,
                        max_value=18.0,
                        value=8.0,
                        step=0.5,
                        key=f"{prefix}{category_key}_years_needed",
                    ),
                }

            elif category_key == "camps":
                params[category_key] = {
                    "annual_budget": st.slider(
                        "Annual camp budget",
                        min_value=0,
                        max_value=10000,
                        value=int(defaults["camps_annual"]),
                        step=50,
                        format="$%d",
                        key=f"{prefix}{category_key}_annual_budget",
                    ),
                    "start_age": st.slider(
                        "Camp starts at age",
                        min_value=3,
                        max_value=16,
                        value=6,
                        step=1,
                        key=f"{prefix}{category_key}_start_age",
                    ),
                    "years_needed": st.slider(
                        "Years of camp spending",
                        min_value=1.0,
                        max_value=16.0,
                        value=8.0,
                        step=0.5,
                        key=f"{prefix}{category_key}_years_needed",
                    ),
                }

            elif category_key == "tutoring":
                params[category_key] = {
                    "annual_budget": st.slider(
                        "Annual tutoring budget",
                        min_value=0,
                        max_value=15000,
                        value=int(defaults["tutoring_annual"]),
                        step=100,
                        format="$%d",
                        key=f"{prefix}{category_key}_annual_budget",
                    ),
                    "start_age": st.slider(
                        "Tutoring starts at age",
                        min_value=5,
                        max_value=20,
                        value=12,
                        step=1,
                        key=f"{prefix}{category_key}_start_age",
                    ),
                    "years_needed": st.slider(
                        "Years of tutoring support",
                        min_value=1.0,
                        max_value=12.0,
                        value=3.0,
                        step=0.5,
                        key=f"{prefix}{category_key}_years_needed",
                    ),
                }

            elif category_key == "test_prep":
                params[category_key] = {
                    "annual_budget": st.slider(
                        "Annual test prep budget",
                        min_value=0,
                        max_value=10000,
                        value=int(defaults["test_prep_annual"]),
                        step=100,
                        format="$%d",
                        key=f"{prefix}{category_key}_annual_budget",
                    ),
                    "start_age": st.slider(
                        "Test prep starts at age",
                        min_value=12,
                        max_value=22,
                        value=16,
                        step=1,
                        key=f"{prefix}{category_key}_start_age",
                    ),
                    "years_needed": st.slider(
                        "Years of prep spending",
                        min_value=1.0,
                        max_value=4.0,
                        value=2.0,
                        step=0.5,
                        key=f"{prefix}{category_key}_years_needed",
                    ),
                }

            elif category_key == "used_car":
                params[category_key] = {
                    "car_price": st.slider(
                        "Used car purchase price",
                        min_value=5000,
                        max_value=40000,
                        value=18000,
                        step=500,
                        format="$%d",
                        key=f"{prefix}{category_key}_car_price",
                    ),
                    "purchase_age": st.slider(
                        "Purchase age",
                        min_value=15,
                        max_value=20,
                        value=16,
                        step=1,
                        key=f"{prefix}{category_key}_purchase_age",
                    ),
                }

            elif category_key == "car_insurance":
                params[category_key] = {
                    "annual_premium": st.slider(
                        "Annual car insurance premium",
                        min_value=1500,
                        max_value=12000,
                        value=int(defaults["teen_car_insurance_annual"]),
                        step=100,
                        format="$%d",
                        key=f"{prefix}{category_key}_annual_premium",
                    ),
                    "start_age": st.slider(
                        "Coverage starts at age",
                        min_value=16,
                        max_value=22,
                        value=16,
                        step=1,
                        key=f"{prefix}{category_key}_start_age",
                    ),
                    "years_needed": st.slider(
                        "Years of coverage",
                        min_value=1.0,
                        max_value=10.0,
                        value=7.0,
                        step=0.5,
                        key=f"{prefix}{category_key}_years_needed",
                    ),
                }

            elif category_key == "public_university":
                params[category_key] = {
                    "annual_tuition": st.slider(
                        "Annual public university tuition",
                        min_value=4000,
                        max_value=30000,
                        value=int(defaults["public_university_tuition"]),
                        step=250,
                        format="$%d",
                        key=f"{prefix}{category_key}_annual_tuition",
                    ),
                    "start_age": st.slider(
                        "Start age",
                        min_value=17,
                        max_value=24,
                        value=18,
                        step=1,
                        key=f"{prefix}{category_key}_start_age",
                    ),
                    "years_needed": st.slider(
                        "Years enrolled",
                        min_value=1.0,
                        max_value=6.0,
                        value=4.0,
                        step=0.5,
                        key=f"{prefix}{category_key}_years_needed",
                    ),
                }

            elif category_key == "private_university":
                params[category_key] = {
                    "annual_tuition": st.slider(
                        "Annual private university tuition",
                        min_value=15000,
                        max_value=90000,
                        value=int(defaults["private_university_tuition"]),
                        step=500,
                        format="$%d",
                        key=f"{prefix}{category_key}_annual_tuition",
                    ),
                    "start_age": st.slider(
                        "Start age",
                        min_value=17,
                        max_value=24,
                        value=18,
                        step=1,
                        key=f"{prefix}{category_key}_start_age",
                    ),
                    "years_needed": st.slider(
                        "Years enrolled",
                        min_value=1.0,
                        max_value=6.0,
                        value=4.0,
                        step=0.5,
                        key=f"{prefix}{category_key}_years_needed",
                    ),
                }

            elif category_key == "undergrad_housing":
                params[category_key] = {
                    "annual_room_board": st.slider(
                        "Annual housing / room and board support",
                        min_value=6000,
                        max_value=35000,
                        value=int(defaults["undergrad_room_board"]),
                        step=250,
                        format="$%d",
                        key=f"{prefix}{category_key}_annual_room_board",
                    ),
                    "start_age": st.slider(
                        "Start age",
                        min_value=17,
                        max_value=24,
                        value=18,
                        step=1,
                        key=f"{prefix}{category_key}_start_age",
                    ),
                    "years_needed": st.slider(
                        "Years of support",
                        min_value=1.0,
                        max_value=6.0,
                        value=4.0,
                        step=0.5,
                        key=f"{prefix}{category_key}_years_needed",
                    ),
                }

            elif category_key == "graduate_school_2":
                params[category_key] = {
                    "annual_tuition": st.slider(
                        "Annual graduate school cost",
                        min_value=5000,
                        max_value=50000,
                        value=int(defaults["graduate_school_annual"]),
                        step=250,
                        format="$%d",
                        key=f"{prefix}{category_key}_annual_tuition",
                    ),
                    "start_age": st.slider(
                        "Start age",
                        min_value=20,
                        max_value=30,
                        value=22,
                        step=1,
                        key=f"{prefix}{category_key}_start_age",
                    ),
                }

            elif category_key == "graduate_school_4":
                params[category_key] = {
                    "annual_tuition": st.slider(
                        "Annual graduate school cost",
                        min_value=5000,
                        max_value=50000,
                        value=int(defaults["graduate_school_annual"]),
                        step=250,
                        format="$%d",
                        key=f"{prefix}{category_key}_annual_tuition",
                    ),
                    "start_age": st.slider(
                        "Start age",
                        min_value=20,
                        max_value=30,
                        value=22,
                        step=1,
                        key=f"{prefix}{category_key}_start_age",
                    ),
                }

            elif category_key == "medical_school":
                params[category_key] = {
                    "annual_tuition": st.slider(
                        "Annual medical school cost",
                        min_value=20000,
                        max_value=100000,
                        value=int(defaults["medical_school_annual"]),
                        step=500,
                        format="$%d",
                        key=f"{prefix}{category_key}_annual_tuition",
                    ),
                    "start_age": st.slider(
                        "Start age",
                        min_value=21,
                        max_value=30,
                        value=22,
                        step=1,
                        key=f"{prefix}{category_key}_start_age",
                    ),
                    "years_needed": st.slider(
                        "Years in medical school",
                        min_value=4.0,
                        max_value=6.0,
                        value=4.0,
                        step=0.5,
                        key=f"{prefix}{category_key}_years_needed",
                    ),
                }

            elif category_key == "dental_school":
                params[category_key] = {
                    "annual_tuition": st.slider(
                        "Annual dental school cost",
                        min_value=20000,
                        max_value=100000,
                        value=int(defaults["dental_school_annual"]),
                        step=500,
                        format="$%d",
                        key=f"{prefix}{category_key}_annual_tuition",
                    ),
                    "start_age": st.slider(
                        "Start age",
                        min_value=21,
                        max_value=30,
                        value=22,
                        step=1,
                        key=f"{prefix}{category_key}_start_age",
                    ),
                    "years_needed": st.slider(
                        "Years in dental school",
                        min_value=3.0,
                        max_value=5.0,
                        value=4.0,
                        step=0.5,
                        key=f"{prefix}{category_key}_years_needed",
                    ),
                }

            elif category_key == "law_school":
                params[category_key] = {
                    "annual_tuition": st.slider(
                        "Annual law school cost",
                        min_value=15000,
                        max_value=90000,
                        value=int(defaults["law_school_annual"]),
                        step=500,
                        format="$%d",
                        key=f"{prefix}{category_key}_annual_tuition",
                    ),
                    "start_age": st.slider(
                        "Start age",
                        min_value=21,
                        max_value=30,
                        value=22,
                        step=1,
                        key=f"{prefix}{category_key}_start_age",
                    ),
                    "years_needed": st.slider(
                        "Years in law school",
                        min_value=2.0,
                        max_value=4.0,
                        value=3.0,
                        step=0.5,
                        key=f"{prefix}{category_key}_years_needed",
                    ),
                }

            elif category_key == "veterinary_school":
                params[category_key] = {
                    "annual_tuition": st.slider(
                        "Annual veterinary school cost",
                        min_value=15000,
                        max_value=90000,
                        value=int(defaults["veterinary_school_annual"]),
                        step=500,
                        format="$%d",
                        key=f"{prefix}{category_key}_annual_tuition",
                    ),
                    "start_age": st.slider(
                        "Start age",
                        min_value=21,
                        max_value=30,
                        value=22,
                        step=1,
                        key=f"{prefix}{category_key}_start_age",
                    ),
                    "years_needed": st.slider(
                        "Years in veterinary school",
                        min_value=3.0,
                        max_value=5.0,
                        value=4.0,
                        step=0.5,
                        key=f"{prefix}{category_key}_years_needed",
                    ),
                }

            elif category_key == "adult_support":
                params[category_key] = {
                    "monthly_housing": st.slider(
                        "Monthly housing support",
                        min_value=0,
                        max_value=5000,
                        value=int(defaults["adult_housing_support_monthly"]),
                        step=50,
                        format="$%d",
                        key=f"{prefix}{category_key}_monthly_housing",
                    ),
                    "monthly_stipend": st.slider(
                        "Monthly stipend / living support",
                        min_value=0,
                        max_value=4000,
                        value=int(defaults["adult_stipend_monthly"]),
                        step=50,
                        format="$%d",
                        key=f"{prefix}{category_key}_monthly_stipend",
                    ),
                    "start_age": st.slider(
                        "Support starts at age",
                        min_value=22,
                        max_value=30,
                        value=24,
                        step=1,
                        key=f"{prefix}{category_key}_start_age",
                    ),
                    "years_needed": st.slider(
                        "Years of support",
                        min_value=1.0,
                        max_value=8.0,
                        value=6.0,
                        step=0.5,
                        key=f"{prefix}{category_key}_years_needed",
                    ),
                }

            elif category_key == "food":
                params[category_key] = {
                    "spending_multiplier": st.slider(
                        "Food spending level",
                        min_value=0.5,
                        max_value=2.0,
                        value=1.0,
                        step=0.05,
                        key=f"{prefix}{category_key}_spending_multiplier",
                    ),
                    "end_age": st.slider(
                        "Food support ends at age",
                        min_value=10,
                        max_value=30,
                        value=22,
                        step=1,
                        key=f"{prefix}{category_key}_end_age",
                    ),
                }

            elif category_key == "clothing":
                params[category_key] = {
                    "spending_multiplier": st.slider(
                        "Clothing spending level",
                        min_value=0.4,
                        max_value=2.0,
                        value=1.0,
                        step=0.05,
                        key=f"{prefix}{category_key}_spending_multiplier",
                    ),
                    "end_age": st.slider(
                        "Clothing support ends at age",
                        min_value=10,
                        max_value=30,
                        value=22,
                        step=1,
                        key=f"{prefix}{category_key}_end_age",
                    ),
                }

            elif category_key == "toys":
                params[category_key] = {
                    "spending_multiplier": st.slider(
                        "Toy spending level",
                        min_value=0.2,
                        max_value=2.0,
                        value=1.0,
                        step=0.05,
                        key=f"{prefix}{category_key}_spending_multiplier",
                    ),
                    "end_age": st.slider(
                        "Toy-heavy years end at age",
                        min_value=6,
                        max_value=18,
                        value=15,
                        step=1,
                        key=f"{prefix}{category_key}_end_age",
                    ),
                }

            elif category_key == "house_cleaning":
                params[category_key] = {
                    "hourly_rate": st.slider(
                        "Hourly house cleaning rate",
                        min_value=10.0,
                        max_value=60.0,
                        value=float(defaults["house_cleaning_hourly"]),
                        step=0.5,
                        format="$%.2f",
                        key=f"{prefix}{category_key}_hourly_rate",
                    ),
                    "hours_per_visit": st.slider(
                        "Hours per cleaning visit",
                        min_value=1.0,
                        max_value=10.0,
                        value=3.0,
                        step=0.5,
                        key=f"{prefix}{category_key}_hours_per_visit",
                    ),
                    "cleanings_per_month": st.slider(
                        "Cleanings per month",
                        min_value=0.5,
                        max_value=8.0,
                        value=2.0,
                        step=0.5,
                        key=f"{prefix}{category_key}_cleanings_per_month",
                    ),
                    "start_age": st.slider(
                        "Child age when this starts",
                        min_value=0,
                        max_value=18,
                        value=0,
                        step=1,
                        key=f"{prefix}{category_key}_start_age",
                    ),
                    "years_needed": st.slider(
                        "Years of house cleaning support",
                        min_value=0.5,
                        max_value=25.0,
                        value=8.0,
                        step=0.5,
                        key=f"{prefix}{category_key}_years_needed",
                    ),
                }

            elif category_key == "travel":
                params[category_key] = {
                    "vacations_per_year": st.slider(
                        "Family vacations per year",
                        min_value=0.0,
                        max_value=3.0,
                        value=1.5,
                        step=0.5,
                        key=f"{prefix}{category_key}_vacations_per_year",
                    ),
                    "cost_per_trip": st.slider(
                        "Extra cost per child per trip",
                        min_value=100,
                        max_value=4000,
                        value=int(defaults["travel_cost_per_trip"]),
                        step=50,
                        format="$%d",
                        key=f"{prefix}{category_key}_cost_per_trip",
                    ),
                    "end_age": st.slider(
                        "Trips continue through age",
                        min_value=5,
                        max_value=30,
                        value=18,
                        step=1,
                        key=f"{prefix}{category_key}_end_age",
                    ),
                }

            elif category_key == "orthodontics":
                params[category_key] = {
                    "treatment_cost": st.slider(
                        "Total orthodontia cost",
                        min_value=1500,
                        max_value=12000,
                        value=6000,
                        step=250,
                        format="$%d",
                        key=f"{prefix}{category_key}_treatment_cost",
                    ),
                    "start_age": st.slider(
                        "Treatment starts at age",
                        min_value=8,
                        max_value=18,
                        value=13,
                        step=1,
                        key=f"{prefix}{category_key}_start_age",
                    ),
                }

            elif category_key == "expensive_hobbies":
                params[category_key] = {
                    "annual_cost": st.slider(
                        "Annual premium hobby budget",
                        min_value=500,
                        max_value=25000,
                        value=int(defaults["hobby_annual"]),
                        step=100,
                        format="$%d",
                        key=f"{prefix}{category_key}_annual_cost",
                    ),
                    "start_age": st.slider(
                        "Activity starts at age",
                        min_value=2,
                        max_value=18,
                        value=6,
                        step=1,
                        key=f"{prefix}{category_key}_start_age",
                    ),
                    "years_needed": st.slider(
                        "Years active",
                        min_value=1.0,
                        max_value=18.0,
                        value=10.0,
                        step=0.5,
                        key=f"{prefix}{category_key}_years_needed",
                    ),
                }

            elif category_key == "medical_insurance":
                params[category_key] = {
                    "coverage_multiplier": st.slider(
                        "Medical spending level",
                        min_value=0.5,
                        max_value=2.0,
                        value=1.0,
                        step=0.05,
                        key=f"{prefix}{category_key}_coverage_multiplier",
                    ),
                    "end_age": st.slider(
                        "Coverage support ends at age",
                        min_value=10,
                        max_value=30,
                        value=26,
                        step=1,
                        key=f"{prefix}{category_key}_end_age",
                    ),
                }

            elif category_key == "after_school_sports":
                params[category_key] = {
                    "annual_cost": st.slider(
                        "Annual sports / activities budget",
                        min_value=200,
                        max_value=10000,
                        value=int(defaults["sports_annual"]),
                        step=50,
                        format="$%d",
                        key=f"{prefix}{category_key}_annual_cost",
                    ),
                    "start_age": st.slider(
                        "Activities start at age",
                        min_value=6,
                        max_value=15,
                        value=11,
                        step=1,
                        key=f"{prefix}{category_key}_start_age",
                    ),
                    "years_needed": st.slider(
                        "Years active",
                        min_value=1.0,
                        max_value=12.0,
                        value=7.0,
                        step=0.5,
                        key=f"{prefix}{category_key}_years_needed",
                    ),
                }

            if children_count > 1:
                rule = get_multi_child_rule(category_key)
                if rule and rule["mode"] == "shared_service":
                    params[category_key]["additional_child_cost"] = (
                        st.slider(
                            "Extra household cost for each additional simultaneous child",
                            min_value=0,
                            max_value=100,
                            value=int(rule["default_additional_child_cost"] * 100),
                            step=5,
                            format="%d%%",
                            help="A value of 20% means two children cost 1.2x the single-child service cost during overlapping years.",
                            key=f"{prefix}{category_key}_additional_child_cost",
                        )
                        / 100
                    )

                if rule and rule["mode"] == "handoff":
                    params[category_key]["reuse_rate"] = (
                        st.slider(
                            "Reusable or hand-me-down share for later children",
                            min_value=0,
                            max_value=90,
                            value=int(rule["default_reuse_rate"] * 100),
                            step=5,
                            format="%d%%",
                            help="Applies to second and later children. Very close sibling spacing automatically reduces how much of this reuse can actually happen.",
                            key=f"{prefix}{category_key}_reuse_rate",
                        )
                        / 100
                    )
                    spacing_note = rule.get("full_reuse_spacing_years", 1.0)
                    st.caption(
                        f"The model reaches full reuse for this category once siblings are about {spacing_note:.0f} year(s) apart."
                    )

            params[category_key]["target_children"] = render_child_target_selector(
                category_key,
                children_count,
                prefix,
            )

    return params


def build_line_chart(years: list[int], total_series: list[float], per_active_child_series: list[float]) -> go.Figure:
    figure = go.Figure()
    figure.add_trace(
        go.Scatter(
            x=years,
            y=total_series,
            mode="lines",
            name="Household total",
            line={"width": 4, "color": "#2dd4bf"},
            hovertemplate="Year %{x}<br>$%{y:,.0f}<extra></extra>",
        )
    )
    figure.add_trace(
        go.Scatter(
            x=years,
            y=per_active_child_series,
            mode="lines",
            name="Average per active child",
            line={"width": 2, "dash": "dot", "color": "#f59e0b"},
            hovertemplate="Year %{x}<br>$%{y:,.0f}<extra></extra>",
        )
    )
    figure.update_layout(
        title={
            "text": "Annual spend over time",
            "x": 0.02,
            "xanchor": "left",
            "y": 0.98,
            "yanchor": "top",
        },
        height=440,
        margin={"l": 82, "r": 28, "t": 92, "b": 72},
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.02, "x": 0},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"color": CHART_TEXT_COLOR},
        hoverlabel={"bgcolor": "#0f172a", "font_color": CHART_TEXT_COLOR},
    )
    figure.update_xaxes(
        title="Years from now",
        title_standoff=18,
        automargin=True,
        gridcolor=CHART_GRID_COLOR,
        linecolor=CHART_GRID_COLOR,
    )
    figure.update_yaxes(
        title="Annual spend",
        title_standoff=18,
        automargin=True,
        tickprefix="$",
        separatethousands=True,
        gridcolor=CHART_GRID_COLOR,
        zerolinecolor=CHART_GRID_COLOR,
    )
    return figure


def build_category_bar_chart(category_df: pd.DataFrame) -> go.Figure:
    chart_df = category_df.sort_values("Total", ascending=True)
    figure = px.bar(
        chart_df,
        x="Total",
        y="Category",
        orientation="h",
        text="Total label",
        color="Category",
        custom_data=["Full category"],
        color_discrete_sequence=CHART_COLOR_SEQUENCE,
    )
    figure.update_traces(
        textposition="outside",
        textfont={"color": CHART_TEXT_COLOR},
        hovertemplate="%{customdata[0]}<br>$%{x:,.0f}<extra></extra>",
        marker_line_width=1,
        marker_line_color="rgba(255, 255, 255, 0.08)",
        cliponaxis=False,
    )
    figure.update_layout(
        title={
            "text": "Lifetime cost by selected category",
            "x": 0.02,
            "xanchor": "left",
            "y": 0.98,
            "yanchor": "top",
        },
        height=max(420, 26 * len(chart_df) + 160),
        margin={"l": 24, "r": 120, "t": 92, "b": 76},
        showlegend=False,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"color": CHART_TEXT_COLOR},
        hoverlabel={"bgcolor": "#0f172a", "font_color": CHART_TEXT_COLOR},
    )
    figure.update_xaxes(
        title="Lifetime spend",
        title_standoff=18,
        automargin=True,
        tickprefix="$",
        separatethousands=True,
        gridcolor=CHART_GRID_COLOR,
        zerolinecolor=CHART_GRID_COLOR,
    )
    figure.update_yaxes(title="", automargin=True)
    return figure


def main() -> None:
    st.set_page_config(page_title=APP_TITLE, layout="wide")
    st.markdown(
        """
        <style>
        :root {
          color-scheme: dark;
          --fp-bg: #08111f;
          --fp-surface: rgba(13, 22, 37, 0.88);
          --fp-surface-strong: rgba(11, 19, 32, 0.95);
          --fp-surface-soft: rgba(18, 30, 49, 0.72);
          --fp-border: rgba(148, 163, 184, 0.18);
          --fp-border-strong: rgba(45, 212, 191, 0.28);
          --fp-text: #e5edf6;
          --fp-muted: #acc0d4;
          --fp-shadow: rgba(2, 6, 23, 0.34);
          --fp-sidebar-shadow: rgba(2, 6, 23, 0.24);
          --fp-gradient-top: rgba(45, 212, 191, 0.12);
          --fp-gradient-warm: rgba(245, 158, 11, 0.10);
        }
        .stApp {
          color: var(--fp-text);
          background-color: var(--fp-bg);
          background-image:
            radial-gradient(circle at top left, var(--fp-gradient-top), transparent 28%),
            radial-gradient(circle at top right, var(--fp-gradient-warm), transparent 24%),
            linear-gradient(180deg, rgba(255, 255, 255, 0.02) 0%, rgba(15, 23, 42, 0.02) 100%);
        }
        .block-container {
          padding-top: 2rem;
          padding-bottom: 3rem;
          max-width: 1400px;
        }
        [data-testid="stAppViewContainer"],
        [data-testid="stHeader"] {
          background: transparent;
        }
        h1, h2, h3, h4 {
          font-family: "Iowan Old Style", "Palatino Linotype", Georgia, serif;
          letter-spacing: -0.02em;
          color: var(--fp-text);
        }
        html, body, [class*="css"] {
          font-family: "Avenir Next", "Segoe UI", "Helvetica Neue", sans-serif;
        }
        .stApp p,
        .stApp li,
        .stApp label,
        .stApp legend,
        .stApp [data-testid="stMarkdownContainer"] p,
        .stApp [data-testid="stMarkdownContainer"] li {
          color: var(--fp-text);
        }
        .stApp [data-testid="stCaptionContainer"],
        .stApp [data-testid="stCaptionContainer"] p,
        .stApp [data-testid="stCaptionContainer"] span,
        .stApp small {
          color: var(--fp-muted) !important;
        }
        .stApp a {
          color: #7dd3fc;
        }
        .metric-card {
          background: var(--fp-surface);
          border: 1px solid var(--fp-border);
          border-radius: 18px;
          padding: 1rem 1.1rem 1rem 1.1rem;
          box-shadow: 0 16px 40px var(--fp-shadow);
          min-height: 150px;
        }
        .metric-label {
          color: var(--fp-muted);
          font-size: 0.9rem;
          font-weight: 600;
          margin-bottom: 0.55rem;
        }
        .metric-value {
          color: var(--fp-text);
          font-size: 2rem;
          font-weight: 800;
          line-height: 1.1;
          margin-bottom: 0.6rem;
        }
        .metric-note {
          color: var(--fp-muted);
          font-size: 0.9rem;
          line-height: 1.45;
        }
        div[data-testid="stSidebar"] {
          background: var(--fp-surface-strong);
          border-right: 1px solid var(--fp-border);
          box-shadow: 10px 0 26px var(--fp-sidebar-shadow);
        }
        div[data-testid="stSidebar"] * {
          color: var(--fp-text);
        }
        div[data-testid="stExpander"] {
          background: var(--fp-surface);
          border: 1px solid var(--fp-border);
          border-radius: 16px;
          overflow: hidden;
          box-shadow: 0 10px 24px var(--fp-shadow);
        }
        div[data-testid="stExpander"] summary,
        div[data-testid="stExpander"] summary p {
          color: var(--fp-text);
        }
        div[data-testid="stElementToolbar"] {
          color: var(--fp-muted);
        }
        div[data-testid="stAlert"] {
          background: var(--fp-surface-soft);
          border: 1px solid var(--fp-border);
          border-radius: 16px;
        }
        div[data-baseweb="select"] > div,
        div[data-baseweb="base-input"] > div,
        div[data-baseweb="input"] > div,
        div[role="listbox"],
        div[data-testid="stDataFrame"],
        div[data-testid="stTable"] {
          background: rgba(10, 18, 31, 0.92);
          color: var(--fp-text);
          border-color: var(--fp-border) !important;
        }
        div[data-baseweb="tag"] {
          background: rgba(45, 212, 191, 0.16);
          color: var(--fp-text);
        }
        div.stButton > button {
          background: linear-gradient(135deg, rgba(45, 212, 191, 0.16), rgba(56, 189, 248, 0.14));
          border: 1px solid var(--fp-border);
          border-radius: 999px;
          color: var(--fp-text);
          font-weight: 600;
        }
        div.stButton > button:hover {
          border-color: var(--fp-border-strong);
          color: #f8fafc;
        }
        .preset-card {
          background: var(--fp-surface);
          border: 1px solid var(--fp-border);
          border-radius: 20px;
          padding: 1rem 1rem 0.95rem 1rem;
          min-height: 182px;
          box-shadow: 0 14px 34px var(--fp-shadow);
          margin-bottom: 0.75rem;
        }
        .preset-card-active {
          border-color: var(--fp-border-strong);
          box-shadow: 0 18px 38px rgba(8, 145, 178, 0.16);
        }
        .preset-kicker {
          color: #67e8f9;
          font-size: 0.76rem;
          font-weight: 700;
          letter-spacing: 0.06em;
          text-transform: uppercase;
          margin-bottom: 0.55rem;
        }
        .preset-card h4 {
          margin: 0 0 0.45rem 0;
          font-size: 1.16rem;
        }
        .preset-card p {
          color: var(--fp-muted);
          min-height: 4.9rem;
          margin-bottom: 0.8rem;
          line-height: 1.45;
        }
        .preset-meta {
          color: var(--fp-text);
          font-size: 0.82rem;
          font-weight: 600;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    preset_configs = build_preset_configs()

    st.title(APP_TITLE)
    st.markdown(
        "A planning tool for modeling the cost of adding children to your family, "
        "with adjustable assumptions, location-sensitive defaults, and a 30+ year cost timeline.\n\n"
        "Time to fortify yourself, squint bravely at the future, and see what the adorable chaos might really cost. "
        "Have fun, keep it playful, and do not let the spreadsheet goblin overwhelm you."
    )
    render_preset_picker(preset_configs)
    st.divider()

    with st.sidebar:
        st.header("1. Setup")
        location_key = st.selectbox(
            "Choose a home location",
            options=list(LOCATION_DATA.keys()),
            format_func=lambda key: LOCATION_DATA[key]["label"],
            key=SETUP_WIDGET_KEYS["location_key"],
        )
        defaults = build_location_defaults(location_key)

        children_count = st.slider(
            "Future children to model",
            min_value=1,
            max_value=4,
            value=1,
            step=1,
            key=SETUP_WIDGET_KEYS["children_count"],
        )
        spacing_years = st.slider(
            "Years between births",
            min_value=1,
            max_value=8,
            value=3,
            step=1,
            key=SETUP_WIDGET_KEYS["spacing_years"],
        )
        inflation_rate_percent = st.slider(
            "General inflation assumption",
            min_value=0.0,
            max_value=6.0,
            value=2.5,
            step=0.1,
            format="%.1f%%",
            key=SETUP_WIDGET_KEYS["inflation_rate_percent"],
        )
        education_premium_percent = st.slider(
            "Extra annual inflation for college / grad school",
            min_value=0.0,
            max_value=4.0,
            value=1.0,
            step=0.1,
            format="%.1f%%",
            key=SETUP_WIDGET_KEYS["education_premium_percent"],
        )
        display_mode = st.radio(
            "Display amounts in",
            options=["Nominal future dollars", "Today's dollars"],
            horizontal=False,
            key=SETUP_WIDGET_KEYS["display_mode"],
        )
        inflation_rate = inflation_rate_percent / 100
        education_premium = education_premium_percent / 100

        st.divider()
        st.subheader("Local benchmarks")
        st.metric("Babysitter rate", f"${defaults['babysitter_hourly']:.2f}/hr")
        st.metric("Night nurse rate", f"${defaults['night_nanny_hourly']:.2f}/hr")
        st.metric("Preschool / childcare", format_currency(defaults["preschool_annual"]))
        st.metric("Public university tuition", format_currency(defaults["public_university_tuition"]))
        st.metric("Teen car insurance", format_currency(defaults["teen_car_insurance_annual"]))

        with st.expander("Virtual tip jar (totally optional)", expanded=False):
            st.caption(
                "If this app saved you from a spreadsheet spiral and you feel like tossing the developer an ETH high-five, the jar lives here."
            )
            st.code(TIP_JAR_ETH_ADDRESS, language=None)
            st.caption("No pressure. The planner works exactly the same either way.")

    st.header("2. Choose expense categories")
    st.caption("These checkboxes determine which categories flow into the projection. You can fine-tune each selected category in the next section.")

    selected_categories = []
    group_columns = st.columns(2)
    group_items = list(CATEGORY_GROUPS.items())
    for index, (group_name, category_keys) in enumerate(group_items):
        with group_columns[index % 2]:
            with st.expander(group_name, expanded=True):
                for category_key in category_keys:
                    if st.checkbox(
                        CATEGORY_META[category_key]["label"],
                        value=CATEGORY_META[category_key]["default_selected"],
                        help=CATEGORY_META[category_key]["description"],
                        key=f"select_{category_key}",
                    ):
                        selected_categories.append(category_key)

    st.header("3. Tune the selected assumptions")
    if not selected_categories:
        st.info("Select at least one category above to unlock the sliders and the projection charts.")
        return
    if children_count > 1:
        st.caption(
            "For multiple children, relevant categories now include overlap and hand-me-down controls so the model does not simply multiply everything at full cost."
        )

    category_params = get_category_params(location_key, selected_categories, defaults, children_count)

    if "public_university" in selected_categories and "private_university" in selected_categories:
        overlapping_children = set(category_params["public_university"]["target_children"]).intersection(
            category_params["private_university"]["target_children"]
        )
        if overlapping_children:
            st.warning(
                "Public and private university are both selected for at least one of the same children, so those college paths will stack together for those children."
            )

    professional_tracks = {
        "graduate_school_2",
        "graduate_school_4",
        "medical_school",
        "dental_school",
        "law_school",
        "veterinary_school",
    }
    targeted_tracks = professional_tracks.intersection(selected_categories)
    if len(targeted_tracks) > 1:
        children_with_multiple_tracks = []
        for child_index in range(children_count):
            track_count = sum(
                child_index in category_params[category_key]["target_children"]
                for category_key in targeted_tracks
            )
            if track_count > 1:
                children_with_multiple_tracks.append(child_label(child_index).lower())

        if children_with_multiple_tracks:
            child_phrase = ", ".join(children_with_multiple_tracks)
            st.warning(
                f"Multiple graduate or professional tracks are assigned to {child_phrase}, so those paths will stack together in the projection."
            )

    projection = build_family_projection(
        selected_categories,
        category_params,
        defaults,
        children_count,
        spacing_years,
        inflation_rate,
        education_premium,
    )

    if display_mode == "Nominal future dollars":
        household_series = projection["household_nominal"]
        average_per_active_child = projection["average_per_active_child_nominal"]
        category_series = projection["per_category_nominal"]
        mode_note = "Includes inflation over time."
        all_child_series = projection["per_child_nominal_totals"]
    else:
        household_series = projection["household_real"]
        average_per_active_child = projection["average_per_active_child_real"]
        category_series = projection["per_category_real"]
        mode_note = "Holds everything in today's dollars for easier comparison."
        all_child_series = projection["per_child_real_totals"]

    st.header("4. Results")
    st.caption(mode_note)

    if children_count > 1:
        child_options = ["Average across children"] + [child_label(index) for index in range(children_count)]
        summary_focus = st.selectbox(
            "Per-child summary focus",
            options=child_options,
            index=0,
            help="Use this to inspect the average child path or a specific child when categories are assigned unevenly.",
        )
        if summary_focus == "Average across children":
            per_child_series = average_series(all_child_series)
            per_child_title = "Average child total, years 0-30"
            per_child_note = "Average of the modeled children after any child-specific category assignments."
        else:
            selected_child_index = child_options.index(summary_focus) - 1
            per_child_series = all_child_series[selected_child_index]
            per_child_title = f"{summary_focus} total, years 0-30"
            per_child_note = "This child's life-stage cost path under the current category assignments."
    else:
        summary_focus = "Only child"
        per_child_series = all_child_series[0]
        per_child_title = "Per-child total, years 0-30"
        per_child_note = "The modeled lifetime cost for one child under the selected assumptions."

    total_per_child = sum(per_child_series)
    household_total = sum(household_series)
    peak_annual = max(household_series)
    peak_year = household_series.index(peak_annual)

    metric_columns = st.columns(4)
    with metric_columns[0]:
        render_metric_card(per_child_title, format_currency_compact(total_per_child), per_child_note)
    with metric_columns[1]:
        render_metric_card("Household total", format_currency_compact(household_total), f"Across {children_count} child(ren) and the full modeled household timeline.")
    with metric_columns[2]:
        render_metric_card("Peak annual household spend", format_currency_compact(peak_annual), f"The highest yearly spend lands in year {peak_year} from today.")
    with metric_columns[3]:
        render_metric_card(
            "Average annual spend for this path",
            format_currency_compact(total_per_child / PER_CHILD_HORIZON),
            "Simple average across ages 0-30 for the current per-child summary focus.",
        )

    chart_columns = st.columns([1.35, 1.0])
    years = list(range(projection["total_horizon"]))
    with chart_columns[0]:
        st.plotly_chart(
            build_line_chart(years, household_series, average_per_active_child),
            use_container_width=True,
            theme=None,
            config={"displayModeBar": False},
        )
    with chart_columns[1]:
        category_df = pd.DataFrame(
            [
                {
                    "Category": short_category_label(key),
                    "Full category": CATEGORY_META[key]["label"],
                    "Total": sum(values),
                    "Total label": format_currency_compact(sum(values)),
                }
                for key, values in category_series.items()
            ]
        )
        st.plotly_chart(
            build_category_bar_chart(category_df),
            use_container_width=True,
            theme=None,
            config={"displayModeBar": False},
        )

    summary_columns = st.columns([1.05, 1.0])
    with summary_columns[0]:
        st.subheader("Per-child age-band summary")
        st.caption(
            f"Showing {summary_focus.lower()}. These buckets are reported exactly as requested, including the overlapping 16-18 / 18-22 / 22-30 bands."
        )
        age_band_df = build_age_band_summary(per_child_series)
        st.dataframe(
            age_band_df.style.format(
                {
                    "Total cost": "${:,.0f}",
                    "Average per year": "${:,.0f}",
                    "Average per month": "${:,.0f}",
                }
            ),
            use_container_width=True,
            hide_index=True,
        )

    with summary_columns[1]:
        st.subheader("Annual household detail")
        detail_df = pd.DataFrame(
            {
                "Year from now": years,
                "Active children": projection["active_children"],
                "Household total": household_series,
                "Avg per active child": average_per_active_child,
            }
        )
        st.dataframe(
            detail_df.style.format(
                {
                    "Household total": "${:,.0f}",
                    "Avg per active child": "${:,.0f}",
                }
            ),
            use_container_width=True,
            hide_index=True,
            height=380,
        )

    with st.expander("Sources and methodology", expanded=False):
        st.markdown(
            "The app stores its default assumptions locally. Location-sensitive defaults come from county-level MIT Living Wage data and local Care.com rate pages; education and teen-driving defaults come from current national/state reference data. Clothing, toys, furniture and equipment, travel, orthodontics, pregnancy and birth costs, school-year add-ons, and premium hobbies are intentionally modeled as editable planning heuristics so you can tune them to your household."
        )
        st.markdown(
            "- In multi-child scenarios, selected categories use one of three approaches: full per-child stacking, shared-service overlap scaling, or hand-me-down/reuse scaling for younger children."
        )
        for source in SOURCE_LIBRARY:
            st.markdown(
                f"- [{source['title']}]({source['url']}): {source['applies_to']}. {source['note']}"
            )
        st.markdown(
            f"- The undergrad housing slider defaults to the national public room-and-board benchmark. For reference, the private room-and-board benchmark used during design was {format_currency(PRIVATE_UNDERGRAD_ROOM_BOARD)}."
        )


if __name__ == "__main__":
    main()
