import os
import csv
import matplotlib.pyplot as plt


def generate_staircase_commands(
    max_rpm=750,
    step_rpm=30,
    ramp_ms=200,
    dwell_ms=500,
    max_active_steps=98
):
    if step_rpm <= 0 or max_rpm <= 0:
        raise ValueError("max_rpm 與 step_rpm 必須大於 0")

    # 1. 上升段 (30 -> 750) 與下降段 (720 -> 30)，扣除尾端 0 rpm
    up_levels = list(range(step_rpm, max_rpm + 1, step_rpm))
    peak_actual = up_levels[-1]
    down_levels = list(range(peak_actual - step_rpm, 0, -step_rpm))
    
    # 預留 PATH 99 給 0 rpm 停止，故非零有效指令最多 98 筆
    active_levels = (up_levels + down_levels)[:max_active_steps]

    commands = []
    for idx, rpm in enumerate(active_levels):
        commands.append({
            "step": idx,
            "target_rpm": float(rpm),
            "ramp_ms": int(ramp_ms),
            "dwell_ms": int(dwell_ms)
        })

    return commands


# ==========================================
# 參數設定區
# ==========================================
max_rpm = 750
step_rpm = 30
ramp_time_ms = 200
dwell_time_ms = 500

commands = generate_staircase_commands(
    max_rpm=max_rpm,
    step_rpm=step_rpm,
    ramp_ms=ramp_time_ms,
    dwell_ms=dwell_time_ms,
    max_active_steps=98
)

print(f"✅ 共產生 {len(commands)} 筆非零轉速指令 (起點 {commands[0]['target_rpm']} RPM，末點 {commands[-1]['target_rpm']} RPM)")

# ==========================================
# 波形預覽 (尾端只留單一 0.0 RPM)
# ==========================================
t_plot = [0.0]
rpm_plot = [0.0]

for cmd in commands:
    t_plot.append(t_plot[-1] + cmd["ramp_ms"] / 1000.0)
    rpm_plot.append(cmd["target_rpm"])
    t_plot.append(t_plot[-1] + cmd["dwell_ms"] / 1000.0)
    rpm_plot.append(cmd["target_rpm"])

# 最後降至 0 RPM（僅 1 個 0.0 點）
t_plot.append(t_plot[-1] + ramp_time_ms / 1000.0)
rpm_plot.append(0.0)

print("rpm_plot 尾端確認:", rpm_plot[-4:])

plt.figure(figsize=(12, 5))
plt.plot(t_plot, rpm_plot, "b.-", label=f"Staircase ({step_rpm} RPM step, Ramp {ramp_time_ms} ms)")
plt.title(f"Staircase Profile: {step_rpm} -> {max_rpm} -> {commands[-1]['target_rpm']} -> 0 RPM")
plt.xlabel("Time (s)")
plt.ylabel("Speed (RPM)")
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.show()

# ==========================================
# 匯出 CSV (不含 0 rpm)
# ==========================================
choice = input("\n❓ 是否要匯出此階梯指令為 CSV（不含 0 rpm）？(y/n): ").strip().lower()
if choice in ["y", "yes"]:
    os.makedirs("DELTA", exist_ok=True)
    csv_path = os.path.join("DELTA", f"motor_staircase_0to{max_rpm}_step{step_rpm}_ramp{ramp_time_ms}ms.csv")
    with open(csv_path, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["step", "target_rpm", "ramp_ms", "dwell_ms"])
        writer.writeheader()
        writer.writerows(commands)
    print(f"✅ 已匯出：{csv_path}")
else:
    print("❌ 已取消匯出。")