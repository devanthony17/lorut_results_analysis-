import json
import re
import pdfplumber

def check_hypothesis_and_unknowns():
    with open('WASSCE_2025_Data_0100112.json', 'r') as f:
        data = json.load(f)

    # 1. Check English Grades for mismatches
    mismatches = {
        'GEORGE': 'B3',
        'CALVIN': 'C4',
        'DESTINA': 'C4',
        'ISABELLA': 'B3'
    }
    
    print("\n--- English Language Hypothesis Check ---")
    for name, exp_math in mismatches.items():
        found = False
        for s in data['students']:
            if name in s['name'].upper():
                found = True
                eng = s['results'].get('ENGLISH LANG', 'N/A')
                math = s['results'].get('MATHEMATICS(CORE)', 'N/A')
                
                match_status = "MATCHES EXPECTED MATH" if eng == exp_math else "NO MATCH"
                print(f"{name}: English={eng}, Actual Math={math}, User Expects Math={exp_math} -> {match_status}")
        if not found:
            print(f"{name}: NOT FOUND")

    # 2. Debug UNKNOWN names
    print("\n--- Debugging UNKNOWN Names ---")
    unknowns = [s for s in data['students'] if s['name'] == 'UNKNOWN']
    if not unknowns:
        print("No UNKNOWN students found.")
        return

    indices = [s['index'] for s in unknowns]
    print(f"Found {len(unknowns)} UNKNOWN students: {indices}")
    
    # Extract text around these indices
    pdf_path = 'LOUIS_RUTTEN_SHS_RESULTS_LISTING.pdf'
    with pdfplumber.open(pdf_path) as pdf:
        all_pages_text = [p.extract_text() for p in pdf.pages if p.extract_text()]
        combined_text = '\n'.join(all_pages_text)
        combined_text = re.sub(r'\s+', ' ', combined_text)
        
        for idx in indices:
            match = re.search(rf'({idx}.{{0,100}})', combined_text)
            if match:
                print(f"\nContext for {idx}:")
                print(f"  {match.group(1)}")
                # Try to manually find name match
                name_match = re.search(rf'{idx}\s+(.+?)\s+(Male|Female)', combined_text)
                if name_match:
                    print(f"  Regex sees name as: '{name_match.group(1)}'")
                else:
                    print("  Regex FAILED to find name pattern")

if __name__ == "__main__":
    check_hypothesis_and_unknowns()
