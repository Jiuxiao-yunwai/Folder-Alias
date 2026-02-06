import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
import os
import ctypes
from ctypes import wintypes
import pathlib

# Constants
FILE_ATTRIBUTE_READONLY = 0x01
FILE_ATTRIBUTE_HIDDEN = 0x02
FILE_ATTRIBUTE_SYSTEM = 0x04

SHCNE_UPDATEITEM = 0x02000
SHCNE_UPDATEDIR = 0x01000
SHCNF_PATHW = 0x0005
SHCNF_FLUSH = 0x1000

kernel32 = ctypes.windll.kernel32
shell32 = ctypes.windll.shell32

# Structs for SHGetFileInfo
class SHFILEINFOW(ctypes.Structure):
    _fields_ = [
        ("hIcon", wintypes.HICON),
        ("iIcon", ctypes.c_int),
        ("dwAttributes", ctypes.c_ulong),
        ("szDisplayName", ctypes.c_wchar * 260),
        ("szTypeName", ctypes.c_wchar * 80)
    ]

# Constants for SHGetFileInfo
SHGFI_DISPLAYNAME = 0x000000200
SHGFI_TYPENAME = 0x000000400


class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Window setup
        self.title("Folder Alias Tool")
        self.geometry("500x350")
        ctk.set_appearance_mode("System")
        ctk.set_default_color_theme("blue")

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Main Frame setup
        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        self.main_frame.grid_columnconfigure(1, weight=1)

        # Title Label
        self.label_title = ctk.CTkLabel(self.main_frame, text="Folder Alias Manager", font=ctk.CTkFont(size=20, weight="bold"))
        self.label_title.grid(row=0, column=0, columnspan=2, padx=10, pady=(20, 20))

        # Folder Selection
        self.btn_select = ctk.CTkButton(self.main_frame, text="选择文件夹", command=self.select_folder)
        self.btn_select.grid(row=1, column=0, padx=20, pady=10, sticky="w")
        
        self.entry_path = ctk.CTkEntry(self.main_frame, placeholder_text="未选择文件夹")
        self.entry_path.grid(row=1, column=1, padx=20, pady=10, sticky="ew")
        self.entry_path.configure(state="readonly")

        # Alias Name Input
        self.label_alias = ctk.CTkLabel(self.main_frame, text="显示名称:")
        self.label_alias.grid(row=2, column=0, padx=20, pady=10, sticky="w")
        
        self.entry_alias = ctk.CTkEntry(self.main_frame, placeholder_text="输入新的显示名称")
        self.entry_alias.grid(row=2, column=1, padx=20, pady=10, sticky="ew")

        # Buttons
        self.btn_apply = ctk.CTkButton(self.main_frame, text="应用更改", fg_color="green", hover_color="darkgreen", command=self.apply_alias)
        self.btn_apply.grid(row=3, column=0, columnspan=2, padx=20, pady=(30, 10), sticky="ew")
        
        self.btn_restore = ctk.CTkButton(self.main_frame, text="恢复默认", fg_color="transparent", border_width=2, text_color=("gray10", "#DCE4EE"), command=self.restore_alias)
        self.btn_restore.grid(row=4, column=0, columnspan=2, padx=20, pady=10, sticky="ew")

        self.selected_folder = None

    def select_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.selected_folder = os.path.abspath(folder)
            self.entry_path.configure(state="normal")
            self.entry_path.delete(0, "end")
            self.entry_path.insert(0, self.selected_folder)
            self.entry_path.configure(state="readonly")
            
            # Try to read existing alias
            self.read_current_alias()




    def get_display_name(self, path):
        """Get the display name of the folder using Windows API"""
        shfileinfo = SHFILEINFOW()
        shell32.SHGetFileInfoW(
            path,
            0,
            ctypes.byref(shfileinfo),
            ctypes.sizeof(shfileinfo),
            SHGFI_DISPLAYNAME
        )
        return shfileinfo.szDisplayName

    def read_current_alias(self):
        """Read the current display name using Windows API"""
        if not self.selected_folder:
            return
        
        display_name = self.get_display_name(self.selected_folder)
        self.entry_alias.delete(0, "end")
        self.entry_alias.insert(0, display_name)

    def apply_alias(self):
        if not self.selected_folder:
            messagebox.showwarning("警告", "请先选择一个文件夹")
            return
        
        new_alias = self.entry_alias.get().strip()
        if not new_alias:
            messagebox.showwarning("警告", "请输入显示名称")
            return

        try:
            desktop_ini = os.path.join(self.selected_folder, "desktop.ini")
            
            # 1. Unhide/Unsystem desktop.ini if it exists to allow editing
            if os.path.exists(desktop_ini):
                kernel32.SetFileAttributesW(desktop_ini, 0) # Reset to normal

            # 2. Prepare content
            # We must preserve other keys if they exist, but ConfigParser is tricky with duplicate keys (custom icons etc).
            # For this lightweight tool, we'll try to read existing lines or just overwrite if simple.
            # To be safe against deleting icons: Read all, update line, write back.
            
            content_lines = []
            if os.path.exists(desktop_ini):
                try:
                    with open(desktop_ini, 'r', encoding='utf-16') as f:
                        content_lines = f.readlines()
                except UnicodeError:
                    # Fallback if it wasn't utf-16 (e.g. ansi)
                    try:
                        with open(desktop_ini, 'r', encoding='mbcs') as f: # mbcs for local ansi
                            content_lines = f.readlines()
                    except:
                        content_lines = [] # Corrupt or unreadable, start fresh
            
            # Parse and update
            has_section = False
            updated = False
            new_lines = []
            
            # Simple line-based parser to avoid ConfigParser strictness
            for line in content_lines:
                clean_line = line.strip()
                if clean_line.lower() == "[.shellclassinfo]":
                    has_section = True
                    new_lines.append(line)
                    continue
                
                if clean_line.lower().startswith("localizedresourcename="):
                    if has_section and not updated:
                        new_lines.append(f"LocalizedResourceName={new_alias}\n")
                        updated = True
                    continue # Skip old entry
                
                new_lines.append(line)
            
            if not has_section:
                new_lines.append("\n[.ShellClassInfo]\n")
                new_lines.append(f"LocalizedResourceName={new_alias}\n")
            elif not updated:
                # Had section but no key, insert after section header
                final_lines = []
                for line in new_lines:
                    final_lines.append(line)
                    if line.strip().lower() == "[.shellclassinfo]":
                         final_lines.append(f"LocalizedResourceName={new_alias}\n")
                new_lines = final_lines

            # 3. Write with UTF-16
            with open(desktop_ini, 'w', encoding='utf-16') as f:
                f.writelines(new_lines)

            # 4. Set desktop.ini attributes (Hidden + System)
            kernel32.SetFileAttributesW(desktop_ini, FILE_ATTRIBUTE_HIDDEN | FILE_ATTRIBUTE_SYSTEM)

            # 5. Make folder ReadOnly (Critical trigger)
            current_attr = kernel32.GetFileAttributesW(self.selected_folder)
            # Ensure ReadOnly is set
            kernel32.SetFileAttributesW(self.selected_folder, current_attr | FILE_ATTRIBUTE_READONLY)

            # 6. Refresh Explorer
            self.refresh_explorer()
            
            messagebox.showinfo("成功", f"文件夹名称已修改为: {new_alias}")
            
        except Exception as e:
            messagebox.showerror("错误", f"发生错误: {str(e)}")

    def restore_alias(self):
        if not self.selected_folder:
            return

        try:
            desktop_ini = os.path.join(self.selected_folder, "desktop.ini")
            
            if os.path.exists(desktop_ini):
                # Unhide
                kernel32.SetFileAttributesW(desktop_ini, 0)
                
                # Read and remove key
                try:
                    with open(desktop_ini, 'r', encoding='utf-16') as f:
                        lines = f.readlines()
                except:
                    with open(desktop_ini, 'r', encoding='mbcs') as f:
                        lines = f.readlines()
                
                new_lines = []
                for line in lines:
                    if line.strip().lower().startswith("localizedresourcename="):
                        continue
                    new_lines.append(line)
                
                # Check if desktop.ini is empty or just has section header
                is_empty = all(not l.strip() or l.strip().startswith("[") for l in new_lines)
                
                if is_empty:
                    # If empty or useless, delete it
                    os.remove(desktop_ini)
                    # Also consider removing ReadOnly from folder if we want to be clean, 
                    # but keeping it is harmless and safer if we left other keys.
                    # Let's checking if we should unmark folder:
                    # If we deleted desktop.ini, we can unmark folder.
                    current_attr = kernel32.GetFileAttributesW(self.selected_folder)
                    kernel32.SetFileAttributesW(self.selected_folder, current_attr & ~FILE_ATTRIBUTE_READONLY)
                else:
                    # Write back
                    with open(desktop_ini, 'w', encoding='utf-16') as f:
                        f.writelines(new_lines)
                    kernel32.SetFileAttributesW(desktop_ini, FILE_ATTRIBUTE_HIDDEN | FILE_ATTRIBUTE_SYSTEM)

            self.refresh_explorer()
            self.entry_alias.delete(0, "end")
            messagebox.showinfo("成功", "已恢复文件夹原始名称")

        except Exception as e:
            messagebox.showerror("错误", f"发生错误: {str(e)}")

    def refresh_explorer(self):
        # Refresh the specific folder and its parent
        if self.selected_folder:
            shell32.SHChangeNotify(SHCNE_UPDATEITEM, SHCNF_PATHW, self.selected_folder, None)
            shell32.SHChangeNotify(SHCNE_UPDATEDIR, SHCNF_PATHW, self.selected_folder, None)

if __name__ == "__main__":
    app = App()
    app.mainloop()
