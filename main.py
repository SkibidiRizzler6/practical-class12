import os
import time
import random
from datetime import datetime, timedelta
import threading
import sys
from termcolor import colored,cprint

HOSPITAL_NAME = "San Jose St. Bonaventure Hospital"

DEPARTMENTS = {}
current_dept = None

with open("data/departments.txt", "r") as f:
    for line in f:
        line = line.strip()

        if not line:
            continue

        if line.startswith("[") and line.endswith("]"):
            current_dept = line[1:-1]
            DEPARTMENTS[current_dept] = []
        else:
            DEPARTMENTS[current_dept].append(line)

PATIENTS = []
current_patient = {}


with open("data/patients.txt", "r") as f:
    for line in f:
        line = line.strip()
        if not line:
            if current_patient:
                PATIENTS.append(current_patient)
                current_patient = {}
            continue
        if line.startswith("[") and line.endswith("]"):
            current_patient["name"] = line[1:-1]
        else:
            key, value = line.split("=", 1)
            if key == "balance":
                value = int(value)
            current_patient[key] = value
    if current_patient:
        PATIENTS.append(current_patient)


PROCEDURES = {}
with open("data/procedures.txt", "r") as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        name, rate = line.split("=", 1)
        PROCEDURES[name] = float(rate)


HOSPITAL_CODES = []
with open("data/hospital_codes.txt", "r") as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        code, color, desc = line.split("|")
        HOSPITAL_CODES.append({"code": code, "color": color, "desc": desc})



alert_active = False
alert_lock = threading.Lock()
alert_triggered = False
current_alert = None

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def print_header(border_color="cyan", code_alert=None):
    clear_screen()
    width = 80
    if code_alert:
        border_char = "█"
        cprint(border_char * width, code_alert["color"], attrs=['bold'])
        cprint(f" ⚠️  {code_alert['code'].upper()} - {code_alert['desc']} ⚠️ ".center(width), code_alert["color"], attrs=['bold', 'reverse'])
        cprint(border_char * width, code_alert["color"], attrs=['bold'])
        print()
    
    cprint("═" * width, border_color)
    cprint(f"  {HOSPITAL_NAME}  ".center(width), border_color, attrs=['bold'])
    cprint("═" * width, border_color)
    print()

def print_footer():
    print()
    cprint(f"Current Date & Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", "cyan")
    cprint("Made by Soham Mukherjee", "yellow", attrs=['bold'])
    print()

def show_menu(title, options, border_color="cyan", code_alert=None):
    print_header(border_color, code_alert)
    cprint(f">>> {title} <<<", "green", attrs=['bold'])
    print()
    for idx, option in enumerate(options, 1):
        print(colored(f"  [{idx}] ", "yellow") + colored(option, "white"))
    print()
    print_footer()

def trigger_random_alert():
    global alert_active, alert_triggered, current_alert
    while True:
        time.sleep(random.randint(20, 35))  
        if not alert_active:
            alert_triggered = True
            current_alert = {
                "alert": random.choice(HOSPITAL_CODES),
                "patient": random.choice(PATIENTS)
            }

def check_and_show_alert():
    global alert_triggered, alert_active, current_alert
    if alert_triggered and not alert_active:
        alert_active = True
        alert = current_alert["alert"]
        patient = current_alert["patient"]
        

        clear_screen()
        width = 80
        
    
        print("\n" * 3)
        cprint("█" * width, alert["color"], attrs=['bold'])
        cprint("█" * width, alert["color"], attrs=['bold'])
        print()
        cprint(f"⚠️  {alert['code'].upper()} ⚠️".center(width), alert["color"], attrs=['bold', 'reverse'])
        cprint(f"{alert['desc'].upper()}".center(width), alert["color"], attrs=['bold', 'reverse'])
        print()
        cprint("█" * width, alert["color"], attrs=['bold'])
        cprint("█" * width, alert["color"], attrs=['bold'])
        print("\n")
        
        cprint(f"  Patient: {patient['name']}", "white", attrs=['bold'])
        cprint(f"  Location: Bed {patient['bed']}", "white", attrs=['bold'])
        cprint(f"  Time: {datetime.now().strftime('%H:%M:%S')}", "white", attrs=['bold'])
        print("\n")
        
        cprint("█" * width, alert["color"], attrs=['bold'])
        print("\n")
        
        input(colored(">>> Press ENTER to acknowledge emergency alert <<< ", alert["color"], attrs=['bold']))
        
        alert_triggered = False
        alert_active = False
        current_alert = None

