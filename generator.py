import pandas as pd  # Library for reading Excel files
from PIL import Image, ImageDraw, ImageFont  # Libraries for image manipulation (Pillow)
import os  # Library for interacting with the operating system (creating folders)
import re  # Library for Regular Expressions (used to clean text)
import tkinter as tk  # Library for creating the popup windows
from tkinter import filedialog, simpledialog, messagebox  # Specific tools for file selection and alerts

# --- CONFIGURATION SETTINGS ---

# Font settings
FONT_PATH = "BRITANIC.TTF"   # The filename of the font to use
NAME_FONT_SIZE = 70          # Size of the participant name
THEME_FONT_SIZE = 30         # Size of the theme text (only for winners)

# Coordinates (Where to write on the image)
NAME_X = 960                 # Horizontal center point for the Name
NAME_Y = 450                 # Vertical position for the Name
NAME_COLOR = (0, 0, 0)   # Text color (Red, Green, Blue)

THEME_X = 960                # Horizontal center point for the Theme
THEME_Y = 710                # Vertical position for the Theme
THEME_COLOR = (0, 0, 0)      # Text color (Black)

def clean_filename(text):
    """
    Function to remove bad characters from folder names.
    Windows does not allow < > : " / \ | ? * in folder names.
    """
    # Replace invalid characters with an empty string and strip whitespace
    return re.sub(r'[<>:"/\\|?*]', '', str(text)).strip()

def process_data():
    """
    Main function to read Excel, process images, and save files.
    """
    print("--- STARTING CERTIFICATE GENERATOR ---")
    
    # Initialize tkinter but hide the main small window
    root = tk.Tk()
    root.withdraw()
    
    # 1. Select Excel File
    print("Select Excel file...")
    # Open a file explorer popup to select the .xlsx file
    excel_path = filedialog.askopenfilename(title="Select Excel File", filetypes=[("Excel", "*.xlsx")])
    if not excel_path: return  # If user cancels, stop the script

    # 2. Select Template Image
    print("Select Template image...")
    # Open a file explorer popup to select the image file
    template_path = filedialog.askopenfilename(title="Select Template Image", filetypes=[("Images", "*.png;*.jpg")])
    if not template_path: return  # If user cancels, stop the script

    # 3. Ask for Certificate Mode (Winner vs Participation)
    # This determines if we print the 'Theme' or not
    mode = simpledialog.askstring("Mode", "Type 'winner' or 'participation':").lower().strip()

    # 4. Read the Excel File
    try:
        df = pd.read_excel(excel_path) # Load data into a Pandas DataFrame
        df.columns = df.columns.str.strip() # Clean column headers (remove hidden spaces)
        print(f"Successfully loaded {len(df)} teams.")
    except Exception as e:
        # Show an error popup if Excel is unreadable
        messagebox.showerror("Error", f"Could not read Excel: {e}")
        return

    # 5. Start Processing Loop
    total_generated = 0 # Counter for success
    
    # Iterate through every row (Team) in the Excel file
    for index, row in df.iterrows():
        # Get the Team Name. If missing, call it 'Unknown Team'
        raw_team_name = str(row.get('Team Name', 'Unknown Team')).strip()
        
        # Clean the name to ensure valid folder creation (Removes '?')
        team_name = clean_filename(raw_team_name)
        
        # Get the Theme (Only used if mode is 'winner')
        theme = "Not Yet Decided"
        # Check different possible column names for Theme
        if 'Theme' in df.columns:
            theme = str(row['Theme']).strip()
        elif 'Choose Your Theme' in df.columns:
            theme = str(row['Choose Your Theme']).strip()
        
        # Create the Output Directory
        # Format: Output_Certificates/TeamName/
        team_folder = os.path.join("Output_Certificates", team_name)
        os.makedirs(team_folder, exist_ok=True) # Create folder if it doesn't exist
        
        print(f"\nProcessing Team [{index+1}/{len(df)}]: {team_name}...")

        # Create a list to hold all members of this team
        members = []
        
        # Helper function to grab name/email from columns safely
        def add_member(name_col):
            # Check if column exists AND the cell is not empty
            if name_col in df.columns and pd.notna(row[name_col]):
                # Add the name to our list
                members.append(row[name_col])

        # Add all possible members using your specific column headers
        add_member('Team Leader Name')
        add_member('2nd Participant Name')
        add_member('3rd Participant Name')
        add_member('4th Participant Name')
        add_member('5th Participant Name')
        add_member('6th Participant Name')

        # Generate a certificate for every member found in the list
        for name in members:
            # FORMAT NAME: Title Case (e.g., "kotla anirudh" -> "Kotla Anirudh")
            name = str(name).strip().title()
            
            try:
                # Open the template image
                img = Image.open(template_path)
                draw = ImageDraw.Draw(img) # Create a drawing object
                
                # Load Fonts
                try:
                    # Try to load the custom Britanic font
                    font_name = ImageFont.truetype(FONT_PATH, NAME_FONT_SIZE)
                    font_theme = ImageFont.truetype(FONT_PATH, THEME_FONT_SIZE)
                except:
                    # Fallback to default computer font if Britanic is missing
                    if total_generated == 0:
                        print("Warning: Font file not found, using default.")
                    font_name = ImageFont.load_default()
                    font_theme = ImageFont.load_default()

                # --- DRAWING THE NAME ---
                # Get image dimensions (Width, Height)
                W, H = img.size
                # Calculate the width of the text to center it
                bbox = draw.textbbox((0, 0), name, font=font_name)
                w_text = bbox[2] - bbox[0]
                # Draw the text at the calculated center X and fixed Y
                draw.text(((W - w_text) / 2, NAME_Y), name, fill=NAME_COLOR, font=font_name)

                # --- DRAWING THE THEME (Only if Winner) ---
                if mode == 'winner' and theme and theme != "Not Yet Decided":
                    bbox_theme = draw.textbbox((0, 0), theme, font=font_theme)
                    w_theme = bbox_theme[2] - bbox_theme[0]
                    draw.text(((W - w_theme) / 2, THEME_Y), theme, fill=THEME_COLOR, font=font_theme)

                # --- SAVING THE FILE ---
                # Construct the full filename: Output_Certificates/TeamName/Name.png
                save_path = os.path.join(team_folder, f"{clean_filename(name)}.png")
                img.save(save_path) # Save image to disk
                print(f"  -> Generated: {clean_filename(name)}.png")
                
                total_generated += 1 # Increment counter

            except Exception as e:
                print(f"  -> Error creating image for {name}: {e}")

    # Finished! Show a popup summary.
    messagebox.showinfo("Done", f"Batch Process Complete!\nGenerated {total_generated} certificates.")

# Standard Python boilerplate to run the function
if __name__ == "__main__":
    process_data()