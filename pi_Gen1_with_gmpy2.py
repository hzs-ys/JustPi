import math
import time
import sys
import os
import threading

# ==============================
# 参数设置
# ==============================

START_DIGITS = 10000
GROWTH = 2
GUARD_DIGITS = 40
REFRESH = 0.25
AUTO_SAVE = True
SAVE_FILE = "pi_result.txt"

# 解除 Python 3.11+ 整数转字符串限制
if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)

# 优先使用 GMP 加速
try:
    import gmpy2
    Integer = gmpy2.mpz
    isqrt = gmpy2.isqrt
    ENGINE = "GMP / gmpy2"
except ImportError:
    Integer = int
    isqrt = math.isqrt
    ENGINE = "Python Big Integer"

C3 = Integer(640320 ** 3 // 24)
DIGITS_PER_TERM = 14.181647462725477

state = {
    "digits": 0,
    "target": START_DIGITS,
    "terms": 0,
    "total_terms": 1,
    "speed": 0,
    "phase": "Initializing",
    "preview": "3.141592653589793...",
    "last_time": 0
}

start_time = time.perf_counter()
stop_event = threading.Event()


# ==============================
# Chudnovsky 二分拆分算法
# ==============================

def binary_split(a, b):
    if b - a == 1:
        if a == 0:
            P = Q = Integer(1)
        else:
            P = Integer(
                (6 * a - 5)
                * (2 * a - 1)
                * (6 * a - 1)
            )
            Q = Integer(a) ** 3 * C3

        T = P * (13591409 + 545140134 * a)

        if a % 2:
            T = -T

        state["terms"] += 1
        return P, Q, T

    m = (a + b) // 2

    P1, Q1, T1 = binary_split(a, m)
    P2, Q2, T2 = binary_split(m, b)

    return (
        P1 * P2,
        Q1 * Q2,
        T1 * Q2 + P1 * T2
    )


# ==============================
# 实时终端监控
# ==============================

def display():
    while not stop_event.is_set():
        elapsed = time.perf_counter() - start_time

        digits = state["digits"]
        target = state["target"]
        terms = state["terms"]
        total = state["total_terms"]

        progress = min(1, terms / max(1, total))
        width = 36
        filled = int(width * progress)

        bar = "█" * filled + "░" * (width - filled)

        hours = int(elapsed // 3600)
        minutes = int(elapsed % 3600 // 60)
        seconds = int(elapsed % 60)

        runtime = f"{hours:02}:{minutes:02}:{seconds:02}"

        precision = (
            f"10^(-{digits})" if digits else "Pending"
        )

        screen = (
            "\033[2J\033[H"
            "\033[96m"
            "========================================\n"
            "        PI INFINITY ENGINE v1.0\n"
            "========================================\n"
            "\033[0m"
            f"Engine       : {ENGINE}\n"
            f"Algorithm    : Chudnovsky + BS\n"
            f"Status       : {state['phase']}\n"
            "----------------------------------------\n"
            f"Digits done  : {digits:,}\n"
            f"Next target  : {target:,}\n"
            f"Speed        : {state['speed']:,.0f} digits/s\n"
            f"Average      : {digits / max(elapsed, 0.001):,.0f} digits/s\n"
            f"Precision    : {precision}\n"
            f"Guard digits : {GUARD_DIGITS}\n"
            f"Runtime      : {runtime}\n"
            f"Last round   : {state['last_time']:.3f} s\n"
            "----------------------------------------\n"
            f"Series terms : {terms:,}/{total:,}\n"
            f"\033[92m[{bar}] {progress * 100:6.2f}%\033[0m\n"
            "----------------------------------------\n"
            f"PI = {state['preview']}\n"
            "----------------------------------------\n"
            "Press Ctrl+C to stop.\n"
        )

        sys.stdout.write(screen)
        sys.stdout.flush()
        stop_event.wait(REFRESH)


# ==============================
# 无限精度计算
# ==============================

def main():
    digits = START_DIGITS
    previous_terms = 0

    P = Q = Integer(1)
    T = Integer(0)

    monitor = threading.Thread(
        target=display,
        daemon=True
    )
    monitor.start()

    try:
        while True:
            round_start = time.perf_counter()
            old_digits = state["digits"]

            precision = digits + GUARD_DIGITS

            n = int(
                precision / DIGITS_PER_TERM
            ) + 2

            state["target"] = digits
            state["total_terms"] = n
            state["terms"] = previous_terms
            state["phase"] = "Computing series"

            # 只计算新增级数，复用旧结果
            p, q, t = binary_split(
                previous_terms, n
            )

            T = T * q + P * t
            P = P * p
            Q = Q * q

            previous_terms = n

            # 高精度整数平方根
            state["phase"] = "Integer square root"

            scale = Integer(10) ** precision
            root = isqrt(
                Integer(10005) * scale * scale
            )

            # 计算圆周率
            state["phase"] = "Final division"

            pi_scaled = (
                Q * 426880 * root
            ) // T

            # 去除额外保护位
            pi_scaled //= Integer(10) ** GUARD_DIGITS

            state["phase"] = "Formatting digits"

            raw = str(pi_scaled)
            result = raw[0] + "." + raw[1:]

            duration = time.perf_counter() - round_start

            state["digits"] = len(raw) - 1
            state["speed"] = (
                (state["digits"] - old_digits)
                / max(duration, 0.000001)
            )
            state["last_time"] = duration
            state["preview"] = result[:62] + "..."

            # 自动保存最新完整结果
            if AUTO_SAVE:
                state["phase"] = "Saving result"

                temp_file = SAVE_FILE + ".tmp"

                with open(temp_file, "w") as f:
                    f.write(result)

                os.replace(temp_file, SAVE_FILE)

            # 释放本轮不再使用的大整数
            del p, q, t
            del scale, root, pi_scaled
            del raw, result

            # 下一轮精度翻倍
            digits *= GROWTH

    except KeyboardInterrupt:
        pass

    except MemoryError:
        print("\nDevice memory exhausted.")

    finally:
        stop_event.set()
        monitor.join(timeout=1)

        print("\n================================")
        print("Calculation stopped.")
        print(f"Completed: {state['digits']:,} digits")

        if AUTO_SAVE and os.path.exists(SAVE_FILE):
            print(f"Saved to: {os.path.abspath(SAVE_FILE)}")

        print("================================")


if __name__ == "__main__":
    main()