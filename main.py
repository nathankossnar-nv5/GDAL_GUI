import customtkinter as ctk
from tkinter import filedialog, messagebox
import subprocess
import os
import threading

class GDALCommandBuilder(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Window configuration
        self.title("GDAL Command Builder")
        self.geometry("1000x700")
        
        # Set theme
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        # Variables
        self.input_file = ctk.StringVar()
        self.output_file = ctk.StringVar()
        self.command_type = ctk.StringVar(value="gdalinfo")
        
        # Create UI
        self.create_widgets()
        
    def create_widgets(self):
        # Main container
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Title
        title_label = ctk.CTkLabel(
            main_frame, 
            text="GDAL Command Builder", 
            font=("Arial", 24, "bold")
        )
        title_label.pack(pady=(10, 20))
        
        # Command type selection
        command_frame = ctk.CTkFrame(main_frame)
        command_frame.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(command_frame, text="Command Type:", font=("Arial", 14)).pack(side="left", padx=5)
        
        self.command_menu = ctk.CTkOptionMenu(
            command_frame,
            values=["gdalinfo", "gdal_translate", "gdalwarp", "ogr2ogr", "gdaldem"],
            variable=self.command_type,
            command=self.on_command_change
        )
        self.command_menu.pack(side="left", padx=5)
        
        # Input file selection
        input_frame = ctk.CTkFrame(main_frame)
        input_frame.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(input_frame, text="Input File:", font=("Arial", 12)).pack(side="left", padx=5)
        
        self.input_entry = ctk.CTkEntry(input_frame, textvariable=self.input_file, width=400)
        self.input_entry.pack(side="left", padx=5)
        
        ctk.CTkButton(
            input_frame, 
            text="Browse", 
            command=self.browse_input_file,
            width=100
        ).pack(side="left", padx=5)
        
        # Output file selection
        self.output_frame = ctk.CTkFrame(main_frame)
        self.output_frame.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(self.output_frame, text="Output File:", font=("Arial", 12)).pack(side="left", padx=5)
        
        self.output_entry = ctk.CTkEntry(self.output_frame, textvariable=self.output_file, width=400)
        self.output_entry.pack(side="left", padx=5)
        
        ctk.CTkButton(
            self.output_frame, 
            text="Browse", 
            command=self.browse_output_file,
            width=100
        ).pack(side="left", padx=5)
        
        # Options frame (dynamic based on command type)
        self.options_frame = ctk.CTkScrollableFrame(main_frame, height=200)
        self.options_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Initialize options for default command
        self.create_options()
        
        # Command preview
        preview_frame = ctk.CTkFrame(main_frame)
        preview_frame.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(preview_frame, text="Command Preview:", font=("Arial", 12, "bold")).pack(anchor="w", padx=5)
        
        self.command_preview = ctk.CTkTextbox(preview_frame, height=60, wrap="word")
        self.command_preview.pack(fill="x", padx=5, pady=5)
        
        # Update preview button
        ctk.CTkButton(
            preview_frame,
            text="Update Preview",
            command=self.update_command_preview
        ).pack(pady=5)
        
        # Execute and output frame
        button_frame = ctk.CTkFrame(main_frame)
        button_frame.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkButton(
            button_frame,
            text="Execute Command",
            command=self.execute_command,
            font=("Arial", 14, "bold"),
            height=40
        ).pack(side="left", padx=5, expand=True, fill="x")
        
        ctk.CTkButton(
            button_frame,
            text="Clear Output",
            command=self.clear_output,
            height=40
        ).pack(side="left", padx=5)
        
        # Output area
        output_label_frame = ctk.CTkFrame(main_frame)
        output_label_frame.pack(fill="x", padx=10, pady=(5, 0))
        ctk.CTkLabel(output_label_frame, text="Output:", font=("Arial", 12, "bold")).pack(anchor="w", padx=5)
        
        self.output_text = ctk.CTkTextbox(main_frame, height=150)
        self.output_text.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
    def on_command_change(self, choice):
        """Handle command type change"""
        # Show/hide output file based on command
        if choice == "gdalinfo":
            self.output_frame.pack_forget()
        else:
            self.output_frame.pack(fill="x", padx=10, pady=5, after=self.input_entry.master)
        
        # Recreate options
        self.create_options()
        
    def create_options(self):
        """Create option widgets based on selected command"""
        # Clear existing options
        for widget in self.options_frame.winfo_children():
            widget.destroy()
        
        self.option_vars = {}
        command = self.command_type.get()
        
        ctk.CTkLabel(
            self.options_frame, 
            text=f"Options for {command}:", 
            font=("Arial", 14, "bold")
        ).pack(anchor="w", pady=(0, 10))
        
        if command == "gdalinfo":
            self.create_gdalinfo_options()
        elif command == "gdal_translate":
            self.create_gdal_translate_options()
        elif command == "gdalwarp":
            self.create_gdalwarp_options()
        elif command == "ogr2ogr":
            self.create_ogr2ogr_options()
        elif command == "gdaldem":
            self.create_gdaldem_options()
    
    def create_gdalinfo_options(self):
        """Options for gdalinfo command"""
        self.option_vars['mm'] = ctk.BooleanVar()
        ctk.CTkCheckBox(
            self.options_frame, 
            text="Show min/max values (-mm)",
            variable=self.option_vars['mm']
        ).pack(anchor="w", padx=10, pady=2)
        
        self.option_vars['stats'] = ctk.BooleanVar()
        ctk.CTkCheckBox(
            self.options_frame, 
            text="Show statistics (-stats)",
            variable=self.option_vars['stats']
        ).pack(anchor="w", padx=10, pady=2)
        
        self.option_vars['approx_stats'] = ctk.BooleanVar()
        ctk.CTkCheckBox(
            self.options_frame, 
            text="Show approximate statistics (-approx_stats)",
            variable=self.option_vars['approx_stats']
        ).pack(anchor="w", padx=10, pady=2)
        
        self.option_vars['hist'] = ctk.BooleanVar()
        ctk.CTkCheckBox(
            self.options_frame, 
            text="Show histogram (-hist)",
            variable=self.option_vars['hist']
        ).pack(anchor="w", padx=10, pady=2)
        
        self.option_vars['nogcp'] = ctk.BooleanVar()
        ctk.CTkCheckBox(
            self.options_frame, 
            text="Suppress GCP info (-nogcp)",
            variable=self.option_vars['nogcp']
        ).pack(anchor="w", padx=10, pady=2)
        
        self.option_vars['nomd'] = ctk.BooleanVar()
        ctk.CTkCheckBox(
            self.options_frame, 
            text="Suppress metadata (-nomd)",
            variable=self.option_vars['nomd']
        ).pack(anchor="w", padx=10, pady=2)
    
    def create_gdal_translate_options(self):
        """Options for gdal_translate command"""
        # Output format
        format_frame = ctk.CTkFrame(self.options_frame)
        format_frame.pack(fill="x", padx=10, pady=5)
        ctk.CTkLabel(format_frame, text="Output Format:").pack(side="left", padx=5)
        self.option_vars['of'] = ctk.StringVar(value="GTiff")
        ctk.CTkOptionMenu(
            format_frame,
            values=["GTiff", "PNG", "JPEG", "HFA", "VRT", "MEM", "NetCDF"],
            variable=self.option_vars['of']
        ).pack(side="left", padx=5)
        
        # Compression
        self.option_vars['compress'] = ctk.BooleanVar()
        compress_cb = ctk.CTkCheckBox(
            self.options_frame, 
            text="Compression",
            variable=self.option_vars['compress']
        )
        compress_cb.pack(anchor="w", padx=10, pady=2)
        
        compress_frame = ctk.CTkFrame(self.options_frame)
        compress_frame.pack(fill="x", padx=30, pady=2)
        ctk.CTkLabel(compress_frame, text="Type:").pack(side="left", padx=5)
        self.option_vars['compress_type'] = ctk.StringVar(value="LZW")
        ctk.CTkOptionMenu(
            compress_frame,
            values=["LZW", "DEFLATE", "PACKBITS", "JPEG", "NONE"],
            variable=self.option_vars['compress_type']
        ).pack(side="left", padx=5)
        
        # Output type
        outtype_frame = ctk.CTkFrame(self.options_frame)
        outtype_frame.pack(fill="x", padx=10, pady=5)
        ctk.CTkLabel(outtype_frame, text="Output Type:").pack(side="left", padx=5)
        self.option_vars['ot'] = ctk.StringVar(value="")
        ctk.CTkOptionMenu(
            outtype_frame,
            values=["", "Byte", "Int16", "UInt16", "Int32", "UInt32", "Float32", "Float64"],
            variable=self.option_vars['ot']
        ).pack(side="left", padx=5)
        
        # Bands
        band_frame = ctk.CTkFrame(self.options_frame)
        band_frame.pack(fill="x", padx=10, pady=5)
        ctk.CTkLabel(band_frame, text="Bands (comma-separated, e.g., 1,2,3):").pack(side="left", padx=5)
        self.option_vars['bands'] = ctk.StringVar()
        ctk.CTkEntry(band_frame, textvariable=self.option_vars['bands'], width=150).pack(side="left", padx=5)
    
    def create_gdalwarp_options(self):
        """Options for gdalwarp command"""
        # Target SRS
        srs_frame = ctk.CTkFrame(self.options_frame)
        srs_frame.pack(fill="x", padx=10, pady=5)
        ctk.CTkLabel(srs_frame, text="Target SRS (e.g., EPSG:4326):").pack(side="left", padx=5)
        self.option_vars['t_srs'] = ctk.StringVar()
        ctk.CTkEntry(srs_frame, textvariable=self.option_vars['t_srs'], width=200).pack(side="left", padx=5)
        
        # Source SRS
        s_srs_frame = ctk.CTkFrame(self.options_frame)
        s_srs_frame.pack(fill="x", padx=10, pady=5)
        ctk.CTkLabel(s_srs_frame, text="Source SRS (optional):").pack(side="left", padx=5)
        self.option_vars['s_srs'] = ctk.StringVar()
        ctk.CTkEntry(s_srs_frame, textvariable=self.option_vars['s_srs'], width=200).pack(side="left", padx=5)
        
        # Resampling method
        resample_frame = ctk.CTkFrame(self.options_frame)
        resample_frame.pack(fill="x", padx=10, pady=5)
        ctk.CTkLabel(resample_frame, text="Resampling:").pack(side="left", padx=5)
        self.option_vars['r'] = ctk.StringVar(value="near")
        ctk.CTkOptionMenu(
            resample_frame,
            values=["near", "bilinear", "cubic", "cubicspline", "lanczos", "average"],
            variable=self.option_vars['r']
        ).pack(side="left", padx=5)
        
        # Output format
        format_frame = ctk.CTkFrame(self.options_frame)
        format_frame.pack(fill="x", padx=10, pady=5)
        ctk.CTkLabel(format_frame, text="Output Format:").pack(side="left", padx=5)
        self.option_vars['of'] = ctk.StringVar(value="GTiff")
        ctk.CTkOptionMenu(
            format_frame,
            values=["GTiff", "PNG", "JPEG", "VRT", "NetCDF"],
            variable=self.option_vars['of']
        ).pack(side="left", padx=5)
        
        # Target resolution
        res_frame = ctk.CTkFrame(self.options_frame)
        res_frame.pack(fill="x", padx=10, pady=5)
        ctk.CTkLabel(res_frame, text="Target Resolution (x y):").pack(side="left", padx=5)
        self.option_vars['tr'] = ctk.StringVar()
        ctk.CTkEntry(res_frame, textvariable=self.option_vars['tr'], width=150).pack(side="left", padx=5)
    
    def create_ogr2ogr_options(self):
        """Options for ogr2ogr command"""
        # Output format
        format_frame = ctk.CTkFrame(self.options_frame)
        format_frame.pack(fill="x", padx=10, pady=5)
        ctk.CTkLabel(format_frame, text="Output Format:").pack(side="left", padx=5)
        self.option_vars['f'] = ctk.StringVar(value="ESRI Shapefile")
        ctk.CTkOptionMenu(
            format_frame,
            values=["ESRI Shapefile", "GeoJSON", "GPKG", "KML", "CSV", "GML"],
            variable=self.option_vars['f']
        ).pack(side="left", padx=5)
        
        # Target SRS
        srs_frame = ctk.CTkFrame(self.options_frame)
        srs_frame.pack(fill="x", padx=10, pady=5)
        ctk.CTkLabel(srs_frame, text="Target SRS (e.g., EPSG:4326):").pack(side="left", padx=5)
        self.option_vars['t_srs'] = ctk.StringVar()
        ctk.CTkEntry(srs_frame, textvariable=self.option_vars['t_srs'], width=200).pack(side="left", padx=5)
        
        # Source SRS
        s_srs_frame = ctk.CTkFrame(self.options_frame)
        s_srs_frame.pack(fill="x", padx=10, pady=5)
        ctk.CTkLabel(s_srs_frame, text="Source SRS (optional):").pack(side="left", padx=5)
        self.option_vars['s_srs'] = ctk.StringVar()
        ctk.CTkEntry(s_srs_frame, textvariable=self.option_vars['s_srs'], width=200).pack(side="left", padx=5)
        
        # SQL query
        sql_frame = ctk.CTkFrame(self.options_frame)
        sql_frame.pack(fill="x", padx=10, pady=5)
        ctk.CTkLabel(sql_frame, text="SQL Query (optional):").pack(anchor="w", padx=5)
        self.option_vars['sql'] = ctk.StringVar()
        ctk.CTkEntry(sql_frame, textvariable=self.option_vars['sql'], width=500).pack(fill="x", padx=5, pady=2)
        
        # Overwrite option
        self.option_vars['overwrite'] = ctk.BooleanVar()
        ctk.CTkCheckBox(
            self.options_frame, 
            text="Overwrite output file",
            variable=self.option_vars['overwrite']
        ).pack(anchor="w", padx=10, pady=2)
    
    def create_gdaldem_options(self):
        """Options for gdaldem command"""
        # Processing mode
        mode_frame = ctk.CTkFrame(self.options_frame)
        mode_frame.pack(fill="x", padx=10, pady=5)
        ctk.CTkLabel(mode_frame, text="Processing Mode:").pack(side="left", padx=5)
        self.option_vars['mode'] = ctk.StringVar(value="hillshade")
        ctk.CTkOptionMenu(
            mode_frame,
            values=["hillshade", "slope", "aspect", "color-relief", "TRI", "TPI", "roughness"],
            variable=self.option_vars['mode']
        ).pack(side="left", padx=5)
        
        # Output format
        format_frame = ctk.CTkFrame(self.options_frame)
        format_frame.pack(fill="x", padx=10, pady=5)
        ctk.CTkLabel(format_frame, text="Output Format:").pack(side="left", padx=5)
        self.option_vars['of'] = ctk.StringVar(value="GTiff")
        ctk.CTkOptionMenu(
            format_frame,
            values=["GTiff", "PNG", "JPEG"],
            variable=self.option_vars['of']
        ).pack(side="left", padx=5)
        
        # Altitude (for hillshade)
        alt_frame = ctk.CTkFrame(self.options_frame)
        alt_frame.pack(fill="x", padx=10, pady=5)
        ctk.CTkLabel(alt_frame, text="Altitude (degrees, hillshade only):").pack(side="left", padx=5)
        self.option_vars['altitude'] = ctk.StringVar(value="45")
        ctk.CTkEntry(alt_frame, textvariable=self.option_vars['altitude'], width=100).pack(side="left", padx=5)
        
        # Azimuth (for hillshade)
        az_frame = ctk.CTkFrame(self.options_frame)
        az_frame.pack(fill="x", padx=10, pady=5)
        ctk.CTkLabel(az_frame, text="Azimuth (degrees, hillshade only):").pack(side="left", padx=5)
        self.option_vars['azimuth'] = ctk.StringVar(value="315")
        ctk.CTkEntry(az_frame, textvariable=self.option_vars['azimuth'], width=100).pack(side="left", padx=5)
    
    def browse_input_file(self):
        """Browse for input file"""
        filename = filedialog.askopenfilename(
            title="Select Input File",
            filetypes=[
                ("All Files", "*.*"),
                ("GeoTIFF", "*.tif *.tiff"),
                ("Shapefile", "*.shp"),
                ("GeoJSON", "*.geojson *.json"),
                ("Raster", "*.img *.nc *.hdf")
            ]
        )
        if filename:
            self.input_file.set(filename)
    
    def browse_output_file(self):
        """Browse for output file"""
        filename = filedialog.asksaveasfilename(
            title="Select Output File",
            filetypes=[
                ("GeoTIFF", "*.tif"),
                ("Shapefile", "*.shp"),
                ("GeoJSON", "*.geojson"),
                ("PNG", "*.png"),
                ("JPEG", "*.jpg")
            ]
        )
        if filename:
            self.output_file.set(filename)
    
    def build_command(self):
        """Build the GDAL command based on current settings"""
        command = self.command_type.get()
        cmd_parts = [command]
        
        if command == "gdalinfo":
            if self.option_vars.get('mm', ctk.BooleanVar()).get():
                cmd_parts.append("-mm")
            if self.option_vars.get('stats', ctk.BooleanVar()).get():
                cmd_parts.append("-stats")
            if self.option_vars.get('approx_stats', ctk.BooleanVar()).get():
                cmd_parts.append("-approx_stats")
            if self.option_vars.get('hist', ctk.BooleanVar()).get():
                cmd_parts.append("-hist")
            if self.option_vars.get('nogcp', ctk.BooleanVar()).get():
                cmd_parts.append("-nogcp")
            if self.option_vars.get('nomd', ctk.BooleanVar()).get():
                cmd_parts.append("-nomd")
            
            if self.input_file.get():
                cmd_parts.append(f'"{self.input_file.get()}"')
        
        elif command == "gdal_translate":
            of = self.option_vars.get('of', ctk.StringVar()).get()
            if of:
                cmd_parts.extend(["-of", of])
            
            if self.option_vars.get('compress', ctk.BooleanVar()).get():
                compress_type = self.option_vars.get('compress_type', ctk.StringVar()).get()
                cmd_parts.extend(["-co", f"COMPRESS={compress_type}"])
            
            ot = self.option_vars.get('ot', ctk.StringVar()).get()
            if ot:
                cmd_parts.extend(["-ot", ot])
            
            bands = self.option_vars.get('bands', ctk.StringVar()).get()
            if bands:
                for band in bands.split(','):
                    cmd_parts.extend(["-b", band.strip()])
            
            if self.input_file.get():
                cmd_parts.append(f'"{self.input_file.get()}"')
            if self.output_file.get():
                cmd_parts.append(f'"{self.output_file.get()}"')
        
        elif command == "gdalwarp":
            t_srs = self.option_vars.get('t_srs', ctk.StringVar()).get()
            if t_srs:
                cmd_parts.extend(["-t_srs", t_srs])
            
            s_srs = self.option_vars.get('s_srs', ctk.StringVar()).get()
            if s_srs:
                cmd_parts.extend(["-s_srs", s_srs])
            
            r = self.option_vars.get('r', ctk.StringVar()).get()
            if r:
                cmd_parts.extend(["-r", r])
            
            of = self.option_vars.get('of', ctk.StringVar()).get()
            if of:
                cmd_parts.extend(["-of", of])
            
            tr = self.option_vars.get('tr', ctk.StringVar()).get()
            if tr:
                tr_parts = tr.split()
                if len(tr_parts) == 2:
                    cmd_parts.extend(["-tr"] + tr_parts)
            
            if self.input_file.get():
                cmd_parts.append(f'"{self.input_file.get()}"')
            if self.output_file.get():
                cmd_parts.append(f'"{self.output_file.get()}"')
        
        elif command == "ogr2ogr":
            f = self.option_vars.get('f', ctk.StringVar()).get()
            if f:
                cmd_parts.extend(["-f", f'"{f}"'])
            
            if self.output_file.get():
                cmd_parts.append(f'"{self.output_file.get()}"')
            if self.input_file.get():
                cmd_parts.append(f'"{self.input_file.get()}"')
            
            t_srs = self.option_vars.get('t_srs', ctk.StringVar()).get()
            if t_srs:
                cmd_parts.extend(["-t_srs", t_srs])
            
            s_srs = self.option_vars.get('s_srs', ctk.StringVar()).get()
            if s_srs:
                cmd_parts.extend(["-s_srs", s_srs])
            
            sql = self.option_vars.get('sql', ctk.StringVar()).get()
            if sql:
                cmd_parts.extend(["-sql", f'"{sql}"'])
            
            if self.option_vars.get('overwrite', ctk.BooleanVar()).get():
                cmd_parts.append("-overwrite")
        
        elif command == "gdaldem":
            mode = self.option_vars.get('mode', ctk.StringVar()).get()
            if mode:
                cmd_parts.append(mode)
            
            if self.input_file.get():
                cmd_parts.append(f'"{self.input_file.get()}"')
            if self.output_file.get():
                cmd_parts.append(f'"{self.output_file.get()}"')
            
            of = self.option_vars.get('of', ctk.StringVar()).get()
            if of:
                cmd_parts.extend(["-of", of])
            
            if mode == "hillshade":
                altitude = self.option_vars.get('altitude', ctk.StringVar()).get()
                if altitude:
                    cmd_parts.extend(["-alt", altitude])
                
                azimuth = self.option_vars.get('azimuth', ctk.StringVar()).get()
                if azimuth:
                    cmd_parts.extend(["-az", azimuth])
        
        return " ".join(cmd_parts)
    
    def update_command_preview(self):
        """Update the command preview"""
        command = self.build_command()
        self.command_preview.delete("1.0", "end")
        self.command_preview.insert("1.0", command)
    
    def execute_command(self):
        """Execute the built command"""
        command = self.build_command()
        
        if not self.input_file.get():
            messagebox.showerror("Error", "Please select an input file")
            return
        
        if self.command_type.get() != "gdalinfo" and not self.output_file.get():
            messagebox.showerror("Error", "Please select an output file")
            return
        
        self.output_text.insert("end", f"Executing: {command}\n\n")
        self.output_text.see("end")
        
        # Run command in a thread to avoid blocking UI
        thread = threading.Thread(target=self.run_command, args=(command,))
        thread.daemon = True
        thread.start()
    
    def run_command(self, command):
        """Run the command in a subprocess"""
        try:
            # Execute command
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )
            
            # Display output
            self.after(0, self.display_output, result.stdout, result.stderr, result.returncode)
            
        except subprocess.TimeoutExpired:
            self.after(0, self.display_error, "Command timed out after 5 minutes")
        except Exception as e:
            self.after(0, self.display_error, str(e))
    
    def display_output(self, stdout, stderr, returncode):
        """Display command output"""
        if stdout:
            self.output_text.insert("end", "Output:\n")
            self.output_text.insert("end", stdout + "\n")
        
        if stderr:
            self.output_text.insert("end", "Errors/Warnings:\n")
            self.output_text.insert("end", stderr + "\n")
        
        if returncode == 0:
            self.output_text.insert("end", "\n✓ Command completed successfully!\n\n")
        else:
            self.output_text.insert("end", f"\n✗ Command failed with return code {returncode}\n\n")
        
        self.output_text.see("end")
    
    def display_error(self, error_msg):
        """Display error message"""
        self.output_text.insert("end", f"Error: {error_msg}\n\n")
        self.output_text.see("end")
    
    def clear_output(self):
        """Clear the output text"""
        self.output_text.delete("1.0", "end")


if __name__ == "__main__":
    app = GDALCommandBuilder()
    app.mainloop()
