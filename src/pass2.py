import re
from src.logger import logger

def run_pass2(source_code, mnt, mdt, ala):
    lines = source_code.split('\n')
    errors = []
    expanded_output = []
    
    is_macro_def = False
    
    for line_num, line in enumerate(lines, start=1):
        original_line = line
        stripped_line = line.strip()
        
        if not stripped_line:
            continue
            
        # Skip macro definition block in Pass 2
        if stripped_line.startswith("MACRO"):
            is_macro_def = True
            continue
            
        if is_macro_def:
            if stripped_line == "MEND":
                is_macro_def = False
            continue
            
        # Check if line is a macro call
        # Simple macro call format: MACRO_NAME(ARG1, ARG2) or MACRO_NAME
        match = re.match(r'^([A-Za-z_][A-Za-z0-9_]*)(?:\s*\((.*)\))?$', stripped_line)
        is_macro_call = False
        
        if match:
            potential_macro_name = match.group(1)
            args_str = match.group(2)
            
            macro_entry = mnt.get_macro(potential_macro_name)
            if macro_entry:
                is_macro_call = True
                actual_params = [p.strip() for p in args_str.split(',')] if args_str and args_str.strip() else []
                
                # Fetch definition to get formal parameters
                mdt_index = macro_entry["mdt_index"]
                macro_def_lines = mdt.get_definition(mdt_index)
                
                if macro_def_lines:
                    header = macro_def_lines[0].strip()
                    header_match = re.match(r'^MACRO\s+([A-Za-z_][A-Za-z0-9_]*)\s*\((.*)\)$', header)
                    formal_params = []
                    if header_match:
                        f_params_str = header_match.group(2)
                        formal_params = [p.strip() for p in f_params_str.split(',')] if f_params_str.strip() else []
                    
                    if len(formal_params) != len(actual_params):
                        errors.append(f"Error at line {line_num}: Incorrect number of parameters for '{potential_macro_name}'. Expected {len(formal_params)}, got {len(actual_params)}.")
                        logger.error(f"Parameter mismatch for '{potential_macro_name}' at line {line_num}")
                    else:
                        logger.log(f"Expanding MACRO: {potential_macro_name}")
                        ala.set_mapping(formal_params, actual_params)
                        
                        # Expand (skip header and MEND)
                        for body_line in macro_def_lines[1:-1]:
                            expanded_line = ala.substitute(body_line)
                            # Remove trailing whitespace but preserve indentation
                            expanded_output.append(expanded_line.rstrip())
                else:
                    errors.append(f"Error at line {line_num}: MDT entry missing for '{potential_macro_name}'.")
                    
        if not is_macro_call:
            # It's a normal instruction
            # Validate keywords slightly (if required)
            first_word = stripped_line.split()[0] if stripped_line.split() else ""
            if first_word not in ["PRINT", "SET", "END"] and not stripped_line.startswith("END"):
                if mnt.get_macro(first_word):
                    # Handled above
                    pass
                else:
                    errors.append(f"Error at line {line_num}: Undefined Macro or Instruction '{first_word}'.")
                    logger.error(f"Undefined Macro '{first_word}' at line {line_num}")
            expanded_output.append(original_line.rstrip())
            
    return expanded_output, errors
