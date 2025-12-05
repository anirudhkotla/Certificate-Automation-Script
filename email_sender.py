import pandas as pd  # Data processing
import os  # File system access
import smtplib  # Sending emails
import re  # Text cleaning
from email.message import EmailMessage  # Constructing email format
import tkinter as tk  # GUI
from tkinter import filedialog, simpledialog, messagebox  # Popups

def clean_filename(text):
    """Must match the logic in the generator to find folders correctly."""
    return re.sub(r'[<>:"/\\|?*]', '', str(text)).strip()

def get_credentials():
    """Popup to securely ask for Gmail App Password."""
    root = tk.Tk()
    root.withdraw()
    email = simpledialog.askstring("Login", "Enter your GMAIL Address:")
    # 'show=*' hides the password characters
    password = simpledialog.askstring("Login", "Enter your Google APP Password:", show='*')
    return email, password

def send_team_email(sender, password, leader_email, leader_name, team_name, folder_path, mode):
    """
    Sends ONE email to the Team Leader with ALL team certificates attached.
    """
    msg = EmailMessage()
    msg['Subject'] = f'Hacknovate 2025 - {mode.capitalize()} Certificates for Team {team_name}'
    msg['From'] = sender
    msg['To'] = leader_email
    
    # Email Body
    body = f"""Hello {leader_name},

Congratulations to team "{team_name}"! 

Attached please find the {mode} certificates for all your team members.
Please distribute them accordingly.

Best Regards,
Hacknovate Organizing Team"""
    
    msg.set_content(body)

    # --- ATTACHMENT LOGIC ---
    files_attached = 0
    
    # Check if the team folder exists
    if os.path.exists(folder_path):
        # Loop through every file in the team's folder
        for filename in os.listdir(folder_path):
            if filename.lower().endswith(('.png', '.jpg')):
                file_path = os.path.join(folder_path, filename)
                
                # Open the file and attach it
                with open(file_path, 'rb') as f:
                    file_data = f.read()
                    msg.add_attachment(file_data, maintype='image', subtype='png', filename=filename)
                files_attached += 1
    else:
        print(f"  [ERROR] Folder not found: {folder_path}")
        return

    # Don't send empty emails
    if files_attached == 0:
        print(f"  [SKIP] No certificates found in {folder_path}")
        return

    # --- SENDING LOGIC ---
    try:
        # Connect to Gmail Server
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
            smtp.login(sender, password) # Login
            smtp.send_message(msg) # Send
        print(f"  [SENT] Email sent to Leader: {leader_email} ({files_attached} attachments)")
    except Exception as e:
        print(f"  [FAILED] Could not send to {leader_email}: {e}")

def process_emails():
    print("--- STARTING EMAIL SENDER ---")
    
    root = tk.Tk()
    root.withdraw()
    
    # 1. Select Files
    print("Select Excel file...")
    excel_path = filedialog.askopenfilename(title="Select Excel File", filetypes=[("Excel", "*.xlsx")])
    if not excel_path: return

    # 2. Get Login Details
    sender_email, sender_password = get_credentials()
    if not sender_email or not sender_password: return

    # 3. Ask Mode (just for the email subject line)
    mode = simpledialog.askstring("Mode", "Type 'winner' or 'participation':").lower().strip()

    # 4. Read Excel
    try:
        df = pd.read_excel(excel_path)
        df.columns = df.columns.str.strip()
    except Exception as e:
        messagebox.showerror("Error", f"Could not read Excel: {e}")
        return

    # 5. Loop through Teams
    count = 0
    for index, row in df.iterrows():
        # Get Team Name and clean it (to find the folder)
        raw_team_name = str(row.get('Team Name', 'Unknown Team')).strip()
        team_name = clean_filename(raw_team_name)
        
        # Get Team Leader Details
        leader_name = str(row.get('Team Leader Name', 'Leader')).strip().title()
        leader_email = str(row.get('Team Leader Email', '')).strip()

        # Define where the certificates are located
        team_folder_path = os.path.join("Output_Certificates", team_name)

        print(f"\nProcessing Team: {team_name}...")
        
        # Validate Email
        if leader_email and "@" in leader_email:
            # Send the email with attachments
            send_team_email(sender_email, sender_password, leader_email, leader_name, raw_team_name, team_folder_path, mode)
            count += 1
        else:
            print(f"  [SKIP] No valid email found for Team Leader of {team_name}")

    messagebox.showinfo("Done", f"Email Process Complete!\nSent emails to {count} Team Leaders.")

if __name__ == "__main__":
    process_emails()