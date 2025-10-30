# APT Package Manager GUI

![Screenshot](<img width="1060" height="795" alt="image" src="https://github.com/user-attachments/assets/07d9baaf-c5fb-4ebc-acc5-46a8d6d11a01" />
) <!-- Ersetze placeholder.png durch einen echten Screenshot deiner App! -->

A user-friendly graphical interface for the APT package manager, built with Python and CustomTkinter. This tool allows you to easily search, install, remove, and update packages on Debian-based Linux systems like Ubuntu.

---

## Features

-   **List Packages:** View a comprehensive list of all available APT packages.
-   **Live Search:** Instantly filter packages as you type in the search bar.
-   **Filter by Status:** Quickly display only the packages that are currently installed on your system.
-   **Package Details:** Select a package to view its description.
-   **Easy Management:**
    -   Install or reinstall packages with a single click.
    -   Remove installed packages.
    -   Update package sources (equivalent to `apt update`).
    -   Upgrade all installed packages (equivalent to `apt upgrade`).
-   **User-Friendly:** A clean interface that prevents freezing during long operations and provides status updates.

---

## Requirements

Before you begin, ensure you have the necessary system dependencies installed.

```bash
sudo apt update
sudo apt install python3-tk python3-apt
```

-   `python3-tk`: Required for the graphical user interface.
-   `python3-apt`: The Python library to interact with the APT package manager.

This project uses the `CustomTkinter` and `darkdetect` libraries, which are included in this repository. No `pip install` is needed.

---

## Installation & Setup

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/tiwut/APT-Package-Manager.git
    ```

2.  **Navigate to the project directory:**
    ```bash
    cd APT-Package-Manager
    ```

3.  **Ensure all files are present:**
    Your directory should look like this:
    ```
    .
    ├── apt_gui.py          # The main application script
    ├── customtkinter/      # The UI library folder
    └── darkdetect/         # A dependency for customtkinter
    ```
    If you downloaded a ZIP file, make sure you have extracted all these folders and files correctly.

---

## Usage

Because the application installs and removes software, it requires administrator privileges to run.

Start the application from your terminal using `sudo`:

```bash
sudo python3 apt_gui.py
```

The graphical user interface will then appear.

---

## License

This project is licensed under the **GNU General Public License v3.0**. See the `LICENSE` file for more details.
