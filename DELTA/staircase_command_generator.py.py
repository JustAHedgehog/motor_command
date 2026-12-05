import os
import csv
import matplotlib.pyplot as plt

def generate_staircase_commands(
    init_rpm=0,
    max_rpm=750,
    step_rpm=30,
    ramp_ms=200,
    dwell_ms=500
):
    if step_rpm <= 0 or max_rpm <= 0:
        raise ValueError("max_rpm 與 step_rpm 必須大於 0")
    if max_rpm % step_rpm != 0:
        print(f"⚠️ 提醒：{max_rpm} 無法被 {step_rpm} 整除，最高階將取至最接近的倍數。")

    # 1. 上升段：從 step_rpm 到 max_rpm
    up_levels = list(range(step_rpm, max_rpm + 1, step_rpm))
    # 2. 下降段：從最高階的前一階一路降回 0
    peak_actual = up_levels[-1]
    down_levels = list(range(peak_actual - step_rpm, -1, -step_rpm))
    if down_levels[-1] != 0:
        down_levels.append(0)

    all_levels = up_levels + down_levels

    commands = [{
        "step": 0,
        "target_rpm": float(init_rpm),
        "ramp_ms": 0,
        "dwell_ms": 0
    }]

    for idx, rpm in enumerate(all_levels, start=1):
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
init_rpm = 0
max_rpm = 750
step_rpm = 30
ramp_time_ms = 200
dwell_time_ms = 500  # 每階停留時間 (ms)，可依測試需求調整

commands = generate_staircase_commands(
    init_rpm=init_rpm,
    max_rpm=max_rpm,
    step_rpm=step_rpm,
    ramp_ms=ramp_time_ms,
    dwell_ms=dwell_time_ms
)

print(f"✅ 共產生 {len(commands) - 1} 個階梯步階 (含 Step 0 共 {len(commands)} 筆指令)")

# ==========================================
# 波形預覽
# ==========================================
t_plot = [0.0]
rpm_plot = [float(commands[0]["target_rpm"])]

for cmd in commands[1:]:
    # 爬坡段
    t_plot.append(t_plot[-1] + cmd["ramp_ms"] / 1000.0)
    rpm_plot.append(cmd["target_rpm"])
    # 停留段
    t_plot.append(t_plot[-1] + cmd["dwell_ms"] / 1000.0)
    rpm_plot.append(cmd["target_rpm"])

plt.figure(figsize=(12, 5))
plt.plot(t_plot, rpm_plot, "b.-", label=f"Staircase ({step_rpm} RPM step, Ramp {ramp_time_ms} ms)")
plt.title(f"Staircase Profile: 0 -> {max_rpm} -> 0 RPM (Step: {step_rpm} RPM)")
plt.xlabel("Time (s)")
plt.ylabel("Speed (RPM)")
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.show()

# ==========================================
# 匯出 CSV
# ==========================================
choice = input("\n❓ 是否要匯出此階梯指令為 CSV？(y/n): ").strip().lower()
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