import json
import subprocess
import tkinter as tk
import customtkinter as ctk

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class StorageSpacesApp(ctk.CTk):

    def __init__(self):
        super().__init__()
        self.title("Enterprise Storage Spaces Manager")
        self.geometry("1250 stopped 900")
        self.geometry("1250x900")
        self.drive_checkboxes = {}
        
        self.grid_columnconfigure(0, weight=4)
        self.grid_columnconfigure(1, weight=3)
        self.grid_rowconfigure(0, weight=1)

        self.left_panel = ctk.CTkFrame(self, corner_radius=10)
        self.left_panel.grid(row=0, column=0, padx=15, pady=15, sticky="nsew")
        self.left_panel.grid_rowconfigure(1, weight=1)
        self.left_panel.grid_columnconfigure(0, weight=1)

        self.left_title = ctk.CTkLabel(self.left_panel, text="Detected Physical Hardware", font=ctk.CTkFont(size=18, weight="bold"))
        self.left_title.grid(row=0, column=0, padx=15, pady=10, sticky="w")

        self.drive_list_frame = ctk.CTkScrollableFrame(self.left_panel, fg_color="transparent")
        self.drive_list_frame.grid(row=1, column=0, padx=10, pady=5, sticky="nsew")

        self.refresh_btn = ctk.CTkButton(self.left_panel, text="Scan Physical Hardware", command=self.refresh_all_views)
        self.refresh_btn.grid(row=2, column=0, padx=15, pady=15, sticky="ew")

        self.right_container = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.right_container.grid(row=0, column=1, padx=15, pady=15, sticky="nsew")
        self.right_container.grid_columnconfigure(0, weight=1)

        self.right_panel = ctk.CTkFrame(self.right_container, corner_radius=10)
        self.right_panel.grid(row=0, column=0, padx=0, pady=(0, 10), sticky="ew")
        self.right_panel.grid_columnconfigure(0, weight=1)

        self.right_title = ctk.CTkLabel(self.right_panel, text="Pool Parameters Panel", font=ctk.CTkFont(size=18, weight="bold"))
        self.right_title.grid(row=0, column=0, padx=15, pady=10, sticky="w")

        self.pool_name_label = ctk.CTkLabel(self.right_panel, text="Pool & Volume Label Name:")
        self.pool_name_label.grid(row=1, column=0, padx=15, pady=(5, 2), sticky="w")
        self.pool_name_entry = ctk.CTkEntry(self.right_panel, placeholder_text="e.g., Enterprise_Array")
        self.pool_name_entry.grid(row=2, column=0, padx=15, pady=5, sticky="ew")

        self.resiliency_label = ctk.CTkLabel(self.right_panel, text="Resiliency Topology:")
        self.resiliency_label.grid(row=3, column=0, padx=15, pady=(5, 2), sticky="w")
        self.resiliency_combo = ctk.CTkComboBox(self.right_panel, values=["Spanned Volume (Concatenated)","RAID0 (Simple / Striped)", "RAID1 (Mirror / Secure)", "RAID5 (Parity Array)"], command=self.toggle_layout_parameters)
        self.resiliency_combo.grid(row=4, column=0, padx=15, pady=5, sticky="ew")

        self.fs_label = ctk.CTkLabel(self.right_panel, text="File System Layer Allocation:")
        self.fs_label.grid(row=5, column=0, padx=15, pady=(5, 2), sticky="w")
        self.fs_combo = ctk.CTkComboBox(self.right_panel, values=["NTFS (Standard / Compatible)", "ReFS (Resilient / Auto-Scrubbing)"])
        self.fs_combo.grid(row=6, column=0, padx=15, pady=5, sticky="ew")

        self.prov_label = ctk.CTkLabel(self.right_panel, text="Provisioning Allocation Style:")
        self.prov_label.grid(row=7, column=0, padx=15, pady=(5, 2), sticky="w")
        self.prov_combo = ctk.CTkComboBox(self.right_panel, values=["Fixed (Reserve Total Capacity Immediately)", "Thin (Virtual Sizing / Expand Dynamic)"], command=self.toggle_provisioning_input)
        self.prov_combo.grid(row=8, column=0, padx=15, pady=5, sticky="ew")

        self.thin_size_label = ctk.CTkLabel(self.right_panel, text="Thin Sizing Capacity Boundary (GB):")
        self.thin_size_entry = ctk.CTkEntry(self.right_panel, placeholder_text="e.g., 20000")
        self.thin_size_entry.configure(state="disabled")
        self.columns_label = ctk.CTkLabel(self.right_panel, text="Active Drive Pathway Columns (Auto / Custom):")
        self.columns_label.grid(row=11, column=0, padx=15, pady=(5, 2), sticky="w")
        self.columns_combo = ctk.CTkComboBox(self.right_panel, values=["Default (Automatic Allocation)", "1 Column", "2 Columns", "3 Columns", "4 Columns", "8 Columns"])
        self.columns_combo.grid(row=12, column=0, padx=15, pady=5, sticky="ew")

        self.interleave_label = ctk.CTkLabel(self.right_panel, text="Block Interleave Sector Sizing:")
        self.interleave_label.grid(row=13, column=0, padx=15, pady=(5, 2), sticky="w")
        self.interleave_combo = ctk.CTkComboBox(self.right_panel, values=["64KB (Default Window)", "128KB (Database / Large)", "256KB", "512KB", "1MB Media Sizing"])
        self.interleave_combo.grid(row=14, column=0, padx=15, pady=5, sticky="ew")

        self.create_pool_btn = ctk.CTkButton(self.right_panel, text="Deploy Storage Fabric Blueprint", fg_color="darkgreen", hover_color="green", command=self.execute_pool_creation)
        self.create_pool_btn.grid(row=15, column=0, padx=15, pady=20, sticky="ew")

        self.dash_panel = ctk.CTkFrame(self.right_container, corner_radius=10)
        self.dash_panel.grid(row=1, column=0, padx=0, pady=10, sticky="ew")
        self.dash_panel.grid_columnconfigure(0, weight=1)

        self.dash_title = ctk.CTkLabel(self.dash_panel, text="Active Array Status Console", font=ctk.CTkFont(size=18, weight="bold"))
        self.dash_title.grid(row=0, column=0, padx=15, pady=10, sticky="w")

        self.pools_combo = ctk.CTkComboBox(self.dash_panel, values=["No pools indexed"])
        self.pools_combo.grid(row=1, column=0, padx=15, pady=5, sticky="ew")

        self.btn_sub_frame = ctk.CTkFrame(self.dash_panel, fg_color="transparent")
        self.btn_sub_frame.grid(row=2, column=0, padx=15, pady=10, sticky="ew")
        self.btn_sub_frame.grid_columnconfigure((0, 1, 2), weight=1)

        self.inspect_pool_btn = ctk.CTkButton(self.btn_sub_frame, text="Inspect Configuration", fg_color="#004B49", hover_color="#006663", command=self.execute_pool_inspection)
        self.inspect_pool_btn.grid(row=0, column=0, padx=2, sticky="ew")

        self.bench_pool_btn = ctk.CTkButton(self.btn_sub_frame, text="Run Hardware Test", fg_color="#4B4B00", hover_color="#666600", command=self.execute_pool_benchmark)
        self.bench_pool_btn.grid(row=0, column=1, padx=2, sticky="ew")

        self.destroy_pool_btn = ctk.CTkButton(self.btn_sub_frame, text="Dissolve Array", fg_color="#8B0000", hover_color="#B22222", command=self.execute_pool_destruction)
        self.destroy_pool_btn.grid(row=0, column=2, padx=2, sticky="ew")

        self.status_box = ctk.CTkTextbox(self.dash_panel, height=130)
        self.status_box.grid(row=3, column=0, padx=15, pady=5, sticky="ew")
        self.status_box.insert("0.0", "Console initialized safely...\n")

        self.refresh_all_views()

    def toggle_layout_parameters(self, choice):
        if "Simple" in choice:
            self.interleave_combo.configure(state="normal")
        else:
            self.interleave_combo.configure(state="disabled")

    def toggle_provisioning_input(self, choice):
        if "Thin" in choice:
            self.thin_size_entry.grid(row=10, column=0, padx=15, pady=5, sticky="ew")
            self.thin_size_label.grid(row=9, column=0, padx=15, pady=(5, 2), sticky="w")
            self.thin_size_entry.configure(state="normal")
        else:
            self.thin_size_entry.configure(state="disabled")
            self.thin_size_entry.grid_forget()
            self.thin_size_label.grid_forget()

    def refresh_all_views(self):
        self.load_physical_drives()
        self.load_active_pools()

    def get_windows_drives(self):
        cmd = "G" + "e" + "t" + "-" + "P" + "h" + "y" + "s" + "i" + "c" + "a" + "l" + "D" + "i" + "s" + "k"
        ps_script = f"{cmd} | Select-Object DeviceId, FriendlyName, MediaType, Size, CanPool | ConvertTo-Json"
        try:
            res = subprocess.run(["powershell", "-Command", ps_script], capture_output=True, text=True, check=True)
            if not res.stdout.strip(): return []
            data = json.loads(res.stdout)
            return data if isinstance(data, list) else [data]
        except Exception: return []

    def get_windows_pools(self):
        cmd = "G" + "e" + "t" + "-" + "S" + "t" + "o" + "r" + "a" + "g" + "e" + "P" + "o" + "o" + "l"
        ps_script = f"{cmd} | Where-Object IsPrimordial -eq $False | Select-Object FriendlyName, OperationalStatus, HealthStatus | ConvertTo-Json"
        try:
            res = subprocess.run(["powershell", "-Command", ps_script], capture_output=True, text=True, check=True)
            if not res.stdout.strip(): return []
            data = json.loads(res.stdout)
            return data if isinstance(data, list) else [data]
        except Exception: return []

    def load_physical_drives(self):
        for w in self.drive_list_frame.winfo_children(): w.destroy()
        self.drive_checkboxes.clear()
        drives = self.get_windows_drives()
        if not drives: return
        for drive in drives:
            dev_id = drive.get("DeviceId")
            name = drive.get("FriendlyName", "Unknown Device")
            size = round(drive.get("Size", 0) / (1024**3), 1)
            can_p = drive.get("CanPool", False)
            card = ctk.CTkFrame(self.drive_list_frame, corner_radius=6, border_width=1)
            card.pack(fill="x", padx=5, pady=5)
            chk_var = tk.BooleanVar(value=False)
            cb = ctk.CTkCheckBox(card, text=f"Disk #{dev_id} : {name}", variable=chk_var)
            cb.pack(anchor="w", padx=10, pady=5)
            if not can_p: cb.configure(state="disabled")
            self.drive_checkboxes[dev_id] = {"variable": chk_var, "FriendlyName": name}
            lbl = ctk.CTkLabel(card, text=f"Type: {drive.get('MediaType')} | Capacity: {size} GB", font=ctk.CTkFont(size=11), text_color="gray")
            lbl.pack(anchor="w", padx=30, pady=(0, 5))
    def load_active_pools(self):
        pools = self.get_windows_pools()
        if not pools:
            self.pools_combo.configure(values=["No pools indexed"])
            self.pools_combo.set("No pools indexed")
            return
        names = [f"{p.get('FriendlyName')} ({p.get('HealthStatus')})" for p in pools]
        self.pools_combo.configure(values=names)
        self.pools_combo.set(names[0])

    def execute_pool_creation(self):
        pool_name = self.pool_name_entry.get().strip()
        selected_ids = [str(k) for k, v in self.drive_checkboxes.items() if v["variable"].get()]
        if not pool_name or not selected_ids: return

        res_choice = self.resiliency_combo.get()
        res_param = "Simple" if ("Simple" in res_choice or "Spanned" in res_choice) else "Mirror" if "Mirror" in res_choice else "Parity"

        # Override columns to 1 if Spanned is selected, otherwise read the columns combo box
        if "Spanned" in res_choice:
            col_clause = "-NumberOfColumns 1"
        else:
            col_choice = self.columns_combo.get()
            col_clause = f"-NumberOfColumns {col_choice.split(' ')[0]}" if "Column" in col_choice else ""

        fs_param = "NTFS" if "NTFS" in self.fs_combo.get() else "ReFS"
        
        prov_style = "Thin" if "Thin" in self.prov_combo.get() else "Fixed"
        size_clause = f"-Size {int(self.thin_size_entry.get().strip())}GB" if prov_style == "Thin" else "-UseMaximumSize"

        col_choice = self.columns_combo.get()
        col_clause = f"-NumberOfColumns {col_choice.split(' ')[0]}" if "Column" in col_choice else ""

        int_choice = self.interleave_combo.get()
        bytes_val = "65536" if "64KB" in int_choice else "131072" if "128KB" in int_choice else "262144" if "256KB" in int_choice else "524288" if "512KB" in int_choice else "1048576"
        int_clause = f"-Interleave {bytes_val}" if res_param == "Simple" else ""

        self.status_box.insert("end", f"Provisioning blueprint {pool_name}...\n")
        csv_ids = ",".join(selected_ids)
        
        pool_cmd = f"$list = '{csv_ids}'; $Disks = Get-PhysicalDisk | Where-Object DeviceId -in $list.Split(','); New-StoragePool -FriendlyName '{pool_name}' -StorageSubsystemFriendlyName 'Windows Storage*' -PhysicalDisks $Disks -LogicalSectorSize 4096"
        vdisk_cmd = f"New-VirtualDisk -StoragePoolFriendlyName '{pool_name}' -FriendlyName '{pool_name}' -ResiliencySettingName {res_param} -ProvisioningType {prov_style} {size_clause} {col_clause} {int_clause} | Initialize-Disk -PartitionStyle GPT -PassThru | New-Partition -AssignDriveLetter -UseMaximumSize | Format-Volume -FileSystem {fs_param} -NewFileSystemLabel '{pool_name}' -Confirm:$False"
        
        try:
            subprocess.run(["powershell", "-Command", pool_cmd], capture_output=True, text=True, check=True)
            subprocess.run(["powershell", "-Command", vdisk_cmd], capture_output=True, text=True, check=True)
            self.status_box.insert("end", f"🚀 {pool_name} Fabric Online ({fs_param}/{prov_style})!\n")
            self.refresh_all_views()
        except subprocess.CalledProcessError as e:
            self.status_box.insert("end", f"Deployment Rejection: {e.stderr}\n")

    def execute_pool_inspection(self):
        raw = self.pools_combo.get()
        if "No pools" in raw: return
        pool_to_inspect = raw.split(" (")[0]
        ps_script = f"Get-StoragePool -FriendlyName '{pool_to_inspect}' | Get-VirtualDisk | Select-Object ResiliencySettingName, NumberOfColumns, Interleave, ProvisioningType, Size | ConvertTo-Json"
        try:
            res = subprocess.run(["powershell", "-Command", ps_script], capture_output=True, text=True, check=True)
            v = json.loads(res.stdout)
            v_disk = v if not isinstance(v, list) else v[0]
            self.status_box.insert("end", f"\n--- REPORT: {pool_to_inspect} ---\nColumns: {v_disk.get('NumberOfColumns')}\nInterleave: {v_disk.get('Interleave')} bytes\nAllocation: {v_disk.get('ProvisioningType')}\n")
        except Exception: pass

    def execute_pool_benchmark(self):
        raw = self.pools_combo.get()
        if "No pools" in raw: return
        pool_name = raw.split(" (")[0]
        find_letter = f"Get-Volume -FileSystemLabel '{pool_name}' | Select-Object -ExpandProperty DriveLetter"
        try:
            res = subprocess.run(["powershell", "-Command", find_letter], capture_output=True, text=True, check=True)
            let = res.stdout.strip()
            if not let: return
            self.status_box.insert("end", f"Benchmarking storage path {let}:...\n")
            self.update()
            script = f"$p='{let}:\\_tmp.dat';$d=New-Object Byte[] 1048576;(New-Object Random).NextBytes($d);$w=[System.Diagnostics.Stopwatch]::StartNew();for($i=0;$i -lt 300;$i++){{[System.IO.File]::WriteAllBytes($p,$d)}};$ws=$w.Elapsed.TotalSeconds;Remove-Item $p -Force;@{{WriteSpeed=[Math]::Round(300/$ws,1)}}|ConvertTo-Json"
            bench = subprocess.run(["powershell", "-Command", script], capture_output=True, text=True, check=True)
            out = json.loads(bench.stdout)
            self.status_box.insert("end", f" Sequential Write: {out.get('WriteSpeed')} MB/s\n")
        except Exception: pass

    def execute_pool_destruction(self):
        raw = self.pools_combo.get()
        if "No pools" in raw: return
        pool_to_destroy = raw.split(" (")[0]
        cmd = f"Get-StoragePool -FriendlyName '{pool_to_destroy}' | Get-VirtualDisk | Remove-VirtualDisk -Confirm:$False; Get-StoragePool -FriendlyName '{pool_to_destroy}' | Remove-StoragePool -Confirm:$False; Get-PhysicalDisk | Where-Object CanPool -eq $False | Reset-PhysicalDisk; Update-StorageProviderCache"
        try:
            subprocess.run(["powershell", "-Command", cmd], capture_output=True, text=True, check=True)
            self.status_box.insert("end", f"💥 Dissolved array {pool_to_destroy} cleanly.\n")
            self.refresh_all_views()
        except Exception: pass

if __name__ == "__main__":
    app = StorageSpacesApp()
    app.mainloop()
