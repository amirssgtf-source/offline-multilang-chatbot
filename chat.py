import ollama
import sys

try:
    SYSTEM_PROMPT = open("system_prompt.txt", encoding="utf-8").read()
except FileNotFoundError:
    print("فایل system_prompt.txt پیدا نشد!")
    input("اینتر بزن برای خروج...")
    sys.exit()

print("=" * 55)
print("     چت‌بات آفلاین چندزبانه")
print("زبان‌ها: فارسی | عربی | ژاپنی | کره‌ای")
print("حالت‌ها: دوستانه | عامیانه | صمیمی")
print("=" * 55)
print("مثال برای تغییر حالت: فارسی - صمیمی")
print("برای خروج بنویس: خروج")
print()

current_language = "فارسی"
current_mode = "دوستانه"

messages = [
    {"role": "system", "content": SYSTEM_PROMPT}
]

while True:
    try:
        user_input = input(f"[{current_language} - {current_mode}] تو: ").strip()
    except (KeyboardInterrupt, EOFError):
        print("\nخداحافظ!")
        break

    if not user_input:
        continue

    if user_input.lower() in ["خروج", "exit", "quit"]:
        print("خداحافظ!")
        break

    # تغییر زبان و حالت
    if " - " in user_input:
        parts = user_input.split(" - ")
        if len(parts) == 2:
            lang = parts[0].strip()
            mode = parts[1].strip()
            changed = False
            if lang in ["فارسی", "عربی", "ژاپنی", "کره‌ای"]:
                current_language = lang
                changed = True
            if mode in ["دوستانه", "عامیانه", "صمیمی"]:
                current_mode = mode
                changed = True
            if changed:
                print(f"→ تغییر کرد به: {current_language} - {current_mode}\n")
                continue

    full_prompt = f"الان در حالت «{current_mode}» و زبان «{current_language}» هستی. فقط به همین زبان و با همین لحن جواب بده.\n\nپیام کاربر: {user_input}"

    messages.append({"role": "user", "content": full_prompt})

    try:
        response = ollama.chat(
            model="qwen2.5:3b",
            messages=messages,
            options={
                "temperature": 0.75,
                "num_predict": 512
            }
        )
        answer = response["message"]["content"].strip()
        print(f"\nبات: {answer}\n")
        messages.append({"role": "assistant", "content": answer})

        # محدود کردن حافظه مکالمه
        if len(messages) > 14:
            messages = [messages[0]] + messages[-12:]

    except Exception as e:
        print(f"\nخطا: {e}")
        print("لطفاً مطمئن شو که:")
        print("1. Ollama نصب و روشنه")
        print("2. مدل qwen2.5:3b رو دانلود کردی (دستور: ollama pull qwen2.5:3b)\n")
