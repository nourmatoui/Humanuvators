class HospitalSelector:
    def __init__(self, criticality_level):
        """
        criticality_level: 1 (Low) to 5 (Extreme/Life-threatening)
        Matches "cruciality of the case" requested by the citizen.
        """
        self.criticality = criticality_level
        # Weights adapt based on criticality [cite: 54]
        self.weights = self._set_weights()

    def _set_weights(self):
        if self.criticality >= 4:
            # For high criticality, speed and specialized care are everything
            return {"time": 0.6, "capability": 0.3, "availability": 0.1}
        else:
            # For low criticality, avoid overcrowding busy ERs
            return {"time": 0.3, "capability": 0.2, "availability": 0.5}

    def calculate_score(self, travel_time, has_specialty, er_occupancy):
        """
        Calculates score for one hospital.
        travel_time: minutes (from your A* routing engine)
        has_specialty: Boolean (e.g., does it have a Cardiology unit?)
        er_occupancy: 0.0 to 1.0 (Resource constraint [cite: 60])
        """
        
        # 1. Time Score: Inverse relationship (Lower time = Higher score)
        # Using a decay function to penalize long travel heavily
        time_score = 100 / (travel_time + 1) 
        
        # 2. Capability Score: Binary multiplier or bonus
        capability_score = 100 if has_specialty else 20
        
        # 3. Availability Score: Inverse of occupancy [cite: 51]
        availability_score = (1 - er_occupancy) * 100
        
        # Weighted Final Score [cite: 41]
        final_score = (
            (time_score * self.weights["time"]) +
            (capability_score * self.weights["capability"]) +
            (availability_score * self.weights["availability"])
        )
        
        return round(final_score, 2)

    def select_best_hospital(self, hospitals_data):
        """
        hospitals_data: List of dicts containing hospital stats
        """
        results = []
        for hospital in hospitals_data:
            score = self.calculate_score(
                hospital['travel_time'], 
                hospital['has_specialty'], 
                hospital['er_occupancy']
            )
            results.append({"name": hospital['name'], "score": score})
        
        # Sort by highest score [cite: 34]
        return sorted(results, key=lambda x: x['score'], reverse=True)
    # --- TEST BLOCK ---
if __name__ == "__main__":
    # 1. Citizen chooses high criticality (Level 5)
    selector = HospitalSelector(criticality_level=5)

    # 2. Simulated data for three nearby hospitals
    hospitals = [
        {
            "name": "City General", 
            "travel_time": 12,    # Fast
            "has_specialty": False, 
            "er_occupancy": 0.9    # Very crowded
        },
        {
            "name": "Specialized Trauma Center", 
            "travel_time": 18,    # Further away
            "has_specialty": True,  # Has the right equipment!
            "er_occupancy": 0.4    # Not crowded
        },
        {
            "name": "Community Clinic", 
            "travel_time": 8,     # Closest
            "has_specialty": False, 
            "er_occupancy": 0.2
        }
    ]

    # 3. Run the decision logic
    recommendations = selector.select_best_hospital(hospitals)

    print(f"--- Recommendations for Criticality Level {selector.criticality} ---")
    for rec in recommendations:
        print(f"Hospital: {rec['name']} | Suitability Score: {rec['score']}")