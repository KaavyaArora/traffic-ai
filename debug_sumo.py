"""
Run this FIRST before the GA code.
It will tell you exactly why SUMO is returning -9999.
"""
import os, sys, subprocess

# ── 1. Check SUMO is installed ──────────────────────────────
result = subprocess.run(["which", "sumo"], capture_output=True, text=True)
print("SUMO path    :", result.stdout.strip() or "❌ NOT FOUND")

result = subprocess.run(["sumo", "--version"], capture_output=True, text=True)
print("SUMO version :", result.stdout.split("\n")[0] if result.returncode == 0 else "❌ NOT FOUND")

# ── 2. Check files exist ─────────────────────────────────────
files = [
    "sumo_sim/net.net.xml",
    "sumo_sim/routes.rou.xml",
    "sumo_sim/tls.add.xml",
    "sumo_sim/sim.sumocfg",
]
print("\n📁 File check:")
for f in files:
    exists = os.path.exists(f)
    size   = os.path.getsize(f) if exists else 0
    print(f"  {'✅' if exists else '❌'} {f}  ({size} bytes)")

# ── 3. Run SUMO WITH stderr visible ─────────────────────────
print("\n🔍 Running SUMO with full error output:")
print("-" * 50)

# First generate tls.add.xml if missing
if not os.path.exists("sumo_sim/tls.add.xml"):
    os.makedirs("sumo_sim", exist_ok=True)
    with open("sumo_sim/tls.add.xml", "w") as f:
        f.write("""<additional>
    <tlLogic id="C" type="static">
        <phase duration="30" state="GGrr"/>
        <phase duration="3"  state="yyrr"/>
        <phase duration="30" state="rrGG"/>
        <phase duration="3"  state="rryy"/>
    </tlLogic>
</additional>""")

result = subprocess.run(
    ["sumo", "-c", "sumo_sim/sim.sumocfg"],
    capture_output=True,
    text=True
)
print("Return code:", result.returncode)
print("\nSTDOUT:\n", result.stdout[:2000] or "(empty)")
print("\nSTDERR:\n", result.stderr[:2000] or "(empty)")

# ── 4. Check tripinfo output ─────────────────────────────────
print("\n📄 tripinfo.xml check:")
if os.path.exists("tripinfo.xml"):
    size = os.path.getsize("tripinfo.xml")
    print(f"  ✅ exists ({size} bytes)")
    with open("tripinfo.xml") as f:
        print(f.read()[:500])
else:
    print("  ❌ NOT created — SUMO failed before writing output")

# ── 5. Check TLS state string length ────────────────────────
print("\n🚦 TLS state string check:")
import xml.etree.ElementTree as ET
try:
    net = ET.parse("sumo_sim/net.net.xml")
    for tl in net.findall(".//tlLogic"):
        print(f"  TL id={tl.attrib.get('id')} has phases:")
        for ph in tl.findall("phase"):
            state = ph.attrib.get("state","")
            print(f"    duration={ph.attrib.get('duration')}  state='{state}'  len={len(state)}")
except Exception as e:
    print("  Could not parse net.xml:", e)

print("\n" + "="*50)
print("Share the output above to diagnose the issue.")