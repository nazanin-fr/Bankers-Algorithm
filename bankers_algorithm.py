"""نمونه‌ای آموزشی از الگوریتم بانکدار برای اجتناب از بن‌بست."""

import sys

# پنج پردازه و سه نوع منبع A، B و C داریم.
available = [3, 3, 2]
max_matrix = [
    [7, 5, 3],  # P0
    [3, 2, 2],  # P1
    [9, 0, 2],  # P2
    [2, 2, 2],  # P3
    [4, 3, 3],  # P4
]
allocation = [
    [0, 1, 0],  # P0
    [2, 0, 0],  # P1
    [3, 0, 2],  # P2
    [2, 1, 1],  # P3
    [0, 0, 2],  # P4
]


def calculate_need():
    """نیاز باقی‌مانده هر پردازه را از تفاضل Max و Allocation بساز."""
    return [
        [maximum - allocated for maximum, allocated in zip(max_row, alloc_row)]
        for max_row, alloc_row in zip(max_matrix, allocation)
    ]


# این ماتریس همراه با هر تخصیص موفق به‌روز می‌شود.
need = calculate_need()


def print_need():
    """ماتریس نیاز فعلی را در قالب یک جدول خوانا چاپ کن."""
    print("\nماتریس نیاز (Need):")
    print("Process    A    B    C")
    for process_id, row in enumerate(need):
        print(f"P{process_id:<9}" + "".join(f"{value:<5}" for value in row))


def safety_check():
    """بدون تغییر وضعیت واقعی، امن بودن و توالی امن را برگردان."""
    # Work نسخه‌ای موقت است؛ Finish پایان فرضی پردازه‌ها را نگه می‌دارد.
    work = available.copy()
    finish = [False] * len(allocation)
    safe_sequence = []

    while len(safe_sequence) < len(allocation):
        found = False
        for process_id in range(len(allocation)):
            # پردازه فقط وقتی اجرا می‌شود که تمام نیازش با Work تأمین شود.
            if not finish[process_id] and all(
                required <= free for required, free in zip(need[process_id], work)
            ):
                # پس از پایان فرضی، منابع تخصیص‌یافته به Work بازمی‌گردند.
                for resource_id in range(len(work)):
                    work[resource_id] += allocation[process_id][resource_id]
                finish[process_id] = True
                safe_sequence.append(process_id)
                found = True

        # اگر هیچ پردازه دیگری اجرا نشود، توالی کامل امن وجود ندارد.
        if not found:
            return False, safe_sequence

    return True, safe_sequence


def print_safety_result(is_safe, sequence):
    """نتیجه بررسی امنیت و در صورت وجود، توالی امن را نمایش بده."""
    if is_safe:
        print("سیستم در وضعیت امن (Safe State) قرار دارد")
        print("توالی امن: " + " -> ".join(f"P{process_id}" for process_id in sequence))
    else:
        print("سیستم در وضعیت ناامن (Unsafe) است و احتمال بن‌بست وجود دارد")


def request_resources(process_id, request_vector):
    """درخواست را بررسی و فقط در صورت حفظ امنیت تخصیص بده.

    خروجی True به معنی پذیرش و False به معنی رد یا انتظار درخواست است.
    """
    # ورودی نامعتبر نباید باعث تغییر ماتریس‌ها یا استفاده از اندیس منفی شود.
    if type(process_id) is not int or not 0 <= process_id < len(allocation):
        print("شناسه پردازه نامعتبر است.")
        return False
    if not isinstance(request_vector, (list, tuple)) or len(request_vector) != len(available):
        print("بردار درخواست باید به تعداد انواع منابع عضو داشته باشد.")
        return False
    if any(type(amount) is not int or amount < 0 for amount in request_vector):
        print("مقدار هر درخواست باید یک عدد صحیح نامنفی باشد.")
        return False

    # درخواست بیش از حداکثر نیاز اعلام‌شده مجاز نیست.
    if any(amount > remaining for amount, remaining in zip(request_vector, need[process_id])):
        print("درخواست از نیاز باقی‌مانده پردازه بیشتر است.")
        return False
    # اگر منابع کافی نباشند، پردازه باید منتظر بماند.
    if any(amount > free for amount, free in zip(request_vector, available)):
        print("منابع کافی موجود نیست؛ پردازه باید منتظر بماند.")
        return False

    # ابتدا تخصیص را به‌طور موقت در هر سه ساختار اعمال می‌کنیم.
    for resource_id, amount in enumerate(request_vector):
        available[resource_id] -= amount
        allocation[process_id][resource_id] += amount
        need[process_id][resource_id] -= amount

    is_safe, sequence = safety_check()
    if is_safe:
        print("درخواست پذیرفته و منابع تخصیص داده شدند.")
        print_safety_result(is_safe, sequence)
        return
        True

    # وضعیت ناامن است؛ تمام تغییرات موقت را دقیقاً برمی‌گردانیم.
    for resource_id, amount in enumerate(request_vector):
        available[resource_id] += amount
        allocation[process_id][resource_id] -= amount
        need[process_id][resource_id] += amount
    print("درخواست رد شد؛ تخصیص موقت باعث وضعیت ناامن می‌شد و بازگردانده شد.")
    return False


def main():
    """وضعیت اولیه و یک نمونه درخواست منابع را نمایش بده."""
    print_need()
    print_safety_result(*safety_check())

    # نمونه کتابی: پردازه P1 یک واحد A و دو واحد C درخواست می‌کند.
    print("\nدرخواست P1: [1, 0, 2]")
    request_resources(1, [1, 0, 2])
    print_need()


if __name__ == "__main__":
    # خروجی فارسی حتی هنگام هدایت خروجی در ویندوز با UTF-8 نوشته می‌شود.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()