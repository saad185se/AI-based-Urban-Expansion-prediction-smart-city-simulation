"""IP-05: find the date and the source of an image from its file name.

Landsat and Sentinel files have standard names:
    LC08_L2SP_149038_20150412_20200909_02_T1_SR_B4.TIF   -> Landsat 8, 12 April 2015
    S2A_MSIL2A_20250315T054641_N0511_R048_T43RDQ.tif     -> Sentinel-2, 15 March 2025
"""
import re
from datetime import datetime

SOURCES = {'LT04': 'Landsat 4', 'LT05': 'Landsat 5', 'LE07': 'Landsat 7', 'LC08': 'Landsat 8', 'LC09': 'Landsat 9',
           'S2A': 'Sentinel-2', 'S2B': 'Sentinel-2', 'S2C': 'Sentinel-2'}


def find_source(name):
    """The satellite, or an empty text when the name does not tell it."""
    start = name.upper().split('_')[0]
    return SOURCES.get(start, '')


def find_date(name):
    """The first real date (YYYYMMDD) in the name, or None."""
    for digits in re.findall(r'(?<!\d)(?:19|20)\d{6}(?!\d)', name):
        try:
            return datetime.strptime(digits, '%Y%m%d').date()
        except ValueError:
            continue  # for example month 13
    return None
