"""
Blackspot AI — sample data seeder.
Run from inside road_safety_app/:  python seed_data.py
Safe to run multiple times; duplicate rows are skipped automatically.
"""
import json
import os

os.chdir(os.path.dirname(__file__))

from app import get_db, init_db, generate_password_hash

TARGET_REPORTS = 60
TARGET_PREDICTIONS = 30

# ──────────────────────────────────────────────────────────────────────────────
# DRIVERS
# (name, username, email, password)
# ──────────────────────────────────────────────────────────────────────────────
DRIVERS = [
    ("Samer Issa",       "samer_issa",      "samer.issa@blackspotai.jo", "Driver@1234"),
    ("Khalid Abdullah",  "khalid_abdullah", "khalid@gmail.com",   "Driver@1234"),
    ("Sara Mahmoud",     "sara_mahmoud",    "sara@gmail.com",     "Driver@1234"),
    ("Omar Nassar",      "omar_nassar",     "omar@gmail.com",     "Driver@1234"),
    ("Reem Al Haddad",   "reem_haddad",     "reem@gmail.com",     "Driver@1234"),
    ("Faris Ibrahim",    "faris_ibrahim",   "faris@gmail.com",    "Driver@1234"),
    # New
    ("Layla Hassan",     "layla_hassan",    "layla@gmail.com",    "Driver@1234"),
    ("Yousef Khalil",    "yousef_khalil",   "yousef@gmail.com",   "Driver@1234"),
    ("Nadia Saleh",      "nadia_saleh",     "nadia@gmail.com",    "Driver@1234"),
    ("Maya Darwish",     "maya_darwish",     "maya.darwish@blackspotai.jo",     "Driver@1234"),
    ("Tariq Mansour",    "tariq_mansour",    "tariq.mansour@blackspotai.jo",    "Driver@1234"),
    ("Hiba Qasem",       "hiba_qasem",       "hiba.qasem@blackspotai.jo",       "Driver@1234"),
    ("Anas Haddad",      "anas_haddad",      "anas.haddad@blackspotai.jo",      "Driver@1234"),
    ("Noor Khoury",      "noor_khoury",      "noor.khoury@blackspotai.jo",      "Driver@1234"),
    ("Bilal Rashed",     "bilal_rashed",     "bilal.rashed@blackspotai.jo",     "Driver@1234"),
]

# ──────────────────────────────────────────────────────────────────────────────
# AUTHORITIES
# (full_name, military_number, national_id, department, email, password)
# ──────────────────────────────────────────────────────────────────────────────
AUTHORITIES = [
    ("Ahmad Mohammad Ali Saleh",              "123456", "9876543210",
     "Traffic Operations",            "authority@blackspotai.jo", "Auth@1234"),
    ("Lieutenant Khaled Samir Younis Awad",   "23456",  "8765432109",
     "Civil Defense - Amman",         "lt.khaled@police.jo",      "Auth@1234"),
    ("Major Samira Nour Farid Zayed",         "34567",  "7654321098",
     "Traffic Police - Zarqa",        "maj.samira@police.jo",     "Auth@1234"),
    ("Sergeant Hassan Wael Ramzi Qasim",      "45678",  "6543210987",
     "Highway Patrol - Aqaba",        "sgt.hassan@police.jo",     "Auth@1234"),
    # New
    ("Colonel Ramzi Nabil Ahmad Darwish",     "56789",  "5432109876",
     "Traffic Police - Irbid",        "col.ramzi@police.jo",      "Auth@1234"),
    ("Captain Lina Walid Hassan Nimr",        "67890",  "4321098765",
     "Civil Defense - Zarqa",         "cap.lina@police.jo",       "Auth@1234"),
    ("Lieutenant Omar Ziad Faris Mansour",    "78901",  "3210987654",
     "Highway Patrol - Jordan Valley", "lt.omar@police.jo",       "Auth@1234"),
    ("Major Rana Fadi Yousef Khoury",          "89012",  "2109876543",
     "Traffic Police - Petra",         "maj.rana@police.jo",      "Auth@1234"),
    ("Captain Tareq Jamal Nasser Haddad",      "90123",  "1098765432",
     "Civil Defense - Aqaba",          "cap.tareq@police.jo",     "Auth@1234"),
]

# ──────────────────────────────────────────────────────────────────────────────
# EXTRA ADMINS  (the default Admin1 is seeded by init_db in app.py)
# ──────────────────────────────────────────────────────────────────────────────
ADMINS = [
    {"name": "Operations Admin",       "username": "admin2",       "email": "admin2@blackspotai.jo",        "password": "Admin@1234"},
    {"name": "Platform Administrator", "username": "system_admin", "email": "system.admin@blackspotai.jo", "password": "Admin@1234"},
    {"name": "Safety Data Admin",      "username": "safety_admin", "email": "safety.admin@blackspotai.jo", "password": "Admin@1234"},
]

