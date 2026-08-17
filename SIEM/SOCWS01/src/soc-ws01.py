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
            "question": "1. The victim was deceived by the ClickFix attack and followed the provided instructions, executing the supplied command three times. What is the timestamp of the final command execution?",
            "format": "YYYY-MM-DD HH:MM:SS",
        },
        {
            "question": "2. Reconstruct the staged malware delivery chain and identify the two malicious FQDNs contacted to download the subsequent payloads (Alphabetical Order)",
            "format": "FQDN1:FQDN2",
        },
        {
            "question": "3. Identify the threat actor's IP address used for C2. Then, determine the corresponding Autonomous System Number (ASN) and the country associated with the IP address.",
            "format": "IP_ADDRESS:ASN:COUNTRY_CODE",
        }
    ]

    # Pre-hashed answers (SHA-256 of the normalized correct answer).
    # Answers are normalized before hashing (strip + lowercase + / -> \).
    answer_hashes = [
        sha("2026-07-14 23:02:00"),
        sha("prep-phones-aqua-addition.trycloudflare.com:linda-proved-desktops-regression.trycloudflare.com"),
        sha("103.185.44.142:139456:ID"),
    ]

    MAX_ATTEMPTS = 5  # per question; set to None for unlimited

    print("Please answer the questions provided below:")
    print(f"{CYAN}(type 'quit' to exit){RESET}")

    correct_answers = 0
    submitted = [None, None, None]  # store correct submissions for flag derivation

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
        # print("\n")
        flag = derive_flag(submitted)
        colors = [CYAN]
        # colors = [RED, YELLOW, GREEN, CYAN, PURPLE]
        fl = "".join(colors[i % len(colors)] + ch for i, ch in enumerate(flag)) + RESET
        print(f"Here is your flag: {fl}")
        print("\n")
        print(f"{PURPLE}\n[+] Proud of you, we are.{RESET}")
    else:
        print(f"\n{CYAN}[=] Score: {correct_answers}/{total}{RESET}")

if __name__ == "__main__":
    main()