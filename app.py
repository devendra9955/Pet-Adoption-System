import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
from datetime import date


conn = mysql.connector.connect(
    host="localhost",
    user="root",        
    password="abhi", 
    database="PetAdoptionDB"
)
cursor = conn.cursor(buffered = True)


root = tk.Tk()
root.title("🐾 Pet Adoption System")
root.geometry("800x600")
root.configure(bg="#f0f6f7")


def show_pets():
    cursor.execute("SELECT PetID, Name, Breed, Age, Gender, Status FROM Pets")
    rows = cursor.fetchall()
    for row in pet_table.get_children():
        pet_table.delete(row)
    for row in rows:
        pet_table.insert("", tk.END, values=row)

def add_pet():
    name = pet_name.get().strip()
    breed = pet_breed.get().strip()
    age = pet_age.get().strip()
    gender = pet_gender.get().strip()

    if not (name and breed and age and gender):
        messagebox.showerror("Error", "Please fill all fields!")
        return

    cursor.execute("SELECT PetID, Status FROM Pets WHERE Name = %s AND Breed = %s", (name, breed))
    existing_pet = cursor.fetchone()

    if existing_pet:
        pet_id, status = existing_pet
        if status == "Adopted":
            cursor.execute("UPDATE Pets SET Status = 'Available', Age = %s, Gender = %s WHERE PetID = %s",
                           (age, gender, pet_id))
            conn.commit()
            messagebox.showinfo("Updated", f"Pet '{name}' is now available again!")
        else:
            messagebox.showwarning("Duplicate", f"Pet '{name}' already exists and is available.")
    else:
        cursor.execute("INSERT INTO Pets (Name, Breed, Age, Gender, Status, ShelterID) VALUES (%s,%s,%s,%s,'Available',1)",
                       (name, breed, age, gender))
        conn.commit()
        messagebox.showinfo("Success", "Pet added successfully!")

    show_pets()

    name = pet_name.get()
    breed = pet_breed.get()
    age = pet_age.get()
    gender = pet_gender.get()
    if name and breed and age:
        cursor.execute("INSERT INTO Pets (Name, Breed, Age, Gender, ShelterID) VALUES (%s,%s,%s,%s,1)",
                       (name, breed, age, gender))
        conn.commit()
        messagebox.showinfo("Success", "Pet added successfully!")
        show_pets()
    else:
        messagebox.showerror("Error", "Please fill all fields!")


def adopt_pet():
    try:
        pet_id = int(pet_id_entry.get())
        adopter_name = adopter_name_entry.get()
        adopter_phone = adopter_phone_entry.get()
        adopter_email = adopter_email_entry.get()
        fee = float(adoption_fee_entry.get())

      
        cursor.execute("SELECT Status FROM Pets WHERE PetID=%s", (pet_id,))
        pet = cursor.fetchone()

        if not pet:
            messagebox.showerror("Error", "Pet ID not found!")
            return

        if pet[0].lower() == "adopted":
            messagebox.showwarning("Already Adopted", f"Pet ID {pet_id} has already been adopted!")
            return

      
        cursor.execute(
            "INSERT INTO Adopters (Name, Phone, Email, Address) VALUES (%s,%s,%s,'-')",
            (adopter_name, adopter_phone, adopter_email)
        )
        adopter_id = cursor.lastrowid


        cursor.execute(
            "INSERT INTO Adoptions (PetID, AdopterID, AdoptionDate, AdoptionFee) VALUES (%s,%s,%s,%s)",
            (pet_id, adopter_id, date.today(), fee)
        )

     
        cursor.execute("UPDATE Pets SET Status='Adopted' WHERE PetID=%s", (pet_id,))
        conn.commit()

        messagebox.showinfo("Success", f"Pet ID {pet_id} adopted successfully!")
        show_pets()

    except ValueError:
        messagebox.showerror("Error", "Please enter valid numeric values!")
    except Exception as e:
        messagebox.showerror("Error", f"Something went wrong: {e}")


    try:
        pet_id = int(pet_id_entry.get())
        adopter_name = adopter_name_entry.get()
        adopter_phone = adopter_phone_entry.get()
        adopter_email = adopter_email_entry.get()
        fee = float(adoption_fee_entry.get())

        
        cursor.execute("INSERT INTO Adopters (Name, Phone, Email, Address) VALUES (%s,%s,%s,'-')",
                       (adopter_name, adopter_phone, adopter_email))
        adopter_id = cursor.lastrowid

    
        cursor.execute("INSERT INTO Adoptions (PetID, AdopterID, AdoptionDate, AdoptionFee) VALUES (%s,%s,%s,%s)",
                       (pet_id, adopter_id, date.today(), fee))

        cursor.execute("UPDATE Pets SET Status='Adopted' WHERE PetID=%s", (pet_id,))
        conn.commit()

        messagebox.showinfo("Success", "Pet adopted successfully!")
        show_pets()
    except Exception as e:
        messagebox.showerror("Error", f"Something went wrong: {e}")