# ──────────────────────────────────────────────────────────────────────────────
# REPORTS
# (reporter_username_or_None, reporter_name, location, description,
#  lat, lon, risk_level, status, authority_note,
#  accident_time, weather, road_condition, junction_type, traffic_control,
#  created_at)
#
# Uniqueness key: location + reporter_name + created_at
# ──────────────────────────────────────────────────────────────────────────────
REPORTS = [
    # ── batch 1 – original 16 ─────────────────────────────────────────────────
    ("khalid_abdullah", "Khalid Abdullah",
     "7th Circle - Amman",
     "Multi-vehicle collision during rush hour. Two cars involved, minor injuries reported.",
     31.9656, 35.8751, "High Risk", "Resolved",
     "Patrol dispatched. Road cleared within 40 minutes. Referral to traffic court issued.",
     "2026-05-10 08:30", "Clear", "Dry", "Roundabout", "None",
     "2026-05-10 08:45:00"),

    ("sara_mahmoud", "Sara Mahmoud",
     "University Street - Irbid",
     "Pedestrian struck by motorcycle near university gate. Victim transported to hospital.",
     32.5568, 35.8497, "High Risk", "Under Review",
     "Investigation ongoing. CCTV footage requested from municipality.",
     "2026-05-15 17:00", "Clear", "Dry", "Crosswalk", "Traffic Signal",
     "2026-05-15 17:20:00"),

    ("omar_nassar", "Omar Nassar",
     "Desert Highway - Km 45",
     "Head-on collision in foggy conditions. Road was poorly lit and markings were faded.",
     31.4850, 36.0120, "High Risk", "Resolved",
     "Temporary lighting installed. Road markings scheduled for repainting.",
     "2026-04-28 03:15", "Foggy", "Dry", "Two-way Road", "None",
     "2026-04-28 03:50:00"),

    ("reem_haddad", "Reem Al Haddad",
     "Zarqa-Amman Highway",
     "Vehicle skidded off road after rain. No injuries but significant property damage.",
     32.0704, 36.0882, "Medium Risk", "Resolved",
     "Safety barriers inspected. Drainage issue reported to road authority.",
     "2026-05-02 14:10", "Rainy", "Wet", "Straight Road", "None",
     "2026-05-02 14:30:00"),

    ("faris_ibrahim", "Faris Ibrahim",
     "Aqaba Corniche Road",
     "Two motorcycles clashed near the port entrance. One rider had minor injuries.",
     29.5363, 35.0063, "Medium Risk", "Under Review",
     None,
     "2026-05-20 19:45", "Clear", "Dry", "T-Junction", "Stop Sign",
     "2026-05-20 20:00:00"),

    ("khalid_abdullah", "Khalid Abdullah",
     "Airport Road - Amman",
     "Rear-end collision during morning peak. Traffic signal was malfunctioning.",
     31.7227, 35.9932, "High Risk", "Pending",
     None,
     "2026-05-25 07:50", "Clear", "Dry", "Signalized Intersection", "Traffic Signal",
     "2026-05-25 08:05:00"),

    ("sara_mahmoud", "Sara Mahmoud",
     "Rainbow Street - Jabal Amman",
     "Minor fender-bender in narrow street. No injuries. Road obstruction for 15 min.",
     31.9530, 35.9228, "Low Risk", "Resolved",
     "No further action required. Both drivers exchanged details.",
     "2026-05-18 12:30", "Clear", "Dry", "Narrow Street", "None",
     "2026-05-18 12:45:00"),

    ("omar_nassar", "Omar Nassar",
     "King Abdullah II Street - Mafraq",
     "Truck overturned spilling cargo on road. Major traffic disruption for 3 hours.",
     32.3424, 36.2080, "High Risk", "Resolved",
     "Road cleared. Truck operator fined. Cargo company notified of violations.",
     "2026-04-15 06:00", "Windy", "Dry", "Straight Road", "None",
     "2026-04-15 06:20:00"),

    ("reem_haddad", "Reem Al Haddad",
     "Mecca Street - Amman",
     "Slippery road after late-night rain. Three cars involved in chain collision.",
     31.9401, 35.8897, "Medium Risk", "Under Review",
     "Road condition assessment underway. Awaiting municipality response.",
     "2026-05-22 23:10", "Rainy", "Slippery", "Straight Road", "None",
     "2026-05-22 23:30:00"),

    ("faris_ibrahim", "Faris Ibrahim",
     "Dead Sea Road - Junction 12",
     "Single vehicle accident. Driver lost control on sharp curve. No other vehicles.",
     31.7000, 35.5800, "Medium Risk", "Pending",
     None,
     "2026-05-27 16:20", "Clear", "Dry", "Sharp Curve", "None",
     "2026-05-27 16:35:00"),

    ("khalid_abdullah", "Khalid Abdullah",
     "Wadi Seer Tunnel - Amman",
     "Vehicle stalled inside tunnel causing 20-min backup. No collision.",
     31.9300, 35.8200, "Low Risk", "Resolved",
     "Towing arranged. Tunnel lighting checked and found functional.",
     "2026-05-08 11:00", "Clear", "Dry", "Tunnel", "None",
     "2026-05-08 11:15:00"),

    ("sara_mahmoud", "Sara Mahmoud",
     "Salt Road - Bridge Section",
     "Near-miss — speeding vehicle drifted into oncoming lane on bridge.",
     32.0300, 35.7300, "High Risk", "Pending",
     None,
     "2026-05-28 21:30", "Clear", "Dry", "Bridge", "None",
     "2026-05-28 21:45:00"),

    (None, "Ahmad Mohammad Ali Saleh",
     "Salt Road",
     "Authority field report: missing warning sign near a sharp curve.",
     32.0392, 35.7272, "Medium Risk", "Under Review",
     None,
     "2026-05-31 15:30", "Clear", "Dry", "Curve", "None",
     "2026-05-31 15:55:00"),

    ("samer_issa", "Samer Issa",
     "Amman - Airport Road",
     "Minor crash risk near lane merge with faded road markings.",
     31.8721, 35.9474, "Medium Risk", "Pending",
     None,
     "2026-05-27 08:20", "Clear", "Dry", "Merge", "Signalized",
     "2026-05-27 08:35:00"),

    ("samer_issa", "Samer Issa",
     "Amman - 7th Circle",
     "Traffic signal timing issue causing sudden braking during peak hour.",
     31.9590, 35.8618, "High Risk", "Under Review",
     None,
     "2026-05-28 17:10", "Clear", "Dry", "Roundabout", "Traffic Signal",
     "2026-05-28 17:25:00"),

    ("samer_issa", "Samer Issa",
     "Zarqa Highway",
     "Broken shoulder barrier and debris close to the right lane.",
     32.0608, 36.0870, "High Risk", "Resolved",
     "Barrier repaired. Debris cleared by highway crew.",
     "2026-05-29 22:40", "Windy", "Dry", "Straight Road", "None",
     "2026-05-29 23:00:00"),

    # ── batch 2 – new reports ─────────────────────────────────────────────────
    ("layla_hassan", "Layla Hassan",
     "Abdali Boulevard - Amman",
     "Driver lost control on wet road during heavy rain. Car struck a curb. No other vehicles involved.",
     31.9785, 35.9167, "High Risk", "Pending",
     None,
     "2026-04-05 18:40", "Rainy", "Wet", "Straight Road", "None",
     "2026-04-05 18:55:00"),

    ("yousef_khalil", "Yousef Khalil",
     "3rd Circle - Amman",
     "Minor side-swipe between two cars exiting the roundabout. Both drivers uninjured.",
     31.9704, 35.9012, "Medium Risk", "Resolved",
     "Traffic cleared. Both drivers received minor fines for unsafe lane change.",
     "2026-04-08 10:15", "Clear", "Dry", "Roundabout", "None",
     "2026-04-08 10:30:00"),

    ("nadia_saleh", "Nadia Saleh",
     "Gardens Road - Amman",
     "Pedestrian narrowly avoided being hit by a speeding vehicle jumping a red light.",
     31.9762, 35.8932, "High Risk", "Under Review",
     "Witness statements collected. Speed camera footage under review.",
     "2026-04-10 08:05", "Clear", "Dry", "Signalized Intersection", "Traffic Signal",
     "2026-04-10 08:20:00"),

    ("khalid_abdullah", "Khalid Abdullah",
     "Shmaisani District - Amman",
     "Parked car was hit by a reversing vehicle in a busy commercial parking lot.",
     31.9751, 35.8929, "Low Risk", "Resolved",
     "Scene documented. No follow-up required. Insurance claims submitted.",
     "2026-04-12 15:30", "Clear", "Dry", "Parking Area", "None",
     "2026-04-12 15:45:00"),

    ("sara_mahmoud", "Sara Mahmoud",
     "5th Circle - Amman",
     "Strong crosswind caused a delivery van to drift across lanes on the overpass.",
     31.9560, 35.8820, "Medium Risk", "Pending",
     None,
     "2026-04-14 13:20", "Windy", "Dry", "Overpass", "None",
     "2026-04-14 13:35:00"),

    ("omar_nassar", "Omar Nassar",
     "Wadi Abdoun Bridge - Amman",
     "Two vehicles collided head-on when one ran a red light in rainy conditions.",
     31.9445, 35.8904, "High Risk", "Under Review",
     "Scene investigation underway. Dashcam footage requested from both parties.",
     "2026-04-17 07:50", "Rainy", "Wet", "Signalized Intersection", "Traffic Signal",
     "2026-04-17 08:10:00"),

    ("reem_haddad", "Reem Al Haddad",
     "Sweifieh - Amman",
     "Motorcycle skidded on loose gravel near a construction zone. Rider had minor abrasions.",
     31.9563, 35.8678, "Medium Risk", "Resolved",
     "Emergency services responded. Construction site manager warned about debris.",
     "2026-04-20 16:55", "Clear", "Dry", "Construction Zone", "None",
     "2026-04-20 17:10:00"),

    ("faris_ibrahim", "Faris Ibrahim",
     "Jabal Hussein - Amman",
     "Car door opened into traffic causing a cyclist to swerve and fall. Cyclist had bruises.",
     31.9890, 35.9221, "Low Risk", "Pending",
     None,
     "2026-04-22 09:30", "Clear", "Dry", "On-street Parking", "None",
     "2026-04-22 09:45:00"),

    ("layla_hassan", "Layla Hassan",
     "Queen Alia Highway",
     "Dense morning fog caused a pile-up of 4 vehicles near the airport exit. Two injured.",
     31.7963, 35.9897, "High Risk", "Under Review",
     "Civil defense dispatched. Two victims transported to Al-Bashir Hospital.",
     "2026-04-24 06:10", "Foggy", "Dry", "Highway Merge", "None",
     "2026-04-24 06:30:00"),

    ("yousef_khalil", "Yousef Khalil",
     "Al Wahdat Road - Amman",
     "Bus braked suddenly causing passenger injuries. Road surface had a large pothole.",
     31.9444, 35.9311, "Medium Risk", "Resolved",
     "Pothole repaired by municipality. Bus company received formal notice.",
     "2026-04-26 14:40", "Clear", "Dry", "Straight Road", "Bus Stop",
     "2026-04-26 14:55:00"),

    ("nadia_saleh", "Nadia Saleh",
     "Azmi Mufti Street - Amman",
     "Three vehicles involved in chain collision after sudden brake on slippery surface.",
     31.9622, 35.9015, "Medium Risk", "Pending",
     None,
     "2026-04-29 19:00", "Rainy", "Slippery", "Straight Road", "None",
     "2026-04-29 19:15:00"),

    ("samer_issa", "Samer Issa",
     "Hashmi Shamali - Amman",
     "Speeding car ran through a stop sign and clipped a turning vehicle at an intersection.",
     31.9981, 35.9417, "High Risk", "Resolved",
     "Area inspected. Stop sign visibility improved with new reflective markings.",
     "2026-05-01 11:20", "Cloudy", "Dry", "T-Junction", "Stop Sign",
     "2026-05-01 11:35:00"),

    ("khalid_abdullah", "Khalid Abdullah",
     "Jordan Valley Road - Deir Alla",
     "Dust storm reduced visibility to near-zero. Three cars collided on the main road.",
     32.1200, 35.6100, "Medium Risk", "Under Review",
     "Environmental conditions noted. Road advisory issued for the area.",
     "2026-05-03 12:50", "Windy", "Sandy", "Straight Road", "None",
     "2026-05-03 13:05:00"),

    ("sara_mahmoud", "Sara Mahmoud",
     "Petra Highway - Wadi Musa",
     "Tour bus drifted to the road shoulder on a steep downhill stretch. No collision.",
     30.3285, 35.4444, "High Risk", "Pending",
     None,
     "2026-05-05 10:00", "Clear", "Dry", "Mountain Road", "None",
     "2026-05-05 10:15:00"),

    ("layla_hassan", "Layla Hassan",
     "Tla Al Ali - Amman",
     "Minor rear-end collision at traffic light. Both vehicles had minimal damage.",
     31.9829, 35.8667, "Low Risk", "Resolved",
     "No injuries confirmed. Report filed and closed.",
     "2026-05-07 08:45", "Clear", "Dry", "Signalized Intersection", "Traffic Signal",
     "2026-05-07 09:00:00"),

    ("yousef_khalil", "Yousef Khalil",
     "Khalda District - Amman",
     "Car aquaplaned on a flooded section of the road after heavy overnight rain.",
     31.9679, 35.8525, "Medium Risk", "Pending",
     None,
     "2026-05-09 07:30", "Rainy", "Wet", "Straight Road", "None",
     "2026-05-09 07:45:00"),

    ("nadia_saleh", "Nadia Saleh",
     "Bayader Wadi Sir - Amman",
     "Unmarked speed bump caused a vehicle to lose control and hit a fence.",
     31.9267, 35.8044, "High Risk", "Under Review",
     "Speed bump reported to municipality for proper marking and signage.",
     "2026-05-11 17:15", "Clear", "Dry", "Residential Street", "None",
     "2026-05-11 17:30:00"),

    ("reem_haddad", "Reem Al Haddad",
     "4th Circle - Amman",
     "Pedestrian crossing was blocked by a double-parked car, forcing pedestrians into traffic.",
     31.9625, 35.8960, "Low Risk", "Resolved",
     "Patrol attended. No structural road damage found. Vehicle towed.",
     "2026-05-13 13:45", "Clear", "Dry", "Crosswalk", "Traffic Signal",
     "2026-05-13 14:00:00"),

    ("faris_ibrahim", "Faris Ibrahim",
     "Nablus Road - Amman",
     "Large pothole caused a blowout forcing the driver to stop abruptly on a busy road.",
     31.9995, 35.9287, "Medium Risk", "Pending",
     None,
     "2026-05-16 06:55", "Clear", "Dry", "Straight Road", "None",
     "2026-05-16 07:10:00"),

    ("omar_nassar", "Omar Nassar",
     "Sports City Circle - Amman",
     "Three-car pile-up during heavy rainfall near the circle exit. One driver hospitalised.",
     31.9901, 35.9039, "High Risk", "Resolved",
     "Drainage cleared. Circle area marked for surface maintenance next quarter.",
     "2026-05-19 20:30", "Rainy", "Wet", "Roundabout", "None",
     "2026-05-19 20:50:00"),

    ("layla_hassan", "Layla Hassan",
     "Shmeisani Road - Amman",
     "Vehicle cut through a red light hitting a taxi making a legal turn.",
     31.9774, 35.9032, "Medium Risk", "Under Review",
     "CCTV footage obtained. Case referred to traffic court.",
     "2026-05-21 15:10", "Clear", "Dry", "Signalized Intersection", "Traffic Signal",
     "2026-05-21 15:25:00"),

    ("yousef_khalil", "Yousef Khalil",
     "Tabarbour - Amman",
     "Fallen tree branch from roadside blocked one lane. Minor collision while avoiding it.",
     32.0231, 35.9454, "Low Risk", "Pending",
     None,
     "2026-05-23 09:00", "Windy", "Dry", "Straight Road", "None",
     "2026-05-23 09:15:00"),

    ("nadia_saleh", "Nadia Saleh",
     "Al Hussein Camp Road - Amman",
     "Van ran a stop sign and collided with a motorcycle. Motorcyclist taken to hospital.",
     31.9937, 35.9145, "Medium Risk", "Resolved",
     "Both vehicles impounded. Driver cited for failure to yield.",
     "2026-05-24 11:30", "Clear", "Dry", "T-Junction", "Stop Sign",
     "2026-05-24 11:45:00"),

    ("khalid_abdullah", "Khalid Abdullah",
     "Wadi Rum Junction - Aqaba",
     "Sand drift across highway caused two vehicles to veer off-road. No injuries.",
     29.6178, 35.4319, "Low Risk", "Pending",
     None,
     "2026-05-26 14:00", "Windy", "Sandy", "Highway", "None",
     "2026-05-26 14:15:00"),

    (None, "Lieutenant Khaled Samir Younis Awad",
     "Eastern Ring Road - Amman",
     "Authority inspection report: guardrails missing on a 200-metre stretch of the ring road.",
     31.9820, 36.0011, "High Risk", "Under Review",
     None,
     "2026-05-30 09:00", "Clear", "Dry", "Straight Road", "None",
     "2026-05-30 09:20:00"),

    ("maya_darwish", "Maya Darwish",
     "King Hussein Street - Amman",
     "Taxi and private car collided near a bus stop during lane merging.",
     31.9628, 35.9302, "Medium Risk", "Verified",
     "Report verified. Lane markings requested for repainting.",
     "2026-06-02 16:25", "Cloudy", "Dry", "Bus Stop", "None",
     "2026-06-02 16:45:00"),

    ("tariq_mansour", "Tariq Mansour",
     "Irbid Ring Road",
     "Truck rear-ended a compact vehicle in slow traffic near the industrial area.",
     32.5451, 35.8662, "High Risk", "Pending",
     None,
     "2026-06-04 07:35", "Clear", "Dry", "Highway Merge", "None",
     "2026-06-04 07:55:00"),

    ("hiba_qasem", "Hiba Qasem",
     "Zarqa New Highway",
     "Car swerved around road debris and struck the median barrier.",
     32.0825, 36.1022, "Medium Risk", "Resolved",
     "Debris removed and barrier inspection completed.",
     "2026-06-06 13:10", "Windy", "Dry", "Straight Road", "None",
     "2026-06-06 13:30:00"),

    ("anas_haddad", "Anas Haddad",
     "Aqaba Airport Road",
     "Minor collision at uncontrolled access road. No injuries reported.",
     29.6112, 35.0189, "Low Risk", "Rejected",
     "Insufficient evidence for enforcement action.",
     "2026-06-08 10:05", "Clear", "Dry", "Access Road", "None",
     "2026-06-08 10:25:00"),

    ("noor_khoury", "Noor Khoury",
     "Mafraq Main Market Road",
     "Pedestrian near-miss caused by illegal parking blocking visibility.",
     32.3437, 36.2051, "Medium Risk", "Under Review",
     "Parking enforcement requested near market entrance.",
     "2026-06-10 18:20", "Clear", "Dry", "Crosswalk", "None",
     "2026-06-10 18:40:00"),

    ("bilal_rashed", "Bilal Rashed",
     "Dead Sea Road - Panorama Curve",
     "Vehicle crossed lane line on sharp curve and forced another car to brake suddenly.",
     31.6841, 35.5835, "High Risk", "Verified",
     "Sharp curve signage confirmed missing. Work order opened.",
     "2026-06-12 15:15", "Clear", "Dry", "Sharp Curve", "None",
     "2026-06-12 15:35:00"),

    ("khalid_abdullah", "Khalid Abdullah",
     "Petra Highway - Shobak Descent",
     "Tourist bus reported brake fade on downhill section. No collision occurred.",
     30.5158, 35.5601, "High Risk", "Pending",
     None,
     "2026-06-14 11:45", "Clear", "Dry", "Mountain Road", "Warning Sign",
     "2026-06-14 12:05:00"),

    ("sara_mahmoud", "Sara Mahmoud",
     "Jordan Valley Road - Karameh",
     "Dust reduced visibility and caused a side-swipe between two cars.",
     31.9535, 35.5798, "Medium Risk", "Resolved",
     "Temporary warning issued for sandy conditions.",
     "2026-06-16 14:30", "Sandy", "Sandy", "Straight Road", "None",
     "2026-06-16 14:50:00"),

    ("omar_nassar", "Omar Nassar",
     "Wadi Rum Visitor Center Road",
     "Four-wheel-drive vehicle rolled into roadside sand after speeding.",
     29.5751, 35.4214, "High Risk", "Under Review",
     "Tour operator contacted. Speed-control signs recommended.",
     "2026-06-18 17:55", "Windy", "Sandy", "Desert Road", "None",
     "2026-06-18 18:15:00"),

    ("reem_haddad", "Reem Al Haddad",
     "Sweimeh Junction - Dead Sea",
     "Low-speed crash at crowded junction near hotel entrance.",
     31.7182, 35.5866, "Low Risk", "Verified",
     "Junction reviewed. No major hazard confirmed.",
     "2026-06-20 09:40", "Clear", "Dry", "T-Junction", "Stop Sign",
     "2026-06-20 10:00:00"),

    ("faris_ibrahim", "Faris Ibrahim",
     "Amman Bus Station - Tabarbour",
     "Bus clipped a parked vehicle while entering the station lane.",
     32.0168, 35.9441, "Medium Risk", "Pending",
     None,
     "2026-06-22 08:10", "Cloudy", "Dry", "Bus Station", "Traffic Signal",
     "2026-06-22 08:30:00"),

    ("layla_hassan", "Layla Hassan",
     "Al Madina Al Munawara Street - Amman",
     "Three-car rear-end crash during sudden rain near shopping area.",
     31.9805, 35.8728, "Medium Risk", "Resolved",
     "Drainage inlet cleaned and patrol presence increased.",
     "2026-06-24 19:05", "Rainy", "Wet", "Straight Road", "Traffic Signal",
     "2026-06-24 19:25:00"),

    ("yousef_khalil", "Yousef Khalil",
     "Irbid University Gate",
     "Student crossing area crowded during dismissal. Vehicle stopped abruptly.",
     32.5353, 35.8514, "Low Risk", "Under Review",
     "Crossing timing under review by local traffic team.",
     "2026-06-26 13:15", "Clear", "Dry", "Crosswalk", "Traffic Signal",
     "2026-06-26 13:35:00"),

    ("nadia_saleh", "Nadia Saleh",
     "Zarqa City Center",
     "Motorcycle hit pothole and fell near market entrance.",
     32.0728, 36.0877, "Medium Risk", "Verified",
     "Pothole location verified and sent to municipality.",
     "2026-06-28 12:20", "Clear", "Dry", "Market Street", "None",
     "2026-06-28 12:40:00"),

    ("maya_darwish", "Maya Darwish",
     "Airport Road - Bridge 5",
     "Vehicle hydroplaned during heavy rain and struck guardrail.",
     31.8084, 35.9840, "High Risk", "Resolved",
     "Guardrail repaired. Drainage maintenance scheduled.",
     "2026-07-01 06:50", "Rainy", "Slippery", "Bridge", "None",
     "2026-07-01 07:10:00"),

    ("tariq_mansour", "Tariq Mansour",
     "Mafraq Desert Highway Exit",
     "Truck tire debris caused sudden braking and minor collision.",
     32.3388, 36.2450, "Medium Risk", "Rejected",
     "Duplicate field report already handled by patrol.",
     "2026-07-03 21:25", "Clear", "Dry", "Highway Exit", "None",
     "2026-07-03 21:45:00"),

    ("hiba_qasem", "Hiba Qasem",
     "Jabal Al Weibdeh - Amman",
     "Narrow hill road caused scraping collision between two vehicles.",
     31.9589, 35.9282, "Low Risk", "Pending",
     None,
     "2026-07-05 11:35", "Cloudy", "Dry", "Narrow Street", "None",
     "2026-07-05 11:55:00"),

    ("anas_haddad", "Anas Haddad",
     "Jordan Valley - North Shuna Road",
     "Fog and low light caused a vehicle to drift onto road shoulder.",
     32.3412, 35.6205, "High Risk", "Under Review",
     "Night patrol requested for fog-prone section.",
     "2026-07-07 05:25", "Foggy", "Wet", "Rural Road", "None",
     "2026-07-07 05:45:00"),

    (None, "Major Rana Fadi Yousef Khoury",
     "Petra Visitor Road",
     "Authority report: faded pedestrian signs near tourist crossing.",
     30.3248, 35.4692, "Medium Risk", "Verified",
     "Tourist crossing signs approved for replacement.",
     "2026-07-09 16:00", "Clear", "Dry", "Crosswalk", "Warning Sign",
     "2026-07-09 16:20:00"),
]

