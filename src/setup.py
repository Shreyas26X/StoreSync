from cx_Freeze import setup, Executable

build_exe_options = {
    "packages": ["tkinter", "pymongo", "cv2", "pyzbar"],
    "include_files": []
}

setup(
    name="Inventory Management System",
    version="1.0",
    description="A Python-based Inventory Management System with Barcode Scanning",
    options={"build_exe": build_exe_options},
    executables=[Executable("gui.py", base="Win32GUI")]
)