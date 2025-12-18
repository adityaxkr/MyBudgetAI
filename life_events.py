class LifeEventCalculator:
    def __init__(self):
        self.event_parameters = {
            'wedding': {
                'base_cost': 1000000,  # Base cost in INR
                'factors': ['guest_count', 'venue_type', 'season', 'city_tier'],
                'timeline_months': 12
            },
            'education': {
                'base_cost': 800000,  # Per year
                'factors': ['course_type', 'institution_type', 'location', 'duration'],
                'timeline_months': 48
            },
            'home_purchase': {
                'base_cost': 5000000,
                'factors': ['location', 'size', 'property_type'],
                'timeline_months': 240  # 20 years typical mortgage
            }
        }

    def _get_venue_multiplier(self, venue_type):
        multipliers = {
            'Budget': 0.7,
            'Premium': 1.0,
            'Luxury': 1.5
        }
        return multipliers.get(venue_type, 1.0)

    def _get_season_multiplier(self, season):
        multipliers = {
            'Peak': 1.2,
            'Off-peak': 0.8
        }
        return multipliers.get(season, 1.0)

    def _get_city_multiplier(self, city_tier):
        multipliers = {
            'Tier 1': 1.3,
            'Tier 2': 1.0,
            'Tier 3': 0.8
        }
        return multipliers.get(city_tier, 1.0)

    def calculate_event_cost(self, event_type, parameters):
        base_cost = self.event_parameters[event_type]['base_cost']
        
        if event_type == 'wedding':
            cost = base_cost * (
                parameters.get('guest_count', 100) / 100 * 
                self._get_venue_multiplier(parameters.get('venue_type')) *
                self._get_season_multiplier(parameters.get('season')) *
                self._get_city_multiplier(parameters.get('city_tier'))
            )
        elif event_type == 'education':
            cost = base_cost * parameters.get('duration', 4)  # 4 years default
        elif event_type == 'home_purchase':
            cost = base_cost * (
                self._get_city_multiplier(parameters.get('city_tier')) *
                (parameters.get('size', 1000) / 1000)  # Size in sq ft
            )
        
        return cost

    def generate_savings_plan(self, event_type, target_amount, timeline_months):
        monthly_savings = target_amount / timeline_months
        return {
            'monthly_savings_required': monthly_savings,
            'timeline_months': timeline_months,
            'total_amount': target_amount
        } 