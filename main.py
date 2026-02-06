import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
import os
import ctypes
from ctypes import wintypes
import subprocess
import pathlib
from PIL import Image, ImageTk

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
# Constants for SHGetFileInfo
SHGFI_DISPLAYNAME = 0x000000200
SHGFI_TYPENAME = 0x000000400


class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Window setup
        self.title("Folder Alias Manager")
        self.geometry("600x450")
        ctk.set_appearance_mode("System")
        ctk.set_default_color_theme("blue") 

        # Set App Icon (Robust Method for Windows)
        try:
            assets_dir = os.path.join(os.path.dirname(__file__), "assets")
            png_path = os.path.join(assets_dir, "FloderAlias.png")
            ico_path = os.path.join(assets_dir, "FloderAlias.ico")

            if os.path.exists(png_path):
                # Convert to ICO if not exists
                if not os.path.exists(ico_path):
                    try:
                        img = Image.open(png_path)
                        img.save(ico_path, format='ICO', sizes=[(256, 256)])
                    except Exception as e:
                        print(f"ICO conversion failed: {e}")

                # Use ICO if available (Best for Windows Taskbar)
                if os.path.exists(ico_path):
                    self.iconbitmap(ico_path)
                else:
                    # Fallback to PNG
                    img = Image.open(png_path)
                    icon_image = ImageTk.PhotoImage(img)
                    self.iconphoto(True, icon_image) 
        except Exception as e:
            print(f"Failed to load icon: {e}")

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Main Container (Background)
        # Adaptive: (Light Mode, Dark Mode)
        self.configure(fg_color=("gray95", "#1a1a1a")) 

        # UI Elements
        self._setup_header()
        self._setup_folder_selection()
        self._setup_alias_input()
        self._setup_actions()
        self._setup_footer()

        self.selected_folder = None

    def _setup_header(self):
        # Frame for header to hold title and theme switcher
        self.frame_header = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_header.grid(row=0, column=0, padx=40, pady=(40, 5), sticky="ew")
        self.frame_header.grid_columnconfigure(0, weight=1)

        self.label_title = ctk.CTkLabel(
            self.frame_header, 
            text="文件夹别名管理器", 
            font=ctk.CTkFont(family="Microsoft YaHei UI", size=28, weight="bold"),
            text_color=("gray10", "#ffffff")
        )
        self.label_title.grid(row=0, column=0, sticky="w")

        # Theme Switcher
        self.option_theme = ctk.CTkOptionMenu(
            self.frame_header,
            values=["System", "Light", "Dark"],
            command=self.change_appearance_mode,
            width=100,
            height=28,
            anchor="center",    
            font=ctk.CTkFont(family="Microsoft YaHei UI", size=12),
            fg_color=("gray80", "#333333"),
            button_color=("gray70", "#404040"),
            button_hover_color=("gray60", "#505050"),
            text_color=("gray10", "#e0e0e0")
        )
        self.option_theme.set("System")
        self.option_theme.grid(row=0, column=1, sticky="e")

        self.label_subtitle = ctk.CTkLabel(
            self, 
            text="快速自定义文件夹显示名称", 
            font=ctk.CTkFont(family="Microsoft YaHei UI", size=13),
            text_color=("gray40", "#a0a0a0")
        )
        self.label_subtitle.grid(row=1, column=0, padx=40, pady=(0, 30), sticky="w")

    def _setup_folder_selection(self):
        self.frame_folder = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_folder.grid(row=2, column=0, padx=40, pady=10, sticky="ew")
        self.frame_folder.grid_columnconfigure(1, weight=1)

        self.btn_select = ctk.CTkButton(
            self.frame_folder, 
            text="选择文件夹", 
            command=self.select_folder,
            width=120,
            height=35,
            fg_color=("white", "#333333"),
            hover_color=("gray90", "#404040"),
            text_color=("gray10", "#e0e0e0"),
            border_width=1,
            border_color=("gray70", "#404040"),
            font=ctk.CTkFont(family="Microsoft YaHei UI", size=13)
        )
        self.btn_select.grid(row=0, column=0, padx=(0, 10), sticky="w")
        
        self.entry_path = ctk.CTkEntry(
            self.frame_folder, 
            placeholder_text="未选择文件夹",
            height=35,
            border_color=("gray70", "#404040"),
            fg_color=("white", "#202020"),
            text_color=("gray10", "#e0e0e0"),
            font=ctk.CTkFont(family="Microsoft YaHei UI", size=13)
        )
        self.entry_path.grid(row=0, column=1, sticky="ew")
        self.entry_path.configure(state="readonly")

    def _setup_alias_input(self):
        self.frame_alias = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_alias.grid(row=3, column=0, padx=40, pady=10, sticky="ew")
        self.frame_alias.grid_columnconfigure(1, weight=1)

        self.label_alias = ctk.CTkLabel(
            self.frame_alias, 
            text="显示名称", 
            font=ctk.CTkFont(family="Microsoft YaHei UI", size=13, weight="bold"),
            text_color=("gray40", "#d0d0d0"),
            width=120,
            anchor="center"
        )
        self.label_alias.grid(row=0, column=0, padx=(0, 10), sticky="w")
        
        self.entry_alias = ctk.CTkEntry(
            self.frame_alias, 
            placeholder_text="输入新的显示名称...",
            height=40,
            border_color=("gray70", "#404040"),
            fg_color=("white", "#202020"),
            text_color=("gray10", "#e0e0e0"),
            font=ctk.CTkFont(family="Microsoft YaHei UI", size=14)
        )
        self.entry_alias.grid(row=0, column=1, sticky="ew")

    def _setup_actions(self):
        self.frame_actions = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_actions.grid(row=5, column=0, padx=40, pady=40, sticky="ew")
        self.frame_actions.grid_columnconfigure(0, weight=1)
        self.frame_actions.grid_columnconfigure(1, weight=1)

        self.btn_restore = ctk.CTkButton(
            self.frame_actions, 
            text="恢复默认", 
            font=ctk.CTkFont(family="Microsoft YaHei UI", size=14, weight="bold"),
            height=45,
            fg_color="transparent",
            border_width=2,
            border_color=("gray70", "#404040"),
            text_color=("gray50", "#a0a0a0"),
            hover_color=("gray90", "#333333"),
            command=self.restore_alias
        )
        self.btn_restore.grid(row=0, column=0, padx=(0, 10), sticky="ew")

        self.btn_apply = ctk.CTkButton(
            self.frame_actions, 
            text="应用更改", 
            font=ctk.CTkFont(family="Microsoft YaHei UI", size=14, weight="bold"),
            height=45,
            fg_color="#4F46E5", # Indigo/Purple primary
            hover_color="#4338ca",
            command=self.apply_alias
        )
        self.btn_apply.grid(row=0, column=1, padx=(10, 0), sticky="ew")

    def _setup_footer(self):
        self.frame_footer = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_footer.grid(row=6, column=0, padx=40, pady=(0, 30), sticky="ew")
        self.frame_footer.grid_columnconfigure(0, weight=1)

        self.btn_restart_explorer = ctk.CTkButton(
            self.frame_footer,
            text="重启资源管理器 (需重启才可看到新文件名)",
            font=ctk.CTkFont(family="Microsoft YaHei UI", size=12),
            height=30,
            fg_color="#C0392B", # Reddish for caution
            hover_color="#A93226",
            command=self.restart_explorer
        )
        self.btn_restart_explorer.grid(row=0, column=0, sticky="ew")
    
    def change_appearance_mode(self, new_appearance_mode: str):
        ctk.set_appearance_mode(new_appearance_mode)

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
            content_lines = []
            if os.path.exists(desktop_ini):
                try:
                    with open(desktop_ini, 'r', encoding='utf-16') as f:
                        content_lines = f.readlines()
                except UnicodeError:
                    try:
                        with open(desktop_ini, 'r', encoding='mbcs') as f:
                            content_lines = f.readlines()
                    except:
                        content_lines = []
            
            # Parse and update
            has_section = False
            updated = False
            new_lines = []
            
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
                    continue 
                
                new_lines.append(line)
            
            if not has_section:
                new_lines.append("\n[.ShellClassInfo]\n")
                new_lines.append(f"LocalizedResourceName={new_alias}\n")
            elif not updated:
                final_lines = []
                for line in new_lines:
                    final_lines.append(line)
                    if line.strip().lower() == "[.shellclassinfo]":
                         final_lines.append(f"LocalizedResourceName={new_alias}\n")
                new_lines = final_lines

            # 3. Write with UTF-16
            with open(desktop_ini, 'w', encoding='utf-16') as f:
                f.writelines(new_lines)

            # 4. Set attributes
            kernel32.SetFileAttributesW(desktop_ini, FILE_ATTRIBUTE_HIDDEN | FILE_ATTRIBUTE_SYSTEM)

            # 5. Make folder ReadOnly
            current_attr = kernel32.GetFileAttributesW(self.selected_folder)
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
                kernel32.SetFileAttributesW(desktop_ini, 0)
                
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
                
                is_empty = all(not l.strip() or l.strip().startswith("[") for l in new_lines)
                
                if is_empty:
                    os.remove(desktop_ini)
                    current_attr = kernel32.GetFileAttributesW(self.selected_folder)
                    kernel32.SetFileAttributesW(self.selected_folder, current_attr & ~FILE_ATTRIBUTE_READONLY)
                else:
                    with open(desktop_ini, 'w', encoding='utf-16') as f:
                        f.writelines(new_lines)
                    kernel32.SetFileAttributesW(desktop_ini, FILE_ATTRIBUTE_HIDDEN | FILE_ATTRIBUTE_SYSTEM)

            self.refresh_explorer()
            self.entry_alias.delete(0, "end")
            messagebox.showinfo("成功", "已恢复文件夹原始名称")

        except Exception as e:
            messagebox.showerror("错误", f"发生错误: {str(e)}")

    def refresh_explorer(self):
        if self.selected_folder:
            shell32.SHChangeNotify(SHCNE_UPDATEITEM, SHCNF_PATHW, self.selected_folder, None)
            shell32.SHChangeNotify(SHCNE_UPDATEDIR, SHCNF_PATHW, self.selected_folder, None)

    def restart_explorer(self):
        if messagebox.askyesno("确认", "这将重启 Windows 资源管理器。您的任务栏和所有打开的文件夹将短暂消失。是否继续？"):
            try:
                subprocess.run(["taskkill", "/f", "/im", "explorer.exe"], shell=True)
                subprocess.Popen(["explorer.exe"])
            except Exception as e:
                messagebox.showerror("错误", f"重启失败: {str(e)}")

if __name__ == "__main__":
    app = App()
    app.mainloop()
