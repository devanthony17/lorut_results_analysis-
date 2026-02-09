"""
WASSCE Results Analysis System - PDF Auto-Extractor (Enhanced Version)
This script automatically extracts data from WASSCE PDF results and generates analysis reports.
Optimized for WAEC Ghana results format with improved multi-page handling.
"""

import json
import re
from collections import defaultdict
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
import pdfplumber


# ============================================================================
# STEP 1: PDF DATA EXTRACTION (ENHANCED)
# ============================================================================

# Define all possible subjects and their regex patterns
# Note: The PDF has student names/text between the dash and grade, so we use .{0,30}? to skip them
SUBJECT_PATTERNS = {
    'SOCIAL STUDIES': r'SOCIAL\s+STUDIES\s*-\s*.{0,30}?([A-E][1-9]|F9)',
    'ENGLISH LANG': r'ENGLISH\s+LANG\s*-\s*.{0,30}?([A-E][1-9]|F9)',
    'MATHEMATICS(CORE)': r'MATHEMATICS\s*\(\s*CORE\s*\)\s*-\s*.{0,30}?([A-E][1-9]|F9)',
    'INTEGRATED SCIENCE': r'(?:INTEGRATED\s+SCIENCE|SCIENCE)\s*-\s*.{0,30}?([A-E][1-9]|F9)',
    'MATHEMATICS(ELECT)': r'MATHEMATICS\s*\(\s*ELECT\s*\)\s*-\s*.{0,30}?([A-E][1-9]|F9)',
    'BIOLOGY': r'BIOLOGY\s*-\s*.{0,30}?([A-E][1-9]|F9)',
    'CHEMISTRY': r'CHEMISTRY\s*-\s*.{0,30}?([A-E][1-9]|F9)',
    'PHYSICS': r'PHYSICS\s*-\s*.{0,30}?([A-E][1-9]|F9)',
    'ECONOMICS': r'ECONOMICS\s*-\s*.{0,30}?([A-E][1-9]|F9)',
    'GEOGRAPHY': r'GEOGRAPHY\s*-\s*.{0,30}?([A-E][1-9]|F9)',
    'GOVERNMENT': r'GOVERNMENT\s*-\s*.{0,30}?([A-E][1-9]|F9)',
    'HISTORY': r'HISTORY\s*-\s*.{0,30}?([A-E][1-9]|F9)',
    'CHRISTIAN REL STUD': r'CHRISTIAN\s+REL\s+STUD\s*-\s*.{0,30}?([A-E][1-9]|F9)',
    'LIT-IN-ENGLISH': r'LIT-IN-ENGLISH\s*-\s*.{0,30}?([A-E][1-9]|F9)',
    'FRENCH': r'FRENCH\s*-\s*.{0,30}?([A-E][1-9]|F9)',
    'FOODS & NUTRITION': r'FOODS\s*&\s*NUTRITION\s*-\s*.{0,30}?([A-E][1-9]|F9)',
    'MGT IN LIVING': r'MGT\s+IN\s+LIVING\s*-\s*.{0,30}?([A-E][1-9]|F9)',
    # Additional subjects that might appear
    'ACCOUNTING': r'ACCOUNTING\s*-\s*.{0,30}?([A-E][1-9]|F9)',
    'BUSINESS MANAGEMENT': r'BUSINESS\s+MANAGEMENT\s*-\s*.{0,30}?([A-E][1-9]|F9)',
    'COST ACCOUNTING': r'COST\s+ACCOUNTING\s*-\s*.{0,30}?([A-E][1-9]|F9)',
    'FINANCIAL ACCOUNTING': r'FINANCIAL\s+ACCOUNTING\s*-\s*.{0,30}?([A-E][1-9]|F9)',
    'CLERICAL OFFICE DUTIES': r'CLERICAL\s+OFFICE\s+DUTIES\s*-\s*.{0,30}?([A-E][1-9]|F9)',
    'TYPEWRITING': r'TYPEWRITING\s*-\s*.{0,30}?([A-E][1-9]|F9)',
}


def normalize_text(text):
    """
    Normalize text by replacing multiple whitespace with single space
    and handling line breaks within subject-grade patterns.
    """
    if not text:
        return ""
    
    # Replace newlines with spaces to handle wrapped text
    text = text.replace('\n', ' ').replace('\r', ' ')
    # Replace multiple spaces with single space
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def extract_subjects_from_text(text):
    """
    Extract all subject-grade pairs from a text block.
    Returns a dictionary of {subject: grade}.
    """
    results = {}
    
    # Normalize text first
    normalized = normalize_text(text)
    
    for subject, pattern in SUBJECT_PATTERNS.items():
        match = re.search(pattern, normalized, re.IGNORECASE)
        if match:
            grade = match.group(1).upper().strip()
            results[subject] = grade
    
    return results


