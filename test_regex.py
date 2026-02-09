import re

text = """
Total Number of Candidates: 44 https://resultslisting.waecgh.org/search 2/11 2/4/26, 12:44 AM WAEC Results Listing
0100112008 Male 12/08/2006 FRANCIS-
0100112009 Male 02/10/2007 ISRAEL
Page 3/11
"""

def clean_text(text):
    print("Original:", text)
    
    # 1. Date/Time FIRST
    text = re.sub(r'\d{1,2}/\d{1,2}/\d{2,4}, \d{1,2}:\d{2} [AP]M', '[DATETIME]', text)
    
    # 2. Page Numbers
    # \b start and end
    # Denominator limited to 1-2 digits (matches 11, fails 2006)
    # Lookahead for /YYYY (extra safety)
    text = re.sub(r'\b\d{1,2}/\d{1,2}\b(?!/\d{4})', '[PAGE]', text)

    print("Cleaned:", text)
    return text

clean_text(text)
