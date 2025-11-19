ROUTE_DATA = {
    ("Tashkent", "Samarkand"): {
        "bus": {
            "station": "Tashkent Central Bus Station",
            "phone": "+998712001010",
            "address": "Chilonzor district, Bunyodkor shoh ko'chasi",
        },
        "train": {
            "station": "Tashkent Railway Station",
            "schedule": "Afrosiyob bullet trains depart 07:30 and 18:00 daily",
        },
        "taxis": [
            {"name": "UzTaxi", "phone": "+998901112233"},
            {"name": "MegaTaxi", "phone": "+998903334455"},
        ],
        "timetable": [
            {"transport": "Bus", "time": "08:00", "notes": "Every 2 hours"},
            {"transport": "Train", "time": "07:30", "notes": "Afrosiyob"},
            {"transport": "Train", "time": "18:00", "notes": "Sharq train"},
        ],
    },
    ("Samarkand", "Bukhara"): {
        "bus": {
            "station": "Samarkand Central Station",
            "phone": "+998662226644",
            "address": "Registan street 45",
        },
        "train": {
            "station": "Samarkand Railway",
            "schedule": "Fast train departs 16:10 daily",
        },
        "taxis": [
            {"name": "Registan Taxi", "phone": "+998933216644"},
        ],
        "timetable": [
            {"transport": "Bus", "time": "09:00", "notes": "Via A380"},
            {"transport": "Mini-bus", "time": "12:00", "notes": "Direct"},
        ],
    },
}

