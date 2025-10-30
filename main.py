#!/usr/bin/env python3

import customtkinter as ctk
import apt
import threading
from tkinter import ttk, messagebox

class AptPackageManagerUI(ctk.CTk):
    def __init__(self):
        super().__init__()

        # --- Window Configuration ---
        self.title("APT Package Manager")
        self.geometry("1000x700")
        ctk.set_appearance_mode("System")
        ctk.set_default_color_theme("blue")

        # --- Main Layout ---
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # --- Top Frame for Controls ---
        self.top_frame = ctk.CTkFrame(self)
        self.top_frame.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        self.top_frame.grid_columnconfigure(1, weight=1)

        # --- Control Widgets ---
        self.update_button = ctk.CTkButton(self.top_frame, text="Update Sources", command=self.update_sources)
        self.update_button.grid(row=0, column=0, padx=5, pady=10)

        self.upgrade_button = ctk.CTkButton(self.top_frame, text="Upgrade All", command=self.upgrade_all)
        self.upgrade_button.grid(row=0, column=2, padx=5, pady=10)
        
        self.search_entry = ctk.CTkEntry(self.top_frame, placeholder_text="Search for a package...")
        self.search_entry.grid(row=0, column=1, padx=5, pady=10, sticky="ew")
        # CHANGED: The key release now calls the new central filter function
        self.search_entry.bind("<KeyRelease>", self._apply_filters)

        # --- NEW: Checkbox to show only installed packages ---
        self.show_installed_checkbox = ctk.CTkCheckBox(self.top_frame, text="Show only installed", command=self._apply_filters)
        self.show_installed_checkbox.grid(row=0, column=3, padx=10, pady=10)
        # --- END OF NEW WIDGET ---

        # --- Package List (Treeview) ---
        self.tree_frame = ctk.CTkFrame(self)
        self.tree_frame.grid(row=1, column=0, padx=10, pady=(0, 10), sticky="nsew")
        self.tree_frame.grid_rowconfigure(0, weight=1)
        self.tree_frame.grid_columnconfigure(0, weight=1)

        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", background="#2b2b2b", foreground="white", fieldbackground="#2b2b2b", borderwidth=0)
        style.configure("Treeview.Heading", background="#565b5e", foreground="white", font=("Arial", 10, "bold"))
        style.map('Treeview', background=[('selected', '#347083')])

        self.package_tree = ttk.Treeview(
            self.tree_frame,
            columns=("Package", "Version", "Status"),
            show="headings"
        )
        self.package_tree.heading("Package", text="Package Name")
        self.package_tree.heading("Version", text="Version")
        self.package_tree.heading("Status", text="Status")
        self.package_tree.column("Package", width=300)
        self.package_tree.column("Version", width=200)
        self.package_tree.column("Status", width=100)
        
        self.package_tree.grid(row=0, column=0, sticky="nsew")
        self.package_tree.bind("<<TreeviewSelect>>", self.on_package_select)
        
        scrollbar = ctk.CTkScrollbar(self.tree_frame, command=self.package_tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.package_tree.configure(yscrollcommand=scrollbar.set)

        # --- Bottom Frame for Details and Actions ---
        self.bottom_frame = ctk.CTkFrame(self)
        self.bottom_frame.grid(row=2, column=0, padx=10, pady=10, sticky="ew")
        self.bottom_frame.grid_columnconfigure(0, weight=1)
        
        self.details_textbox = ctk.CTkTextbox(self.bottom_frame, height=100, wrap="word", state="disabled")
        self.details_textbox.grid(row=0, column=0, padx=(10,0), pady=10, sticky="ew")

        self.action_frame = ctk.CTkFrame(self.bottom_frame, fg_color="transparent")
        self.action_frame.grid(row=0, column=1, padx=10, pady=10)

        self.install_button = ctk.CTkButton(self.action_frame, text="Install/Reinstall", command=self.install_package, state="disabled")
        self.install_button.pack(pady=5, fill="x")

        self.remove_button = ctk.CTkButton(self.action_frame, text="Remove", command=self.remove_package, state="disabled", fg_color="#D32F2F", hover_color="#B71C1C")
        self.remove_button.pack(pady=5, fill="x")
        
        # --- Status Bar ---
        self.status_label = ctk.CTkLabel(self, text="Ready. Loading packages...", anchor="w")
        self.status_label.grid(row=3, column=0, padx=10, pady=5, sticky="ew")
        
        # --- Load Initial Data ---
        self.package_data = []
        self.load_all_packages()

    def run_in_thread(self, target_func, *args):
        thread = threading.Thread(target=target_func, args=args)
        thread.daemon = True
        thread.start()

    def update_status(self, message):
        self.after(0, lambda: self.status_label.configure(text=message))

    def load_all_packages(self):
        self.update_status("Loading packages, please wait...")
        self.run_in_thread(self._load_all_packages_thread)

    def _load_all_packages_thread(self):
        try:
            cache = apt.Cache()
            self.package_data = []
            for pkg in cache:
                status = "Installed" if pkg.is_installed else "Not Installed"
                version = pkg.candidate.version if pkg.candidate else "N/A"
                self.package_data.append((pkg.name, version, status))
            
            self.after(0, self._apply_filters) # Use the filter function to populate initially
            self.update_status("Packages loaded successfully.")
        except Exception as e:
            self.update_status(f"Error loading packages: {e}")
            messagebox.showerror("Error", f"Failed to load package cache: {e}")

    def populate_package_list(self, packages):
        self.package_tree.delete(*self.package_tree.get_children())
        for pkg in packages:
            self.package_tree.insert("", "end", values=pkg)

    # --- NEW / REWORKED: Central function to handle all filtering ---
    def _apply_filters(self, event=None):
        """Filters the package list based on search term and 'show installed' checkbox."""
        search_term = self.search_entry.get().lower()
        show_only_installed = self.show_installed_checkbox.get() == 1

        # Start with a copy of the full data
        filtered_list = self.package_data[:]

        # 1. Filter by installation status if the checkbox is ticked
        if show_only_installed:
            filtered_list = [pkg for pkg in filtered_list if pkg[2] == "Installed"]
        
        # 2. Filter by search term
        if search_term:
            filtered_list = [pkg for pkg in filtered_list if search_term in pkg[0].lower()]

        self.populate_package_list(filtered_list)
    # --- END OF REWORKED FUNCTION ---

    def on_package_select(self, event=None):
        selected_items = self.package_tree.selection()
        if not selected_items:
            self.install_button.configure(state="disabled")
            self.remove_button.configure(state="disabled")
            return

        selected_item = selected_items[0]
        package_name, _, status = self.package_tree.item(selected_item, "values")
        
        self.install_button.configure(state="normal")
        self.remove_button.configure(state="normal" if status == "Installed" else "disabled")

        self.update_status(f"Loading details for {package_name}...")
        self.run_in_thread(self._load_package_details, package_name)

    def _load_package_details(self, pkg_name):
        try:
            cache = apt.Cache()
            pkg = cache.get(pkg_name)
            description = pkg.candidate.description if pkg and pkg.candidate else "No details available."
            
            self.after(0, self._update_details_textbox, description)
            self.update_status(f"Details loaded for {pkg_name}.")
        except Exception as e:
            self.update_status(f"Error fetching details: {e}")
            self.after(0, self._update_details_textbox, f"Error: {e}")

    def _update_details_textbox(self, text):
        self.details_textbox.configure(state="normal")
        self.details_textbox.delete("1.0", "end")
        self.details_textbox.insert("1.0", text)
        self.details_textbox.configure(state="disabled")
        
    def _run_apt_action(self, action_func, pkg_name, success_msg, failure_msg):
        self.update_status(f"Processing '{pkg_name}'...")
        self.set_ui_state("disabled")
        try:
            cache = apt.Cache()
            pkg = cache[pkg_name]
            action_func(pkg)
            cache.commit()
            self.update_status(success_msg)
            messagebox.showinfo("Success", success_msg)
        except Exception as e:
            self.update_status(f"{failure_msg}: {e}")
            messagebox.showerror("Error", f"{failure_msg}: {e}")
        finally:
            self.set_ui_state("normal")
            self.load_all_packages()

    def install_package(self):
        selected_item = self.package_tree.selection()[0]
        pkg_name = self.package_tree.item(selected_item, "values")[0]
        self.run_in_thread(
            self._run_apt_action,
            lambda pkg: pkg.mark_install(),
            pkg_name,
            f"Successfully installed {pkg_name}.",
            f"Failed to install {pkg_name}"
        )

    def remove_package(self):
        selected_item = self.package_tree.selection()[0]
        pkg_name = self.package_tree.item(selected_item, "values")[0]
        if messagebox.askyesno("Confirm Removal", f"Are you sure you want to remove {pkg_name}?"):
            self.run_in_thread(
                self._run_apt_action,
                lambda pkg: pkg.mark_delete(),
                pkg_name,
                f"Successfully removed {pkg_name}.",
                f"Failed to remove {pkg_name}"
            )

    def update_sources(self):
        if messagebox.askyesno("Confirm Update", "This is equivalent to 'apt update'.\nDo you want to continue?"):
            self.update_status("Updating package sources...")
            self.set_ui_state("disabled")
            self.run_in_thread(self._update_sources_thread)
            
    def _update_sources_thread(self):
        try:
            cache = apt.Cache()
            cache.update()
            self.update_status("Package sources updated successfully.")
            messagebox.showinfo("Success", "Package lists have been updated.")
        except Exception as e:
            self.update_status(f"Error updating sources: {e}")
            messagebox.showerror("Error", f"Failed to update sources: {e}")
        finally:
            self.set_ui_state("normal")
            self.load_all_packages()

    def upgrade_all(self):
        if messagebox.askyesno("Confirm Upgrade", "This will upgrade all installed packages (apt upgrade).\nThis can take a while. Continue?"):
            self.update_status("Upgrading all packages...")
            self.set_ui_state("disabled")
            self.run_in_thread(self._upgrade_all_thread)

    def _upgrade_all_thread(self):
        try:
            cache = apt.Cache()
            cache.open(None)
            cache.upgrade()
            cache.commit()
            self.update_status("System upgrade completed successfully.")
            messagebox.showinfo("Success", "All packages have been upgraded.")
        except Exception as e:
            self.update_status(f"Error during upgrade: {e}")
            messagebox.showerror("Error", f"An error occurred during the upgrade: {e}")
        finally:
            self.set_ui_state("normal")
            self.load_all_packages()

    def set_ui_state(self, state):
        for widget in self.top_frame.winfo_children() + self.action_frame.winfo_children():
            if isinstance(widget, (ctk.CTkButton, ctk.CTkEntry, ctk.CTkCheckBox)):
                widget.configure(state=state)
        if state == "disabled":
            self.package_tree.unbind("<<TreeviewSelect>>")
        else:
            self.package_tree.bind("<<TreeviewSelect>>", self.on_package_select)


if __name__ == "__main__":
    app = AptPackageManagerUI()
    app.mainloop()
