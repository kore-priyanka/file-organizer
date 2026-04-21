import os
import shutil
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

# Global variables to hold the planned moves
pending_moves = []
current_source_folder = ""

# Define the dictionary for file types globally
FILE_TYPES = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg"],
    "Documents": [".pdf", ".docx", ".doc", ".txt", ".xlsx", ".pptx", ".csv"],
    "Audio": [".mp3", ".wav", ".aac"],
    "Video": [".mp4", ".mkv", ".avi", ".mov"],
    "Archives": [".zip", ".rar", ".tar", ".gz", ".7z"],
    "Code": [".py", ".java", ".cpp", ".html", ".css", ".js", ".json"],
    "Executables": [".exe", ".msi", ".bat", ".sh"]
}

def center_window(root, width=700, height=650):
    """Utility to center the main Tkinter window on the monitor"""
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    x = (screen_width / 2) - (width / 2)
    y = (screen_height / 2) - (height / 2)
    root.geometry(f'{int(width)}x{int(height)}+{int(x)}+{int(y - 30)}')

def browse_folder():
    """Allows user to select the source folder."""
    folder_selected = filedialog.askdirectory()
    if folder_selected:
        folder_path.set(folder_selected)
        pending_moves.clear()
        
        # Reset GUI state when a new folder is selected
        confirm_btn.config(state="disabled", bg="#c6c6c6", cursor="arrow")
        preview_btn.config(state="normal", bg="#ffc107", cursor="hand2")
        status_var.set("Ready to preview plan.")
        progress_bar["value"] = 0
        
        # Manipulate Text area
        log_text.config(state="normal")
        log_text.delete(1.0, tk.END)
        log_text.insert(tk.END, f"📂 Selected Folder:\n  {folder_selected}\n\n")
        log_text.insert(tk.END, "👉 Next: Click 'Preview Changes' to see what will be moved.\n")
        log_text.config(state="disabled")
        
        # Visually highlight Step 2
        step2_label.config(foreground="#0052cc", font=("Segoe UI", 11, "bold"))
        step3_label.config(foreground="gray", font=("Segoe UI", 11, "normal"))

def preview_organization():
    """Scans the directory and builds a preview of the file movements."""
    global pending_moves, current_source_folder
    source_folder = folder_path.get()
    
    if not source_folder:
        messagebox.showwarning("Warning", "Please select a folder first!")
        return

    if not os.path.exists(source_folder):
        messagebox.showerror("Error", "The selected folder does not exist.")
        return
        
    log_text.config(state="normal")
    log_text.delete(1.0, tk.END)
    pending_moves.clear()
    current_source_folder = source_folder
    status_var.set("Scanning folder...")
    window.update()

    try:
         # Safely try to read the directory
        files = os.listdir(source_folder)
    except Exception as e:
        messagebox.showerror("Error", f"Error reading folder:\n{str(e)}")
        status_var.set("Error during scan.")
        return

    for filename in files:
        file_path = os.path.join(source_folder, filename)
        try:
            if os.path.isdir(file_path):
                continue
                
            _, file_extension = os.path.splitext(filename)
            file_extension = file_extension.lower()

            category = "Others" 
            for folder_name, extensions in FILE_TYPES.items():
                if file_extension in extensions:
                    category = folder_name
                    break
                    
            pending_moves.append((filename, category))
        except Exception:
             pass

    if not pending_moves:
        messagebox.showinfo("Information", "No loose files found to organize in this folder.")
        status_var.set("No files found.")
        log_text.config(state="disabled")
        return
        
    # Formatting output for preview
    log_text.insert(tk.END, "=== 🔍 PREVIEW OF CHANGES ===\n\n")
    for filename, category in pending_moves:
        log_text.insert(tk.END, f"📄 {filename}\n    ↳ Moves to: [{category}]\n")
        
    log_text.see(tk.END)
    log_text.config(state="disabled")
    
    # State Updates
    status_var.set(f"Found {len(pending_moves)} files to organize.")
    confirm_btn.config(state="normal", bg="#28a745", cursor="hand2")
    
    # Visually highlight Step 3
    step2_label.config(foreground="gray", font=("Segoe UI", 11, "normal"))
    step3_label.config(foreground="#0052cc", font=("Segoe UI", 11, "bold"))