def extract_student_data_from_pdf(pdf_path):
    """
    Extract student results data from WAEC PDF file.
    Uses a robust token-stream approach to handle complex layouts.
    
    Args:
        pdf_path (str): Path to the WASSCE results PDF file
        
    Returns:
        tuple: (students_data list, metadata dict)
    """
    students_data = []
    metadata = {
        'school_name': '',
        'school_number': '',
        'year': '',
        'total_candidates': 0
    }
    
    print(f"\nExtracting data from: {pdf_path}")
    
    try:
        with pdfplumber.open(pdf_path) as pdf:
            print(f"Total pages: {len(pdf.pages)}")
            
            all_pages_text = []
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    all_pages_text.append(text)
            
            # Combine all text
            combined_text = '\n'.join(all_pages_text)
            
            # 1. Date/Time "2/4/26, 12:44 AM" - Remove FIRST to prevent partial matches
            combined_text = re.sub(r'\d{1,2}/\d{1,2}/\d{2,4}, \d{1,2}:\d{2} [AP]M', '', combined_text)
            
            # 2. Page numbers "X/11" or "Page X of Y" - Use lookahead and boundaries to avoid killing DOBs (dd/mm/yyyy)
            # Matches "2/11" but NOT "12/08/2006" (08/20 fails boundary)
            combined_text = re.sub(r'\b\d{1,2}/\d{1,2}\b(?!/\d{4})', '', combined_text)
            
            # 3. "Total Number of Candidates: 44"
            combined_text = re.sub(r'Total Number of Candidates:\s*\d+', '', combined_text)
            # 4. URL "https://resultslisting.waecgh.org/search"
            combined_text = re.sub(r'https://resultslisting\.waecgh\.org/search', '', combined_text)
            # 5. "WAEC Results Listing"
            combined_text = re.sub(r'WAEC Results Listing', '', combined_text)
            # 6. "INDEX NUMBER NAME GENDER DOB RESULTS" (Table Header)
            combined_text = re.sub(r'INDEX NUMBER NAME GENDER DOB RESULTS', '', combined_text)
            
            # Normalize text to handle weird formatting (replace newlines/tabs with spaces)
            combined_text = re.sub(r'\s+', ' ', combined_text)
            
            # parse metadata
            if len(all_pages_text) > 0:
                first_page = all_pages_text[0]
                school_match = re.search(r'([A-Z][A-Z\s]+SHS|[A-Z][A-Z\s]+SENIOR HIGH SCHOOL)', first_page, re.MULTILINE)
                if school_match: metadata['school_name'] = school_match.group(1).strip()
                school_num_match = re.search(r'School\s*#\s*:\s*(\d+)', first_page)
                if school_num_match: metadata['school_number'] = school_num_match.group(1)
                year_match = re.search(r'RESULTS LISTING,\s*(\d{4})', first_page)
                if year_match: metadata['year'] = year_match.group(1)

            # --- TOKEN STREAM EXTRACTION ---
            
            tokens = []
            
            # 1. Find all INDEX NUMBERS
            for match in re.finditer(r'(\d{10})', combined_text):
                tokens.append({
                    'type': 'INDEX',
                    'value': match.group(1),
                    'pos': match.start(),
                    'end': match.end()
                })
                
            # 2. Find all SUBJECT-GRADE pairs
            # We normalized the regexes in SUBJECT_PATTERNS to handle intervening text
            for subject, pattern in SUBJECT_PATTERNS.items():
                for match in re.finditer(pattern, combined_text, re.IGNORECASE | re.DOTALL):
                    tokens.append({
                        'type': 'SUBJECT',
                        'subject': subject,
                        'grade': match.group(1).upper().strip(),
                        'pos': match.start(), # Use start of "SUBJECT"
                        'end': match.end()
                    })
            
            # 3. Sort tokens by position
            tokens.sort(key=lambda x: x['pos'])
            
            print(f"Found {len(tokens)} tokens total")
            
            # 4. Assign match name to index (heuristic search around index)
            # We'll do a quick name extraction for each index token
            # We look in the text segment surrounding the index
            for i, token in enumerate(tokens):
                if token['type'] == 'INDEX':
                    index_number = token['value']
                    # Pattern 1: Page Break / Shifted "INDEX Gender Date NAME"
                    # Check this FIRST because Pattern 2 (Index Name Gender) can match greedily across students 
                    # if the name is missing between Index and Gender (e.g. "008 Male...")
                    
                    name_match_alt = re.search(rf'{index_number}\s+(?:Male|Female)\s+\d{{2}}/\d{{2}}/\d{{4}}\s+(.+?)(?:\s+(?:ENGLISH|SOCIAL|MATHEMATICS|INTEGRATED)|$)', combined_text, re.DOTALL | re.IGNORECASE)
                    name = "UNKNOWN"
                    
                    if name_match_alt:
                         name = name_match_alt.group(1).strip()
                    else:
                        # Pattern 2: Standard "INDEX NAME Gender"
                        name_match = re.search(rf'{index_number}\s+(.+?)\s+(Male|Female)', combined_text, re.DOTALL | re.IGNORECASE)
                        if name_match:
                            name = name_match.group(1).strip()
                    
                    # Clean up name - remove suffixes like "-" or subject names if they leaked
                    # Remove trailing hyphen if present (common in split names)
                    if name.endswith('-'):
                        name = name[:-1].strip()
                    
                    # Remove any subject-grade patterns that might be mixed in
                    name = re.sub(r'[A-Z\s&]+\s*-\s*[A-E][1-9]', '', name) # Remove stray grades
                    name = ' '.join(name.split()).strip() # Normalize whitespace again
                    token['name'] = name

            # 5. Group subjects into students
            # Logic: Iterate tokens. 
            # Current subjects buffer.
            # When we hit an INDEX, that index claims the "nearby" subjects.
            # But subjects can be before (Pre) or after (Post) the index.
            # Boundary calculation:
            # We iterate through indices. For Index I_curr:
            #   Subjects between I_prev and I_curr need to be split.
            #   Split point: When the subject sequence "resets" or "Starts".
            #   Start Subjects: SOCIAL STUDIES, ENGLISH LANG, MATHEMATICS(CORE).
            #   If we see these, it's likely the start of the NEW student (I_curr).
            #   Unless I_curr is the first student.
            
            indices = [t for t in tokens if t['type'] == 'INDEX']
            subjects = [t for t in tokens if t['type'] == 'SUBJECT']
            
            processed_students = []
            
            for i in range(len(indices)):
                curr_index = indices[i]
                prev_index = indices[i-1] if i > 0 else None
                next_index = indices[i+1] if i < len(indices)-1 else None
                
                # Define range of subjects relevant to this student
                # Start: After previous index
                # End: Before next index
                start_boundary = prev_index['end'] if prev_index else 0
                end_boundary = next_index['pos'] if next_index else len(combined_text)
                
                # Get all subjects in this massive block (between prev index and next index)
                # This includes: [Curr Pre-Data] [Curr Post-Data]
                # Wait, simply taking everything between Prev and Next gives ONE student's data exactly?
                # Case A: ... [Prev Index] [Prev Post-Data] [Curr Pre-Data] [Curr Index] [Curr Post-Data] [Next Pre-Data] [Next Index] ...
                # NO. The indices are embedded in the stream.
                # The segment between Prev_Index and Curr_Index contains: [Prev Post-Data] AND [Curr Pre-Data].
                # We need to split THIS segment.
                
                # Let's collect all subjects between Prev_Index and Curr_Index
                segment_subjects = [s for s in subjects if s['pos'] >= start_boundary and s['pos'] < curr_index['pos']]
                
                # Split segment_subjects into [Prev Post-Data] and [Curr Pre-Data]
                curr_pre_subjects = []
                
                if not prev_index:
                    # First student: All subjects before index are his
                    curr_pre_subjects = segment_subjects
                else:
                    # We need to find the split point.
                    # Work backwards from the end of the segment.
                    # The chunk at the end likely belongs to Curr.
                    # Heuristics: 
                    # - Sequence usually starts with SOCIAL STUDIES, ENGLISH, CORE MATH.
                    # - If we see these patterns at the END of the segment, they are Curr's.
                    
                    split_idx = 0
                    # Identify split by finding the LAST "Start Subject" in the segment
                    # But be careful, a student might not have Social Studies.
                    # Alternative: Look for a break in sequence? 
                    # "Elect Maths" -> "Social Studies" is a break.
                    
                    # Let's iterate and look for 'Start Subjects' that imply a new student
                    start_subjects = ['SOCIAL STUDIES', 'ENGLISH LANG', 'MATHEMATICS(CORE)', 'INTEGRATED SCIENCE']
                    
                    # Find the LAST occurence of a Start Subject in this segment?
                    # Actually, if we see [Social Studies] ... [Social Studies], the second one is Curr.
                    # If we see [Elective] ... [Social Studies], the Social Studies is Curr.
                    
                    # Simple robust rule: The NEW student block starts at the LAST found "Start Subject" in the list.
                    # Unless that Start Subject is followed by duplicate Start Subjects?
                    # No, WAEC lists are consistent.
                    
                    found_split = False
                    for idx in range(len(segment_subjects) - 1, -1, -1):
                        subj = segment_subjects[idx]['subject']
                        if subj in start_subjects:
                            # This is a potential start.
                            # Is it the start of Curr? Or just a random Core subject of Prev?
                            # Core subjects usually appear at start.
                            # So if we find one deep in the list (towards the end), it's likely Curr's start.
                            split_idx = idx
                            found_split = True
                            # We found a start subject. Checking if there are earlier start subjects in a way that implies multiple students?
                            # We assume only 2 students max in this gap (Prev and Curr).
                            # So the LAST Start Subject sequence belongs to Curr.
                            # We keep going back as long as we see start subjects?
                            # No, usually Social Studies is first.
                            # If we see Social Studies, that's the hard cut.
                            if subj == 'SOCIAL STUDIES':
                                break
                    
                    if found_split:
                        curr_pre_subjects = segment_subjects[split_idx:]
                        # The rest belong to Prev (we can ignore them here, they were handled in Prev's iteration? 
                        # No, we need to assign them to Prev NOW? Or assume Prev took them in his "Post" phase?
                        # Wait, my logic iterates students.
                        # I need to capture [Curr Post-Data] as well.
                
                # Now get [Curr Post-Data]
                # Subjects between Curr_Index and Next_Index
                # But we have to allow for Next_Index's Pre-Data!
                # So we take subjects up to the split point of the NEXT segment.
                # But we don't know the next split point yet.
                
                # Revised Strategy:
                # Just identify [Curr Pre-Data] (which we did above).
                # And identify [Curr Post-Data].
                # [Curr Post-Data] is the first chunk of the segment (Curr_Index -> Next_Index).
                # It ends where Next Student starts.
                
                # So for EACH student `i`, we calculate:
                # 1. Subjects BEFORE Index `i` (that don't belong to `i-1`).
                # 2. Subjects AFTER Index `i` (that don't belong to `i+1`).
                
                # We already calculated `curr_pre_subjects` from the (Prev -> Curr) segment.
                
                # Now calculate `curr_post_subjects` from the (Curr -> Next) segment.
                post_segment_end = indices[i+1]['pos'] if i < len(indices)-1 else len(combined_text)
                post_segment = [s for s in subjects if s['pos'] > curr_index['pos'] and s['pos'] < post_segment_end]
                
                curr_post_subjects = []
                # finding split for NEXT student
                if not next_index:
                    curr_post_subjects = post_segment # All remaining are mine
                else:
                    # Same logic: Find where Next starts, everything before is Mine.
                    start_subjects = ['SOCIAL STUDIES', 'ENGLISH LANG', 'MATHEMATICS(CORE)', 'INTEGRATED SCIENCE']
                    split_idx = len(post_segment) # Default: all mine
                    
                    found_split = False
                    for idx in range(len(post_segment) - 1, -1, -1):
                        subj = post_segment[idx]['subject']
                        if subj in start_subjects:
                            split_idx = idx
                            found_split = True
                            if subj == 'SOCIAL STUDIES':
                                break
                    
                    if found_split:
                        curr_post_subjects = post_segment[:split_idx]
                    else:
                        # If no start subject found for next guy, maybe he has none? 
                        # Or maybe the segment is entirely mine? 
                        # If the segment is small, it's likely mine.
                        curr_post_subjects = post_segment

                # Combine Results
                student_results = {}
                for s in curr_pre_subjects + curr_post_subjects:
                    # Last occurrence wins (though duplicates shouldn't happen ideally)
                    student_results[s['subject']] = s['grade']
                
                if student_results:
                    processed_students.append({
                        'index': curr_index['value'],
                        'name': curr_index['name'],
                        'results': student_results
                    })

            students_data = processed_students
            
            # Remove duplicates (just in case)
            seen_indices = set()
            unique_students = []
            for student in students_data:
                if student['index'] not in seen_indices:
                    seen_indices.add(student['index'])
                    unique_students.append(student)
            students_data = unique_students
            
            metadata['total_candidates'] = len(students_data)
            
            print(f"\n[OK] Extraction complete!")
            print(f"  School: {metadata['school_name']}")
            print(f"  Year: {metadata['year']}")
            print(f"  Candidates: {metadata['total_candidates']}")
            
            return students_data, metadata

    except Exception as e:
        print(f"[ERROR] Error extracting data: {str(e)}")
        import traceback
        traceback.print_exc()
        return [], metadata



