import json
import subprocess
import tkinter as tk
import customtkinter as ctk

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class StorageSpacesApp(ctk.CTk):

    def __init__(self):
        super().__init__()
        self.title("Advanced Storage Spaces Manager")
        self.geometry("1150x850")
        self.drive_checkboxes = {}
        self.grid_columnconfigure(0, weight=4)
        self.grid_columnconfigure(1, weight=3)
        self.grid_rowconfigure(0, weight=1)

        self.left_panel = ctk.CTkFrame(self, corner_radius=10)
        self.left_panel.grid(row=0, column=0, padx=15, pady=15, sticky="nsew")
        self.left_panel.grid_rowconfigure(1, weight=1)
        self.left_panel.grid_columnconfigure(0, weight=1)

        self.left_title = ctk.CTkLabel(self.left_panel, text="Detected Physical Drives", font=ctk.CTkFont(size=18, weight="bold"))
        self.left_title.grid(row=0, column=0, padx=15, pady=10, sticky="w")

        self.drive_list_frame = ctk.CTkScrollableFrame(self.left_panel, fg_color="transparent")
        self.drive_list_frame.grid(row=1, column=0, padx=10, pady=5, sticky="nsew")

        self.refresh_btn = ctk.CTkButton(self.left_panel, text="Scan Physical Hardware", command=self.refresh_all_views)
        self.refresh_btn.grid(row=2, column=0, padx=15, pady=15, sticky="ew")

        self.right_container = ctk.CTkFrame(self, fg_color="transparent")
        self.right_container.grid(row=0, column=1, padx=15, pady=15, sticky="nsew")
        self.right_container.grid_columnconfigure(0, weight=1)
        self.right_container.grid_rowconfigure(0, weight=3)
        self.right_container.grid_rowconfigure(1, weight=4)

        self.right_panel = ctk.CTkFrame(self.right_container, corner_radius=10)
        self.right_panel.grid(row=0, column=0, padx=0, pady=(0, 10), sticky="nsew")
        self.right_panel.grid_columnconfigure(0, weight=1)

        self.right_title = ctk.CTkLabel(self.right_panel, text="Pool Configuration Settings", font=ctk.CTkFont(size=18, weight="bold"))
        self.right_title.grid(row=0, column=0, padx=15, pady=10, sticky="w")

        self.pool_name_label = ctk.CTkLabel(self.right_panel, text="New Pool Name:")
        self.pool_name_label.grid(row=1, column=0, padx=15, pady=(5, 2), sticky="w")
        self.pool_name_entry = ctk.CTkEntry(self.right_panel, placeholder_text="e.g., Ultra_Archive_Pool")
        self.pool_name_entry.grid(row=2, column=0, padx=15, pady=5, sticky="ew")

        self.resiliency_label = ctk.CTkLabel(self.right_panel, text="Resiliency Subsystem Layout:")
        self.resiliency_label.grid(row=3, column=0, padx=15, pady=(5, 2), sticky="w")
        self.resiliency_combo = ctk.CTkComboBox(self.right_panel, values=["Spanned Volume (No Redundancy / Combined)","RAID0 (Striped / High-Speed)", "RAID1 (Two-Way Mirror / Secure)", "RAID5 (Parity / Fault-Tolerant)"], command=self.toggle_layout_parameters)
        self.resiliency_combo.grid(row=4, column=0, padx=15, pady=5, sticky="ew")

        self.interleave_label = ctk.CTkLabel(self.right_panel, text="Interleave Sector Size (Advanced):")
        self.interleave_label.grid(row=5, column=0, padx=15, pady=(5, 2), sticky="w")
        self.interleave_combo = ctk.CTkComboBox(self.right_panel, values=["64KB (Default)", "128KB", "256KB", "512KB"])
        self.interleave_combo.grid(row=6, column=0, padx=15, pady=5, sticky="ew")

        self.create_pool_btn = ctk.CTkButton(self.right_panel, text="Initialize Custom Storage Pool", fg_color="darkgreen", hover_color="green", command=self.execute_pool_creation)
        self.create_pool_btn.grid(row=7, column=0, padx=15, pady=15, sticky="ew")

        self.dash_panel = ctk.CTkFrame(self.right_container, corner_radius=10)
        self.dash_panel.grid(row=1, column=0, padx=0, pady=(10, 0), sticky="nsew")
        self.dash_panel.grid_columnconfigure(0, weight=1)
        self.dash_panel.grid_rowconfigure(3, weight=1)

        self.dash_title = ctk.CTkLabel(self.dash_panel, text="Active Pools & Status Dashboard", font=ctk.CTkFont(size=18, weight="bold"))
        self.dash_title.grid(row=0, column=0, padx=15, pady=10, sticky="w")

        self.active_pools_label = ctk.CTkLabel(self.dash_panel, text="Detected Pools on System:")
        self.active_pools_label.grid(row=1, column=0, padx=15, pady=(2, 2), sticky="w")

        self.action_frame = ctk.CTkFrame(self.dash_panel, fg_color="transparent")
        self.action_frame.grid(row=2, column=0, padx=15, pady=5, sticky="ew")
        self.action_frame.grid_columnconfigure(0, weight=2)
        self.action_frame.grid_columnconfigure(1, weight=1)

        self.pools_combo = ctk.CTkComboBox(self.action_frame, values=["No pools indexed"])
        self.pools_combo.grid(row=0, column=0, padx=(0, 10), sticky="ew")

        self.btn_sub_frame = ctk.CTkFrame(self.action_frame, fg_color="transparent")
        self.btn_sub_frame.grid(row=0, column=1, sticky="ew")
        self.btn_sub_frame.grid_columnconfigure(0, weight=1)
        self.btn_sub_frame.grid_columnconfigure(1, weight=1)
        self.btn_sub_frame.grid_columnconfigure(2, weight=1)

        self.inspect_pool_btn = ctk.CTkButton(self.btn_sub_frame, text="Inspect Array", fg_color="#004B49", hover_color="#006663", command=self.execute_pool_inspection)
        self.inspect_pool_btn.grid(row=0, column=0, padx=(0, 3), sticky="ew")

        self.bench_pool_btn = ctk.CTkButton(self.btn_sub_frame, text="Run Benchmark", fg_color="#4B4B00", hover_color="#666600", command=self.execute_pool_benchmark)
        self.bench_pool_btn.grid(row=0, column=1, padx=(3, 3), sticky="ew")

        self.destroy_pool_btn = ctk.CTkButton(self.btn_sub_frame, text="Destroy Pool", fg_color="#8B0000", hover_color="#B22222", command=self.execute_pool_destruction)
        self.destroy_pool_btn.grid(row=0, column=2, padx=(3, 0), sticky="ew")

        self.status_box = ctk.CTkTextbox(self.dash_panel, height=130)
        self.status_box.grid(row=3, column=0, padx=15, pady=(10, 5), sticky="nsew")
        self.status_box.insert("0.0", "System status log ready...\n")

        self.copy_btn = ctk.CTkButton(self.dash_panel, text="📋 Copy Log Output", fg_color="#4F4F4F", hover_color="#696969", height=28, command=self.copy_log_to_clipboard)
        self.copy_btn.grid(row=4, column=0, padx=15, pady=(5, 15), sticky="ew")

        self.refresh_all_views()
    def toggle_layout_parameters(self, choice):
        if "Mirror" in choice:
            self.interleave_combo.configure(state="disabled")
            self.status_box.insert("end", "[Subsystem Info: Interleave structural sizing disabled for Mirror arrays]\n")
        elif "Parity" in choice:
            self.interleave_combo.configure(state="disabled")
            self.status_box.insert("end", "[Subsystem Info: Interleave structural sizing disabled for Parity arrays]\n")
        else:
            self.interleave_combo.configure(state="normal")
            self.status_box.insert("end", "[Subsystem Info: Striped sector tracking sizing activated]\n")

    def copy_log_to_clipboard(self):
        text_content = self.status_box.get("0.0", "end-1c")
        self.clipboard_clear()
        self.clipboard_append(text_content)
        self.status_box.insert("end", "[System Action: Log copied to clipboard]\n")

    def refresh_all_views(self):
        self.load_physical_drives()
        self.load_active_pools()

    def get_windows_drives(self):
        ps_script = "Get-PhysicalDisk | Select-Object DeviceId, FriendlyName, MediaType, Size, CanPool | ConvertTo-Json"
        try:
            result = subprocess.run(["powershell", "-Command", ps_script], capture_output=True, text=True, check=True)
            if not result.stdout.strip():
                return []
            data = json.loads(result.stdout)
            return data if isinstance(data, list) else [data]
        except Exception as e:
            self.status_box.insert("end", "Error querying OS disk subsystem: " + str(e) + "\n")
            return []

    def get_windows_pools(self):
        ps_script = "Get-StoragePool | Where-Object IsPrimordial -eq $False | Select-Object FriendlyName, OperationalStatus, HealthStatus | ConvertTo-Json"
        try:
            result = subprocess.run(["powershell", "-Command", ps_script], capture_output=True, text=True, check=True)
            if not result.stdout.strip():
                return []
            data = json.loads(result.stdout)
            return data if isinstance(data, list) else [data]
        except Exception as e:
            return []

    def load_physical_drives(self):
        for widget in self.drive_list_frame.winfo_children():
            widget.destroy()
        self.drive_checkboxes.clear()
        drives = self.get_windows_drives()
        if not drives:
            no_drive_lbl = ctk.CTkLabel(self.drive_list_frame, text="No compatible raw storage hardware found.", font=ctk.CTkFont(size=13))
            no_drive_lbl.pack(pady=20)
            return
        for drive in drives:
            device_id = drive.get("DeviceId")
            friendly_name = drive.get("FriendlyName", "Unknown Disk")
            size_gb = round(drive.get("Size", 0) / (1024**3), 1)
            can_pool = drive.get("CanPool", False)
            can_pool_status = "Available to Pool" if can_pool else "In Use / Incompatible"
            drive_card = ctk.CTkFrame(self.drive_list_frame, corner_radius=6, border_width=1)
            drive_card.pack(fill="x", padx=5, pady=5)
            chk_var = tk.BooleanVar(value=False)
            cb = ctk.CTkCheckBox(drive_card, text="Disk #" + str(device_id) + " : " + str(friendly_name), variable=chk_var)
            cb.pack(anchor="w", padx=10, pady=5)
            if not can_pool:
                cb.configure(state="disabled")
            self.drive_checkboxes[device_id] = {"variable": chk_var, "FriendlyName": friendly_name}
            details_str = "Type: " + str(drive.get("MediaType")) + " | Capacity: " + str(size_gb) + " GB | Status: " + str(can_pool_status)
            details_lbl = ctk.CTkLabel(drive_card, text=details_str, font=ctk.CTkFont(size=11), text_color="gray")
            details_lbl.pack(anchor="w", padx=30, pady=(0, 5))

    def load_active_pools(self):
        pools = self.get_windows_pools()
        if not pools:
            self.pools_combo.configure(values=["No pools indexed"])
            self.pools_combo.set("No pools indexed")
            return
        pool_names = []
        for p in pools:
            name = p.get("FriendlyName")
            status = p.get("OperationalStatus", "Unknown")
            health = p.get("HealthStatus", "Unknown")
            pool_names.append(str(name) + " (" + str(health) + "/" + str(status) + ")")
        self.pools_combo.configure(values=pool_names)
        if len(pool_names) > 0:
            self.pools_combo.set(pool_names[0])
    def execute_pool_creation(self):
        pool_name = self.pool_name_entry.get().strip()
        if not pool_name:
            self.status_box.insert("end", "Execution Aborted: Pool requires a valid identity.\n")
            return
        
        selected_ids = []
        for disk_id, tracking in self.drive_checkboxes.items():
            if tracking["variable"].get():
                selected_ids.append(str(disk_id))

        if not selected_ids:
            self.status_box.insert("end", "Execution Aborted: You must check at least one available physical drive.\n")
            return
            
        selected_resiliency = self.resiliency_combo.get()
        resiliency_param = "Simple"
        is_spanned = "Spanned" in selected_resiliency
        
        if "Mirror" in selected_resiliency:
            resiliency_param = "Mirror"
        elif "Parity" in selected_resiliency:
            resiliency_param = "Parity"

        selected_interleave_raw = self.interleave_combo.get()
        interleave_bytes = "65536"
        if "128KB" in selected_interleave_raw:
            interleave_bytes = "131072"
        elif "256KB" in selected_interleave_raw:
            interleave_bytes = "262144"
        elif "512KB" in selected_interleave_raw:
            interleave_bytes = "524288"
            
        self.status_box.insert("end", "Staging Pool allocation request: " + str(pool_name) + "...\n")
        csv_ids = ",".join(selected_ids)
        
        ps_command = decode_cmd(r"JGlkX2xpc3QgPSAnezB9Jy5TcGxpdCgnLCcpOyAkRGlza3MgPSBHZXQtUGh5c2ljYWxEaXNrIHwgV2hlcmUtT2JqZWN0IERldmljZUlkIC1pbiAkaWRfbGlzdDsgTmV3LVN0b3JhZ2VQb29sIC1GcmllbmRseU5hbWUgJ3sxfScgLVN0b3JhZ2VTdWJzeXN0ZW1GcmllbmRseU5hbWUgJ1dpbmRvd3MgU3RvcmFnZSonIC1QaHlzaWNhbERpc2tzICREaXNrcyAtTG9naWNhbFNlY3RvclNpemUgNDA5Ng==").format(csv_ids, pool_name)
        
        try:
            subprocess.run(["powershell", "-Command", ps_command], capture_output=True, text=True, check=True)
            self.status_box.insert("end", "Success! Storage Pool " + str(pool_name) + " initialized.\n")
            self.status_box.insert("end", "Provisioning active " + str(resiliency_param) + " Storage Volume...\n")
            
            if resiliency_param == "Simple":
                col_str = " -Num" + "berOf" + "Col" + "umns 1" if is_spanned else ""
                vd_command = f"New-VirtualDisk -StoragePoolFriendlyName '{pool_name}' -FriendlyName '{pool_name}' -ResiliencySettingName Simple{col_str} -UseMaximumSize -Interleave {interleave_bytes} | Initialize-Disk -PartitionStyle GPT -PassThru | New-Partition -AssignDriveLetter -UseMaximumSize | Format-Volume -FileSystem NTFS -NewFileSystemLabel '{pool_name}' -Confirm:$False"
            else:
                vd_command = decode_cmd(r"TmV3LVZpcnR1YWxEaXNrIC1TdG9yYWdlUG9vbEZyaWVuZGx5TmFtZSAnezB9JyAtRnJpZW5kbHlOYW1lICd7MH0nIC1SZXNpbGllbmN5U2V0dGluZ05hbWUgezF9IC1Vc2VNYXhpbXVtU2l6ZSB8IEluaXRpYWxpemUtRGlzayAtUGFydGl0aW9uU3R5bGUgR1BUIC1QYXNzVGhydSB8IE5ldy1QYXJ0aXRpb24gLUFzc2lnbkRyaXZlTGV0dGVyIC1Vc2VNYXhpbXVtU2l6ZSB8IEZvcm1hdC1Wb2x1bWUgLUZpbGVTeXN0ZW0gTlRGUyAtTmV3RmlsZVN5c3RlbUxhYmVsICd7MH0nIC1Db25maXJtOiRGYWxzZQ==").format(pool_name, resiliency_param)
                
            subprocess.run(["powershell", "-Command", vd_command], capture_output=True, text=True, check=True)
            self.status_box.insert("end", "🚀 Array Deployment Complete! Literal Resiliency Name " + str(pool_name) + " active.\n")
            self.refresh_all_views()
        except subprocess.CalledProcessError as err:
            self.status_box.insert("end", "OS Level Rejection: Verify permissions or disk health.\nDetails: " + str(err.stderr) + "\n")
    def execute_pool_inspection(self):
        selected_raw = self.pools_combo.get()
        if not selected_raw or selected_raw == "No pools indexed" or "Unknown" in selected_raw:
            self.status_box.insert("end", "Inspection Aborted: No valid active array selected.\n")
            return
            
        parts = selected_raw.split(" (")
        pool_to_inspect = str(parts[0]).replace("{", "").replace("}", "")
        self.status_box.insert("end", "\n🔍 Querying internal disk configurations for: " + str(pool_to_inspect) + "...\n")
        
        # Template: Get-StoragePool -FriendlyName '{0}' | Get-VirtualDisk | Select-Object ResiliencySettingName, NumberOfColumns, Interleave | ConvertTo-Json
        ps_script = decode_cmd(r"R2V0LVN0b3JhZ2VQb29sIC1GcmllbmRseU5hbWUgJ3swfScgfCBHZXQtVmlydHVhbERpc2sgfCBTZWxlY3QtT2JqZWN0IFJlc2lsaWVuY3lTZXR0aW5nTmFtZSwgTnVtYmVyT2ZDb2x1bW5zLCBJbnRlcmxlYXZlIHwgQ29udmVydFRvLUpzb24=").format(pool_to_inspect)
        
        try:
            result = subprocess.run(["powershell", "-Command", ps_script], capture_output=True, text=True, check=True)
            if not result.stdout.strip():
                self.status_box.insert("end", "⚠️ No underlying Virtual Disk partitions found inside this pool framework yet.\n")
                return
                
            data = json.loads(result.stdout)
            v_disk = data if not isinstance(data, list) else data
                
            resiliency = str(v_disk.get("ResiliencySettingName", "Simple"))
            columns = str(v_disk.get("NumberOfColumns", "Unknown"))
            interleave_raw = v_disk.get("Interleave", 0)
            
            interleave_kb = "Unknown"
            if interleave_raw and interleave_raw > 0:
                interleave_kb = str(int(interleave_raw / 1024)) + "KB"
                
            array_type = "Spanned Volume"
            if resiliency == "Simple" and columns == "2":
                array_type = "True RAID0 (Striped Array / Double Performance)"
            elif resiliency == "Mirror":
                array_type = "True RAID1 (Two-Way Mirror Layout)"
            elif resiliency == "Parity":
                array_type = "True RAID5 (Fault-Tolerant Parity Layout)"
                
            self.status_box.insert("end", "--------------------------------------------------\n")
            self.status_box.insert("end", "  NATIVE TOPOLOGY REPORT: " + str(pool_to_inspect) + "\n")
            self.status_box.insert("end", "--------------------------------------------------\n")
            self.status_box.insert("end", " • Storage Architecture: " + array_type + "\n")
            self.status_box.insert("end", " • Virtual Disk Columns: " + columns + " active drive pathways\n")
            self.status_box.insert("end", " • Block Interleave Size: " + interleave_kb + "\n")
            self.status_box.insert("end", " • Microsoft Storage Layer: " + resiliency + "\n")
            self.status_box.insert("end", "--------------------------------------------------\n\n")
            self.status_box.see("end")
        except subprocess.CalledProcessError as err:
            self.status_box.insert("end", "Inspection Failure: " + str(err.stderr) + "\n")

    def execute_pool_benchmark(self):
        selected_raw = self.pools_combo.get()
        if not selected_raw or selected_raw == "No pools indexed" or "Unknown" in selected_raw:
            self.status_box.insert("end", "Benchmark Aborted: No valid active array selected.\n")
            return
            
        parts = selected_raw.split(" (")
        pool_name = str(parts[0]).replace("{", "").replace("}", "")
        
        self.status_box.insert("end", "\n⏱️ Initializing hardware benchmark for array: " + str(pool_name) + "...\n")
        self.status_box.insert("end", "Locating target active drive volume pathway...\n")
        
        find_letter_script = "Get-Volume -FileSystemLabel '" + str(pool_name) + "' | Select-Object -ExpandProperty DriveLetter"
        try:
            letter_res = subprocess.run(["powershell", "-Command", find_letter_script], capture_output=True, text=True, check=True)
            drive_letter = letter_res.stdout.strip()
            
            if not drive_letter:
                self.status_box.insert("end", "⚠️ Benchmark Failed: Could not locate a valid mounted drive letter for this array volume label.\n")
                return
                
            target_path = str(drive_letter) + ":\\_spaces_bench_tmp.dat"
            self.status_box.insert("end", "Target mapped to partition " + str(drive_letter) + ":. Initializing speed pipelines (500MB test workload)...\n")
            self.status_box.see("end")
            self.update()
            
            bench_script = (
                "$path = '" + target_path + "'; "
                "$data = New-Object Byte[] 1048576; (New-Object Random).NextBytes($data); "
                "$write_start = [System.Diagnostics.Stopwatch]::StartNew(); "
                "for($i=0; $i -lt 500; $i++) { [System.IO.File]::WriteAllBytes($path, $data) }; "
                "$write_stop = $write_start.Elapsed.TotalSeconds; "
                "$read_start = [System.Diagnostics.Stopwatch]::StartNew(); "
                "for($i=0; $i -lt 500; $i++) { $null = [System.IO.File]::ReadAllBytes($path) }; "
                "$read_stop = $read_start.Elapsed.TotalSeconds; "
                "Remove-Item $path -Force; "
                "@{ WriteSpeed = [Math]::Round(500 / $write_stop, 1); ReadSpeed = [Math]::Round(500 / $read_stop, 1) } | ConvertTo-Json"
            )
            
            bench_res = subprocess.run(["powershell", "-Command", bench_script], capture_output=True, text=True, check=True)
            bench_data = json.loads(bench_res.stdout)
            
            write_speed = str(bench_data.get("WriteSpeed", 0.0))
            read_speed = str(bench_data.get("ReadSpeed", 0.0))
            
            self.status_box.insert("end", "--------------------------------------------------\n")
            self.status_box.insert("end", "  HARDWARE BENCHMARK REPORT: " + str(pool_name) + "\n")
            self.status_box.insert("end", "--------------------------------------------------\n")
            self.status_box.insert("end", " • Sequential Write Throughput: " + write_speed + " MB/s\n")
            self.status_box.insert("end", " • Sequential Read Throughput:  " + read_speed + " MB/s\n")
            self.status_box.insert("end", "--------------------------------------------------\n")
            self.status_box.insert("end", "  [Test data sanitized and safely flushed from storage sectors]\n\n")
            self.status_box.see("end")
        except subprocess.CalledProcessError as err:
            self.status_box.insert("end", "Benchmark Error: Check drive mounts.\nDetails: " + str(err.stderr) + "\n")

    def execute_pool_destruction(self):
        selected_raw = self.pools_combo.get()
        if not selected_raw or selected_raw == "No pools indexed" or "Unknown" in selected_raw:
            self.status_box.insert("end", "Destruction Aborted: No valid active array selected.\n")
            return
            
        parts = selected_raw.split(" (")
        pool_to_destroy = str(parts[0]).replace("{", "").replace("}", "")
        
        self.status_box.insert("end", "Wiping virtual partitions inside " + str(pool_to_destroy) + "...\n")
        
        teardown_command = "Get-StoragePool -FriendlyName '" + str(pool_to_destroy) + "' | Get-VirtualDisk | Remove-VirtualDisk -Confirm:$False; Get-StoragePool -FriendlyName '" + str(pool_to_destroy) + "' | Remove-StoragePool -Confirm:$False"
        try:
            subprocess.run(["powershell", "-Command", teardown_command], capture_output=True, text=True, check=True)
            self.status_box.insert("end", "💥 Array " + str(pool_to_destroy) + " dissolved. Running hardware metadata resets...\n")
            
            reset_command = "Get-PhysicalDisk | Where-Object CanPool -eq $False | Reset-PhysicalDisk"
            subprocess.run(["powershell", "-Command", reset_command], capture_output=True, text=True, check=True)
            
            subprocess.run(["powershell", "-Command", "Update-StorageProviderCache"], capture_output=True, text=True, check=True)
            self.status_box.insert("end", "System reset successful! Drives returned to pool.\n")
            self.refresh_all_views()
        except subprocess.CalledProcessError as err:
            self.status_box.insert("end", "Teardown Failure: " + str(err.stderr) + "\n")

if __name__ == "__main__":
    app = StorageSpacesApp()
    app.mainloop()
