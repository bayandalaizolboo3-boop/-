
import time
import math
import sys
import os
import csv
import zipfile
from pathlib import Path

# Student information
STUDENT_ID = "202644900"
STUDENT_NAME = "졸보오"
LIMIT_SECONDS = 600
OUTPUT = Path("202644900_졸보오")
OUTPUT.mkdir(exist_ok=True)

# Global execution timer
PROGRAM_START = time.perf_counter()
DEADLINE = PROGRAM_START + LIMIT_SECONDS

# -------------------------------------------------
# Algorithm 1: Check every divisor from 2 to N-1
# -------------------------------------------------
def algorithm_1(n, deadline):
    count = 0
    for d in range(2, n):
        count += 1
        if count % 4096 == 0 and time.perf_counter() >= deadline:
            raise TimeoutError("10-minute limit reached")
        if n % d == 0:
            return False, count
    return True, count


# -------------------------------------------------
# Algorithm 2: Check divisors up to square root
# -------------------------------------------------
def algorithm_2(n, deadline):
    count = 0
    for d in range(2, math.isqrt(n) + 1):
        count += 1
        if count % 4096 == 0 and time.perf_counter() >= deadline:
            raise TimeoutError("10-minute limit reached")
        if n % d == 0:
            return False, count
    return True, count


# -------------------------------------------------
# Algorithm 3: Check only odd divisors
# -------------------------------------------------
def algorithm_3(n, deadline):
    if n < 2:
        return False, 0
    if n == 2:
        return True, 0
    if n % 2 == 0:
        return False, 1

    count = 0
    for d in range(3, math.isqrt(n) + 1, 2):
        count += 1
        if count % 4096 == 0 and time.perf_counter() >= deadline:
            raise TimeoutError("10-minute limit reached")
        if n % d == 0:
            return False, count
    return True, count


# -------------------------------------------------
# Algorithm 4: 6k +/- 1 optimization
# -------------------------------------------------
def algorithm_4(n, deadline):
    if n < 2:
        return False, 0
    if n in (2, 3):
        return True, 0
    if n % 2 == 0 or n % 3 == 0:
        return False, 1

    count = 0
    d = 5
    limit = math.isqrt(n)

    while d <= limit:
        count += 1
        if count % 4096 == 0 and time.perf_counter() >= deadline:
            raise TimeoutError("10-minute limit reached")
        if n % d == 0:
            return False, count

        count += 1
        if d + 2 <= limit and n % (d + 2) == 0:
            return False, count

        d += 6

    return True, count


ALGORITHMS = [
    ("Algorithm 1: Basic", algorithm_1),
    ("Algorithm 2: Square Root", algorithm_2),
    ("Algorithm 3: Odd Divisors", algorithm_3),
    ("Algorithm 4: 6k +/- 1", algorithm_4)
]


# Find a prime number at or above 10^k
def next_prime(n):
    if n <= 2:
        return 2
    n = n if n % 2 else n + 1
    while True:
        limit = math.isqrt(n)
        prime = True
        for d in range(3, limit + 1, 2):
            if n % d == 0:
                prime = False
                break
        if prime:
            return n
        n += 2


# -------------------------------------------------
# Trace example: N = 17
# -------------------------------------------------
def show_trace():
    n = 17
    count = 0
    lines = ["LOOP TRACE: N = 17"]

    for d in range(2, math.isqrt(n) + 1):
        count += 1
        lines.append(f"17 % {d} = {17 % d}")

    lines.append(f"Iteration count: {count}")
    lines.append("Result: 17 is a prime number")

    for line in lines:
        print(line)

    return "\n".join(lines)


# -------------------------------------------------
# Benchmark
# -------------------------------------------------
def run_benchmark():
    results = []
    print("\nPRIME NUMBER BENCHMARK")

    for exponent in range(1, 11):
        if time.perf_counter() >= DEADLINE:
            break

        n = next_prime(10 ** exponent)
        print(f"\nTesting N = {n}")

        for name, function in ALGORITHMS:
            if time.perf_counter() >= DEADLINE:
                break

            start = time.perf_counter()
            try:
                result, iterations = function(n, DEADLINE)
                elapsed = time.perf_counter() - start

                status = "Completed"
                print(
                    f"{name}: {result}, "
                    f"Time={elapsed:.8f}s, "
                    f"Iterations={iterations}"
                )

            except TimeoutError:
                elapsed = time.perf_counter() - start
                iterations = None
                result = None
                status = "Timeout"
                print(f"{name}: TIMEOUT")
                
            results.append({
                "Exponent": exponent,
                "N": n,
                "Algorithm": name,
                "Result": result,
                "Time (seconds)": elapsed,
                "Iterations": iterations,
                "Status": status
            })

            if status == "Timeout":
                break

        if time.perf_counter() >= DEADLINE:
            break

    return results


