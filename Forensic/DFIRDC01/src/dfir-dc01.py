import sys
import hmac
import hashlib
from datetime import datetime, timezone

# ANSI color codes
GREEN  = "\033[92m"
YELLOW = "\033[93m"
CYAN   = "\033[96m"
PURPLE = "\033[95m"
RED    = "\033[91m"
RESET  = "\033[0m"


def normalize(text):
    return text.strip().lower().replace("/", "\\")


def sha(text):
    return hashlib.sha256(normalize(text).encode()).hexdigest()


def log(question_num, user_answer, is_correct):
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    status = "CORRECT" if is_correct else "INCORRECT"
    print(
        f"[{timestamp}] Q{question_num} | {status} | Submitted: '{user_answer}'",
        file=sys.stderr,
        flush=True,
    )


def derive_flag(answers):
    # Key material = concatenation of normalized correct answers.
    # If any answer is wrong, the HMAC won't match and the flag stays garbage.
    key = "".join(normalize(a) for a in answers).encode()
    digest = hmac.new(key, b"LKS-flag", hashlib.sha256).hexdigest()[:40]
    return "LKS{" + digest + "}"


def main():
    questions = [
        {
            "question": "1. The threat actor successfully performed lateral movement to DC01 using Pass-the-Hash. Identify the first user account compromised during this activity.",
            "format": "DOMAIN\\useraccount",
        },
        {
            "question": "2. Following a successful lateral movement to the Domain Controller, the threat actor deployed another dropper that also acted as a stager to modify the Windows Firewall configuration. Identify the full path of the binary.",
            "format": "path_to_binary",
        },
        {
            "question": "3. Identify the Alternate Data Stream (ADS) used to store the payload responsible for modifying the Windows Firewall rules.",
            "format": "user_account:ADS",
        },
        {
            "question": "4. Once again, the threat actor established persistence by modifying the current user's registry. Identify the full registry key path used for this persistence mechanism.",
            "format": "HKEY_XXXX\\XXXX\\XXXX\\....",
        },
        {
            "question": "5. Shortly after the credential dumping attempt, the threat actor created a Golden Ticket and exfiltrated it from the compromised host. Identify the name of the Golden Ticket file and the executable used for the exfiltration.",
            "format": "goldenticket_Path-to-file",
        },
        {
            "question": "6. The threat actor attempted to exfiltrate files by creating another ZIP archive and moving it to a shared folder. Identify the full path of the ZIP file.",
            "format": "path_to_file",
        },
    ]

    # Pre-hashed answers (SHA-256 of the normalized correct answer).
    # Answers are normalized before hashing (strip + lowercase + / -> \).
    answer_hashes = [
        sha("SYNTROPY\\sqlsvc"),
        sha("C:\\Users\\sqlsvc\\Documents\\bitsadmins.exe"),
        sha("fwdis"),
        sha("HKEY_CURRENT_USER\\Software\\Microsoft\\Windows\\CurrentVersion\\RunOnce\\Google Updater"),
        sha("svc.kirbi_C:\\Users\\DefaultUser\\Documents\\MoUsoCoreWorker.exe"),
        sha(r"\\STY-DC01\backupdata\health-check.zip"),
    ]

    MAX_ATTEMPTS = 5  # per question; set to None for unlimited

    print("Please answer the questions provided below:")
    print(f"{CYAN}(type 'quit' to exit){RESET}")

    correct_answers = 0
    submitted = [None] * len(questions)  # store correct submissions for flag derivation

    for index, q in enumerate(questions, start=1):
        print(f"\nNo {index}:")
        print("Question: " + q["question"])
        print(f"{CYAN}Format:{RESET} " + q["format"])

        attempts = 0
        while True:
            user_answer = input("Ans: ").strip()

            if user_answer.lower() == "quit":
                print(f"{RED}[x] Exiting.{RESET}")
                _finish(correct_answers, len(questions), submitted)
                return

            print(f"Your answer: '{user_answer}'")

            is_correct = sha(user_answer) == answer_hashes[index - 1]
            log(index, user_answer, is_correct)

            if is_correct:
                correct_answers += 1
                submitted[index - 1] = user_answer
                print(f"{GREEN}[+] Correct!{RESET}")
                break

            attempts += 1
            if MAX_ATTEMPTS is not None and attempts >= MAX_ATTEMPTS:
                print(f"{RED}[!] Out of attempts. Terminating.{RESET}")
                _finish(correct_answers, len(questions), submitted)
                return
            print(f"{YELLOW}[!] Incorrect, try again.{RESET}")

    _finish(correct_answers, len(questions), submitted)


def _finish(correct_answers, total, submitted):
    if correct_answers == total:
        print(f"\n{PURPLE}[+] A strong analysis, you have done, Young Padawan.{RESET}")
        flag = derive_flag(submitted)
        colors = [CYAN]
        fl = "".join(colors[i % len(colors)] + ch for i, ch in enumerate(flag)) + RESET
        print(f"Here is your flag: {fl}")
        print(f"{PURPLE}\n[+] Proud of you, we are.{RESET}")
    else:
        print(f"\n{CYAN}[=] Score: {correct_answers}/{total}{RESET}")


if __name__ == "__main__":
    main()