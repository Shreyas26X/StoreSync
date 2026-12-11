# 📦 StoreSync – Smart Inventory Management System

StoreSync is a desktop-based Inventory Management System designed to automate and streamline inventory operations using barcode scanning, real-time database interaction, and an intuitive graphical interface.

This project was developed as part of an academic mini-project under the Department of Information Technology at Atharva College of Engineering.

> 🚀 A barcode-enabled inventory system designed to reduce manual errors and improve real-time stock tracking.
---

## 🚀 Features

* 📷 **Barcode-based item handling**
  * Scan items with a webcam (OpenCV + pyzbar), or type the barcode if no camera is available

* 📊 **Batch-aware inventory**
  * Stock is tracked in batches by expiry date; adding stock with the same expiry merges into the existing batch
  * Sales always take from the batch that **expires first** (FEFO)
  * **Expired stock is never sold**, and an oversized sale is rejected instead of half-processed

* 💰 **Profit calculation**
  * Profit is calculated on every sale and stored with the transaction

* 🏷️ **Automatic expiry discount**
  * Items within 30 days of expiry are sold at 10% off; stock expiring within 7 days triggers a warning at startup

* 🗂️ **Transaction history**
  * Every add and sale is logged with price and profit

* 🖥️ **Desktop GUI (Tkinter)** plus a command-line version
  * Inventory table with colour-coded status (OK / discounted / expiring soon / expired)

* 💾 **Zero-setup storage**
  * Data is saved in a local SQLite file (`~/StoreSync/storesync.db`), so no database server is needed

---

## 🛠️ Tech Stack

* **Programming Language:** Python 3
* **Database:** SQLite (originally built on MongoDB)
* **GUI Framework:** Tkinter
* **Libraries Used:** OpenCV, pyzbar
* **Testing / Packaging:** pytest, PyInstaller

---
## 📁 Project Structure

```
StoreSync/
├── src/
│   ├── inventory.py   # core logic: batches, FEFO selling, profit, discounts (no GUI code)
│   ├── gui.py         # Tkinter desktop app
│   ├── main.py        # command-line version
│   └── barcode.py     # webcam barcode scanning
├── tests/             # pytest suite (inventory logic + barcode decoding)
├── Screenshots/
├── build.bat          # builds StoreSync.exe on Windows
├── requirements.txt
└── README.md
```

---
## 🧠 System Architecture

The system follows a modular architecture:

* **GUI Layer:** Handles user interaction (Tkinter)
* **Application Logic (`inventory.py`):** All business rules, kept separate from the GUI so they can be tested
* **Database Layer:** Stores batches & transactions (SQLite)
* **Barcode Module:** Handles real-time scanning using camera

<img width="756" height="136" alt="storesync_architecture" src="https://github.com/user-attachments/assets/75b026b5-48c8-46cc-9b2d-154df308b1da" />

---

## ⚙️ Installation & Setup

Requires Python 3.9+ (Windows, macOS or Linux).

```bash
git clone https://github.com/Shreyas26X/StoreSync.git
cd StoreSync
pip install -r requirements.txt
python src/gui.py          # desktop app
python src/main.py         # or the command-line version
```

No database installation is needed. If you have no webcam (or a scan fails), the app asks you to type the barcode instead.

### Run the tests

```bash
pip install -r requirements-dev.txt
python -m pytest tests
```

### Build a Windows `.exe`

Double-click `build.bat` (or run it in a terminal). The app appears in `dist\StoreSync.exe`.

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
* Built the **database layer** (originally MongoDB with PyMongo; later migrated to SQLite so the app runs with no setup)
* Developed **core logic for inventory management**, including add/remove items, batch handling, and profit calculation
* Worked on **barcode scanning integration using OpenCV and pyzbar**
* Contributed to **system design and flow** based on project methodology and architecture

---

## 🤝 Team Contribution

This project was developed collaboratively as part of a group mini-project.

* **Shreyas Indap**

  * GUI development, database integration and core logic implementation.

* **Mahavir Gujarani**

  * Assisted in system design, requirement analysis, and implementation planning

* **Harsh Kanchan**

  * Worked on backend structure, module integration, and feature implementation

* **Nihar Kandalkar**

  * Contributed to documentation, testing, and validation of system workflows

> Note: All members contributed collectively to project development, testing, and report preparation.

---

## 📈 Testing & Results

* **26 automated tests** cover batch ordering across year boundaries, expiry rules, discounts, profit, stock limits, validation and data persistence
* Barcode decoding verified on generated EAN-13 images (clean, rotated/scaled, and blurred/dim); real-webcam accuracy depends on lighting and camera quality and has not been formally measured
* Integrated GUI, database and barcode modules into one working desktop application

---

## 🔐 Future Enhancements

* User authentication and role-based access control  
* Write-off/report for expired stock and low-stock alerts  
* Web version (browser camera scanning) with cloud database  
* AI-based demand forecasting  
---

## 📚 References

* Research on Inventory Management Systems
* IEEE papers on inventory optimization
* Open-source libraries documentation

---

## 📌 Conclusion

StoreSync successfully demonstrates how modern tools like Python, SQLite, and computer vision can be combined to create an efficient, low-cost inventory management solution. The system improves operational efficiency, reduces manual errors, and provides real-time insights into inventory data.

---

⭐ If you found this project useful, consider giving it a star!
