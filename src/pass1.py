import re
from src.logger import logger

def run_pass1(source_code, mnt, mdt):
    mnt.clear()
    mdt.clear()
    
    lines = source_code.split('\n')
    errors = []
    
    is_macro_def = False
    macro_name = ""
    formal_params = []
    
    for line_num, line in enumerate(lines, start=1):
        original_line = line
        line = line.strip()
        if not line:
            continue
            
        # Parse macro header
        if line.startswith("MACRO"):
            if is_macro_def:
                errors.append(f"Error at line {line_num}: Nested MACRO definitions not allowed.")
                logger.error(f"Nested MACRO definitions at line {line_num}")
                continue
            
            is_macro_def = True
            parts = line.split("MACRO", 1)[1].strip()
            
            # Match MACRO NAME(PARAM1, PARAM2)
            match = re.match(r'^([A-Za-z_][A-Za-z0-9_]*)\s*\((.*)\)$', parts)
            if match:
                macro_name = match.group(1)
                params_str = match.group(2)
                formal_params = [p.strip() for p in params_str.split(',')] if params_str.strip() else []
            else:
                # Might just be MACRO NAME without params
                match = re.match(r'^([A-Za-z_][A-Za-z0-9_]*)$', parts)
                if match:
                    macro_name = match.group(1)
                    formal_params = []
                else:
                    errors.append(f"Error at line {line_num}: Invalid MACRO definition syntax.")
                    logger.error(f"Invalid MACRO syntax at line {line_num}")
                    is_macro_def = False
                    continue
            
            mdt_start_index = len(mdt.table) + 1
            if not mnt.add(macro_name, len(formal_params), mdt_start_index):
                errors.append(f"Error at line {line_num}: Duplicate Macro Name '{macro_name}'.")
                logger.error(f"Duplicate Macro Name '{macro_name}' at line {line_num}")
            else:
                # Add MACRO header to MDT
                mdt.add(original_line)
                logger.log(f"Detected MACRO: {macro_name} with {len(formal_params)} parameters.")
            continue
            
        if is_macro_def:
            mdt.add(original_line)
            if line == "MEND":
                is_macro_def = False
                logger.log(f"MEND reached for MACRO: {macro_name}.")
                macro_name = ""
                formal_params = []
            continue
            
    if is_macro_def:
        errors.append("Error: Missing MEND for MACRO.")
        logger.error("Missing MEND at end of file.")
        
    return errors
