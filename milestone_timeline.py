import streamlit as st
import plotly.figure_factory as ff
import datetime

def create_milestone_timeline(milestones):
    # Convert milestones to Plotly timeline format
    df = []
    colors = []
    
    for milestone in milestones:
        df.append(dict(
            Task=milestone['name'],
            Start=milestone['start_date'],
            Finish=milestone['target_date'],
            Resource=milestone['category']
        ))
        colors.append(milestone['color'])
    
    fig = ff.create_gantt(
        df,
        colors=colors,
        index_col='Resource',
        show_colorbar=True,
        group_tasks=True,
        showgrid_x=True,
        showgrid_y=True
    )
    
    # Customize layout
    fig.update_layout(
        title='Your Financial Journey Timeline',
        height=400,
        font=dict(size=10)
    )
    
    return fig

def milestone_timeline_section():
    st.subheader("🎯 Life Milestone Timeline")
    
    # Add new milestone
    with st.expander("Add New Milestone"):
        col1, col2 = st.columns(2)
        with col1:
            milestone_name = st.text_input("Milestone Name")
            milestone_category = st.selectbox(
                "Category",
                ["Wedding", "Education", "Home Purchase", "Other"]
            )
        with col2:
            start_date = st.date_input("Start Date")
            target_date = st.date_input("Target Date")
        
        if st.button("Add Milestone"):
            # Save milestone to session state
            new_milestone = {
                'name': milestone_name,
                'category': milestone_category,
                'start_date': start_date,
                'target_date': target_date,
                'color': '#7B61FF'  # You can assign different colors per category
            }
            if 'milestones' not in st.session_state:
                st.session_state.milestones = []
            st.session_state.milestones.append(new_milestone)
            st.success("Milestone added successfully!")
    
    # Display timeline
    if 'milestones' in st.session_state and st.session_state.milestones:
        timeline_fig = create_milestone_timeline(st.session_state.milestones)
        st.plotly_chart(timeline_fig, use_container_width=True)
        
        # Display milestone details
        st.subheader("Milestone Details")
        for idx, milestone in enumerate(st.session_state.milestones):
            with st.expander(f"{milestone['name']} - {milestone['category']}"):
                st.write(f"Start Date: {milestone['start_date']}")
                st.write(f"Target Date: {milestone['target_date']}")
                if st.button(f"Delete {milestone['name']}", key=f"delete_{idx}"):
                    st.session_state.milestones.pop(idx)
                    st.experimental_rerun()
    else:
        st.info("No milestones added yet. Add your first milestone to see the timeline!") 