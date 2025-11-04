import os
import hashlib
import csv
from cryptography.fernet import Fernet
from datetime import datetime

# === CONFIG ===
TARGET_DIR = "workdir/target_files"
EXPERIMENTS_BASE = "experiments"
KEY_FILE = "workdir/key.key"
SUMMARY_FILE = os.path.join(EXPERIMENTS_BASE, "experiment_summary.csv")
# ===============


# ---------- Helper Functions ----------
def next_experiment_folder(base_dir):
    """Auto-select the next available experiment folder (01–06)."""
    os.makedirs(base_dir, exist_ok=True)
    for i in range(1, 7):
        folder = os.path.join(base_dir, f"{i:02}")
        os.makedirs(folder, exist_ok=True)
        if not any(name.endswith(".csv") for name in os.listdir(folder)):
            return folder
    # All used -> create next
    new_folder = os.path.join(base_dir, f"{len(os.listdir(base_dir)) + 1:02}")
    os.makedirs(new_folder, exist_ok=True)
    return new_folder


def log_action(log_file, action, file, status, details):
    timestamp = datetime.now().isoformat(timespec='seconds')
    with open(log_file, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([timestamp, action, file, status, details])


def file_hash(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            h.update(chunk)
    return h.hexdigest()


def load_or_create_key():
    if not os.path.exists(KEY_FILE):
        os.makedirs(os.path.dirname(KEY_FILE), exist_ok=True)
        key = Fernet.generate_key()
        with open(KEY_FILE, "wb") as f:
            f.write(key)
        print("🔑 New encryption key created.")
    else:
        with open(KEY_FILE, "rb") as f:
            key = f.read()
    return Fernet(key)


# ---------- Core Simulation ----------
def encrypt_files(fernet, target_dir, log_file):
    print("\n🚀 Starting encryption...")
    for file in os.listdir(target_dir):
        file_path = os.path.join(target_dir, file)
        if os.path.isfile(file_path):
            try:
                with open(file_path, "rb") as f:
                    data = f.read()
                encrypted = fernet.encrypt(data)
                with open(file_path + ".enc", "wb") as f:
                    f.write(encrypted)
                log_action(log_file, "encryption", file, "success", "File encrypted successfully")
            except Exception as e:
                log_action(log_file, "encryption", file, "failed", str(e))


def decrypt_files(fernet, target_dir, log_file):
    print("\n🔓 Starting decryption...")
    for file in os.listdir(target_dir):
        if file.endswith(".enc"):
            enc_path = os.path.join(target_dir, file)
            dec_path = os.path.join(target_dir, file.replace(".enc", ".dec"))
            try:
                with open(enc_path, "rb") as f:
                    data = f.read()
                decrypted = fernet.decrypt(data)
                with open(dec_path, "wb") as f:
                    f.write(decrypted)
                log_action(log_file, "decryption", file, "success", "File decrypted successfully")
            except Exception as e:
                log_action(log_file, "decryption", file, "failed", str(e))


def verify_integrity(target_dir, manifest_file):
    print("\n🔍 Running integrity verification...")
    passed = 0
    total = 0
    with open(manifest_file, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["file_name", "original_hash", "decrypted_hash", "integrity_status"])

        for file in os.listdir(target_dir):
            if file.endswith(".dec"):
                total += 1
                original = file.replace(".dec", "")
                orig_path = os.path.join(target_dir, original)
                dec_path = os.path.join(target_dir, file)

                if os.path.exists(orig_path):
                    orig_hash = file_hash(orig_path)
                    dec_hash = file_hash(dec_path)
                    status = "PASS" if orig_hash == dec_hash else "FAIL"
                    if status == "PASS":
                        passed += 1
                    writer.writerow([file, orig_hash, dec_hash, status])
    return total, passed


def update_summary(summary_file, exp_id, start_time, end_time, total_files, passed_files):
    """Append one-line summary to main summary CSV."""
    os.makedirs(os.path.dirname(summary_file), exist_ok=True)
    exists = os.path.exists(summary_file)
    with open(summary_file, "a", newline="") as f:
        writer = csv.writer(f)
        if not exists:
            writer.writerow(["exp_id", "start_time", "end_time", "files_processed", "integrity_passed", "status"])
        status = "SUCCESS" if total_files == passed_files else "PARTIAL/FAIL"
        writer.writerow([exp_id, start_time, end_time, total_files, passed_files, status])


# ---------- Main Entry ----------
if __name__ == "__main__":
    start_time = datetime.now().isoformat(timespec='seconds')

    EXPERIMENT_DIR = next_experiment_folder(EXPERIMENTS_BASE)
    exp_id = os.path.basename(EXPERIMENT_DIR)
    ACTION_LOG = os.path.join(EXPERIMENT_DIR, "actions_log.csv")
    MANIFEST = os.path.join(EXPERIMENT_DIR, "manifest.csv")

    # Initialize action log
    with open(ACTION_LOG, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "action", "file", "status", "details"])

    fernet = load_or_create_key()
    encrypt_files(fernet, TARGET_DIR, ACTION_LOG)
    decrypt_files(fernet, TARGET_DIR, ACTION_LOG)
    total, passed = verify_integrity(TARGET_DIR, MANIFEST)

    end_time = datetime.now().isoformat(timespec='seconds')
    update_summary(SUMMARY_FILE, exp_id, start_time, end_time, total, passed)

    print(f"\n✅ Simulation complete. Results saved in: {EXPERIMENT_DIR}")
    print(f"📊 Summary updated in: {SUMMARY_FILE}")
