# File Organizer

A simple, user-friendly desktop application built with Python and Tkinter for organizing files by category.

## Features
- **File Categorization**: Automatically sort files into appropriate folders (e.g., Images, Videos, Audio, Documents) based on their extensions.
- **Preview & Confirmation**: Review how files will be organized before moving them.
- **Standalone Executable**: Includes a standalone Windows `.exe` to run the app without a Python environment.
- **Landing Page**: Contains a web interface (`index.html` & `style.css`) providing download links and usage instructions.

## Getting Started

### Running the Python Script
You can run the script directly if you have Python installed.

1. Ensure Python 3.x is installed.
2. Run the application:
   ```bash
   python file_organizer.py
   ```

### Building the Executable
If you want to package the application into a standalone executable (`.exe`):

```bash
pip install pyinstaller
pyinstaller --onefile --windowed file_organizer.py
```
This will generate the executable inside the `dist/` directory. If you are using the provided `file_organizer.spec` file, you can build with:
```bash
pyinstaller file_organizer.spec
```

## License
MIT