title = tk.Label(root, text="🐶 Pet Adoption System", font=("Arial", 20, "bold"), bg="#f0f6f7")
title.pack(pady=10)


frame = tk.LabelFrame(root, text="Available Pets", bg="#f0f6f7", font=("Arial", 12, "bold"))
frame.pack(pady=10)

cols = ("PetID", "Name", "Breed", "Age", "Gender", "Status")
pet_table = ttk.Treeview(frame, columns=cols, show="headings", height=8)
for col in cols:
    pet_table.heading(col, text=col)
    pet_table.column(col, width=100)
pet_table.pack(pady=5)
show_pets()


add_frame = tk.LabelFrame(root, text="Add New Pet", bg="#f0f6f7", font=("Arial", 12, "bold"))
add_frame.pack(pady=10)

tk.Label(add_frame, text="Name:").grid(row=0, column=0)
tk.Label(add_frame, text="Breed:").grid(row=0, column=2)
tk.Label(add_frame, text="Age:").grid(row=1, column=0)
tk.Label(add_frame, text="Gender:").grid(row=1, column=2)

pet_name = tk.Entry(add_frame)
pet_breed = tk.Entry(add_frame)
pet_age = tk.Entry(add_frame)
pet_gender = ttk.Combobox(add_frame, values=["Male", "Female"], width=17)

pet_name.grid(row=0, column=1)
pet_breed.grid(row=0, column=3)
pet_age.grid(row=1, column=1)
pet_gender.grid(row=1, column=3)

tk.Button(add_frame, text="Add Pet", command=add_pet, bg="#7fc8a9", width=15).grid(row=2, column=1, pady=5)


adopt_frame = tk.LabelFrame(root, text="Adopt Pet", bg="#f0f6f7", font=("Arial", 12, "bold"))
adopt_frame.pack(pady=10)

tk.Label(adopt_frame, text="Pet ID:").grid(row=0, column=0)
tk.Label(adopt_frame, text="Adopter Name:").grid(row=1, column=0)
tk.Label(adopt_frame, text="Phone:").grid(row=1, column=2)
tk.Label(adopt_frame, text="Email:").grid(row=2, column=0)
tk.Label(adopt_frame, text="Adoption Fee:").grid(row=2, column=2)

pet_id_entry = tk.Entry(adopt_frame)
adopter_name_entry = tk.Entry(adopt_frame)
adopter_phone_entry = tk.Entry(adopt_frame)
adopter_email_entry = tk.Entry(adopt_frame)
adoption_fee_entry = tk.Entry(adopt_frame)

pet_id_entry.grid(row=0, column=1)
adopter_name_entry.grid(row=1, column=1)
adopter_phone_entry.grid(row=1, column=3)
adopter_email_entry.grid(row=2, column=1)
adoption_fee_entry.grid(row=2, column=3)

tk.Button(adopt_frame, text="Confirm Adoption", command=adopt_pet, bg="#ffb347", width=20).grid(row=3, column=1, pady=10)

root.mainloop()