# ──────────────────────────────────────────────────────────────────────────────
# PREDICTIONS
# (username, input_data_dict, prediction, explanation, recommendation)
# ──────────────────────────────────────────────────────────────────────────────
SAMPLE_PREDICTIONS = [
    ("samer_issa",
     {"visibility": "10", "precipitation": "0", "hour": "12"},
     "Low Risk",
     "Clear daytime conditions with no major road hazards.",
     "Normal driving caution is recommended."),
    ("samer_issa",
     {"visibility": "3", "precipitation": "0.2", "hour": "18"},
     "Medium Risk",
     "Reduced visibility and rush hour traffic increase risk.",
     "Drive carefully and monitor road/weather conditions."),
    ("khalid_abdullah",
     {"visibility": "5", "precipitation": "0.1", "hour": "7"},
     "Medium Risk",
     "Morning rush hour with light rain reduces safe stopping distance.",
     "Increase following distance and reduce speed."),
    ("omar_nassar",
     {"visibility": "1", "precipitation": "0", "hour": "3"},
     "High Risk",
     "Very low visibility during night hours near a blackspot area.",
     "Avoid travel if possible. Use high beams and hazard lights."),
    ("sara_mahmoud",
     {"visibility": "9", "precipitation": "0", "hour": "14"},
     "Low Risk",
     "Good daytime conditions with clear skies.",
     "Stay alert near school zones during afternoon hours."),
    ("layla_hassan",
     {"visibility": "2", "precipitation": "0.4", "hour": "18"},
     "High Risk",
     "Heavy rain and low visibility during evening peak hour combine to create dangerous conditions.",
     "Delay travel if possible. If driving, reduce speed significantly and use hazard lights."),
    ("yousef_khalil",
     {"visibility": "8", "precipitation": "0", "hour": "10"},
     "Low Risk",
     "Clear mid-morning with good visibility. Minimal traffic expected.",
     "Routine alertness is sufficient. Watch for pedestrians near commercial areas."),
    ("nadia_saleh",
     {"visibility": "4", "precipitation": "0.15", "hour": "8"},
     "Medium Risk",
     "Light rain during school rush hour reduces road traction and increases pedestrian crossings.",
     "Reduce speed near schools and crosswalks. Allow extra braking distance."),
    ("maya_darwish",
     {"visibility": "7", "precipitation": "0", "hour": "16"},
     "Low Risk",
     "Clear afternoon conditions with moderate road complexity.",
     "Maintain normal spacing and watch for buses near stops."),
    ("tariq_mansour",
     {"visibility": "4", "precipitation": "0.05", "hour": "7"},
     "Medium Risk",
     "Morning traffic with light precipitation can increase braking distance.",
     "Reduce speed and leave extra distance from trucks."),
    ("hiba_qasem",
     {"visibility": "6", "precipitation": "0", "hour": "13"},
     "Low Risk",
     "Daytime travel with dry roads and fair visibility keeps risk low.",
     "Drive normally while monitoring road debris."),
    ("anas_haddad",
     {"visibility": "2", "precipitation": "0.3", "hour": "21"},
     "High Risk",
     "Night driving with rain and limited visibility increases accident risk.",
     "Consider delaying the trip or using a safer main road."),
    ("noor_khoury",
     {"visibility": "5", "precipitation": "0", "hour": "18"},
     "Medium Risk",
     "Evening rush hour near pedestrian areas increases route risk.",
     "Slow down near crossings and parked vehicles."),
    ("bilal_rashed",
     {"visibility": "1", "precipitation": "0", "hour": "5"},
     "High Risk",
     "Very low visibility before sunrise is risky on curved roads.",
     "Use low speed, headlights, and avoid sharp curves if possible."),
    ("khalid_abdullah",
     {"visibility": "9", "precipitation": "0", "hour": "11", "road_complexity": "1"},
     "Low Risk",
     "Good visibility and light traffic create safer driving conditions.",
     "Continue routine caution and obey speed limits."),
    ("sara_mahmoud",
     {"visibility": "3", "precipitation": "0.2", "hour": "19", "road_complexity": "3"},
     "High Risk",
     "Rain, evening traffic, and complex intersections combine to raise risk.",
     "Use alternate roads if available and drive with extra caution."),
    ("omar_nassar",
     {"visibility": "6", "precipitation": "0", "hour": "15", "road_complexity": "2"},
     "Medium Risk",
     "Moderate road complexity requires careful lane changes.",
     "Keep a steady speed and avoid sudden maneuvers."),
    ("reem_haddad",
     {"visibility": "10", "precipitation": "0", "hour": "9", "road_complexity": "0"},
     "Low Risk",
     "Clear morning conditions and simple road layout indicate low risk.",
     "Normal defensive driving is sufficient."),
    ("faris_ibrahim",
     {"visibility": "4", "precipitation": "0", "hour": "22", "is_night": "1"},
     "Medium Risk",
     "Night travel with moderate visibility increases caution needs.",
     "Use headlights and reduce speed on unlit roads."),
    ("layla_hassan",
     {"visibility": "2", "precipitation": "0.1", "hour": "6", "weather_severity": "2"},
     "High Risk",
     "Low visibility near morning commute time increases collision risk.",
     "Delay departure if possible or choose a major road."),
    ("yousef_khalil",
     {"visibility": "8", "precipitation": "0.05", "hour": "17", "road_complexity": "2"},
     "Medium Risk",
     "Light rain and rush hour can slow reaction time.",
     "Increase following distance and avoid aggressive lane changes."),
    ("nadia_saleh",
     {"visibility": "10", "precipitation": "0", "hour": "14", "road_complexity": "1"},
     "Low Risk",
     "Dry roads and strong visibility indicate favorable conditions.",
     "Stay alert around school and market areas."),
    ("maya_darwish",
     {"visibility": "3", "precipitation": "0.4", "hour": "20", "weather_severity": "3"},
     "High Risk",
     "Heavy rain at night creates reduced traction and poor visibility.",
     "Avoid unnecessary travel and use alternate routes."),
    ("tariq_mansour",
     {"visibility": "7", "precipitation": "0", "hour": "12", "road_complexity": "1"},
     "Low Risk",
     "Midday clear weather keeps expected risk low.",
     "Maintain normal awareness near highway exits."),
    ("hiba_qasem",
     {"visibility": "5", "precipitation": "0.1", "hour": "8", "road_complexity": "2"},
     "Medium Risk",
     "Wet roads and morning traffic add moderate risk.",
     "Brake early and watch for pedestrians."),
    ("anas_haddad",
     {"visibility": "1.5", "precipitation": "0", "hour": "23", "is_night": "1"},
     "High Risk",
     "Very low night visibility is dangerous on rural roads.",
     "Drive slowly and use an alternate route when possible."),
    ("noor_khoury",
     {"visibility": "9", "precipitation": "0", "hour": "10", "road_complexity": "1"},
     "Low Risk",
     "Clear late-morning travel with dry roads is low risk.",
     "Normal caution is recommended."),
    ("bilal_rashed",
     {"visibility": "6", "precipitation": "0.05", "hour": "17", "rush_hour": "1"},
     "Medium Risk",
     "Rush hour and light rain can increase stopping distance.",
     "Reduce speed and keep extra space."),
    ("khalid_abdullah",
     {"visibility": "2", "precipitation": "0.5", "hour": "18", "blackspot_area": "1"},
     "High Risk",
     "Bad weather near a blackspot area makes this route dangerous.",
     "Use an alternate road if possible."),
    ("sara_mahmoud",
     {"visibility": "8", "precipitation": "0", "hour": "16", "road_complexity": "2"},
     "Medium Risk",
     "Afternoon traffic near intersections creates moderate risk.",
     "Drive carefully and avoid sudden braking."),
]

