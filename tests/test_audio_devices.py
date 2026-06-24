import soundcard as sc

print("=" * 80)
print("Default speaker:")
print(sc.default_speaker())

print("\n" + "=" * 80)
print("All microphones including loopback:")
for i, mic in enumerate(sc.all_microphones(include_loopback=True)):
    print(f"[{i}] {mic.name}")

print("\n" + "=" * 80)
print("Tip:")
print("如果你想抓系统播放声音，优先找名字里带 loopback / Speakers / Headphones 的设备。")
print("如果后面用 VB-CABLE，就找 CABLE Output。")