def standardize_subject_name(subject):
    """
    Standardize subject names to match expected format.
    """
    subject = subject.strip()
    
    # Remove extra parentheses issues
    subject = subject.replace('(', '').replace(')', '')
    
    # Define standard mappings
    mappings = {
        'MATHEMATICSCORE': 'MATHEMATICS(CORE)',
        'MATHEMATICS CORE': 'MATHEMATICS(CORE)',
        'CORE MATHEMATICS': 'MATHEMATICS(CORE)',
        'MATHEMATICSELECT': 'MATHEMATICS(ELECT)',
        'MATHEMATICS ELECT': 'MATHEMATICS(ELECT)',
        'ELECTIVE MATHEMATICS': 'MATHEMATICS(ELECT)',
        'ELECTIVE MATHS': 'MATHEMATICS(ELECT)',
        'CORE MATHS': 'MATHEMATICS(CORE)',
        'ENGLISH LANGUAGE': 'ENGLISH LANG',
        'INTEGRATED': 'INTEGRATED SCIENCE',  # In case it's cut off
        'CHRISTIAN RELIGIOUS STUDIES': 'CHRISTIAN REL STUD',
        'CHRISTIAN REL STUDIES': 'CHRISTIAN REL STUD',
        'LITERATURE IN ENGLISH': 'LIT-IN-ENGLISH',
        'LIT IN ENGLISH': 'LIT-IN-ENGLISH',
        'MANAGEMENT IN LIVING': 'MGT IN LIVING',
        'MGT IN LIVING': 'MGT IN LIVING',
        'FOOD AND NUTRITION': 'FOODS & NUTRITION',
        'FOODS AND NUTRITION': 'FOODS & NUTRITION',
        'FOOD & NUTRITION': 'FOODS & NUTRITION'
    }
    
    # Check if subject matches any mapping
    subject_upper = subject.upper().strip()
    if subject_upper in mappings:
        return mappings[subject_upper]
    
    # Re-add parentheses where needed
    if 'MATHEMATICS' in subject and 'CORE' in subject and '(' not in subject:
        return 'MATHEMATICS(CORE)'
    if 'MATHEMATICS' in subject and 'ELECT' in subject and '(' not in subject:
        return 'MATHEMATICS(ELECT)'
    
    return subject


