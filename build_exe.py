import PyInstaller.__main__
import os
import shutil

# Clean previous builds
if os.path.exists("dist"):
    shutil.rmtree("dist")
if os.path.exists("build"):
    shutil.rmtree("build")

# Define assets
assets_path = os.path.join("assets", "FloderAlias.ico")
if not os.path.exists(assets_path):
    print("WARNING: Icon file not found, trying to generate from PNG...")
    try:
        from PIL import Image
        img = Image.open(os.path.join("assets", "FloderAlias.png"))
        img.save(assets_path, format='ICO', sizes=[(256, 256)])
        print("Icon generated successfully.")
    except Exception as e:
        print(f"Error generating icon: {e}")

# Run PyInstaller
PyInstaller.__main__.run([
    'main.py',
    '--name=FolderAliasManager',
    '--noconsole',
    '--onefile',
    '--windowed',
    f'--icon={assets_path}',
    '--add-data=assets;assets',
    '--collect-all=customtkinter',
    '--clean',
    '--log-level=INFO',
])

print("Build complete. Check 'dist' folder.")
