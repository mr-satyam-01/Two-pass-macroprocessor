# Two-Pass Macro Processor Algorithm

## Data Structures
- **MNT (Macro Name Table)**: Stores Macro Name, Number of Parameters, MDT Starting Index.
- **MDT (Macro Definition Table)**: Stores Macro Body.
- **ALA (Argument List Array)**: Maps Formal parameters to Actual parameters.

## Pass 1 Algorithm
1. Initialize MNT and MDT.
2. Read the source code line by line.
3. If `MACRO` keyword is encountered:
   a. Parse the next line (or same line) for Macro Name and Formal Parameters.
   b. Enter Macro Name into MNT, along with the starting index of MDT.
   c. Write the macro header to MDT.
   d. Read next lines and write them to MDT until `MEND` is encountered.
   e. Write `MEND` to MDT.
4. Detect and report errors like Duplicate Macros or Missing `MEND`.

## Pass 2 Algorithm
1. Read the source code line by line.
2. If `MACRO` block is found, skip it until `MEND` (already processed in Pass 1).
3. If the first word of the line matches a Macro Name in MNT:
   a. Get MDT starting index from MNT.
   b. Parse Actual Parameters from the macro call.
   c. Map Formal Parameters to Actual Parameters in ALA.
   d. Fetch lines from MDT starting at the index.
   e. Substitute Formal Parameters with Actual Parameters using ALA.
   f. Append substituted lines to Expanded Output.
4. If not a macro call, append the line directly to Expanded Output.
5. Report errors like Undefined Macros or Parameter Mismatch.
