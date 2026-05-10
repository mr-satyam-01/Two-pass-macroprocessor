# MiniMacro – GUI Based Two-Pass Macro Processor

## Project Overview
MiniMacro is a simple, modern GUI-based macro processor simulator built using Python and CustomTkinter. It demonstrates the internal working of a Two-Pass Macro Processor, used in System Programming and Compiler Design.

## Features
- **Modern UI**: Dark-mode, IDE-like interface using `CustomTkinter`.
- **Code Editor**: Multi-line code editor with basic syntax highlighting.
- **Two-Pass Processing**:
  - **Pass 1**: Detects macros, builds MNT (Macro Name Table), MDT (Macro Definition Table).
  - **Pass 2**: Expands macro calls, builds ALA (Argument List Array).
- **Error Handling**: Detects syntax errors, duplicate macros, missing MEND, incorrect parameters, and undefined macros.
- **Export Outputs**: Save expanded outputs and logs to `.txt` files.
- **Visual Tables**: Interactive UI tables to view the internal memory structures (MNT, MDT, ALA).

## Installation
1. Install Python 3.x
2. Install `customtkinter`:
   ```bash
   pip install customtkinter
   ```
3. Clone or download this repository.

## How to Run
```bash
python3 -m src.main
```

## Folder Structure
- `src/`: Contains source code (GUI, Logic, Tables, Logger).
- `samples/`: Contains sample `.mm` files to test macro processing.
- `output/`: Generated output files are saved here.
- `docs/`: Algorithm, report, and viva questions.
- `assets/`: UI screenshots.

## Sample Execution
1. Click **Load Sample**.
2. Click **Run Pass 1**. Observe MNT and MDT tables being populated.
3. Click **Run Pass 2**. Observe expanded output and ALA table.

## Future Improvements
- Advanced nested macro support.
- Recursive macro expansion.
- Full custom syntax highlighting via an advanced editor widget.
