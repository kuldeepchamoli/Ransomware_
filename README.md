# 🔐 Ransomware Simulation — Safe & Controlled Experiment

**Author:** Kuldeep Chamoli  
**Date:** November 2025  
**Course:** CSE 866 — Advanced Cyber Security  

---

## 🧩 Overview

This project demonstrates the **core behavior of ransomware** in a **completely safe and controlled environment**.  
The goal is to **simulate encryption, decryption, and integrity verification** — without any real malicious intent or harmful code execution.

All operations are performed inside a sandboxed directory (`workdir/`) ensuring no system files are affected.

---

## 🎯 Objectives

- Simulate the encryption and decryption stages of ransomware safely.  
- Generate experiment logs to analyze timing, data size, and file integrity.  
- Understand the challenges in ransomware recovery without the correct decryption key.  
- Produce reproducible, measurable results through experiment logs and summaries.

---

## ⚙️ Project Structure

.
├── ransom_safe.py # Main Python script (simulation engine)
├── workdir/
│ ├── key.key # AES key generated automatically
│ └── target_files/ # Files to encrypt/decrypt safely
├── experiments/
│ ├── 01/
│ │ ├── actions_log.csv # Encryption/Decryption actions log
│ │ └── manifest.csv # File integrity verification results
│ ├── 02/
│ └── ...
└── experiment_summary.csv # Cumulative summary across all experiments

## How to Run
    Step 1 — Prepare Target Files

    Add a few sample files into the directory:
    workdir/target_files/

    Example:
    workdir/target_files/sample1.txt
    workdir/target_files/sample2.jpg

    Step 2 — Execute Simulation

    Run the script:
    python ransom_safe.py

The program will automatically:

    Generate a new AES key (if not already present).

    Encrypt all files in target_files/.

    Decrypt them again for validation.

    Verify file integrity using SHA-256 hashes.

    Save detailed logs for analysis.

## Log Files Description
File	                Description
actions_log.csv 	    Records each encryption/decryption step with timestamp.
manifest.csv	        Tracks each file’s original and decrypted hash for verification.
experiment_summary.csv	Consolidated summary across all experiments.