# ──────────────────────────────────────────────────────────────────────────────
# Seed functions
# ──────────────────────────────────────────────────────────────────────────────

def update_account(conn, table, old_where, new_values, fallback_values=None):
    row = conn.execute(f"SELECT id FROM {table} WHERE {old_where}").fetchone()
    if not row:
        return
    username = new_values.get("username")
    email = new_values.get("email")
    conflict = None
    if username and email:
        conflict = conn.execute(
            f"SELECT id FROM {table} WHERE (username=? OR email=?) AND id<>?",
            (username, email, row["id"])
        ).fetchone()
    elif email:
        conflict = conn.execute(
            f"SELECT id FROM {table} WHERE email=? AND id<>?",
            (email, row["id"])
        ).fetchone()
    values = fallback_values if conflict and fallback_values else new_values
    assignments = ", ".join([f"{key}=?" for key in values.keys()])
    conn.execute(
        f"UPDATE {table} SET {assignments} WHERE id=?",
        tuple(values.values()) + (row["id"],)
    )


def cleanup_old_demo_accounts(conn):
    update_account(
        conn,
        "users",
        "username='test_driver' OR email='driver@test.com' OR name='Test Driver'",
        {"name": "Samer Issa", "username": "samer_issa", "email": "samer.issa@blackspotai.jo"},
        {"name": "Samer Issa", "username": "samer_issa_archive", "email": "samer.issa.archive@blackspotai.jo"}
    )
    conn.execute("UPDATE reports SET reporter_name='Samer Issa' WHERE reporter_name='Test Driver'")
    conn.execute("UPDATE admins SET username='admin1', name='System Admin' WHERE email='admin@blackspotai.jo' AND username='Admin1'")
    update_account(
        conn,
        "admins",
        "username='AdminTest1' OR email='admin@test.com' OR name='Test Admin'",
        {"name": "Operations Admin", "username": "admin2", "email": "admin2@blackspotai.jo"},
        {"name": "Operations Admin", "username": "admin3", "email": "admin3@blackspotai.jo"}
    )
    update_account(
        conn,
        "admins",
        "username='AdminDemo2' OR email='admin2@test.com' OR name='Demo Admin'",
        {"name": "Platform Administrator", "username": "system_admin", "email": "system.admin@blackspotai.jo"},
        {"name": "Platform Administrator", "username": "platform_admin", "email": "platform.admin@blackspotai.jo"}
    )
    update_account(
        conn,
        "authorities",
        "email='authority@test.com'",
        {"email": "authority@blackspotai.jo"}
    )


