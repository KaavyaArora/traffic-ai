import time
import json

from detection.yolo_detect import detect_vehicles
from detection.weighting import compute_density
from run import run_ga



def get_direction_density(image_paths):
    densities = []

    for path in image_paths:
        detections = detect_vehicles(path)
        density = compute_density(detections)

        print(f"{path} → {detections} → Density: {density}")
        densities.append(density)

    return densities 



def compute_phase_density(densities):
    north, south, east, west = densities

    ns = north + south
    ew = east + west

    return ns, ew




def compute_adaptive_split(ns, ew):
    total = ns + ew + 1  

    ns_ratio = ns / total
    ew_ratio = ew / total

    TOTAL_GREEN = 120  

    ns_time = int(ns_ratio * TOTAL_GREEN)
    ew_time = int(ew_ratio * TOTAL_GREEN)

   
    ns_straight = int(ns_time * 0.7)
    ns_left     = int(ns_time * 0.3)

    ew_straight = int(ew_time * 0.7)
    ew_left     = int(ew_time * 0.3)

    return [ns_straight, ns_left, ew_straight, ew_left]




def combine_ga_yolo(ga_best, adaptive_best):
    final = []

    for g, a in zip(ga_best, adaptive_best):
        
        final.append(int(0.5 * g + 0.5 * a))

    return final



def run_signal_cycle(best):
    ns_straight, ns_left, ew_straight, ew_left = best

    print("\n SIGNAL PLAN (4-PHASE)\n")

   
    print(f" NS STRAIGHT GREEN for {ns_straight} seconds")
    time.sleep(1)

    print(" YELLOW for 4 seconds")
    time.sleep(1)


    print(f"NS LEFT GREEN for {ns_left} seconds")
    time.sleep(1)

    print("YELLOW for 4 seconds")
    time.sleep(1)

    
    print(f"EW STRAIGHT GREEN for {ew_straight} seconds")
    time.sleep(1)

    print(" YELLOW for 4 seconds")
    time.sleep(1)

    
    print(f" EW LEFT GREEN for {ew_left} seconds")
    time.sleep(1)

    print(" YELLOW for 4 seconds")
    time.sleep(1)

    print("\n Cycle Complete\n")


def run_inference():

    while True:
      
        print("NEW TRAFFIC ANALYSIS")
       

        image_paths = [
            "north.jpg",
            "south.jpg",
            "east.jpg",
            "west.jpg"
        ]

     
        densities = get_direction_density(image_paths)

       
        ns, ew = compute_phase_density(densities)

        print(f"\n NS Density: {ns}")
        print(f" EW Density: {ew}")

       
        density_factor = int((ns + ew) // 10)
        ga_best = run_ga(density_factor)

        print("\n GA POLICY:", ga_best)

     
        adaptive_best = compute_adaptive_split(ns, ew)

        print(" YOLO ADAPTIVE:", adaptive_best)

       
        final_best = combine_ga_yolo(ga_best, adaptive_best)

        print(" FINAL HYBRID POLICY:", final_best)

        
        with open("best_policy.json", "w") as f:
            json.dump({"best": final_best}, f)

        print(" Policy saved")

       
        run_signal_cycle(final_best)

        print("Taking new input...\n")

        time.sleep(2)




if __name__ == "__main__":
    run_inference()