def login():
    check_and_show_alert()
    print_header()
    cprint("🏥 Hospital Management System Login 🏥", "cyan", attrs=['bold'])
    print()
    print(colored("  [1] ", "yellow") + colored("Admin Login", "white"))
    print(colored("  [2] ", "yellow") + colored("Doctor Login", "white"))
    print(colored("  [3] ", "yellow") + colored("Patient Login", "white"))
    print(colored("  [4] ", "yellow") + colored("Exit", "white"))
    print()
    print_footer()
    
    choice = input(colored("Select login type: ", "green"))
    
    if choice == "1":
        admin_menu()
    elif choice == "2":
        doctor_dashboard()
    elif choice == "3":
        patient_menu()
    elif choice == "4":
        cprint("\nThank you for using our system! Stay healthy! 🏥", "green", attrs=['bold'])
        exit()
    else:
        cprint("\n❌ Invalid choice! Try again.", "red")
        time.sleep(2)
        login()

def admin_menu():
    while True:
        check_and_show_alert()
        options = [
            "View All Doctors",
            "View All Procedures & Mortality Rates",
            "View Surgical Schedule",
            "View Doctors On Call",
            "View Available Doctors",
            "View All Patients",
            "View Hospital Statistics",
            "Logout"
        ]
        show_menu("Admin Dashboard", options, "magenta")
        
        choice = input(colored("Enter choice: ", "green"))
        
        if choice == "1":
            view_all_doctors()
        elif choice == "2":
            view_procedures()
        elif choice == "3":
            view_surgical_schedule()
        elif choice == "4":
            view_doctors_on_call()
        elif choice == "5":
            view_available_doctors()
        elif choice == "6":
            view_all_patients_admin()
        elif choice == "7":
            view_hospital_statistics()
        elif choice == "8":
            break
        else:
            cprint("\n❌ Invalid choice!", "red")
            time.sleep(2)

def view_all_doctors():
    print_header("magenta")
    cprint("📋 All Doctors by Department", "green", attrs=['bold'])
    print()
    for dept, doctors in DEPARTMENTS.items():
        cprint(f"\n🏥 {dept} Department:", "yellow", attrs=['bold'])
        for idx, doctor in enumerate(doctors, 1):
            print(colored(f"  {idx}. ", "cyan") + colored(doctor, "white"))
    print_footer()
    input(colored("\nPress Enter to continue...", "green"))

def view_procedures():
    print_header("magenta")
    cprint("📊 Procedures & Mortality Rates", "green", attrs=['bold'])
    print()
    print(colored("Procedure", "yellow").ljust(30) + colored("Mortality Rate (%)", "yellow"))
    print("─" * 50)
    for procedure, rate in PROCEDURES.items():
        bar = "█" * int(rate * 5)
        print(colored(procedure.ljust(30), "white") + colored(f"{rate}%", "red") + f"  {bar}")
    print_footer()
    input(colored("\nPress Enter to continue...", "green"))

def view_surgical_schedule():
    print_header("magenta")
    cprint("🗓️  Surgical Schedule", "green", attrs=['bold'])
    print()
    surgeries = [
        {"time": "08:00 AM", "procedure": "Heart Bypass", "doctor": "Dr. Neil Melendez", "patient": "Steve Murphy"},
        {"time": "10:30 AM", "procedure": "Brain Surgery", "doctor": "Dr. Shaun Murphy", "patient": "Kenny"},
        {"time": "02:00 PM", "procedure": "Kidney Transplant", "doctor": "Dr. Alex Park", "patient": "Charlie"},
        {"time": "04:30 PM", "procedure": "Cesarean Section", "doctor": "Dr. Morgan Reznick", "patient": "Mia"}
    ]
    for surgery in surgeries:
        cprint(f"\n⏰ {surgery['time']}", "yellow", attrs=['bold'])
        print(colored(f"  Procedure: ", "cyan") + colored(surgery['procedure'], "white"))
        print(colored(f"  Doctor: ", "cyan") + colored(surgery['doctor'], "white"))
        print(colored(f"  Patient: ", "cyan") + colored(surgery['patient'], "white"))
    print_footer()
    input(colored("\nPress Enter to continue...", "green"))

