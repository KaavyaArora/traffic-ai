import os, random, subprocess, json
import numpy as np
import xml.etree.ElementTree as ET

from detection.yolo_detect import detect_vehicles
from detection.weighting import compute_density


SIM_DIR    = "sumo_sim"
NET_FILE   = f"{SIM_DIR}/net.net.xml"
ROUTE_FILE = f"{SIM_DIR}/routes.rou.xml"
TLS_FILE   = f"{SIM_DIR}/tls.add.xml"
CFG_FILE   = f"{SIM_DIR}/sim.sumocfg"

POP_SIZE    = 10
GENERATIONS = 8
YELLOW      = 4
MIN_G, MAX_G = 10, 60

os.makedirs(SIM_DIR, exist_ok=True)



def build_network():
    if os.path.exists(NET_FILE):
        print(" Network already exists")
        return

    with open(f"{SIM_DIR}/nodes.nod.xml", "w") as f:
        f.write("""<nodes>
<node id="C" x="0" y="0" type="traffic_light"/>
<node id="N" x="0" y="300"/>
<node id="S" x="0" y="-300"/>
<node id="E" x="300" y="0"/>
<node id="W" x="-300" y="0"/>
</nodes>""")

    with open(f"{SIM_DIR}/edges.edg.xml", "w") as f:
        f.write("""<edges>
<edge id="NC" from="N" to="C"/>
<edge id="CN" from="C" to="N"/>
<edge id="SC" from="S" to="C"/>
<edge id="CS" from="C" to="S"/>
<edge id="EC" from="E" to="C"/>
<edge id="CE" from="C" to="E"/>
<edge id="WC" from="W" to="C"/>
<edge id="CW" from="C" to="W"/>
</edges>""")

    subprocess.run([
        "netconvert",
        "-n", f"{SIM_DIR}/nodes.nod.xml",
        "-e", f"{SIM_DIR}/edges.edg.xml",
        "-o", NET_FILE,
        "--tls.default-type", "static"
    ])



def generate_routes():
    with open(ROUTE_FILE, "w") as f:
        f.write("""<routes>
<vType id="car" accel="2.0" decel="4.5"/>
<route id="NS" edges="NC CS"/>
<route id="EW" edges="EC CW"/>
""")

        for i in range(50):
            f.write(f'<vehicle id="v{i}" route="NS" depart="{i*2}"/>\n')
            f.write(f'<vehicle id="v{i+100}" route="EW" depart="{i*2}"/>\n')

        f.write("</routes>")