def confirm_organization():
    """Iterates through the pending moves and actually performs the file operations."""
    if not pending_moves:
        return
        
    response = messagebox.askyesno(
        "Confirm Move", 
        f"Ready to move {len(pending_moves)} files?\n\nAre you sure you want to proceed?"
    )
    if not response:
        return

    log_text.config(state="normal")
    log_text.insert(tk.END, "\n=== 🚀 EXECUTING CHANGES ===\n\n")
    window.update()
    
    moved_count = 0
    error_count = 0
    
    # Set up progress bar
    progress_bar["maximum"] = len(pending_moves)
    progress_bar["value"] = 0
    
    for idx, (filename, category) in enumerate(pending_moves):
        file_path = os.path.join(current_source_folder, filename)
        category_folder_path = os.path.join(current_source_folder, category)
        destination_path = os.path.join(category_folder_path, filename)
        
        status_var.set(f"Moving file {idx+1} of {len(pending_moves)}...")
        
        try:
            if not os.path.exists(category_folder_path):
                os.makedirs(category_folder_path)

            shutil.move(file_path, destination_path)
            moved_count += 1
            log_text.insert(tk.END, f"✅ Moved: {filename}\n")
            
        except Exception as e:
            error_count += 1
            log_text.insert(tk.END, f"❌ Failed moving {filename}: {str(e)}\n")
            
        log_text.see(tk.END)
        progress_bar["value"] = idx + 1
        window.update() # Refresh UI
        
    pending_moves.clear()
    confirm_btn.config(state="disabled", bg="#c6c6c6", cursor="arrow")
    step3_label.config(foreground="gray", font=("Segoe UI", 11, "normal"))
    
    msg = f"Organization Complete!\n\nSuccessfully moved: {moved_count}"
    if error_count > 0:
        msg += f"\nFailed to move: {error_count}\n\nPlease check the log for details."
        messagebox.showwarning("Finished with Errors", msg)
        status_var.set(f"Complete: {moved_count} moved, {error_count} failed.")
    else:
        messagebox.showinfo("Success", msg)
        status_var.set("All files successfully organized!")
        
    log_text.config(state="disabled")

# ==========================================
# Enhanced User Friendly GUI Layout
# ==========================================

window = tk.Tk()
window.title("File Organizer - Pro Edition")
center_window(window, 700, 650)
window.configure(bg="#f8f9fa")

# Applying a cleaner ttk style where appropriate
style = ttk.Style()
style.theme_use('clam')

folder_path = tk.StringVar()
status_var = tk.StringVar(value="Waiting for folder selection...")

# --- 1. Header Banner ---
header_frame = tk.Frame(window, bg="#0052cc", height=90)
header_frame.pack(fill="x")
header_frame.pack_propagate(False)

title_lbl = tk.Label(header_frame, text="Smart File Organizer", font=("Segoe UI", 22, "bold"), bg="#0052cc", fg="white")
title_lbl.pack(pady=(15, 0))

sub_lbl = tk.Label(header_frame, text="Tidy up your cluttered folders safely and automatically", font=("Segoe UI", 11, "italic"), bg="#0052cc", fg="#e6f0ff")
sub_lbl.pack()

# --- 2. Main Content Wrapper ---
main_frame = tk.Frame(window, bg="#f8f9fa")
main_frame.pack(fill="both", expand=True, padx=35, pady=20)

# --- 3. Step 1: Browse Location ---
step1_frame = tk.LabelFrame(main_frame, text=" Step 1: Target Folder ", font=("Segoe UI", 11, "bold"), bg="#ffffff", fg="#333333", padx=15, pady=15, relief="flat", highlightbackground="#dee2e6", highlightcolor="#dee2e6", highlightthickness=1)
step1_frame.pack(fill="x", pady=(0, 20))