def view_doctors_on_call():
    print_header("magenta")
    cprint("📞 Doctors On Call (Emergency)", "green", attrs=['bold'])
    print()
    on_call = ["Dr. Shaun Murphy", "Dr. Alex Park", "Dr. Audrey Lim", "Dr. Morgan Reznick", "Dr. Claire Browne"]
    for idx, doctor in enumerate(on_call, 1):
        print(colored(f"  {idx}. ", "yellow") + colored(doctor, "white") + colored(" ✓ Available", "green"))
    print_footer()
    input(colored("\nPress Enter to continue...", "green"))

def view_available_doctors():
    print_header("magenta")
    cprint("✅ Available Doctors", "green", attrs=['bold'])
    print()
    available = random.sample([doc for docs in DEPARTMENTS.values() for doc in docs], 15)
    for idx, doctor in enumerate(available, 1):
        print(colored(f"  {idx}. ", "green") + colored(doctor, "white"))
    print_footer()
    input(colored("\nPress Enter to continue...", "green"))

def view_all_patients_admin():
    print_header("magenta")
    cprint("👥 All Patients", "green", attrs=['bold'])
    print()
    for patient in PATIENTS:
        cprint(f"\n👤 {patient['name']}", "yellow", attrs=['bold'])
        print(colored(f"  Bed: ", "cyan") + colored(patient['bed'], "white"))
        print(colored(f"  Procedure: ", "cyan") + colored(patient['procedure'], "white"))
        print(colored(f"  Balance: ", "cyan") + colored(f"${patient['balance']}", "red"))
        print(colored(f"  Discharge Date: ", "cyan") + colored(patient['discharge'], "white"))
        print(colored(f"  Next of Kin: ", "cyan") + colored(patient['next_of_kin'], "white"))
        
        dnr_color = "red" if patient['dnr'] == "Yes" else "green"
        print(colored(f"  DNR: ", "cyan") + colored(patient['dnr'], dnr_color))
        
        if patient['seizure_warning'] == "Yes":
            print(colored(f"  ⚠️  Seizure Warning", "red", attrs=['bold']))
        
        if patient['allergies'] != "None":
            print(colored(f"  Allergies: ", "cyan") + colored(patient['allergies'], "yellow"))
    print_footer()
    input(colored("\nPress Enter to continue...", "green"))

def view_hospital_statistics():
    print_header("magenta")
    cprint("📈 Hospital Statistics", "green", attrs=['bold'])
    print()
    total_doctors = sum(len(docs) for docs in DEPARTMENTS.values())
    total_patients = len(PATIENTS)
    occupied_beds = len(PATIENTS)
    total_beds = 50  
    occupancy_rate = (occupied_beds / total_beds) * 100
    
    print(colored(f"Total Doctors: ", "yellow") + colored(str(total_doctors), "white", attrs=['bold']))
    print(colored(f"Total Patients: ", "yellow") + colored(str(total_patients), "white", attrs=['bold']))
    print(colored(f"Occupied Beds: ", "yellow") + colored(f"{occupied_beds}/{total_beds}", "white", attrs=['bold']))
    print(colored(f"Occupancy Rate: ", "yellow") + colored(f"{occupancy_rate:.1f}%", "white", attrs=['bold']))
    print(colored(f"Departments: ", "yellow") + colored(str(len(DEPARTMENTS)), "white", attrs=['bold']))
    print_footer()
    input(colored("\nPress Enter to continue...", "green"))

def doctor_menu():
    
    print_header("blue")
    cprint("👨‍⚕️ Doctor Login", "cyan", attrs=['bold'])
    print()
    
   
    all_doctors = []
    for dept, doctors in DEPARTMENTS.items():
        for doctor in doctors:
            if doctor not in all_doctors:
                all_doctors.append(doctor)
    
    all_doctors.sort()
    
    cprint("Select your name:", "yellow")
    for idx, doctor in enumerate(all_doctors, 1):
        print(colored(f"  [{idx}] ", "yellow") + colored(doctor, "white"))
    print()
    print_footer()
    
    choice = input(colored("Enter doctor number: ", "green"))
    
    try:
        doc_idx = int(choice) - 1
        if 0 <= doc_idx < len(all_doctors):
            selected_doctor = all_doctors[doc_idx]
            
           
            password = selected_doctor.replace("Dr. ", "").replace(" ", "").lower()
            
            print()
            entered_password = input(colored(f"Enter password for {selected_doctor}: ", "green"))
            
            if entered_password.lower() == password:
                cprint(f"\n✅ Welcome, {selected_doctor}!", "green", attrs=['bold'])
                time.sleep(1)
                doctor_dashboard()
            else:
                cprint("\n❌ Incorrect password!", "red")
                time.sleep(2)
                login()
        else:
            cprint("\n❌ Invalid selection!", "red")
            time.sleep(2)
            login()
    except:
        cprint("\n❌ Invalid input!", "red")
        time.sleep(2)
        login()