def ensure_default_passwords(conn):
    conn.execute(
        "UPDATE admins SET password_hash=? WHERE username=? OR email=?",
        (generate_password_hash("Admin@1234"), "admin1", "admin@blackspotai.jo")
    )
    conn.execute(
        "UPDATE authorities SET password_hash=? WHERE military_number=?",
        (generate_password_hash("Auth@1234"), "12345")
    )


def seed_drivers(conn):
    ins = skp = 0
    for name, username, email, pw in DRIVERS:
        existing = conn.execute(
            "SELECT id FROM users WHERE email=? OR username=?", (email, username)
        ).fetchone()
        if existing:
            conn.execute(
                "UPDATE users SET password_hash=? WHERE id=?",
                (generate_password_hash(pw), existing["id"])
            )
            skp += 1
        else:
            cur = conn.execute(
                "INSERT INTO users (name, username, email, password_hash, role) VALUES (?,?,?,?,?)",
                (name, username, email, generate_password_hash(pw), "driver")
            )
            ins += 1

    # Build username -> id map for all drivers (including pre-existing ones)
    ids = {}
    for name, username, email, pw in DRIVERS:
        row = conn.execute("SELECT id FROM users WHERE username=?", (username,)).fetchone()
        if row:
            ids[username] = row["id"]
    return ids, ins, skp


