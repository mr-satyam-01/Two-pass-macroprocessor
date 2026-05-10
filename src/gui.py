import customtkinter as ctk
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from src.tables import MNT, MDT, ALA
from src.pass1 import run_pass1
from src.pass2 import run_pass2
from src.logger import logger
from src.utils import read_file, write_file
import os
import time

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class CustomText(tk.Text):
    def __init__(self, *args, **kwargs):
        tk.Text.__init__(self, *args, **kwargs)
        self._orig = self._w + "_orig"
        self.tk.call("rename", self._w, self._orig)
        self.tk.createcommand(self._w, self._proxy)

    def _proxy(self, *args):
        # let the actual widget perform the requested action
        cmd = (self._orig,) + args
        try:
            result = self.tk.call(cmd)
        except Exception:
            return None
        # generate an event if something that changed the text occurred
        if args[0] in ("insert", "replace", "delete") or args[0:3] == ("mark", "set", "insert") or args[0:2] == ("xview", "moveto") or args[0:2] == ("xview", "scroll") or args[0:2] == ("yview", "moveto") or args[0:2] == ("yview", "scroll"):
            self.event_generate("<<Change>>", when="tail")
        return result

class TextLineNumbers(tk.Canvas):
    def __init__(self, *args, **kwargs):
        tk.Canvas.__init__(self, *args, **kwargs)
        self.textwidget = None

    def attach(self, text_widget):
        self.textwidget = text_widget

    def redraw(self, *args):
        self.delete("all")
        i = self.textwidget.index("@0,0")
        while True:
            dline= self.textwidget.dlineinfo(i)
            if dline is None: break
            y = dline[1]
            linenum = str(i).split(".")[0]
            self.create_text(35, y, anchor="ne", text=linenum, fill="#6e7681", font=("Consolas", 14))
            i = self.textwidget.index("%s+1line" % i)