def doctor_dashboard():
    while True:
        check_and_show_alert()
        options = [
            "View Departments & Doctors",
            "View Mortality Rates (Graph)",
            "View Patient Status",
            "View All Patients & Occupied Beds",
            "Emergency Codes Reference",
            "Logout"
        ]
        show_menu("Doctor Dashboard", options, "blue")
        
        choice = input(colored("Enter choice: ", "green"))
        
        if choice == "1":
            view_departments()
        elif choice == "2":
            view_mortality_graph()
        elif choice == "3":
            view_patient_status()
        elif choice == "4":
            view_patients_and_beds()
        elif choice == "5":
            view_emergency_codes()
        elif choice == "6":
            break
        else:
            cprint("\n❌ Invalid choice!", "red")
            time.sleep(2)

def view_departments():
    print_header("blue")
    cprint("🏥 Hospital Departments & Staff", "green", attrs=['bold'])
    print()
    for dept, doctors in DEPARTMENTS.items():
        cprint(f"\n{dept} Department ({len(doctors)} doctors):", "yellow", attrs=['bold'])
        for idx, doctor in enumerate(doctors, 1):
            print(colored(f"  {idx}. ", "cyan") + colored(doctor, "white"))
    print_footer()
    input(colored("\nPress Enter to continue...", "green"))

def view_mortality_graph():
    print_header("blue")
    cprint("📊 Procedure Mortality Rates", "green", attrs=['bold'])
    print()
    max_rate = max(PROCEDURES.values())
    for procedure, rate in sorted(PROCEDURES.items(), key=lambda x: x[1], reverse=True):
        bar_length = int((rate / max_rate) * 40)
        bar = "█" * bar_length
        print(colored(f"{procedure:.<25}", "white") + colored(f" {rate}%", "red", attrs=['bold']) + f"  {colored(bar, 'red')}")
    print()
    cprint("Lower mortality rates indicate safer procedures.", "cyan")
    print_footer()
    input(colored("\nPress Enter to continue...", "green"))

def view_patient_status():
    print_header("blue")
    cprint("👥 Patient Status Overview", "green", attrs=['bold'])
    print()
    statuses = ["Stable", "Critical", "Recovering", "Under Observation"]
    for patient in PATIENTS:
        status = random.choice(statuses)
        status_color = "green" if status == "Stable" else "red" if status == "Critical" else "yellow"
        cprint(f"\n👤 {patient['name']} (Bed {patient['bed']})", "yellow", attrs=['bold'])
        print(colored(f"  Status: ", "cyan") + colored(status, status_color, attrs=['bold']))
        print(colored(f"  Procedure: ", "cyan") + colored(patient['procedure'], "white"))
    print_footer()
    input(colored("\nPress Enter to continue...", "green"))

def view_patients_and_beds():
    print_header("blue")
    cprint("🛏️  Patients & Occupied Beds", "green", attrs=['bold'])
    print()
    for patient in PATIENTS:
        print(colored(f"Bed {patient['bed']:.<15}", "yellow") + colored(f" {patient['name']:.<25}", "white") + colored(f" [{patient['procedure']}]", "cyan"))
    print()
    cprint(f"Total Occupied: {len(PATIENTS)}/50 beds", "green", attrs=['bold'])
    print_footer()
    input(colored("\nPress Enter to continue...", "green"))

def view_emergency_codes():
    print_header("blue")
    cprint("🚨 Emergency Code Reference", "green", attrs=['bold'])
    print()
    for code_info in HOSPITAL_CODES:
        cprint(f"\n{code_info['code']}", code_info['color'], attrs=['bold'])
        print(colored(f"  → {code_info['desc']}", "white"))
    print_footer()
    input(colored("\nPress Enter to continue...", "green"))

