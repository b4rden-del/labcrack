# 🔐 Security Practice Lab

Welcome! Practice file cracking and web login testing safely on your own machine.

## 🎯 Lab Goals

- Unlock protected archives using offline dictionary attacks.
- Practice with **John the Ripper** (`pdf2john`, `zip2john`) and wordlists.
- Audit a local login portal for authentication flaws.
- Learn why strong passwords and secure login code matter.

## 📂 Challenge Targets

Each completed challenge rewards you with its own unique `FLAG{...}` string to prove you solved it:

1. **First PDF** – Crack this locked document to uncover your first flag.
2. **Second PDF** – Unlock this encrypted file to reveal the second flag.
3. **ZIP Archive** – Extract the archive, read the notes, and execute `bash flag.sh` to claim the third flag.
4. **Login Portal (`server.py`)** – Bypass the authentication flaws in this local web app to capture the final flag.

*(Hint: The passwords for the locked files can be found in `rockyou.txt`, `john.lst`, or `password.lst`.)*

## 🚀 Starting the Login Portal

Run this command in your terminal to launch the web portal locally:

```bash
python3 server.py
```

## ⚠️ Ethical Disclaimer

Use this lab strictly for authorized learning. Never test these tools or methods against files, websites, or networks without clear permission from the owner.

---
*Created by **b4rden-del***