def seed_authorities(conn):
    ins = skp = 0
    for full_name, mil, nid, dept, email, pw in AUTHORITIES:
        existing = conn.execute(
            "SELECT id FROM authorities WHERE military_number=? OR email=?", (mil, email)
        ).fetchone()
        if existing:
            if mil == "123456":
                conn.execute(
                    """UPDATE authorities
                       SET full_name=?, national_id=?, department=?, email=?,
                           password_hash=?, status=?
                       WHERE id=?""",
                    (full_name, nid, dept, email, generate_password_hash(pw), "active", existing["id"])
                )
            else:
                conn.execute(
                    "UPDATE authorities SET password_hash=? WHERE id=?",
                    (generate_password_hash(pw), existing["id"])
                )
            skp += 1
        else:
            conn.execute(
                """INSERT INTO authorities
                   (full_name, military_number, national_id, department, email, password_hash, status)
                   VALUES (?,?,?,?,?,?,?)""",
                (full_name, mil, nid, dept, email, generate_password_hash(pw), "active")
            )
            ins += 1
    return ins, skp


def seed_admins(conn):
    ins = skp = 0
    for a in ADMINS:
        existing = conn.execute(
            "SELECT id FROM admins WHERE email=? OR username=?", (a["email"], a["username"])
        ).fetchone()
        if existing:
            conn.execute(
                "UPDATE admins SET password_hash=? WHERE id=?",
                (generate_password_hash(a["password"]), existing["id"])
            )
            skp += 1
        else:
            conn.execute(
                "INSERT INTO admins (name, username, email, password_hash) VALUES (?,?,?,?)",
                (a["name"], a["username"], a["email"], generate_password_hash(a["password"]))
            )
            ins += 1
    return ins, skp


