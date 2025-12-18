import streamlit as st
from life_events import LifeEventCalculator
from ai_utils import get_ai_response

@st.cache_data
def calculate_event_details(event_type, parameters, timeline_months):
    calculator = LifeEventCalculator()
    estimated_cost = calculator.calculate_event_cost(event_type.lower(), parameters)
    monthly_savings = estimated_cost / timeline_months
    
    current_finances = {
        'income': st.session_state.get('monthly_income', 50000),
        'expenses': st.session_state.get('total_expenses', 30000),
        'savings': st.session_state.get('current_savings', 20000)
    }
    
    event_data = {
        'type': event_type,
        'target_amount': estimated_cost,
        'timeline_months': timeline_months,
        'monthly_savings_required': monthly_savings
    }
    
    recommendations = generate_event_recommendations(event_data, current_finances)
    
    return {
        'estimated_cost': estimated_cost,
        'monthly_savings': monthly_savings,
        'recommendations': recommendations
    }

def generate_event_recommendations(event_data, current_finances):
    # Prepare the context for the AI
    context = f"""
    Current monthly income: ₹{current_finances['income']}
    Current monthly expenses: ₹{current_finances['expenses']}
    Current savings: ₹{current_finances['savings']}
    
    Planned event: {event_data['type']}
    Target amount: ₹{event_data['target_amount']}
    Timeline: {event_data['timeline_months']} months
    Required monthly savings: ₹{event_data['monthly_savings_required']}
    """
    
    # Use the existing get_ai_response function
    question = "Based on the current financial situation and the planned life event, what specific adjustments should be made to the budget? Please provide practical recommendations for reaching the savings goal."
    
    recommendations = get_ai_response(question, context)
    return recommendations

def life_event_planning_section():
    st.title("🎯 Life Event Planning")
    
    # Initialize session state for parameters if not exists
    if 'event_parameters' not in st.session_state:
        st.session_state.event_parameters = {}
    
    # Create a form to prevent automatic updates
    with st.form("life_event_form"):
        # Event Selection
        event_type = st.selectbox(
            "Select Life Event",
            ["Wedding", "Education", "Home Purchase"],
            key="event_type"
        )
        
        # Dynamic Parameters based on event type
        parameters = {}
        if event_type == "Wedding":
            col1, col2 = st.columns(2)
            with col1:
                parameters['guest_count'] = st.number_input(
                    "Number of Guests", 
                    50, 1000, 
                    value=st.session_state.event_parameters.get('guest_count', 100),
                    key="guest_count"
                )
                parameters['venue_type'] = st.selectbox(
                    "Venue Type", 
                    ["Budget", "Premium", "Luxury"],
                    index=["Budget", "Premium", "Luxury"].index(
                        st.session_state.event_parameters.get('venue_type', "Premium")
                    ),
                    key="venue_type"
                )
            with col2:
                parameters['season'] = st.selectbox(
                    "Season", 
                    ["Peak", "Off-peak"],
                    index=["Peak", "Off-peak"].index(
                        st.session_state.event_parameters.get('season', "Peak")
                    ),
                    key="season"
                )
                parameters['city_tier'] = st.selectbox(
                    "City Tier", 
                    ["Tier 1", "Tier 2", "Tier 3"],
                    index=["Tier 1", "Tier 2", "Tier 3"].index(
                        st.session_state.event_parameters.get('city_tier', "Tier 2")
                    ),
                    key="city_tier"
                )
        
        elif event_type == "Education":
            col1, col2 = st.columns(2)
            with col1:
                parameters['course_type'] = st.selectbox(
                    "Course Type", 
                    ["Engineering", "Medical", "Business", "Arts"],
                    index=["Engineering", "Medical", "Business", "Arts"].index(
                        st.session_state.event_parameters.get('course_type', "Engineering")
                    ),
                    key="course_type"
                )
                parameters['institution_type'] = st.selectbox(
                    "Institution Type", 
                    ["Public", "Private", "International"],
                    index=["Public", "Private", "International"].index(
                        st.session_state.event_parameters.get('institution_type', "Private")
                    ),
                    key="institution_type"
                )
            with col2:
                parameters['location'] = st.selectbox(
                    "Location", 
                    ["Domestic", "International"],
                    index=["Domestic", "International"].index(
                        st.session_state.event_parameters.get('location', "Domestic")
                    ),
                    key="location"
                )
                parameters['duration'] = st.number_input(
                    "Duration (years)", 
                    1, 8, 
                    value=st.session_state.event_parameters.get('duration', 4),
                    key="duration"
                )
        
        elif event_type == "Home Purchase":
            col1, col2 = st.columns(2)
            with col1:
                parameters['city_tier'] = st.selectbox(
                    "City Tier", 
                    ["Tier 1", "Tier 2", "Tier 3"],
                    index=["Tier 1", "Tier 2", "Tier 3"].index(
                        st.session_state.event_parameters.get('city_tier', "Tier 2")
                    ),
                    key="home_city_tier"
                )
                parameters['size'] = st.number_input(
                    "Size (sq ft)", 
                    500, 5000, 
                    value=st.session_state.event_parameters.get('size', 1000),
                    key="size"
                )
            with col2:
                parameters['property_type'] = st.selectbox(
                    "Property Type", 
                    ["Apartment", "Independent House", "Plot"],
                    index=["Apartment", "Independent House", "Plot"].index(
                        st.session_state.event_parameters.get('property_type', "Apartment")
                    ),
                    key="property_type"
                )
        
        # Timeline input
        timeline_months = st.number_input(
            "Timeline (months)", 
            12, 240, 
            value=st.session_state.event_parameters.get('timeline_months', 36),
            key="timeline_months"
        )
        
        # Submit button
        submitted = st.form_submit_button("Calculate and Update")
        
        if submitted:
            # Update session state with current parameters
            st.session_state.event_parameters.update(parameters)
            st.session_state.event_parameters['timeline_months'] = timeline_months
            
            # Calculate and cache results
            results = calculate_event_details(event_type, parameters, timeline_months)
            
            # Store results in session state
            st.session_state.event_results = results
    
    # Display results outside the form
    if 'event_results' in st.session_state and st.session_state.event_results:
        st.subheader("Financial Summary")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Estimated Cost", f"₹{st.session_state.event_results['estimated_cost']:,.2f}")
        with col2:
            st.metric("Timeline", f"{st.session_state.event_parameters['timeline_months']} months")
        with col3:
            st.metric("Required Monthly Savings", 
                     f"₹{st.session_state.event_results['monthly_savings']:,.2f}")
        
        st.subheader("💡 Smart Recommendations")
        st.write(st.session_state.event_results['recommendations']) 