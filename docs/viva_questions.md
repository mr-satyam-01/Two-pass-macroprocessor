# Viva Questions & Answers

1. **What is a Macro?**
   A macro is a single-line abbreviation for a sequence of instructions. It is expanded inline before compilation or assembly.

2. **What is a Macro Processor?**
   A software program that replaces macro invocations with their corresponding sequence of instructions (macro expansion).

3. **Why do we need Two Passes?**
   - Pass 1 defines all macros and stores them in memory (MNT/MDT).
   - Pass 2 expands the macro calls. Two passes allow macro calls to appear before their definitions (depending on language design) and separate the logic cleanly.

4. **What is MNT?**
   Macro Name Table. It stores the name of the macro, the number of parameters, and a pointer to the start of its definition in the MDT.

5. **What is MDT?**
   Macro Definition Table. It stores the actual body/instructions of the macros sequentially.

6. **What is ALA?**
   Argument List Array. It is used during macro expansion to substitute formal parameters (from the definition) with actual parameters (from the call).

7. **How does your project handle errors?**
   The project scans for syntax violations (like nested macros, duplicate names, missing MEND) in Pass 1, and missing macro definitions or parameter mismatches in Pass 2, displaying them in a dedicated Error Console.