def patient_menu():
    print_header()
    cprint("Patient Login", "green", attrs=['bold'])
    print()
    cprint("Available Patients:", "yellow")
    for idx, patient in enumerate(PATIENTS, 1):
        print(colored(f"  [{idx}] ", "yellow") + colored(patient['name'], "white"))
    print()
    print_footer()
    
    choice = input(colored("Select patient number: ", "green"))
    try:
        patient_idx = int(choice) - 1
        if 0 <= patient_idx < len(PATIENTS):
            patient_dashboard(PATIENTS[patient_idx])
        else:
            cprint("\n❌ Invalid selection!", "red")
            time.sleep(2)
            login()
    except:
        cprint("\n❌ Invalid input!", "red")
        time.sleep(2)
        login()

def patient_dashboard(patient):
    while True:
        check_and_show_alert()
        options = [
            "View My Complete Information",
            "View Amount Due & Payment Options",
            "View Wellness & Aftercare Books",
            "View Aftercare Instructions",
            "View Medical Alerts (DNR, Seizure, Allergies)",
            "Logout"
        ]
        show_menu(f"Welcome, {patient['name']}", options, "green")
        
        choice = input(colored("Enter choice: ", "green"))
        
        if choice == "1":
            view_patient_info(patient)
        elif choice == "2":
            view_payment_info(patient)
        elif choice == "3":
            view_wellness_books(patient)
        elif choice == "4":
            view_aftercare(patient)
        elif choice == "5":
            view_medical_alerts(patient)
        elif choice == "6":
            break
        else:
            cprint("\n❌ Invalid choice!", "red")
            time.sleep(2)

def view_patient_info(patient):
    print_header("green")
    cprint(f"📋 Patient Information: {patient['name']}", "yellow", attrs=['bold'])
    print()
    print(colored("Name: ", "cyan") + colored(patient['name'], "white", attrs=['bold']))
    print(colored("Bed Number: ", "cyan") + colored(patient['bed'], "white", attrs=['bold']))
    print(colored("Procedure: ", "cyan") + colored(patient['procedure'], "white", attrs=['bold']))
    print(colored("Balance Due: ", "cyan") + colored(f"${patient['balance']}", "red", attrs=['bold']))
    print(colored("Discharge Date: ", "cyan") + colored(patient['discharge'], "white", attrs=['bold']))
    print()
    days_left = (datetime.strptime(patient['discharge'], "%Y-%m-%d") - datetime.now()).days
    if days_left > 0:
        cprint(f"⏰ {days_left} days until discharge", "green")
    else:
        cprint("✅ Ready for discharge!", "green", attrs=['bold'])
    print_footer()
    input(colored("\nPress Enter to continue...", "green"))

def view_wellness_books(patient):
    print_header("green")
    cprint("📚 Recommended Wellness Books", "yellow", attrs=['bold'])
    print()
    books = {
        "Heart Bypass": ["The Heart of Health by Dr. Mark Houston", "Healing Your Heart by Dr. Michael Ozner"],
        "Brain Surgery": ["The Brain's Way of Healing by Norman Doidge", "Neuroscience for Dummies by Frank Amthor"],
        "Kidney Transplant": ["Living Well with Kidney Disease by Mackenzie Walser", "The Renal Diet Cookbook"],
        "Appendectomy": ["The Healthy Kitchen by Andrew Weil", "Recovery Nutrition Guide"],
        "Cesarean Section": ["The Fourth Trimester by Kimberly Ann Johnson", "Postpartum Recovery Guide"],
        "Gallbladder Removal": ["Digestive Wellness by Elizabeth Lipski", "Eating Well After Surgery"],
        "Fracture Treatment": ["Strong Bones by Amy Lanou", "The Bone Health Revolution"]
    }
    
    recommended = books.get(patient['procedure'], ["General Health & Wellness", "Recovery Guide"])
    for idx, book in enumerate(recommended, 1):
        print(colored(f"  {idx}. ", "yellow") + colored(book, "white"))
    print()
    cprint("💡 Reading these books can help you understand your recovery better!", "cyan")
    print_footer()
    input(colored("\nPress Enter to continue...", "green"))