path_entry = ttk.Entry(step1_frame, textvariable=folder_path, font=("Segoe UI", 10), state="readonly")
path_entry.pack(side="left", fill="x", expand=True, padx=(0, 15), ipady=5)

browse_btn = tk.Button(step1_frame, text="📁 Browse Folder...", command=browse_folder, font=("Segoe UI", 10, "bold"), bg="#e9ecef", fg="#333333", relief="flat", cursor="hand2", padx=15, pady=5)
browse_btn.pack(side="right")

# --- 4. Steps 2 & 3: Actions ---
actions_frame = tk.Frame(main_frame, bg="#f8f9fa")
actions_frame.pack(fill="x", pady=5)

# Visual Progress indicators
steps_frame = tk.Frame(actions_frame, bg="#f8f9fa")
steps_frame.pack(fill="x", pady=(0, 10))
step2_label = tk.Label(steps_frame, text="Step 2: Review Plan ➔", font=("Segoe UI", 11, "normal"), bg="#f8f9fa", fg="gray")
step2_label.pack(side="left", padx=(0, 5))

step3_label = tk.Label(steps_frame, text="Step 3: Execute Move", font=("Segoe UI", 11, "normal"), bg="#f8f9fa", fg="gray")
step3_label.pack(side="right", padx=(5, 0))

# Buttons container
btns_frame = tk.Frame(actions_frame, bg="#f8f9fa")
btns_frame.pack(fill="x")

preview_btn = tk.Button(btns_frame, text="🔍 Preview Changes", command=preview_organization, font=("Segoe UI", 12, "bold"), bg="#ffc107", fg="#333", relief="flat", cursor="hand2", width=25, pady=10)
preview_btn.pack(side="left", expand=True, fill="x", padx=(0, 10))

confirm_btn = tk.Button(btns_frame, text="🚀 Confirm & Move Files", command=confirm_organization, font=("Segoe UI", 12, "bold"), bg="#c6c6c6", fg="white", relief="flat", state="disabled", cursor="arrow", width=25, pady=10)
confirm_btn.pack(side="right", expand=True, fill="x", padx=(10, 0))

# --- 5. Status & Progress Bar ---
status_frame = tk.Frame(main_frame, bg="#f8f9fa")
status_frame.pack(fill="x", pady=(20, 10))

status_lbl = ttk.Label(status_frame, textvariable=status_var, font=("Segoe UI", 10, "italic"), background="#f8f9fa", foreground="#495057")
status_lbl.pack(side="left")

progress_bar = ttk.Progressbar(status_frame, orient="horizontal", mode="determinate", length=220)
progress_bar.pack(side="right")

# --- 6. Log Section ---
log_frame = tk.LabelFrame(main_frame, text=" Activity Log ", font=("Segoe UI", 11, "bold"), bg="#ffffff", fg="#333333", padx=10, pady=10, relief="flat", highlightbackground="#dee2e6", highlightthickness=1)
log_frame.pack(fill="both", expand=True)

scrollbar = ttk.Scrollbar(log_frame)
scrollbar.pack(side="right", fill="y")

log_text = tk.Text(
    log_frame, 
    height=10, 
    font=("Consolas", 10), 
    yscrollcommand=scrollbar.set,
    bg="#fefefe",
    fg="#212529",
    relief="flat",
)
log_text.pack(side="left", fill="both", expand=True)
scrollbar.config(command=log_text.yview)

# Initial welcome message in the log
log_text.insert(tk.END, "Welcome to Smart File Organizer!\n\n")
log_text.insert(tk.END, "To get started, please click 'Browse Folder...' above to choose the location you want to tidy up. ")
log_text.config(state="disabled") # Make text read-only to prevent user typing

window.mainloop()