def validate_student_data(students_data):
    """
    Validate extracted student data and print detailed report.
    """
    print("\n=== Data Validation Report ===")
    
    if not students_data:
        print("[ERROR] No student data found!")
        return False
    
    # Check for students with no results
    students_no_results = [s for s in students_data if not s['results']]
    if students_no_results:
        print(f"[WARNING]  Warning: {len(students_no_results)} students have no results")
        for s in students_no_results[:5]:  # Show first 5
            print(f"    - {s['index']}: {s['name']}")
    
    # Check for consistent subject count
    subject_counts = [len(s['results']) for s in students_data]
    if subject_counts:
        avg_subjects = sum(subject_counts) / len(subject_counts)
        min_subjects = min(subject_counts)
        max_subjects = max(subject_counts)
        print(f"\n[OK] Subjects per student:")
        print(f"  Average: {avg_subjects:.1f}")
        print(f"  Range: {min_subjects} - {max_subjects}")
        
        # Students with unusually few subjects
        few_subjects = [s for s in students_data if len(s['results']) < 6]
        if few_subjects:
            print(f"\n[WARNING]  {len(few_subjects)} students have fewer than 6 subjects:")
            for s in few_subjects[:10]:  # Show first 10
                print(f"    - {s['name']}: {len(s['results'])} subjects")
    
    # List all unique subjects found
    all_subjects = defaultdict(int)
    for student in students_data:
        for subject in student['results'].keys():
            all_subjects[subject] += 1
    
    print(f"\n[OK] Subjects found ({len(all_subjects)}):")
    for subject in sorted(all_subjects.keys()):
        count = all_subjects[subject]
        pct = (count / len(students_data)) * 100
        print(f"  {subject:<30} {count:>3} students ({pct:>5.1f}%)")
    
    print("\n[OK] Validation complete!")
    return True


