import ollama

SYSTEM_PROMPT = open("system_prompt.txt", encoding="utf-8").read()

print("=" * 50)
print("چت‌بات آفلاین چندزبانه")
print("زبان‌ها: فارسی | عربی | ژاپنی | کره‌ای")
print("حالت‌ها: دوستانه | عامیانه | صمیمی")
print("=" * 50)
print("مثال: فارسی - صمیمی")
print("برای خروج بنویس: خروج\n")

# حالت پیش‌فرض
current_language = "فارسی"
current_mode = "دوستانه"

messages = [
    {"role": "system", "content": SYSTEM_PROMPT}
]

while True:
    user_input = input(f"[{current_language} - {current_mode}] تو: ").strip()

    if user_input.lower() in ["خروج", "exit", "quit"]:
        print("خداحافظ!")
        break

    # تشخیص تغییر زبان و حالت
    if " - " in user_input and len(user_input.split(" - ")) == 2:
        lang, mode = user_input.split(" - ")
        if lang.strip() in ["فارسی", "عربی", "ژاپنی", "کره‌ای"]:
            current_language = lang.strip()
        if mode.strip() in ["دوستانه", "عامیانه", "صمیمی"]:
            current_mode = mode.strip()
        print(f"→ زبان و حالت تغییر کرد به: {current_language} - {current_mode}")
        continue

    # ساخت پرامپت با حالت فعلی
    full_prompt = f"الان در حالت «{current_mode}» و زبان «{current_language}» هستی. به این پیام جواب بده:\n{user_input}"

    messages.append({"role": "user", "content": full_prompt})

    try:
        response = ollama.chat(
            model="qwen2.5:3b",
            messages=messages,
            options={"temperature": 0.7}
        )
        answer = response["message"]["content"]
        print(f"\nبات: {answer}\n")
        messages.append({"role": "assistant", "content": answer})

        # جلوگیری از طولانی شدن حافظه
        if len(messages) > 12:
            messages = [messages[0]] + messages[-10:]

    except Exception as e:
        print(f"خطا: {e}")
        print("مطمئن شو Ollama روشنه و مدل رو دانلود کردی.")