def view_aftercare(patient):
    print_header("green")
    cprint(f"🏥 Aftercare Instructions: {patient['procedure']}", "yellow", attrs=['bold'])
    print()
    aftercare = {
        "Heart Bypass": ["Take medications as prescribed", "Light walking daily", "Low-fat diet", "Attend cardiac rehab", "Monitor blood pressure"],
        "Brain Surgery": ["Rest and avoid stress", "No heavy lifting", "Attend follow-up appointments", "Watch for headaches", "Gradual return to activities"],
        "Kidney Transplant": ["Take immunosuppressants daily", "Stay hydrated", "Avoid infections", "Regular check-ups", "Balanced diet"],
        "Appendectomy": ["Rest for 1-2 weeks", "Avoid heavy lifting", "Keep incision clean", "Light diet initially", "Watch for fever"],
        "Cesarean Section": ["Rest and bond with baby", "Care for incision", "Avoid heavy lifting", "Pelvic floor exercises", "Postpartum check-up"],
        "Gallbladder Removal": ["Low-fat diet", "Small frequent meals", "Stay hydrated", "Gradual return to activities", "Monitor digestion"],
        "Fracture Treatment": ["Keep cast dry", "Elevate limb", "Pain management", "Physical therapy", "Follow-up X-rays"]
    }
    
    instructions = aftercare.get(patient['procedure'], ["Rest adequately", "Follow doctor's orders", "Attend follow-ups"])
    for idx, instruction in enumerate(instructions, 1):
        print(colored(f"  ✓ ", "green") + colored(instruction, "white"))
    print()
    cprint("💊 Remember: Your health is your wealth!", "cyan", attrs=['bold'])
    print_footer()
    input(colored("\nPress Enter to continue...", "green"))

def view_medical_alerts(patient):
    print_header("green")
    cprint(f"⚠️  Medical Alerts: {patient['name']}", "yellow", attrs=['bold'])
    print()
    print(colored("═" * 50, "red"))
    print(colored("CRITICAL MEDICAL INFORMATION", "red", attrs=['bold']))
    print(colored("═" * 50, "red"))
    print()
    
    # DNR Status
    if patient['dnr'] == "Yes":
        cprint("🔴 DO NOT RESUSCITATE (DNR) ORDER IN EFFECT", "red", attrs=['bold'])
        print(colored("   Patient has requested no CPR or resuscitation", "red"))
    else:
        cprint("✅ Full Code - Resuscitation Authorized", "green", attrs=['bold'])
    print()
    
    # Seizure Warning
    if patient['seizure_warning'] == "Yes":
        cprint("⚠️  SEIZURE PRECAUTIONS REQUIRED", "red", attrs=['bold'])
        print(colored("   Patient has history of seizures", "red"))
        print(colored("   → Keep bed rails up", "yellow"))
        print(colored("   → Monitor closely", "yellow"))
        print(colored("   → Have emergency medications ready", "yellow"))
    else:
        cprint("✓ No Seizure History", "green")
    print()
    
    # Allergies
    if patient['allergies'] != "None":
        cprint(f"🚫 ALLERGIES: {patient['allergies'].upper()}", "red", attrs=['bold'])
        print(colored(f"   DO NOT ADMINISTER: {patient['allergies']}", "red"))
    else:
        cprint("✓ No Known Allergies", "green")
    print()
    
    # Next of Kin
    print(colored("Emergency Contact:", "cyan"))
    print(colored(f"   Next of Kin: ", "cyan") + colored(patient['next_of_kin'], "white", attrs=['bold']))
    print()
    
    print(colored("═" * 50, "red"))
    print_footer()
    input(colored("\nPress Enter to continue...", "green"))

def view_payment_info(patient):
    print_header("green")
    cprint(f"💰 Payment Information", "yellow", attrs=['bold'])
    print()
    print(colored("Patient: ", "cyan") + colored(patient['name'], "white", attrs=['bold']))
    print(colored("Total Balance Due: ", "cyan") + colored(f"${patient['balance']}", "red", attrs=['bold']))
    print()
    cprint("Payment Options:", "yellow")
    print(colored("  • Cash", "white"))
    print(colored("  • Credit/Debit Card", "white"))
    print(colored("  • Insurance", "white"))
    print(colored("  • Payment Plan Available", "white"))
    print()
    cprint("💡 Contact billing department for payment arrangements.", "cyan")
    print_footer()
    input(colored("\nPress Enter to continue...", "green"))

def main():
    # Start alert thread
    alert_thread = threading.Thread(target=trigger_random_alert, daemon=True)
    alert_thread.start()
    
    
    while True:
        login()  

if __name__ == "__main__":
    main()