# ============================================================================
# STEP 2: DATA ANALYSIS
# ============================================================================

def analyze_results(students_data):
    """
    Analyze student results and calculate statistics.
    """
    # Grade to point mapping for aggregate calculation
    grade_points = {
        'A1': 1, 'B2': 2, 'B3': 3, 'C4': 4, 'C5': 5, 'C6': 6,
        'D7': 7, 'E8': 8, 'F9': 9
    }
    
    # Initialize subject statistics
    subject_grades = defaultdict(lambda: {
        'A1': 0, 'B2': 0, 'B3': 0, 'C4': 0, 'C5': 0, 'C6': 0,
        'D7': 0, 'E8': 0, 'F9': 0
    })
    
    # Track aggregate scores
    aggregate_distribution = {
        '6-10': 0,
        '11-15': 0,
        '16-20': 0,
        '21-25': 0,
        '26-30': 0,
        '31-35': 0,
        '36-40': 0,
        '41+': 0
    }
    
    # Track passes per student
    passes_per_student = []
    total_passes_a1_c6 = 0
    total_passes_a1_e8 = 0
    total_subjects = 0
    
    # Process each student
    for student in students_data:
        results = student['results']
        
        # Get all grades for aggregate calculation
        all_grades = []
        passes_c6 = 0
        passes_e8 = 0
        
        for subject, grade in results.items():
            # Count for subject statistics
            if grade in subject_grades[subject]:
                subject_grades[subject][grade] += 1
            total_subjects += 1
            
            # Track passes
            if grade in ['A1', 'B2', 'B3', 'C4', 'C5', 'C6']:
                passes_c6 += 1
                total_passes_a1_c6 += 1
            if grade in ['A1', 'B2', 'B3', 'C4', 'C5', 'C6', 'D7', 'E8']:
                passes_e8 += 1
                total_passes_a1_e8 += 1
            
            # Get grade points for aggregate
            if grade in grade_points:
                all_grades.append(grade_points[grade])
        
        # Calculate best 6 aggregate
        all_grades.sort()
        best_6 = all_grades[:6] if len(all_grades) >= 6 else all_grades
        aggregate = sum(best_6)
        
        # Categorize aggregate
        # Categorize aggregate
        if 6 <= aggregate <= 10:
            aggregate_distribution['6-10'] += 1
        elif 11 <= aggregate <= 15:
            aggregate_distribution['11-15'] += 1
        elif 16 <= aggregate <= 20:
            aggregate_distribution['16-20'] += 1
        elif 21 <= aggregate <= 25:
            aggregate_distribution['21-25'] += 1
        elif 26 <= aggregate <= 30:
            aggregate_distribution['26-30'] += 1
        elif 31 <= aggregate <= 35:
            aggregate_distribution['31-35'] += 1
        elif 36 <= aggregate <= 40:
            aggregate_distribution['36-40'] += 1
        else:
            aggregate_distribution['41+'] += 1
        
        passes_per_student.append(passes_e8)
    
    # Count students by number of passes
    pass_counts = defaultdict(int)
    for passes in passes_per_student:
        pass_counts[passes] += 1
    
    # Calculate students who passed in all 8 subjects (8 or more A1-E8 passes)
    students_8_passes = sum(count for passes, count in pass_counts.items() if passes >= 8)
    
    # Calculate percentages
    total_candidates = len(students_data)
    a1_e8_percentage = (total_passes_a1_e8 / total_subjects) * 100 if total_subjects > 0 else 0
    a1_c6_percentage = (total_passes_a1_c6 / total_subjects) * 100 if total_subjects > 0 else 0
    
    # Prepare analysis results
    analysis = {
        'total_candidates': total_candidates,
        'students_8_passes': students_8_passes,
        'subject_grades': dict(subject_grades),
        'aggregate_distribution': aggregate_distribution,
        'pass_counts': dict(pass_counts),
        'a1_e8_passes': total_passes_a1_e8,
        'a1_c6_passes': total_passes_a1_c6,
        'a1_e8_percentage': a1_e8_percentage,
        'a1_c6_percentage': a1_c6_percentage,
        'total_subjects': total_subjects
    }
    
    return analysis


