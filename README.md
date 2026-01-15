# User Guide – Computer Networks Project
#this project has been made by:

Yuval Dray ID: 314827627

Sagiv Yahav ID:322807033

Amit Bar David ID:324073972
## 📌 Overview
This system enables basic bank account management, money transfers between users, and a chat feature.  
All operations are performed in real time using **sockets** and **threading**.

---

## 1. Prerequisites
- Python 3 installed on your computer
- Make sure both files:
  - `bank_server.py`
  - `bank_customer.py`  
  are located in the **same directory**

---

## 2. Running the Project

### Step A: Starting the Server
> The server must be running before any client connects.

1. Open a terminal (CMD / PowerShell / Terminal)
2. Navigate to the project directory
3. Run the following command:
   ```bash
   python bank_server.py