def seed_reports(conn, driver_ids):
    ins = skp = 0
    total_reports = conn.execute("SELECT COUNT(*) as cnt FROM reports").fetchone()["cnt"]
    for r in REPORTS:
        if total_reports >= TARGET_REPORTS:
            skp += 1
            continue
        (uname, reporter_name, location, description, lat, lon,
         risk_level, status, authority_note,
         accident_time, weather, road_condition, junction_type, traffic_control,
         created_at) = r

        existing = conn.execute(
            "SELECT id FROM reports WHERE location=? AND reporter_name=? AND created_at=?",
            (location, reporter_name, created_at)
        ).fetchone()
        if existing:
            skp += 1
            continue

        user_id = driver_ids.get(uname) if uname else None
        conn.execute(
            """INSERT INTO reports
               (user_id, reporter_name, location, description, latitude, longitude,
                risk_level, status, authority_note, accident_time, weather,
                road_condition, junction_type, traffic_control, created_at, updated_at)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (user_id, reporter_name, location, description, lat, lon,
             risk_level, status, authority_note, accident_time, weather,
             road_condition, junction_type, traffic_control, created_at, created_at)
        )
        ins += 1
        total_reports += 1
    return ins, skp


def seed_predictions(conn, driver_ids):
    ins = skp = 0
    total_predictions = conn.execute("SELECT COUNT(*) as cnt FROM predictions").fetchone()["cnt"]
    for uname, input_dict, prediction, explanation, recommendation in SAMPLE_PREDICTIONS:
        if total_predictions >= TARGET_PREDICTIONS:
            skp += 1
            continue
        uid = driver_ids.get(uname)
        if not uid:
            skp += 1
            continue
        existing = conn.execute(
            "SELECT id FROM predictions WHERE user_id=? AND prediction=? AND input_data=?",
            (uid, prediction, json.dumps(input_dict))
        ).fetchone()
        if existing:
            skp += 1
        else:
            conn.execute(
                "INSERT INTO predictions (user_id, input_data, prediction, explanations, recommendations)"
                " VALUES (?,?,?,?,?)",
                (uid, json.dumps(input_dict), prediction,
                 json.dumps([explanation]), json.dumps([recommendation]))
            )
            ins += 1
            total_predictions += 1
    return ins, skp

# ──────────────────────────────────────────────────────────────────────────────
# Main
# ──────────────────────────────────────────────────────────────────────────────

def main():
    init_db()
    conn = get_db()

    cleanup_old_demo_accounts(conn)
    ensure_default_passwords(conn)
    driver_ids, d_ins, d_skp = seed_drivers(conn)
    a_ins,  a_skp  = seed_authorities(conn)
    ad_ins, ad_skp = seed_admins(conn)
    r_ins,  r_skp  = seed_reports(conn, driver_ids)
    p_ins,  p_skp  = seed_predictions(conn, driver_ids)

    conn.commit()
    conn.close()

    sep = "=" * 64
    thin = "-" * 58

    print()
    print(sep)
    print("  BLACKSPOT AI  --  SEED COMPLETE")
    print(sep)

    print()
    print("  SUMMARY")
    print("  " + thin)
    print(f"  Drivers     : {d_ins:>3} inserted  /  {d_skp:>3} skipped")
    print(f"  Authorities : {a_ins:>3} inserted  /  {a_skp:>3} skipped")
    print(f"  Admins      : {ad_ins:>3} inserted  /  {ad_skp:>3} skipped")
    print(f"  Reports     : {r_ins:>3} inserted  /  {r_skp:>3} skipped")
    print(f"  Predictions : {p_ins:>3} inserted  /  {p_skp:>3} skipped")

    print()
    print("  DRIVER ACCOUNTS  (login: username OR email | /driver/login)")
    print("  " + thin)
    for name, username, email, pw in DRIVERS:
        print(f"  {name:<22}  username: {username:<22}  pw: {pw}")

    print()
    print("  AUTHORITY ACCOUNTS  (login: military number | /authority/login)")
    print("  " + thin)
    print(f"  {'Captain Ahmad Ali Hassan':<42}  mil#: 12345   pw: Auth@1234  (built-in)")
    for full_name, mil, _, _, _, pw in AUTHORITIES:
        print(f"  {full_name:<42}  mil#: {mil:<7} pw: {pw}")

    print()
    print("  ADMIN ACCOUNTS  (login: username | /admin/login)")
    print("  " + thin)
    print(f"  admin1       pw: Admin@1234   email: admin@blackspotai.jo  (built-in)")
    for a in ADMINS:
        print(f"  {a['username']:<12} pw: {a['password']}   email: {a['email']}")

    print()
    print("  Start the app:  python app.py")
    print(sep)
    print()


if __name__ == "__main__":
    main()
