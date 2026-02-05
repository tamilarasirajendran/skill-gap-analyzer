import streamlit as st
import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from evaluation import SkillEvaluator
from recommendations import get_recommendations, generate_roadmap
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="🎯 AI Skill Gap Analyzer",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better UI
st.markdown("""
<style>
    .main-header {font-size: 3rem; color: #1f77b4; text-align: center;}
    .skill-card {background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                 padding: 2rem; border-radius: 15px; color: white; text-align: center;}
    .gap-high {background: linear-gradient(135deg, #ff6b6b, #ee5a52); color: white;}
    .gap-medium {background: linear-gradient(135deg, #feca57, #ff9ff3); color: white;}
    .strength {background: linear-gradient(135deg, #00b894, #00cec9); color: white;}
    .metric-card {padding: 1rem; border-radius: 10px;}
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def init_app():
    """Initialize skill evaluator"""
    return SkillEvaluator()

def main():
    # Header
    st.markdown('<h1 class="main-header">🎯 AI Skill Gap Analyzer</h1>', unsafe_allow_html=True)
    st.markdown('<p style="text-align: center; color: #666;">Assess your skills • Identify gaps • Get personalized roadmap</p>', unsafe_allow_html=True)
    st.markdown("---")
    
    # Initialize session state
    if 'evaluator' not in st.session_state:
        st.session_state.evaluator = init_app()
    if 'scores' not in st.session_state:
        st.session_state.scores = {}
    if 'step' not in st.session_state:
        st.session_state.step = 0
    if 'role' not in st.session_state:
        st.session_state.role = None
    if 'assessment_complete' not in st.session_state:
        st.session_state.assessment_complete = False
    
    # Sidebar - Role Selection & Controls
    with st.sidebar:
        st.header("⚙️ Assessment Settings")
        role_options = list(st.session_state.evaluator.roles_data.keys())
        selected_role = st.selectbox("🎯 Select Target Role:", role_options, key="role_select")
        
        st.markdown("---")
        if st.button("🚀 Start New Assessment", type="primary", use_container_width=True):
            st.session_state.role = selected_role
            st.session_state.scores = {}
            st.session_state.step = 0
            st.session_state.assessment_complete = False
            st.rerun()
        
        if st.session_state.scores:
            st.markdown("---")
            st.metric("Skills Assessed", len(st.session_state.scores))
    
    # Main Content Area
    if st.session_state.role:
        role_data = st.session_state.evaluator.roles_data[st.session_state.role]
        all_skills = role_data['core_skills'] + role_data.get('advanced_skills', [])
        
        if not st.session_state.assessment_complete:
            # ASSESSMENT FLOW
            st.markdown("---")
            
            # Progress Header
            col1, col2, col3 = st.columns([1, 4, 1])
            with col2:
                progress = st.session_state.step / len(all_skills)
                st.progress(progress)
                st.markdown(f"""
                    <div class="skill-card">
                        <h3>Step {st.session_state.step + 1} of {len(all_skills)}</h3>
                        <h2>{all_skills[st.session_state.step]}</h2>
                        <p>{'Core' if all_skills[st.session_state.step] in role_data['core_skills'] else 'Advanced'}</p>
                    </div>
                """, unsafe_allow_html=True)
            
            # Question & Response
            st.subheader("❓ Assessment Question:")
            questions = role_data['questions'].get(all_skills[st.session_state.step], 
                                                 ["Tell me about your experience with this skill"])
            st.info(questions[0])
            
            st.subheader("💬 Your Response:")
            response = st.text_area("", 
                                  key=f"response_{st.session_state.step}", 
                                  height=120,
                                  help="Be specific about your projects and experience")
            
            # Action buttons
            col1, col2 = st.columns([3, 1])
            with col1:
                if st.button("✅ Evaluate & Continue", type="primary", use_container_width=True):
                    if response.strip():
                        with st.spinner("🤖 AI is evaluating your response..."):
                            score_data = st.session_state.evaluator.evaluate_response(
                                all_skills[st.session_state.step], 
                                response, 
                                st.session_state.role
                            )
                            st.session_state.scores[all_skills[st.session_state.step]] = score_data
                            st.session_state.step += 1
                            
                            if st.session_state.step >= len(all_skills):
                                st.session_state.assessment_complete = True
                            st.rerun()
            
            # Live Progress Chart
            if st.session_state.scores:
                st.subheader("📊 Real-time Progress")
                df_progress = pd.DataFrame([
                    {'Skill': k, 'Score': v['score']}
                    for k, v in st.session_state.scores.items()
                ])
                fig = px.bar(df_progress, x='Skill', y='Score', 
                           range_y=[0, 10],
                           title="Your Skill Scores So Far",
                           color='Score',
                           color_continuous_scale='RdYlGn')
                st.plotly_chart(fig, use_container_width=True)
        
        else:
            # RESULTS DASHBOARD
            render_results(st.session_state.role, st.session_state.scores)
    else:
        # Welcome screen
        st.info("👈 Select a role from sidebar and click 'Start New Assessment'")

def render_results(role: str, scores: dict):
    """Render comprehensive results dashboard"""
    st.markdown("---")
    st.markdown('<h2 style="color: #10ac84; text-align: center;">🎉 Assessment Complete!</h2>', unsafe_allow_html=True)
    
    # 1. Summary Metrics
    total_skills = len(scores)
    strengths = sum(1 for v in scores.values() if v['score'] >= 7)
    gaps = sum(1 for v in scores.values() if v['score'] < 5)
    
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Skills", total_skills)
    col2.metric("Strengths", strengths, delta=f"{strengths/total_skills*100:.0f}%")
    col3.metric("Priority Gaps", gaps, delta=f"-{gaps/total_skills*100:.0f}%")
    col4.metric("Readiness", f"{(strengths/total_skills*100):.0f}%", "Target: 80%")
    
    # 2. Detailed Skill Report
    st.subheader("📋 Complete Skill Analysis")
    df_scores = pd.DataFrame([
        {
            'Skill': skill, 
            'Score': f"{data['score']}/10",
            'Level': data['level'].title(),
            'Status': "🟢 Strength" if data['score'] >= 7 else "🟡 Practice" if data['score'] >= 5 else "🔴 Priority",
            'Feedback': data['feedback']
        }
        for skill, data in scores.items()
    ])
    
    st.dataframe(df_scores, use_container_width=True)
    
    # 3. Strengths vs Gaps
    strengths = {k: v for k, v in scores.items() if v['score'] >= 7}
    gaps = {k: v for k, v in scores.items() if v['score'] < 5}
    
    col1, col2 = st.columns(2)
    with col1:
        st.success("✅ **Your Strengths**")
        for skill, data in strengths.items():
            st.metric(skill, f"{data['score']}/10", "Portfolio Ready")
    
    with col2:
        st.error("🔥 **Priority Learning Areas**")
        for skill, data in gaps.items():
            st.metric(skill, f"{data['score']}/10", "Learn Now!")
    
    # 4. Personalized Recommendations
    st.subheader("📚 Learning Recommendations")
    for skill, data in gaps.items():
        with st.expander(f"🎯 {skill} Improvement Plan ({data['score']}/10)"):
            recos = get_recommendations(skill, data['score'])
            for i, reco in enumerate(recos, 1):
                st.write(f"**Step {i}:** {reco}")
    
    # 5. Visualizations
    st.subheader("📈 Skill Profile")
    
    # Radar Chart
    categories = list(scores.keys())
    values = [scores[skill]['score'] for skill in categories]
    ideal_scores = [10] * len(categories)
    
    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=values, theta=categories, fill='toself', name='Your Skills',
        line_color='royalblue'
    ))
    fig.add_trace(go.Scatterpolar(
        r=ideal_scores, theta=categories, fill='toself', name='Target Level',
        line_color='lightgray', opacity=0.3
    ))
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 10])),
        showlegend=True,
        title="Your Skills vs Target (10/10)"
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # 6. Action Items
    st.subheader("✅ Next Steps")
    st.markdown(generate_roadmap(gaps))
    
    # 7. Export Options
    col1, col2 = st.columns(2)
    with col1:
        csv = df_scores.to_csv(index=False)
        st.download_button(
            "💾 Download CSV Report",
            csv,
            f"skill_gap_report_{role}_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
            "text/csv"
        )
    with col2:
        st.info("👈 **Share this page** - Bookmark for progress tracking!")

if __name__ == "__main__":
    main()