def run_simulation(ind):
    
    ns_straight, ns_left, ew_straight, ew_left = ind

   
    ns_straight = int(np.clip(ns_straight, MIN_G, MAX_G))
    ns_left     = int(np.clip(ns_left, MIN_G, MAX_G))
    ew_straight = int(np.clip(ew_straight, MIN_G, MAX_G))
    ew_left     = int(np.clip(ew_left, MIN_G, MAX_G))

   
    CYCLE = ns_straight + ns_left + ew_straight + ew_left + 4 * YELLOW
    if CYCLE < 60 or CYCLE > 180:
        return -9999

   
    if ns_left > ns_straight or ew_left > ew_straight:
        return -9999

   
    tripinfo_path = os.path.join(SIM_DIR, "tripinfo.xml")
    if os.path.exists(tripinfo_path):
        os.remove(tripinfo_path)

    
    with open(TLS_FILE, "w") as f:
        f.write(f"""<additional>
    <tlLogic id="C" type="static">

        <!-- NS STRAIGHT -->
        <phase duration="{ns_straight}" state="GGrrrrGGrrrrGGrrrrGGrrrr"/>
        <phase duration="{YELLOW}" state="yyrrrryyrrrryyrrrryyrrrr"/>

        <!-- NS LEFT -->
        <phase duration="{ns_left}" state="rrGGrrrrGGrrrrGGrrrrGGrr"/>
        <phase duration="{YELLOW}" state="rryyrrrryyrrrryyrrrryyrr"/>

        <!-- EW STRAIGHT -->
        <phase duration="{ew_straight}" state="rrrrGGrrrrGGrrrrGGrrrrGG"/>
        <phase duration="{YELLOW}" state="rrrryyrrrryyrrrryyrrrryy"/>

        <!-- EW LEFT -->
        <phase duration="{ew_left}" state="rrrrrrGGrrrrrrGGrrrrrrGG"/>
        <phase duration="{YELLOW}" state="rrrrrryyrrrrrryyrrrrrryy"/>

    </tlLogic>
</additional>""")

    
    with open(CFG_FILE, "w") as f:
        f.write("""<configuration>
    <input>
        <net-file value="net.net.xml"/>
        <route-files value="routes.rou.xml"/>
        <additional-files value="tls.add.xml"/>
    </input>
    <time>
        <begin value="0"/>
        <end value="300"/>
    </time>
    <output>
        <tripinfo-output value="tripinfo.xml"/>
    </output>
</configuration>""")

  
    result = subprocess.run(
        ["sumo", "-c", "sim.sumocfg", "--no-step-log"],
        cwd=SIM_DIR,
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        print(" SUMO Error:", result.stderr[:200])
        return -9999

    
    try:
        tree = ET.parse(tripinfo_path)
        root = tree.getroot()
        trips = root.findall("tripinfo")

        if not trips:
            return -9999

        total_duration = sum(float(t.attrib["duration"]) for t in trips)
        total_waiting  = sum(float(t.attrib["waitingTime"]) for t in trips)

        avg_duration = total_duration / len(trips)
        avg_waiting  = total_waiting / len(trips)

     
        return -(0.7 * avg_duration + 0.3 * avg_waiting)

    except Exception as e:
        print("Parse Error:", e)
        return -9999
def run_ga(density_factor):

    def random_individual():
        return [
            random.randint(20, 60),  # NS straight
            random.randint(5, 20),   # NS left
            random.randint(20, 60),  # EW straight
            random.randint(5, 20)    # EW left
        ]

    def tournament_selection(population, fitness, k=3):
        selected = random.sample(list(zip(population, fitness)), k)
        return max(selected, key=lambda x: x[1])[0]

    population = [random_individual() for _ in range(POP_SIZE)]
    best_global = None
    best_score = -1e9

    for gen in range(GENERATIONS):
        fitness = [run_simulation(ind) for ind in population]

        gen_best_idx = np.argmax(fitness)
        gen_best = population[gen_best_idx]
        gen_score = fitness[gen_best_idx]

        if gen_score > best_score:
            best_score = gen_score
            best_global = gen_best

        print(f" Gen {gen}: Best = {gen_best}, Score = {gen_score:.2f}")

        sorted_pop = [x for _, x in sorted(zip(fitness, population), reverse=True)]
        new_pop = sorted_pop[:2]

        while len(new_pop) < POP_SIZE:
            p1 = tournament_selection(population, fitness)
            p2 = tournament_selection(population, fitness)

            child = [(a + b)//2 for a, b in zip(p1, p2)]

          
            if random.random() < 0.6:
                idx = random.randint(0, 3)
                child[idx] += random.randint(-10, 10)

            new_pop.append(child)

        if gen % 2 == 0:
            new_pop[-1] = random_individual()

        population = new_pop

    print("\n GLOBAL BEST:", best_global, "Score:", best_score)
    return best_global




if __name__ == "__main__":

    print(" Starting Project...\n")

    build_network()
    generate_routes()

    print("\n Running YOLO Detection...\n")
    detections = detect_vehicles("test.jpg")
    density = compute_density(detections)

    print("Detected:", detections)
    print("Traffic Density:", density)

    density_factor = max(1, int(density // 5))

    if os.path.exists("best_policy.json"):
        print("\n Loading saved policy...\n")
        with open("best_policy.json", "r") as f:
            best = json.load(f)["best"]
    else:
        print("\n Running Genetic Algorithm...\n")
        best = run_ga(density_factor)

        with open("best_policy.json", "w") as f:
            json.dump({"best": best}, f)

        print(" Policy saved!")

    print("\n BEST POLICY:", best)

    baseline = run_simulation([30, 10,30,10])
    optimized = run_simulation(best)

    print("\n COMPARISON:")
    print("Baseline:", baseline)
    print("Optimized:", optimized)