class HospitalSelector:
    def __init__(self, criticality_level):
        self.criticality = criticality_level
        self.weights = self._set_weights()

    def _set_weights(self):
        if self.criticality >= 4:
            return {"time": 0.6, "capability": 0.3, "availability": 0.1}
        else:
            return {"time": 0.3, "capability": 0.2, "availability": 0.5}

    def calculate_score(self, travel_time, has_specialty, er_occupancy):
        time_score = 100 / (travel_time + 1)
        capability_score = 100 if has_specialty else 20
        availability_score = (1 - er_occupancy) * 100
        
        final_score = (
            (time_score * self.weights["time"]) +
            (capability_score * self.weights["capability"]) +
            (availability_score * self.weights["availability"])
        )
        return round(final_score, 2)

    def select_best_hospital(self, hospitals_data):
        results = []
        for hospital in hospitals_data:
            score = self.calculate_score(
                hospital['travel_time'],
                hospital['has_specialty'],
                hospital['er_occupancy']
            )
            results.append({"name": hospital['name'], "score": score})
        return sorted(results, key=lambda x: x['score'], reverse=True)

if __name__ == "__main__":
    selector = HospitalSelector(criticality_level=5)

    hospitals = [
        {"name": "City General",            "travel_time": 12, "has_specialty": False, "er_occupancy": 0.9},
        {"name": "Specialized Trauma Center","travel_time": 18, "has_specialty": True,  "er_occupancy": 0.4},
        {"name": "Community Clinic",         "travel_time": 8,  "has_specialty": False, "er_occupancy": 0.2},
    ]

    recommendations = selector.select_best_hospital(hospitals)

    print(f"--- Recommendations for Criticality Level {selector.criticality} ---")
    for rec in recommendations:
        print(f"Hospital: {rec['name']} | Suitability Score: {rec['score']}")