class MiniMacroGUI(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("MiniMacro – GUI Based Two-Pass Macro Processor")
        
        # Open Maximized
        try:
            self.state('zoomed')
        except:
            self.attributes('-zoomed', True)
        
        if self.winfo_screenwidth() > 0:
            self.geometry(f"{int(self.winfo_screenwidth()*0.8)}x{int(self.winfo_screenheight()*0.8)}")
        else:
            self.geometry("1200x800")
        
        self.mnt = MNT()
        self.mdt = MDT()
        self.ala = ALA()
        
        self.setup_ui()
        
    def setup_ui(self):
        # --- Top Toolbar ---
        self.toolbar = ctk.CTkFrame(self, height=45, corner_radius=0, fg_color="#181818")
        self.toolbar.pack(side="top", fill="x")
        
        btn_kwargs = {"height": 28, "corner_radius": 4, "font": ("Inter", 12)}
        
        # File Actions
        self.btn_open = ctk.CTkButton(self.toolbar, text="Open File", command=self.open_file, fg_color="#2b2b2b", hover_color="#3b3b3b", width=80, **btn_kwargs)
        self.btn_open.pack(side="left", padx=(15, 5), pady=8)
        
        self.btn_save = ctk.CTkButton(self.toolbar, text="Save File", command=self.save_file, fg_color="#2b2b2b", hover_color="#3b3b3b", width=80, **btn_kwargs)
        self.btn_save.pack(side="left", padx=5, pady=8)
        
        self.btn_clear = ctk.CTkButton(self.toolbar, text="Clear", command=self.clear_editor, fg_color="#2b2b2b", hover_color="#3b3b3b", width=60, **btn_kwargs)
        self.btn_clear.pack(side="left", padx=5, pady=8)
        
        # Separator (just padding)
        ctk.CTkLabel(self.toolbar, text="|", text_color="#3b3b3b", font=("Inter", 14)).pack(side="left", padx=10)
        
        # Processor Actions
        self.btn_pass1 = ctk.CTkButton(self.toolbar, text="Run Pass 1", command=self.run_pass1_action, fg_color="#2b8a3e", hover_color="#237032", **btn_kwargs)
        self.btn_pass1.pack(side="left", padx=5, pady=8)
        
        self.btn_pass2 = ctk.CTkButton(self.toolbar, text="Run Pass 2", command=self.run_pass2_action, fg_color="#0b7285", hover_color="#085a69", **btn_kwargs)
        self.btn_pass2.pack(side="left", padx=5, pady=8)
        
        self.btn_reset = ctk.CTkButton(self.toolbar, text="Reset", command=self.reset_all, fg_color="#c92a2a", hover_color="#a61e1e", width=70, **btn_kwargs)
        self.btn_reset.pack(side="right", padx=(5, 15), pady=8)
        
        # --- Status Bar ---
        self.status_bar = ctk.CTkFrame(self, height=26, corner_radius=0, fg_color="#007acc")
        self.status_bar.pack(side="bottom", fill="x")
        
        self.status_label = ctk.CTkLabel(self.status_bar, text=" Ready", text_color="white", font=("Inter", 12))
        self.status_label.pack(side="left", padx=10)
        
        self.timer_label = ctk.CTkLabel(self.status_bar, text="Time: 0.00s", text_color="white", font=("Inter", 12))
        self.timer_label.pack(side="right", padx=10)
        
        self.error_count_label = ctk.CTkLabel(self.status_bar, text="Errors: 0", text_color="white", font=("Inter", 12))
        self.error_count_label.pack(side="right", padx=20)
        
        self.macro_count_label = ctk.CTkLabel(self.status_bar, text="Macros: 0", text_color="white", font=("Inter", 12))
        self.macro_count_label.pack(side="right", padx=10)

        # --- Main Split Layout ---
        style = ttk.Style()
        style.theme_use("default")
        style.configure("TPanedwindow", background="#1e1e1e")
        style.configure("Sash", background="#2b2b2b", thickness=2)
        
        # Configure Table Styles
        style.configure("Treeview", background="#252526", foreground="#d4d4d4", fieldbackground="#252526", borderwidth=0, font=("Consolas", 11), rowheight=24)
        style.configure("Treeview.Heading", background="#181818", foreground="#aaaaaa", relief="flat", font=("Inter", 11, "bold"))
        style.map("Treeview", background=[("selected", "#007acc")])
        
        self.paned_window = ttk.PanedWindow(self, orient=tk.HORIZONTAL)
        self.paned_window.pack(expand=True, fill="both", padx=0, pady=0)
        
        # Left Side: Editor
        self.left_container = ctk.CTkFrame(self.paned_window, corner_radius=0, fg_color="#1e1e1e")
        self.paned_window.add(self.left_container, weight=1)
        
        # Editor Text Area with Line Numbers
        self.editor_frame = tk.Frame(self.left_container, bg="#1e1e1e")
        self.editor_frame.pack(side="top", expand=True, fill="both", padx=15, pady=15)
        
        self.linenumbers = TextLineNumbers(self.editor_frame, width=45, bg="#1e1e1e", bd=0, highlightthickness=0)
        self.linenumbers.pack(side="left", fill="y")
        
        self.editor = CustomText(self.editor_frame, bg="#1e1e1e", fg="#d4d4d4", insertbackground="white", 
                              font=("Consolas", 14), undo=True, bd=0, highlightthickness=0, wrap="none")
        self.editor.pack(side="left", expand=True, fill="both", padx=(5, 0))
        
        self.linenumbers.attach(self.editor)
        
        # Minimal Dark Scrollbar for Editor
        self.editor_scrollbar = ctk.CTkScrollbar(self.editor_frame, orientation="vertical", command=self.editor.yview, fg_color="#1e1e1e", button_color="#424242", button_hover_color="#4f4f4f", width=10)
        self.editor_scrollbar.pack(side="right", fill="y")
        self.editor.configure(yscrollcommand=self.editor_scrollbar.set)
        
        self.editor.bind("<<Change>>", self._on_change)
        self.editor.bind("<Configure>", self._on_change)
        self.editor.bind("<KeyRelease>", self.highlight_syntax)
        
        # Syntax Highlight Tags
        self.editor.tag_configure("keyword", foreground="#569cd6", font=("Consolas", 14, "bold"))
        self.editor.tag_configure("error", background="#5c1616")
        
        # Right Side: Paned Window (Output Console on Top, Tables on Bottom)
        self.right_container = ctk.CTkFrame(self.paned_window, corner_radius=0, fg_color="#1e1e1e")
        self.paned_window.add(self.right_container, weight=1)
        
        self.right_paned_window = ttk.PanedWindow(self.right_container, orient=tk.VERTICAL)
        self.right_paned_window.pack(expand=True, fill="both", padx=15, pady=15)
        
        # Top Right: Output Console Tabs
        self.top_right_frame = ctk.CTkFrame(self.right_paned_window, corner_radius=0, fg_color="#1e1e1e")
        self.right_paned_window.add(self.top_right_frame, weight=3)
        
        self.tabview = ctk.CTkTabview(self.top_right_frame, fg_color="#1e1e1e", bg_color="#1e1e1e", segmented_button_fg_color="#2b2b2b", segmented_button_selected_color="#007acc", segmented_button_unselected_color="#2b2b2b")
        self.tabview.pack(expand=True, fill="both", padx=0, pady=0)
        
        self.tab_output = self.tabview.add("Expanded Output")
        self.tab_errors = self.tabview.add("Error Console")
        self.tab_logs = self.tabview.add("Logs")
        
        tb_kwargs = {"font": ("Consolas", 14), "fg_color": "#1e1e1e", "wrap": "none", "scrollbar_button_color": "#424242", "scrollbar_button_hover_color": "#4f4f4f"}
        
        self.output_text = ctk.CTkTextbox(self.tab_output, text_color="#d4d4d4", **tb_kwargs)
        self.output_text.pack(expand=True, fill="both", padx=0, pady=0)
        
        self.error_text = ctk.CTkTextbox(self.tab_errors, text_color="#ff6b6b", **tb_kwargs)
        self.error_text.pack(expand=True, fill="both", padx=0, pady=0)
        
        self.log_text = ctk.CTkTextbox(self.tab_logs, text_color="#69db7c", **tb_kwargs)
        self.log_text.pack(expand=True, fill="both", padx=0, pady=0)

        # Bottom Right: Stacked Macro Tables
        self.bottom_right_frame = ctk.CTkFrame(self.right_paned_window, corner_radius=0, fg_color="#1e1e1e")
        self.right_paned_window.add(self.bottom_right_frame, weight=2)
        
        def create_table(parent_frame, title, columns, headings, widths, height):
            container = ctk.CTkFrame(parent_frame, fg_color="#1e1e1e", corner_radius=0)
            container.pack(fill="both", expand=True, padx=0, pady=(10, 0))
            
            ctk.CTkLabel(container, text=title, font=("Inter", 11, "bold"), text_color="#858585").pack(anchor="w", pady=(0, 2))
            
            tree_frame = ctk.CTkFrame(container, fg_color="#252526", corner_radius=0)
            tree_frame.pack(fill="both", expand=True)
            
            # Using standard border frame to emulate thin borders
            border_frame = tk.Frame(tree_frame, bg="#333333", bd=1)
            border_frame.pack(fill="both", expand=True)
            
            tree = ttk.Treeview(border_frame, columns=columns, show="headings", height=height)
            for col, heading, width in zip(columns, headings, widths):
                tree.heading(col, text=heading)
                if width:
                    tree.column(col, width=width)
                else:
                    tree.column(col, stretch=True)
            tree.pack(side="left", fill="both", expand=True)
            
            scrollbar = ctk.CTkScrollbar(border_frame, orientation="vertical", command=tree.yview, fg_color="#252526", button_color="#424242", button_hover_color="#4f4f4f", width=10)
            scrollbar.pack(side="right", fill="y")
            tree.configure(yscrollcommand=scrollbar.set)
            
            tree.tag_configure("even", background="#252526")
            tree.tag_configure("odd", background="#1e1e1e")
            
            return tree

        self.mnt_tree = create_table(self.bottom_right_frame, "MACRO NAME TABLE (MNT)", 
                                     ("Index", "Name", "MDT"), ("Index", "Macro Name", "MDT Index"), (60, 0, 80), 3)
        self.mdt_tree = create_table(self.bottom_right_frame, "MACRO DEFINITION TABLE (MDT)", 
                                     ("Index", "Definition"), ("Index", "Definition"), (60, 0), 4)
        self.ala_tree = create_table(self.bottom_right_frame, "ARGUMENT LIST ARRAY (ALA)", 
                                     ("Formal", "Actual"), ("Formal Parameter", "Actual Parameter"), (0, 0), 3)

    def _on_change(self, event=None):
        self.linenumbers.redraw()

    def highlight_syntax(self, event=None):
        keywords = ["MACRO", "MEND", "PRINT", "SET", "END"]
        self.editor.tag_remove("keyword", "1.0", tk.END)
        
        for kw in keywords:
            start = "1.0"
            while True:
                start = self.editor.search(rf"\b{kw}\b", start, stopindex=tk.END, regexp=True)
                if not start:
                    break
                end = f"{start}+{len(kw)}c"
                self.editor.tag_add("keyword", start, end)
                start = end
        self._on_change()

    def get_editor_text(self):
        return self.editor.get("1.0", tk.END)

    def set_editor_text(self, text):
        self.editor.delete("1.0", tk.END)
        self.editor.insert("1.0", text)
        self.highlight_syntax()

    def update_logs(self):
        self.log_text.delete("1.0", tk.END)
        self.log_text.insert("1.0", logger.get_logs())
        self.log_text.see(tk.END)
        
    def update_tables(self):
        # Clear existing
        for item in self.mnt_tree.get_children():
            self.mnt_tree.delete(item)
        for item in self.mdt_tree.get_children():
            self.mdt_tree.delete(item)
            
        # Populate MNT
        for i, entry in enumerate(self.mnt.table):
            tag = "even" if i % 2 == 0 else "odd"
            self.mnt_tree.insert("", tk.END, values=(entry["index"], entry["name"], entry["mdt_index"]), tags=(tag,))
            
        # Populate MDT
        for i, entry in enumerate(self.mdt.table):
            tag = "even" if i % 2 == 0 else "odd"
            self.mdt_tree.insert("", tk.END, values=(entry["index"], entry["definition"]), tags=(tag,))

    def update_ala_table(self):
        # Clear existing
        for item in self.ala_tree.get_children():
            self.ala_tree.delete(item)
            
        # Populate ALA
        for i, entry in enumerate(self.ala.get_list()):
            tag = "even" if i % 2 == 0 else "odd"
            self.ala_tree.insert("", tk.END, values=(entry["formal"], entry["actual"]), tags=(tag,))

    def run_pass1_action(self):
        start_time = time.time()
        source_code = self.get_editor_text()
        if not source_code.strip():
            messagebox.showwarning("Warning", "Editor is empty.")
            return
            
        logger.clear()
        logger.log("Starting Pass 1...")
        self.status_label.configure(text=" Running Pass 1...")
        self.update_idletasks()
        
        errors = run_pass1(source_code, self.mnt, self.mdt)
        
        self.update_tables()
        self.macro_count_label.configure(text=f"Macros: {len(self.mnt.table)}")
        self.error_count_label.configure(text=f"Errors: {len(errors)}")
        
        self.update_logs()
        
        if errors:
            self.error_text.delete("1.0", tk.END)
            self.error_text.insert("1.0", "\n".join(errors))
            logger.error("Pass 1 finished with errors.")
            self.tabview.set("Error Console")
            self.status_bar.configure(fg_color="#c92a2a")
        else:
            self.error_text.delete("1.0", tk.END)
            self.error_text.insert("1.0", "Pass 1 Completed Successfully. No syntax errors found.")
            logger.success("Pass 1 finished successfully.")
            self.tabview.set("Logs")
            self.status_bar.configure(fg_color="#007acc")
        
        end_time = time.time()
        self.timer_label.configure(text=f"Time: {end_time - start_time:.3f}s")
        self.status_label.configure(text=" Pass 1 Completed")
        self.update_logs()

    def run_pass2_action(self):
        start_time = time.time()
        source_code = self.get_editor_text()
        if not source_code.strip():
            return
            
        logger.log("Starting Pass 2 (Macro Expansion)...")
        self.status_label.configure(text=" Running Pass 2...")
        self.update_idletasks()
        
        expanded, errors = run_pass2(source_code, self.mnt, self.mdt, self.ala)
        
        self.output_text.delete("1.0", tk.END)
        self.output_text.insert("1.0", "\n".join(expanded))
        
        self.update_ala_table()
        self.error_count_label.configure(text=f"Errors: {len(errors)}")
        
        if errors:
            current_errors = self.error_text.get("1.0", tk.END)
            self.error_text.delete("1.0", tk.END)
            self.error_text.insert("1.0", current_errors + "\n--- Pass 2 Errors ---\n" + "\n".join(errors))
            logger.error("Pass 2 finished with errors.")
            self.tabview.set("Error Console")
            self.status_bar.configure(fg_color="#c92a2a")
        else:
            logger.success("Pass 2 finished successfully.")
            self.tabview.set("Expanded Output")
            self.status_bar.configure(fg_color="#0b7285")
            
        end_time = time.time()
        self.timer_label.configure(text=f"Time: {end_time - start_time:.3f}s")
        self.status_label.configure(text=" Pass 2 Completed")
        self.update_logs()

    def reset_all(self):
        self.mnt.clear()
        self.mdt.clear()
        self.ala.clear()
        logger.clear()
        self.update_tables()
        self.update_ala_table()
        self.update_logs()
        self.error_text.delete("1.0", tk.END)
        self.output_text.delete("1.0", tk.END)
        self.macro_count_label.configure(text="Macros: 0")
        self.error_count_label.configure(text="Errors: 0")
        self.timer_label.configure(text="Time: 0.00s")
        self.status_label.configure(text=" Ready")
        self.status_bar.configure(fg_color="#007acc")
        self.editor.tag_remove("error", "1.0", tk.END)

    def clear_editor(self):
        self.editor.delete("1.0", tk.END)
        self.highlight_syntax()
        
    def open_file(self):
        filepath = filedialog.askopenfilename(filetypes=[("MiniMacro Files", "*.mm"), ("Text Files", "*.txt"), ("All Files", "*.*")])
        if filepath:
            content = read_file(filepath)
            self.set_editor_text(content)
            logger.log(f"Opened file: {os.path.basename(filepath)}")
            self.update_logs()
            
    def save_file(self):
        filepath = filedialog.asksaveasfilename(defaultextension=".mm", filetypes=[("MiniMacro Files", "*.mm"), ("Text Files", "*.txt")])
        if filepath:
            content = self.get_editor_text()
            if write_file(filepath, content):
                logger.log(f"Saved file: {os.path.basename(filepath)}")
                self.update_logs()
                messagebox.showinfo("Success", "File saved successfully.")

if __name__ == "__main__":
    app = MiniMacroGUI()
    app.mainloop()
