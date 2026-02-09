import json

with open('WASSCE_2025_Data_0100112.json', 'r') as f:
    data = json.load(f)

print(f"Total students loaded: {len(data['students'])}")

expected = {
    'ANULF': 'A1', 'GODSON': 'A1', 'ELIJAH': 'A1', 'ISRAEL': 'A1', 'RUBEN': 'A1', 'REUBEN': 'A1',
    'MICHAEL': 'B2',
    'JOB': 'B3', 'GEORGE': 'B3', 'XAVIER': 'B3', 'CHRISTIANA': 'B3', 'ISABELLA': 'B3', 'LENA': 'B3', 'INAAYA': 'B3', 'ROSE': 'B3', 'AFARI': 'B3', 'LAWER': 'B3',
    'DESTINA': 'C4', 'TYRA': 'C4', 'CALVIN': 'C4', 'PAULINE': 'C4', 'NEIL': 'C4', 'JOSEPH': 'C4',
    'HAKIDU': 'C5',
    'TETTEH': 'C6', 'FRANKLIN': 'C6', 'BRIGHT': 'C6', 'MUSHIDA': 'C6', 'EDNA': 'C6', 'BLESSING': 'C6', 'ESTHER': 'C6', 'TARIK': 'C6',
    'MAJESTA': 'D7', 'EVA': 'D7', 'BONIFACE': 'D7', 'BARBARA': 'D7', 'TRACY': 'D7',
    'PROSPER': 'E8',
    'CLIFFORD': 'F9', 'NICHOLAS': 'F9', 'PATIENCE': 'F9', 'PAMELA': 'F9', 'ANDERSON': 'F9'
}

print("\n--- Verification Report ---")
for name_key, exp_grade in expected.items():
    found = False
    for s in data['students']:
        if name_key in s['name'].upper():
            actual = s['results'].get('MATHEMATICS(CORE)', 'N/A')
            status = "MATCH" if actual == exp_grade else "MISMATCH"
            print(f"{name_key}: Expected {exp_grade}, Found {actual} ({s['name']}) -> {status}")
            found = True
            # Don't break, maybe multiple matches (e.g. Isabella)
    
    if not found:
        print(f"{name_key}: NOT FOUND in extracted data")

print("\n--- Frequencies Check ---")
actual_counts = {}
for s in data['students']:
    g = s['results'].get('MATHEMATICS(CORE)', 'N/A')
    actual_counts[g] = actual_counts.get(g, 0) + 1

print("Actual Counts:", actual_counts)