# -------------------------------------------------
# Export Excel and charts
# -------------------------------------------------
def export_excel(results):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill
    from openpyxl.chart import LineChart, Reference

    wb = Workbook()
    ws = wb.active
    ws.title = "Benchmark"

    headers = [
        "Exponent", "N", "Algorithm", "Prime Result",
        "Execution Time (s)", "Iteration Count", "Status"
    ]
    ws.append(headers)

    for r in results:
        ws.append([
            r["Exponent"], r["N"], r["Algorithm"],
            str(r["Result"]), r["Time (seconds)"],
            r["Iterations"], r["Status"]
        ])

    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill(
            "solid", fgColor="244062"
        )

    for col in ws.columns:
        ws.column_dimensions[col[0].column_letter].width = 23

    trace = wb.create_sheet("Loop Trace")
    trace.append(["Divisor", "Calculation", "Remainder"])
    for d in range(2, 5):
        trace.append([d, f"17 % {d}", 17 % d])

    wb.save(OUTPUT / "execution_data.xlsx")


def export_charts(results):
    import matplotlib.pyplot as plt

    plt.rcParams["axes.unicode_minus"] = False

    algorithms = [a[0] for a in ALGORITHMS]

    # Execution time chart
    plt.figure(figsize=(10, 6))
    for name in algorithms:
        data = [
            r for r in results
            if r["Algorithm"] == name
            and r["Status"] == "Completed"
        ]
        if data:
            plt.plot(
                [r["N"] for r in data],
                [r["Time (seconds)"] for r in data],
                marker="o", label=name
            )

    plt.xscale("log")
    plt.yscale("log")
    plt.xlabel("Input number N (log scale)")
    plt.ylabel("Execution time (seconds, log scale)")
    plt.title("Prime Algorithms - Execution Time")
    plt.grid(True, which="both")
    plt.legend()
    plt.tight_layout()
    plt.savefig(OUTPUT / "execution_time.png", dpi=200)
    plt.close()

    # Iteration count chart
    plt.figure(figsize=(10, 6))
    for name in algorithms:
        data = [
            r for r in results
            if r["Algorithm"] == name
            and r["Iterations"] is not None
        ]
        if data:
            plt.plot(
                [r["N"] for r in data],
                [r["Iterations"] for r in data],
                marker="o", label=name
            )

    plt.xscale("log")
    plt.yscale("log")
    plt.xlabel("Input number N (log scale)")
    plt.ylabel("Iteration count (log scale)")
    plt.title("Prime Algorithms - Iteration Comparison")
    plt.grid(True, which="both")
    plt.legend()
    plt.tight_layout()
    plt.savefig(OUTPUT / "iteration_count.png", dpi=200)
    plt.close()


