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
            "question": "1. Determine the filename of the artifact that marks the beginning of the intrusion on the victim's workstation.",
            "format": "Path_to_file",
        },
        {
            "question": "2. Further analysis reveals that the initial malware leveraged a living-off-the-land binary to retrieve additional stages. Reconstruct the download chain and identify the full paths of the two files downloaded during execution. (Chronologically Ordered)",
            "format": "filename1:filename2",
        },
        {
            "question": "3. The threat actor is known to deploy malware through a dropper. Identify the dropper process in the memory image, then review its process objects to recover all four payload execution control strings.",
            "format": "strings1:strings2:strings3:strings4",
        },
        {
            "question": "4. Further inspection of the process tree reveals an anomalous execution chain. A process with a missing parent suggests it was created in a suspended state before being terminated. Identify the legitimate executable that was hollowed and the malicious binary that was executed within it.",
            "format": "executable1:executable2",
        },
        {
            "question": "5. The threat actor established a persistence mechanism to ensure a malicious binary is executed upon every user logon, ultimately resulting in a DLL sideloading attack. Identify the registry key path used for this persistence mechanism.",
            "format": "HKEY_XXXX\\XXXX\\XXXX\\....",
        },
        {
            "question": "6. Reconstruct the attack sequence following the process hollowing activity. After establishing a reverse shell, the threat actor created a named pipe. What is the name of the pipe?",
            "format": r"\\strings\\strings",
        }
    ]

    # Pre-hashed answers (SHA-256 of the normalized correct answer).
    # Answers are normalized before hashing (strip + lowercase + / -> \).
    answer_hashes = [
        sha("C:\\Users\\SYN-Tech\\Falcon Sensor Early Access Program.pdf"),
        sha("UpdateAssistant.hta:svchost.exe"),
        sha("NSG:winhlp32:taskhostw:libcurl"),
        sha("RuntimeBroker.exe:GUP.exe"),
        sha("HKEY_CURRENT_USER\\Software\\Microsoft\\Windows\\CurrentVersion\\Run\\Windows Updater"),
        sha(r"\\NamedPipe\\backupsvc")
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

        print(f"{PURPLE}[+] Proud of you, we are.{RESET}")
    else:
        print(f"\n{CYAN}[=] Score: {correct_answers}/{total}{RESET}")


if __name__ == "__main__":
    main()