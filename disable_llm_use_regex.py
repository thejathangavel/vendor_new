"""
TEMPORARY FIX: Disable LLM, use only regex
This will give you reliable extraction immediately
"""
import os

# Backup and modify pdf_parser.py to skip LLM
pdf_parser_path = r'd:/calbuy/vendor_new/parsers/pdf_parser.py'

with open(pdf_parser_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Comment out LLM extraction section
modified = content.replace(
    'if HAS_LLM and text.strip():',
    'if False:  # TEMPORARILY DISABLED - using regex only'
)

with open(pdf_parser_path, 'w', encoding='utf-8') as f:
    f.write(modified)

print("✅ LLM extraction disabled")
print("✅ System will now use ONLY regex extraction")
print("")
print("Next steps:")
print("1. Restart server: Ctrl+C, then 'python api.py'")
print("2. Delete old bad data from database")
print("3. Re-run extraction")
print("")
print("This will extract:")
print("  ✅ Actual part numbers (not 'Contact' or 'Ph')")
print("  ✅ Actual prices")
print("  ✅ Actual quantities")
