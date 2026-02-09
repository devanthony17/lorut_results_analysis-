import json
import re
import pdfplumber
from wassce_perfect import SUBJECT_PATTERNS

def debug_tokens():
    pdf_path = 'LOUIS_RUTTEN_SHS_RESULTS_LISTING.pdf'
    target_names = ['GEORGE', 'CALVIN', 'DESTINA', 'ARNULF', 'FRANCIS']
    
    print(f"Extracting tokens for: {target_names}")
    
    with pdfplumber.open(pdf_path) as pdf:
        all_pages_text = [p.extract_text() for p in pdf.pages if p.extract_text()]
        combined_text = '\n'.join(all_pages_text)
        # Normalize as per current code
        combined_text = re.sub(r'\s+', ' ', combined_text)
        
        # 1. Find all INDEX NUMBERS
        tokens = []
        for match in re.finditer(r'(\d{10})', combined_text):
            tokens.append({
                'type': 'INDEX',
                'value': match.group(1),
                'pos': match.start(),
                'end': match.end()
            })
            
        # 2. Find all SUBJECT-GRADE pairs
        for subject, pattern in SUBJECT_PATTERNS.items():
            for match in re.finditer(pattern, combined_text, re.IGNORECASE | re.DOTALL):
                grade = match.group(1).upper().strip() # Group 1 is grade for ALL
                     
                tokens.append({
                    'type': 'SUBJECT',
                    'subject': subject,
                    'grade': grade,
                    'pos': match.start(),
                    'end': match.end()
                })
        
        tokens.sort(key=lambda x: x['pos'])
        
        # Find indices for targets
        target_indices = []
        for i, token in enumerate(tokens):
            if token['type'] == 'INDEX':
                # Peek at name
                idx_pos = token['pos']
                search_window = combined_text[idx_pos:idx_pos+200]
                # Rough name check
                for name in target_names:
                    if name in search_window.upper():
                        print(f"Found Index for {name}: {token['value']} at pos {token['pos']}")
                        target_indices.append((i, token['value'], name))

        # For each target index, dump surrounding tokens
        for idx_idx, idx_val, name in target_indices:
            print(f"\n--- Tokens for {name} ({idx_val}) ---")
            
            # Show tokens from the PREVIOUS index to the NEXT index
            start_idx = max(0, idx_idx - 10) # Show 10 tokens before
            end_idx = min(len(tokens), idx_idx + 15) # Show 15 tokens after
            
            for j in range(start_idx, end_idx):
                t = tokens[j]
                mark = " "
                if t['type'] == 'INDEX' and t['value'] == idx_val:
                    mark = ">>> "
                elif t['type'] == 'INDEX':
                    mark = "[IDX] "
                
                info = f"{t['type']}: {t.get('subject', t.get('value'))} - {t.get('grade', '')}"
                print(f"{mark}{j}: {info} (Pos: {t['pos']})")

if __name__ == "__main__":
    debug_tokens()
