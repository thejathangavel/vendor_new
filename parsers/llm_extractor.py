"""
LLM-based Extractor using OpenRouter API
Extracts structured vendor quote data from PDF text using AI
"""
import os
import json
import time
from openai import OpenAI

def extract_with_llm(text, api_key=None, model="openai/gpt-3.5-turbo", max_retries=2):
    """
    Extract vendor quote information from text using OpenRouter LLM
    
    Args:
        text: Raw text extracted from PDF
        api_key: OpenRouter API key (if None, will try to get from env)
        model: Model to use via OpenRouter
        
    Returns:
        dict: Extracted quote data with keys: vendor_name, part_number, price, quantity
        None: If extraction fails
    """
    if not api_key:
        api_key = os.getenv('OPEN_ROUTER_API_KEY')
    
    if not api_key:
        print("  ⚠️ No OpenRouter API key found, skipping LLM extraction")
        return None
    
    if not text or len(text.strip()) < 10:
        print("  ⚠️ Text too short for LLM extraction")
        return None
    
    try:
        # Initialize OpenAI client pointing to OpenRouter
        client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key,
        )
        
        # Craft ENHANCED prompt for structured extraction
        prompt = f"""You are a data extraction assistant specializing in vendor quotes and purchase orders.

IMPORTANT: Extract PRODUCT QUOTE information ONLY. DO NOT extract contact information, phone numbers, or email addresses.

EXTRACT the following PRODUCT information:

1. vendor_name: Company or vendor name (look for "Vendor:", "From:", "Company:", or letterhead at top of document)
2. part_number: Product/part code or SKU - this should be an ALPHANUMERIC CODE like "ABZ-654", "PART-123", "SKU-789"
   - DO NOT use "Contact", "Phone", "Email", "Address" as part numbers
3. price: Unit price for the PRODUCT as a number (remove $, currency symbols, commas)
   - This should be a reasonable product price (e.g., 12.56, 1250.00)
   - DO NOT use phone numbers (like 12348990) as prices
4. quantity: Quantity of PRODUCT ordered/available (look for "Qty:", "Quantity:", "Count:")
   - This should be a reasonable quantity (e.g., 1, 10, 100, 1000)
   - DO NOT use phone numbers or large numbers (>10000) as quantities

VALIDATION RULES:
- Return ONLY valid JSON with these 4 keys
- Use empty string "" if field not found
- For price: extract ONLY the numeric value (e.g., "$12.56" becomes "12.56")
- For part_number: extract the exact PRODUCT code/SKU (e.g., "ABZ-654", "PART-123")
- SKIP lines containing: "Phone", "Email", "Contact", "Address", "Fax"
- If you see a phone number format (like 12348990 or 123-456-7890), DO NOT extract it as price or quantity

Text to analyze:
{text[:4000]}

JSON:"""
        
        print(f"  🤖 Calling OpenRouter API ({model})...")
        
        # Retry loop for resilience
        last_error = None
        for attempt in range(max_retries):
            try:
                response = client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": "You are a precise data extraction assistant. Extract vendor quote information and return ONLY valid JSON with no markdown formatting."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.1,  # Low temperature for consistent extraction
                    max_tokens=800,  # Increased for more complex extractions
                    timeout=30.0  # 30 second timeout
                )
                break  # Success, exit retry loop
            except Exception as e:
                last_error = e
                if attempt < max_retries - 1:
                    print(f"  ⚠️ API call failed (attempt {attempt + 1}/{max_retries}), retrying...")
                    time.sleep(1)  # Brief pause before retry
                else:
                    raise  # Final attempt failed, raise error
        
        # Parse response
        content = response.choices[0].message.content.strip()
        print(f"  ✅ LLM Response received: {len(content)} chars")
        
        # Try to extract JSON from response (handle markdown code blocks)
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        
        # Parse JSON
        data = json.loads(content)
        
        # Field name normalization (handle variations)
        field_mapping = {
            'vendor': 'vendor_name',
            'company': 'vendor_name',
            'supplier': 'vendor_name',
            'part': 'part_number',
            'item': 'part_number',
            'sku': 'part_number',
            'qty': 'quantity',
            'count': 'quantity',
            'cost': 'price',
            'unit_price': 'price'
        }
        
        # Apply normalization
        for old_key, new_key in field_mapping.items():
            if old_key in data and new_key not in data:
                data[new_key] = data[old_key]
        
        # Validate required keys exist
        required_keys = ['vendor_name', 'part_number', 'price', 'quantity']
        for key in required_keys:
            if key not in data:
                data[key] = ""
        
        # Clean up price (remove any non-numeric except decimal point)
        if data['price']:
            import re
            price_clean = re.sub(r'[^\d\.]', '', str(data['price']))
            data['price'] = price_clean
        
        # Validation: Reject if looks like contact info was extracted
        invalid_part_numbers = ['contact', 'phone', 'ph', 'email', 'address', 'fax', 'tel']
        if data['part_number'] and data['part_number'].lower() in invalid_part_numbers:
            print(f"  ⚠️ Rejected: part_number '{data['part_number']}' looks like contact field")
            return None
        
        # Validation: Reject if quantity looks like phone number (too large)
        if data['quantity']:
            try:
                qty_num = int(data['quantity'])
                if qty_num > 10000:  # Unlikely to order >10k units
                    print(f"  ⚠️ Rejected: quantity '{data['quantity']}' suspiciously large (might be phone number)")
                    return None
            except:
                pass
        
        # Validation: Reject if price looks like phone number
        if data['price']:
            try:
                price_num = float(data['price'])
                if price_num > 100000:  # Unlikely unit price
                    print(f"  ⚠️ Rejected: price '{data['price']}' suspiciously large (might be phone number)")
                    return None
            except:
                pass
        
        print(f"  📊 Extracted: {data}")
        return data
        
    except json.JSONDecodeError as e:
        print(f"  ❌ LLM returned invalid JSON: {e}")
        print(f"  Raw response: {content[:200]}")
        return None
    except Exception as e:
        print(f"  ❌ LLM extraction failed: {e}")
        return None
