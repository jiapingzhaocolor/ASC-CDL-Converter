import tkinter as tk
from tkinter import filedialog, messagebox
import re


class EDLtoCDLConverter:
    def __init__(self, root):
        self.root = root
        self.root.title("EDL to CDL Converter")
        self.root.geometry("600x250")
        
        self.input_path = ""
        self.output_path = ""
        
        # Create UI
        self.create_ui()
    
    def create_ui(self):
        # Input file section
        input_frame = tk.Frame(self.root)
        input_frame.pack(pady=10, padx=20, fill=tk.X)
        
        self.input_button = tk.Button(
            input_frame, 
            text="input file path",
            width=20,
            command=self.select_input_file
        )
        self.input_button.pack(side=tk.LEFT, padx=(0, 10))
        
        self.input_label = tk.Label(input_frame, text="No input file selected")
        self.input_label.pack(side=tk.LEFT)
        
        # Output file section
        output_frame = tk.Frame(self.root)
        output_frame.pack(pady=10, padx=20, fill=tk.X)
        
        self.output_button = tk.Button(
            output_frame,
            text="output file path",
            width=20,
            command=self.select_output_file
        )
        self.output_button.pack(side=tk.LEFT, padx=(0, 10))
        
        self.output_label = tk.Label(output_frame, text="No output path selected")
        self.output_label.pack(side=tk.LEFT)
        
        # Process button
        self.process_button = tk.Button(
            self.root,
            text="Convert EDL to CDL",
            width=25,
            height=2,
            state=tk.DISABLED,
            command=self.convert_edl_to_cdl
        )
        self.process_button.pack(pady=20)
    
    def select_input_file(self):
        filepath = filedialog.askopenfilename(
            title="Select Input EDL File",
            filetypes=[("EDL Files", "*.edl"), ("All Files", "*.*")]
        )
        if filepath:
            self.input_path = filepath
            self.input_label.config(text=f"Input: {filepath}")
            self.check_ready_to_process()
    
    def select_output_file(self):
        filepath = filedialog.asksaveasfilename(
            title="Select Output CDL Path",
            defaultextension=".cdl",
            filetypes=[("CDL Files", "*.cdl"), ("All Files", "*.*")]
        )
        if filepath:
            self.output_path = filepath
            self.output_label.config(text=f"Output: {filepath}")
            self.check_ready_to_process()
    
    def check_ready_to_process(self):
        if self.input_path and self.output_path:
            self.process_button.config(state=tk.NORMAL)
        else:
            self.process_button.config(state=tk.DISABLED)
    
    def convert_edl_to_cdl(self):
        try:
            # Read the EDL file
            with open(self.input_path, 'r') as file:
                content = file.read()
            
            # Parse ASC_SOP and ASC_SAT values
            slope = [0.0, 0.0, 0.0]
            offset = [0.0, 0.0, 0.0]
            power = [0.0, 0.0, 0.0]
            saturation = 1.0
            
            # Find ASC_SOP line
            lines = content.split('\n')
            for line in lines:
                if '*ASC_SOP' in line:
                    # Extract the three triplets from the line
                    sop_data = line.replace('*ASC_SOP ', '').strip()
                    # Find all values within parentheses
                    matches = re.findall(r'\(([^)]+)\)', sop_data)
                    
                    if len(matches) >= 3:
                        # First triplet is Slope
                        slope = [float(x) for x in matches[0].split()]
                        # Second triplet is Offset
                        offset = [float(x) for x in matches[1].split()]
                        # Third triplet is Power
                        power = [float(x) for x in matches[2].split()]
                
                if '*ASC_SAT' in line:
                    sat_value = line.replace('*ASC_SAT', '').strip()
                    saturation = float(sat_value)
            
            # Generate CDL XML
            cdl_content = '<?xml version="1.0" encoding="UTF-8"?> \n'
            cdl_content += '<!-- ASC CDL --> \n'
            cdl_content += '<ColorDecisionList xmlns="urn:ASC:CDL:v1.01">\n'
            cdl_content += '\t<InputDescription> </InputDescription>\n'
            cdl_content += '\t<ColorDecision>\n'
            cdl_content += '\t\t<ColorCorrection>\n'
            cdl_content += '\t\t\t<SOPNode>\n'
            cdl_content += '\t\t\t\t<Description> </Description>\n'
            cdl_content += f'\t\t\t\t<Slope> {slope[0]} {slope[1]} {slope[2]} </Slope>\n'
            cdl_content += f'\t\t\t\t<Offset> {offset[0]} {offset[1]} {offset[2]} </Offset>\n'
            cdl_content += f'\t\t\t\t<Power> {power[0]} {power[1]} {power[2]} </Power>\n'
            cdl_content += '\t\t\t</SOPNode>\n'
            cdl_content += '\t\t\t<SatNode>\n'
            cdl_content += f'\t\t\t\t<Saturation> {saturation} </Saturation>\n'
            cdl_content += '\t\t\t</SatNode>\n'
            cdl_content += '\t\t</ColorCorrection>\n'
            cdl_content += '\t</ColorDecision>\n'
            cdl_content += '</ColorDecisionList>'
            
            # Write the CDL file
            with open(self.output_path, 'w') as output_file:
                output_file.write(cdl_content)
            
            messagebox.showinfo("Success", f"Conversion completed successfully!\nCDL file saved to: {self.output_path}")
            print("Conversion completed successfully!")
            print(f"CDL file saved to: {self.output_path}")
            
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
            print(f"Error: {str(e)}")


if __name__ == "__main__":
    root = tk.Tk()
    app = EDLtoCDLConverter(root)
    root.mainloop()