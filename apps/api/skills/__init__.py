# -*- coding: utf-8 -*-
"""
PetMate Skills 包初始化
"""
from .pet_profile import TOOLS as PET_PROFILE_TOOLS, IMPL as PET_PROFILE_IMPL
from .home_care import TOOLS as HOME_CARE_TOOLS, IMPL as HOME_CARE_IMPL
from .pet_friendly_poi import TOOLS as POI_TOOLS, IMPL as POI_IMPL
from .co_travel_planner import TOOLS as PLANNER_TOOLS, IMPL as PLANNER_IMPL
from .pet_taxi import TOOLS as TAXI_TOOLS, IMPL as TAXI_IMPL
from .pet_supplies_order import TOOLS as SUPPLIES_TOOLS, IMPL as SUPPLIES_IMPL
from .pet_grooming_book import TOOLS as GROOMING_TOOLS, IMPL as GROOMING_IMPL
from .pet_medical_consult import TOOLS as MEDICAL_TOOLS, IMPL as MEDICAL_IMPL

__all__ = [
    'PET_PROFILE_TOOLS', 'PET_PROFILE_IMPL',
    'HOME_CARE_TOOLS', 'HOME_CARE_IMPL',
    'POI_TOOLS', 'POI_IMPL',
    'PLANNER_TOOLS', 'PLANNER_IMPL',
    'TAXI_TOOLS', 'TAXI_IMPL',
    'SUPPLIES_TOOLS', 'SUPPLIES_IMPL',
    'GROOMING_TOOLS', 'GROOMING_IMPL',
    'MEDICAL_TOOLS', 'MEDICAL_IMPL'
]