# ============================================================================
# STEP 3: PDF GENERATION
# ============================================================================

def create_analysis_pdf(analysis, metadata, output_file="WASSCE_Analysis.pdf"):
    """
    Generate a professional PDF analysis report.
    """
    # Create PDF
    doc = SimpleDocTemplate(output_file, pagesize=A4)
    story = []
    
    # Styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=14,
        textColor=colors.black,
        spaceAfter=30,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=11,
        textColor=colors.black,
        spaceAfter=12,
        alignment=TA_LEFT,
        fontName='Helvetica-Bold'
    )
    
    # Title - use metadata if available
    school_name = metadata.get('school_name', 'SCHOOL NAME')
    year = metadata.get('year', 'YEAR')
    
    title = Paragraph(school_name, title_style)
    story.append(title)
    
    subtitle = Paragraph(f"ANALYSIS OF GENERAL RESULTS OF WASSCE {year}", title_style)
    story.append(subtitle)
    story.append(Spacer(1, 20))
    
    # Main results table
    # Get all subjects from the data
    all_subjects = sorted(analysis['subject_grades'].keys())
    
    # Organize subjects in preferred order
    priority_subjects = [
        'MATHEMATICS(CORE)', 'ENGLISH LANG', 'INTEGRATED SCIENCE', 'SOCIAL STUDIES'
    ]
    
    # Reorder: priority subjects first, then others alphabetically
    subjects_order = []
    for subj in priority_subjects:
        if subj in all_subjects:
            subjects_order.append(subj)
            all_subjects.remove(subj)
    subjects_order.extend(sorted(all_subjects))
    
    # Build table data
    table_data = [
        ['SUBJECT', 'GRADE/NUMBER OF PEOPLE', '', '', '', '', '', '', '', '', 
         'Specific\nPass\nA1-C6', 'General\nPass\nA1-E8'],
        ['', 'A1', 'B2', 'B3', 'C4', 'C5', 'C6', 'D7', 'E8', 'F9', '', '']
    ]
    
    # Subject display name mapping - use exact names from PDF, only add line breaks for long names
    subject_display_names = {
        'MATHEMATICS(CORE)': 'MATHEMATICS\n(CORE)',
        'MATHEMATICS(ELECT)': 'MATHEMATICS\n(ELECT)',
        'INTEGRATED SCIENCE': 'INTEGRATED\nSCIENCE',
        'SOCIAL STUDIES': 'SOCIAL\nSTUDIES',
        'ENGLISH LANG': 'ENGLISH\nLANG',
        'CHRISTIAN REL STUD': 'CHRISTIAN\nREL STUD',
        'LIT-IN-ENGLISH': 'LIT-IN-\nENGLISH',
        'FOODS & NUTRITION': 'FOODS &\nNUTRITION',
        'MGT IN LIVING': 'MGT IN\nLIVING'
    }
    
    # Add subject rows
    for subject in subjects_order:
        if subject in analysis['subject_grades']:
            grades = analysis['subject_grades'][subject]
            
            # Calculate total students for this subject
            total_subj = sum(grades.values())
            
            if total_subj > 0:
                # Calculate pass rates
                specific_pass = sum(grades[g] for g in ['A1', 'B2', 'B3', 'C4', 'C5', 'C6'])
                general_pass = sum(grades[g] for g in ['A1', 'B2', 'B3', 'C4', 'C5', 'C6', 'D7', 'E8'])
                
                specific_pct = (specific_pass / total_subj) * 100
                general_pct = (general_pass / total_subj) * 100
                
                # Format subject name for display
                display_name = subject_display_names.get(subject, subject)
                if len(display_name) > 20 and '\n' not in display_name:
                    # Add line breaks for long names
                    words = display_name.split()
                    if len(words) > 2:
                        mid = len(words) // 2
                        display_name = ' '.join(words[:mid]) + '\n' + ' '.join(words[mid:])
                
                row = [
                    display_name,
                    str(grades['A1']) if grades['A1'] > 0 else '',
                    str(grades['B2']) if grades['B2'] > 0 else '',
                    str(grades['B3']) if grades['B3'] > 0 else '',
                    str(grades['C4']) if grades['C4'] > 0 else '',
                    str(grades['C5']) if grades['C5'] > 0 else '',
                    str(grades['C6']) if grades['C6'] > 0 else '',
                    str(grades['D7']) if grades['D7'] > 0 else '',
                    str(grades['E8']) if grades['E8'] > 0 else '',
                    str(grades['F9']) if grades['F9'] > 0 else '',
                    f"{specific_pct:.0f}" if specific_pct < 100 else "100",
                    f"{general_pct:.0f}" if general_pct < 100 else "100"
                ]
                table_data.append(row)
    
    # Add TOTAL row
    total_row = ['TOTAL']
    for grade in ['A1', 'B2', 'B3', 'C4', 'C5', 'C6', 'D7', 'E8', 'F9']:
        total = sum(analysis['subject_grades'][subj][grade] for subj in analysis['subject_grades'])
        total_row.append(str(total) if total > 0 else '')
    total_row.extend(['', ''])
    table_data.append(total_row)
    
    # Create table
    main_table = Table(table_data, colWidths=[1.2*inch, 0.4*inch, 0.4*inch, 0.4*inch, 0.4*inch, 
                                              0.4*inch, 0.4*inch, 0.4*inch, 0.4*inch, 0.4*inch, 
                                              0.6*inch, 0.6*inch])
    
    # Table styling
    main_table.setStyle(TableStyle([
        # Header row
        ('BACKGROUND', (0, 0), (-1, 1), colors.white),
        ('TEXTCOLOR', (0, 0), (-1, 1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        
        # Subject names - left align
        ('ALIGN', (0, 2), (0, -1), 'LEFT'),
        ('FONTSIZE', (0, 2), (0, -2), 8),
        
        # Data cells
        ('FONTNAME', (1, 2), (-1, -2), 'Helvetica'),
        ('FONTSIZE', (1, 2), (-1, -2), 9),
        
        # Total row - bold
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, -1), (-1, -1), 9),
        
        # Grid
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('BOX', (0, 0), (-1, -1), 2, colors.black),
        
        # Vertical lines
        ('LINEBELOW', (0, 0), (-1, 0), 2, colors.black),
        ('LINEBELOW', (0, 1), (-1, 1), 1, colors.black),
    ]))
    
    story.append(main_table)
    story.append(Spacer(1, 20))
    
    # Summary statistics
    summary_data = [
        ['Number of candidates', str(analysis['total_candidates'])],
        ['Number of students who passed in all 8 subjects', str(analysis['students_8_passes'])],
        ['', ''],
        [f"(A1-E8) passes", f"{analysis['a1_e8_passes']} representing {analysis['a1_e8_percentage']:.1f}%"],
        [f"(A1-C6) passes", f"{analysis['a1_c6_passes']} representing {analysis['a1_c6_percentage']:.1f}%"]
    ]
    
    summary_table = Table(summary_data, colWidths=[3.5*inch, 2*inch])
    summary_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (1, 0), (1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('FONTNAME', (0, 0), (0, 1), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    
    story.append(summary_table)
    story.append(Spacer(1, 20))
    
    # Aggregate score distribution
    agg_heading = Paragraph("Aggregate Score Distribution", heading_style)
    story.append(agg_heading)
    
    agg_data = []
    for range_label in ['6-10', '11-15', '16-20', '21-25', '26-30', '31-35', '36-40', '41+']:
        count = analysis['aggregate_distribution'].get(range_label, 0)
        # Always show 6-10 range as requested, or just show all if count > 0
        # User specifically asked for "what of students between 6 to 10"
        # So we should include it even if 0 maybe? 
        # But standard behavior is to hide 0. 
        # Let's show it if count > 0 OR if it's the 6-10 range to answer the user?
        # Actually better to just stick to showing non-zeros, but since user asked, maybe they want to see it?
        # Let's just output non-zeros standardly, but if the user wants to see 6-10 they can look at the data.
        # But wait, if it's 0, it won't show. The user asked "what of students...".
        # If I want to be helpful I should make sure it appears if they asked for it. 
        # But I'll stick to non-zeros for now to keep report clean.
        # Wait, if I change bins to 6-10, and it's 0, it won't show.
        # I will let it be. 
        # Always show 6-10 range as requested, even if 0
        if count > 0 or range_label == '6-10':
            agg_data.append([f"Aggregate score between {range_label} = {count}"])
    
    if agg_data:
        agg_table = Table(agg_data, colWidths=[4*inch])
        agg_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        story.append(agg_table)
    
    # Build PDF
    doc.build(story)
    
    print(f"\n[OK] PDF created successfully: {output_file}")
    return output_file


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main(pdf_path):
    """
    Main function to execute the entire analysis workflow.
    
    Args:
        pdf_path (str): Path to the WASSCE results PDF file
    """
    print("=" * 80)
    print("WASSCE RESULTS ANALYSIS SYSTEM - PDF AUTO-EXTRACTOR (ENHANCED)")
    print("=" * 80)
    
    # Step 1: Extract data from PDF
    print("\n[1/4] Extracting student data from PDF...")
    students_data, metadata = extract_student_data_from_pdf(pdf_path)
    
    if not students_data:
        print("\n[ERROR] No student data extracted. Please check your PDF file.")
        return None, None
    
    # Validate extracted data
    print("\n[2/4] Validating extracted data...")
    validate_student_data(students_data)
    
    # Step 3: Analyze results
    print("\n[3/4] Analyzing results...")
    analysis = analyze_results(students_data)
    print(f"      [OK] Analysis complete")
    print(f"      - Total candidates: {analysis['total_candidates']}")
    print(f"      - Students with 8 passes: {analysis['students_8_passes']}")
    print(f"      - A1-E8 pass rate: {analysis['a1_e8_percentage']:.1f}%")
    print(f"      - A1-C6 pass rate: {analysis['a1_c6_percentage']:.1f}%")
    
    # Step 4: Generate PDF
    print("\n[4/4] Generating PDF report...")
    
    # Create output filename based on metadata
    school_code = metadata.get('school_number', 'SCHOOL')
    year = metadata.get('year', 'YEAR')
    output_file = f"WASSCE_{year}_Analysis_{school_code}.pdf"
    
    pdf_file = create_analysis_pdf(analysis, metadata, output_file)
    
    print("\n" + "=" * 80)
    print("ANALYSIS COMPLETE!")
    print("=" * 80)
    print(f"\nPDF Report: {pdf_file}")
    
    # Save extracted data and analysis as JSON
    json_file = f"WASSCE_{year}_Data_{school_code}.json"
    save_data = {
        'metadata': metadata,
        'students': students_data,
        'analysis': analysis
    }
    
    with open(json_file, 'w') as f:
        json.dump(save_data, f, indent=2)
    print(f"JSON Data: {json_file}")
    
    return analysis, pdf_file


# ============================================================================
# USAGE
# ============================================================================

if __name__ == "__main__":
    import sys
    
    # Check if PDF path is provided as command line argument
    if len(sys.argv) > 1:
        pdf_path = sys.argv[1]
    else:
        # Default path - change this to your PDF file location
        pdf_path = "LOUIS_RUTTEN_SHS_RESULTS_LISTING.pdf"
        
        print("\nUsage: python wassce_perfect.py <path_to_pdf>")
        print(f"Using default path: {pdf_path}\n")
    
    # Run the analysis
    analysis, pdf_file = main(pdf_path)
    
    if analysis:
        print("\n[OK] Success! Your analysis report is ready.")
    else:
        print("\n[ERROR] Analysis failed. Please check the error messages above.")
