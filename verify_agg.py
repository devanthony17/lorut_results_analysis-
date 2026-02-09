import json

def calculate_aggregate(grades):
    points = []
    grade_map = {'A1': 1, 'B2': 2, 'B3': 3, 'C4': 4, 'C5': 5, 'C6': 6, 'D7': 7, 'E8': 8, 'F9': 9}
    for g in grades:
        if g in grade_map:
            points.append(grade_map[g])
    points.sort()
    return sum(points[:6])

with open('WASSCE_2025_Data_0100112.json', 'r') as f:
    data = json.load(f)

students = []
for s in data['students']:
    agg = calculate_aggregate(s['results'].values())
    students.append({'name': s['name'], 'results': s['results'], 'agg': agg})

students.sort(key=lambda x: x['agg'])

print("Top 10 Students:")
for i, s in enumerate(students[:10]):
    print(f"{i+1}. {s['name']} - Aggregate: {s['agg']}")
    if 'ISRAEL' in s['name']:
        print(f"   GRADES: {s['results']}")

print("\nSpecific Check for Israel:")
for s in students:
    if 'ISRAEL' in s['name'] or '0100112009' in str(s): 
        # Using string check just in case index logic changed but name is consistent
        print(f"Found: {s['name']} with Aggregate {s['agg']}")
        print(f"Results: {s['results']}")