# -------------------------------------------------
# Generate Korean PDF report
# -------------------------------------------------
def export_pdf(results, trace_text):
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table,
        TableStyle, PageBreak
    )
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.cidfonts import UnicodeCIDFont

    pdfmetrics.registerFont(
        UnicodeCIDFont("HYSMyeongJo-Medium")
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "KTitle", parent=styles["Title"],
        fontName="HYSMyeongJo-Medium",
        fontSize=19, leading=27
    )
    body = ParagraphStyle(
        "KBody", parent=styles["BodyText"],
        fontName="HYSMyeongJo-Medium",
        fontSize=9, leading=15
    )
    heading = ParagraphStyle(
        "KHeading", parent=styles["Heading2"],
        fontName="HYSMyeongJo-Medium",
        fontSize=13, leading=20
    )

    doc = SimpleDocTemplate(
        str(OUTPUT / "report.pdf"),
        pagesize=A4
    )
    story = []

    def p(text, style=body):
        story.append(Paragraph(text, style))
        story.append(Spacer(1, 8))

    p("소수 판별 알고리즘 구현 및 성능 비교 보고서", title_style)
    p("중간고사 과제 - 프로그래밍 실습", heading)
    p(f"학번: {STUDENT_ID}")
    p(f"이름: {STUDENT_NAME}")
    p("과제 주제: 소수 판별기 구현")

    p("1. 연구 목적", heading)
    p("본 과제에서는 서로 다른 네 가지 소수 판별 알고리즘을 구현하고, "
      "입력 크기에 따른 실행 시간과 반복 횟수를 측정하여 성능을 비교한다.")

    p("2. 알고리즘 설명", heading)
    p("알고리즘 1은 2부터 N-1까지 모든 정수를 검사한다. "
      "알고리즘 2는 제곱근까지 검사한다. "
      "알고리즘 3은 2를 제외한 홀수만 검사한다. "
      "알고리즘 4는 6k±1 후보만 검사하여 불필요한 나눗셈을 줄인다.")

    p("3. 수학적 정확성 및 시간 복잡도", heading)
    p("네 알고리즘은 정수 나눗셈의 나머지를 이용한다. "
      "알고리즘 1의 시간 복잡도는 O(N), "
      "알고리즘 2와 3은 O(√N), "
      "알고리즘 4 역시 O(√N)이다. "
      "정수 연산과 math.isqrt()를 사용하여 부동소수점 오차를 피한다.")

    p("4. 실험 방법", heading)
    p("10의 거듭제곱 이상에서 발견한 소수를 입력값으로 사용하였다. "
      "각 알고리즘의 실행 시간은 time.perf_counter()로 측정하고 "
      "반복 횟수를 기록하였다. 전체 실험에는 600초 제한을 적용하였다.")

    p("5. 실험 결과", heading)
    table_data = [[
        "N", "Algorithm", "Time(s)", "Iterations", "Status"
    ]]
    for r in results:
        table_data.append([
            str(r["N"]),
            r["Algorithm"].replace("Algorithm ", "A"),
            f'{r["Time (seconds)"]:.6f}',
            str(r["Iterations"]),
            r["Status"]
        ])

    t = Table(table_data, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#244062")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 7),
        ("FONTNAME", (0, 0), (-1, -1), "HYSMyeongJo-Medium"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
    ]))
    story.append(t)
    story.append(Spacer(1, 12))

    p("6. 결과 분석 및 결론", heading)
    completed = [
        r for r in results if r["Status"] == "Completed"
    ]

    if completed:
        fastest = min(completed, key=lambda x: x["Time (seconds)"])
        fewest = min(completed, key=lambda x: x["Iterations"])
        p("측정 결과 중 가장 짧은 실행 시간은 "
          f'{fastest["Algorithm"]}에서 관찰되었으며, '
          f'N={fastest["N"]}일 때 '
          f'{fastest["Time (seconds)"]:.6f}초였다.')
        p("가장 적은 반복 횟수는 "
          f'{fewest["Algorithm"]}에서 관찰되었다.')
    else:
        p("완료된 측정 결과가 없습니다.")

    p("일반적으로 제곱근 기반 알고리즘은 N-1까지 검사하는 "
      "기본 알고리즘보다 큰 입력에서 효율적이다. "
      "실제 성능은 컴퓨터 환경과 입력값에 따라 달라질 수 있다.")

    p("7. 루프 추적 예시", heading)
    p(trace_text.replace("\n", "<br/>"))

    p("8. 예외 처리", heading)
    p("실험은 600초 제한을 확인하며, 제한을 초과하면 "
      "TimeoutError를 발생시켜 해당 측정을 중단한다. "
      "측정 결과에는 완료 여부를 기록한다.")

    doc.build(story)


# -------------------------------------------------
# Save CSV and ZIP
# -------------------------------------------------
def export_csv(results):
    with open(
        OUTPUT / "execution_data.csv",
        "w", newline="", encoding="utf-8-sig"
    ) as f:
        writer = csv.DictWriter(f, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)


def make_zip():
    zip_path = Path("202644900_Zolboo.zip")
    with zipfile.ZipFile(
        zip_path, "w", zipfile.ZIP_DEFLATED
    ) as z:
        for file in OUTPUT.iterdir():
            z.write(file, arcname=file.name)
    print(f"\nZIP created: {zip_path.resolve()}")


# -------------------------------------------------
# Main
# -------------------------------------------------
def main():
    print("Student:", STUDENT_ID, STUDENT_NAME)

    trace = show_trace()
    results = run_benchmark()

    if not results:
        print("No benchmark results.")
        return

    export_excel(results)
    export_charts(results)
    export_csv(results)
    export_pdf(results, trace)

    end = time.perf_counter()
    print(f"\nTotal execution time: {end - PROGRAM_START:.4f} seconds")

    make_zip()
    print("All tasks completed.")


if __name__ == "__main__":
    try:
        main()
    except ImportError as e:
        print("Required packages are missing:", e)
        print("Install: pip install openpyxl matplotlib reportlab")
    except Exception as e:
        print("Program error:", e)
