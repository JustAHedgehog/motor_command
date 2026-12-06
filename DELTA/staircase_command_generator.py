import os
import csv
import matplotlib.pyplot as plt


def generate_range_staircase_commands(
    initial_rpm=300,
    max_rpm=750,
    step_rpm=30,
    ramp_ms=200,
    dwell_ms=5000,
    max_active_steps=98
):
    if step_rpm <= 0:
        raise ValueError("step_rpm 必須大於 0")
    if max_rpm <= initial_rpm:
        raise ValueError("max_rpm 必須大於 initial_rpm")

    # 1. 上升段：從 initial_rpm 到 max_rpm
    up_levels = list(range(initial_rpm, max_rpm + 1, step_rpm))
    peak_actual = up_levels[-1]

    # 2. 下降段：(peak_actual - step_rpm) -> initial_rpm
    down_levels = list(range(peak_actual - step_rpm, initial_rpm - 1, -step_rpm))

    # 3. 僅排除尾端 0 rpm（留給 PATH 99 停止指令處理）
    active_levels = [float(rpm) for rpm in (up_levels + down_levels) if rpm > 0]

    if len(active_levels) > max_active_steps:
        print(f"⚠️ [硬體限制] 總步階數 {len(active_levels)} 超過上限 {max_active_steps}，將截斷至 {max_active_steps} 步（保留 PATH 99 給 0 RPM）。")
        active_levels = active_levels[:max_active_steps]

    commands = []
    for idx, rpm in enumerate(active_levels):
        commands.append({
            "step": idx,
            "target_rpm": rpm,
            "ramp_ms": int(ramp_ms),
            "dwell_ms": int(dwell_ms)
        })

    return commands


# ==========================================
# 參數設定區（統一使用 dwell_time_ms 作為停留時間）
# ==========================================
initial_rpm = 300        # 起始／回返轉速 (RPM)
max_rpm = 600            # 最高轉速 (RPM)
step_rpm = 30            # 步階間隔 (RPM)
ramp_time_ms = 200       # 一般步階加減速時間 (ms)
dwell_time_ms = 5000     # 統一停留時間 (ms)

commands = generate_range_staircase_commands(
    initial_rpm=initial_rpm,
    max_rpm=max_rpm,
    step_rpm=step_rpm,
    ramp_ms=ramp_time_ms,
    dwell_ms=dwell_time_ms,
    max_active_steps=98
)

print(f"✅ 區間 [{initial_rpm} -> {max_rpm} -> {initial_rpm}] 共產生 {len(commands)} 筆非零轉速指令（首筆: {commands[0]['target_rpm']} RPM，末筆: {commands[-1]['target_rpm']} RPM）")

# ==========================================
# 波形預覽（避免 initial_rpm > step_rpm 時起段與 commands[0] 重複）
# ==========================================
edge_ramp_ms = ramp_time_ms * 10 if initial_rpm > step_rpm else ramp_time_ms

t_plot = [0.0]
rpm_plot = [0.0]

if initial_rpm > step_rpm:
    # 0 -> initial_rpm（斜率為 10 倍 ramp_time_ms），並停留 dwell_time_ms
    t_plot.append(t_plot[-1] + edge_ramp_ms / 1000.0)
    rpm_plot.append(float(initial_rpm))

    t_plot.append(t_plot[-1] + dwell_time_ms / 1000.0)
    rpm_plot.append(float(initial_rpm))

    plot_steps = commands[1:]  # 跳過已由起段處理的 initial_rpm，直接接下一階
else:
    plot_steps = commands

for cmd in plot_steps:
    t_plot.append(t_plot[-1] + cmd["ramp_ms"] / 1000.0)
    rpm_plot.append(cmd["target_rpm"])
    t_plot.append(t_plot[-1] + cmd["dwell_ms"] / 1000.0)
    rpm_plot.append(cmd["target_rpm"])

# 最終結束歸零（僅 1 個 0.0 點）
t_plot.append(t_plot[-1] + edge_ramp_ms / 1000.0)
rpm_plot.append(0.0)

plt.figure(figsize=(12, 5))
plt.plot(
    t_plot,
    rpm_plot,
    "b.-",
    label=f"0 -> {initial_rpm} -> {max_rpm} -> {initial_rpm} -> 0 RPM (Dwell: {dwell_time_ms} ms, Edge Ramp: {edge_ramp_ms} ms)"
)
plt.title(f"Staircase Profile: 0 -> {initial_rpm} -> {max_rpm} -> {initial_rpm} -> 0 RPM ({len(commands)} CSV Steps)")
plt.xlabel("Time (s)")
plt.ylabel("Speed (RPM)")
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.show()

# ==========================================
# 匯出 CSV（不含 0 rpm）
# ==========================================
choice = input("\n❓ 是否要匯出此階梯指令為 CSV（不含 0 rpm）？(y/n): ").strip().lower()
if choice in ["y", "yes"]:
    os.makedirs("DELTA", exist_ok=True)
    csv_path = os.path.join(
        "DELTA",
        f"motor_staircase_{initial_rpm}to{max_rpm}_step{step_rpm}_ramp{ramp_time_ms}ms_dwell{dwell_time_ms}ms.csv"
    )
    with open(csv_path, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["step", "target_rpm", "ramp_ms", "dwell_ms"])
        writer.writeheader()
        writer.writerows(commands)
    print(f"✅ 已匯出：{csv_path}")
else:
    print("❌ 已取消匯出。")