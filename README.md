# 📦 StoreSync – Smart Inventory Management System

StoreSync is a desktop-based Inventory Management System designed to automate and streamline inventory operations using barcode scanning, real-time database interaction, and an intuitive graphical interface.

This project was developed as part of an academic mini-project under the Department of Information Technology at Atharva College of Engineering.

> 🚀 A barcode-enabled inventory system designed to reduce manual errors and improve real-time stock tracking.
---

## 🚀 Features

* 📷 **Barcode-Based Item Management**

  * Scan items using webcam via OpenCV & pyzbar
  * Automatic detection and processing of barcode data

* 📊 **Inventory Tracking**

  * Add, remove, and manage stock efficiently
  * Batch handling based on expiry dates

* 💰 **Profit Calculation**

  * Automatic profit computation on item removal

* 🗂️ **Transaction Logging**

  * Maintains a history of all inventory operations

* 🖥️ **User-Friendly GUI**

  * Built using Tkinter for easy interaction
  * Clean and responsive interface

* ⚡ **Real-Time Database Integration**

  * MongoDB ensures fast and flexible data storage

---

## 🛠️ Tech Stack

* **Programming Language:** Python
* **Database:** MongoDB
* **GUI Framework:** Tkinter
* **Libraries Used:**

  * PyMongo
  * OpenCV
  * Pyzbar

---
## 📁 Project Structure
storesync/

├── src/

│   ├── gui.py

│   ├── main.py

│   ├── database.py

│   ├── barcode.py

│   ├── inventory_item.py

│   └── setup.py

├── screenshots/

├── requirements.txt

└── README.md

---
## 🧠 System Architecture

The system follows a modular architecture:

* **GUI Layer:** Handles user interaction (Tkinter)
* **Application Logic:** Processes inventory operations
* **Database Layer:** Stores inventory & transaction data (MongoDB)
* **Barcode Module:** Handles real-time scanning using camera

<img width="756" height="136" alt="storesync_architecture" src="https://github.com/user-attachments/assets/75b026b5-48c8-46cc-9b2d-154df308b1da" />

---

## ⚙️ Installation & Setup

### 1. Clone Repository

```bash
git clone https://github.com/Shreyas26X/storesync.git
cd storesync
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Start MongoDB

Make sure MongoDB is installed and running on:

```bash
mongodb://localhost:27017/
```

### 4. Run Application

```bash
python src/gui.py
```

---

## 📸 Screenshots

* 🏠 Home Screen : Main interface for managing inventory operations
<img width="500" height="360" alt="Home" src="https://github.com/user-attachments/assets/5a96e820-4724-44ff-b401-a8f6d3677628" />


* 📦 Inventory View : Displays current stock with item details and expiry dates
<img width="500" height="321" alt="Live_inventory" src="https://github.com/user-attachments/assets/59c6c2f7-28be-4fff-bd96-dbb8f878d27c" />


* 📊 Transactions : Shows history of all inventory operations
<img width="500" height="322" alt="Transaction_after_sell" src="https://github.com/user-attachments/assets/e3788e08-e467-416e-bb0e-bc5188bdcbfd" />

---

## 👨‍💻 My Contribution

* Designed and implemented the **GUI using Tkinter**, including user interaction flows for inventory operations
* Integrated **MongoDB database using PyMongo** for storing inventory and transaction data
* Developed **core logic for inventory management**, including add/remove items, batch handling, and profit calculation
* Worked on **barcode scanning integration using OpenCV and pyzbar**
* Performed **testing and debugging** of the complete system including database and GUI interactions
* Contributed to **system design and flow** based on project methodology and architecture

---

## 🤝 Team Contribution

This project was developed collaboratively as part of a group mini-project.

* **Shreyas Indap**

  * GUI development, database integration, core logic implementation, and system testing

* **Mahavir Gujarani**

  * Assisted in system design, requirement analysis, and implementation planning

* **Harsh Kanchan**

  * Worked on backend structure, module integration, and feature implementation

* **Nihar Kandalkar**

  * Contributed to documentation, testing, and validation of system workflows

> Note: All members contributed collectively to project development, testing, and report preparation.

---

## 📈 Results

* Achieved **>95% barcode detection accuracy** under normal conditions
* Efficient handling of inventory records with minimal latency
* Successful integration of GUI, database, and barcode modules

---

## 🔐 Future Enhancements

* User authentication and role-based access control  
* Input validation and secure database handling  
* Cloud-based database deployment  
* Mobile application integration  
* AI-based demand forecasting  
---

## 📚 References

* Research on Inventory Management Systems
* IEEE papers on inventory optimization
* Open-source libraries documentation

---

## 📌 Conclusion

StoreSync successfully demonstrates how modern tools like Python, MongoDB, and computer vision can be combined to create an efficient, low-cost inventory management solution. The system improves operational efficiency, reduces manual errors, and provides real-time insights into inventory data.

---

⭐ If you found this project useful, consider giving it a star!
