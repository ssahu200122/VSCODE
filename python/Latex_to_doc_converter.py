import customtkinter as ctk
from tkinter import filedialog, messagebox
import pypandoc
from docx import Document
import os
import threading
import re
import sys
import os
# ... your other imports ...

# Add this block immediately after imports:
if getattr(sys, 'frozen', False):
    # If the app is running as a standalone .exe, find the bundled pandoc.exe
    bundled_pandoc = os.path.join(sys._MEIPASS, 'pandoc.exe')
    # Tell pypandoc to use this specific file
    os.environ.setdefault('PYPANDOC_PANDOC', bundled_pandoc)

# --- Configuration ---
ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

class LatexToWordApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Window setup
        self.title("LaTeX to Word Converter (Sourabh Sahu)")
        self.geometry("650x500")
        self.grid_columnconfigure(0, weight=1)

        # Title Label
        self.title_label = ctk.CTkLabel(self, text="LaTeX to Word Renderer By Sourabh sahu", font=("Arial", 24, "bold"))
        self.title_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        # --- Input Section ---
        self.input_frame = ctk.CTkFrame(self)
        self.input_frame.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        self.input_frame.grid_columnconfigure(1, weight=1)

        self.lbl_input = ctk.CTkLabel(self.input_frame, text="Input File:")
        self.lbl_input.grid(row=0, column=0, padx=10, pady=10)

        self.entry_input = ctk.CTkEntry(self.input_frame, placeholder_text="Select your .docx file")
        self.entry_input.grid(row=0, column=1, padx=10, pady=10, sticky="ew")

        self.btn_browse_input = ctk.CTkButton(self.input_frame, text="Browse", width=80, command=self.select_input_file)
        self.btn_browse_input.grid(row=0, column=2, padx=10, pady=10)

        # --- Output Section ---
        self.output_frame = ctk.CTkFrame(self)
        self.output_frame.grid(row=2, column=0, padx=20, pady=10, sticky="ew")
        self.output_frame.grid_columnconfigure(1, weight=1)

        self.lbl_output = ctk.CTkLabel(self.output_frame, text="Save To:")
        self.lbl_output.grid(row=0, column=0, padx=10, pady=10)

        self.entry_output = ctk.CTkEntry(self.output_frame, placeholder_text="Select save location")
        self.entry_output.grid(row=0, column=1, padx=10, pady=10, sticky="ew")

        self.btn_browse_output = ctk.CTkButton(self.output_frame, text="Save As", width=80, command=self.select_output_file)
        self.btn_browse_output.grid(row=0, column=2, padx=10, pady=10)

        # --- Action Section ---
        self.btn_convert = ctk.CTkButton(self, text="Render Equations", font=("Arial", 16), height=40, command=self.start_conversion_thread)
        self.btn_convert.grid(row=3, column=0, padx=20, pady=20)

        # Status Label
        self.status_label = ctk.CTkLabel(self, text="Ready", text_color="gray", font=("Arial", 14))
        self.status_label.grid(row=4, column=0, padx=20, pady=10)

        self.made_label = ctk.CTkLabel(self, text="Made with 💖 By Sourabh Sahu", text_color="gray", font=("Arial", 14))
        self.made_label.grid(row=5, column=0, padx=20, pady=10)

    def select_input_file(self):
        filename = filedialog.askopenfilename(filetypes=[("Word Documents", "*.docx")])
        if filename:
            self.entry_input.delete(0, "end")
            self.entry_input.insert(0, filename)
            if not self.entry_output.get():
                folder = os.path.dirname(filename)
                base = os.path.basename(filename)
                name, ext = os.path.splitext(base)
                suggested_output = os.path.join(folder, f"{name}_rendered{ext}")
                self.entry_output.delete(0, "end")
                self.entry_output.insert(0, suggested_output)

    def select_output_file(self):
        filename = filedialog.asksaveasfilename(defaultextension=".docx", filetypes=[("Word Documents", "*.docx")])
        if filename:
            self.entry_output.delete(0, "end")
            self.entry_output.insert(0, filename)

    def start_conversion_thread(self):
        input_path = self.entry_input.get()
        output_path = self.entry_output.get()

        if not input_path or not output_path:
            self.status_label.configure(text="Error: Please select files.", text_color="red")
            return
        
        if not os.path.exists(input_path):
             self.status_label.configure(text="Error: Input file missing.", text_color="red")
             return

        self.btn_convert.configure(state="disabled", text="Processing...")
        self.status_label.configure(text="Sanitizing and Rendering...", text_color="orange")
        
        threading.Thread(target=self.convert_logic, args=(input_path, output_path)).start()

    def sanitize_text(self, text):
        """
        Cleans Word's auto-formatting and strictly enforces math delimiters.
        """
        # 1. Fix Smart Quotes and Dashes
        text = text.replace('‘', "'").replace('’', "'")
        text = text.replace('“', '"').replace('”', '"')
        text = text.replace('–', '-').replace('—', '-') 
        text = text.replace('\xa0', ' ') 

        # 2. Fix Matrix Rows (Turn " \ " into " \\ " for LaTeX)
        # This is specific to your input text format
        text = text.replace(r' \ ', r' \\ ')

        # 3. Fix Standard LaTeX Display Math \[ ... \] -> $$ ... $$
        text = text.replace(r'\[', ' $$ ').replace(r'\]', ' $$ ')

        # 4. Fix Square Bracket Blocks [ ... ] (The Flattening Fix)
        # We find content between [ and ] and wrap it in $$.
        # CRITICAL: We replace '\n' with ' ' inside the block.
        # This prevents the equation from breaking if it spans multiple lines in Word.
        pattern = r'\[([\s\S]*?)\]'
        text = re.sub(pattern, lambda m: " $$ " + m.group(1).replace('\n', ' ') + " $$ ", text)

        return text

    def convert_logic(self, input_file, output_file):
        try:
            doc = Document(input_file)
            full_text = []
            for para in doc.paragraphs:
                full_text.append(para.text)
            
            raw_markdown = "\n\n".join(full_text)

            # --- SANITIZE STEP ---
            cleaned_markdown = self.sanitize_text(raw_markdown)

            # Convert
            pypandoc.convert_text(
                cleaned_markdown,
                'docx',
                format='markdown',
                outputfile=output_file,
                extra_args=['--standalone']
            )

            self.after(0, lambda: self.status_label.configure(text=f"Success! Saved to: {os.path.basename(output_file)}", text_color="green"))
            self.after(0, lambda: messagebox.showinfo("Success", "File converted successfully!"))

        except Exception as e:
            err_msg = str(e)
            if "Permission denied" in err_msg:
                err_msg = "Error: Close the Word file!"
            self.after(0, lambda: self.status_label.configure(text=err_msg, text_color="red"))
            print(e)
        finally:
            self.after(0, lambda: self.btn_convert.configure(state="normal", text="Render Equations"))

if __name__ == "__main__":
    app = LatexToWordApp()
    app.mainloop()