def get_recommendations(skill: str, score: int) -> list:
    """Generate personalized learning recommendations - SAFE VERSION"""
    recommendations = {
        "Python": {
            0: ["freeCodeCamp Python course", "Python.org tutorial", "100 Days of Code challenge"],
            3: ["Pandas 10 Minutes to Pandas", "Kaggle Learn Python", "Automate the Boring Stuff"],
            6: ["Build Streamlit dashboard", "FastAPI REST API", "Data analysis projects"],
            9: ["Advanced Python design patterns", "Async Python", "Contribute to open source"]
        },
        "SQL": {
            0: ["W3Schools SQL Tutorial", "SQLZoo interactive exercises", "Mode Analytics SQL"],
            3: ["LeetCode SQL 50", "HackerRank SQL", "SQLite practice database"],
            6: ["Advanced Window Functions", "Database design", "PostgreSQL tutorial"],
            9: ["SQL optimization", "NoSQL comparison", "Data warehouse design"]
        },
        "PowerBI": {
            0: ["Microsoft Power BI Guided Learning", "PowerBI YouTube channel"],
            3: ["Build sales dashboard project", "DAX basics tutorial"],
            6: ["Advanced DAX formulas", "PowerBI Service", "Data modeling"],
            9: ["PowerBI Embedded", "Gateway setup", "Enterprise dashboards"]
        },
        "Excel": {
            0: ["Excel Easy tutorial", "ExcelJet functions"],
            3: ["Pivot tables masterclass", "Power Query basics"],
            6: ["Advanced formulas", "VBA macros", "Dashboard creation"],
            9: ["Power Pivot", "Dynamic arrays", "Excel automation"]
        }
    }
    
    # SAFE ACCESS - FIXED!
    skill_recos = recommendations.get(skill, {0: ["Practice hands-on projects"]})
    
    # Map score to nearest available key (0, 3, 6, 9)
    score_key = min([0, 3, 6, 9], key=lambda x: abs(x-score))
    
    # SAFE dictionary access with .get()
    return skill_recos.get(score_key, ["Practice hands-on projects"])

def generate_roadmap(gaps: dict) -> str:
    """Generate 30-day learning roadmap - FIXED SAFE VERSION"""
    if not gaps:
        return "🗺️ **No priority gaps! You're ready for interviews!** 🎉"
    
    roadmap = "🗺️ **30-DAY LEARNING ROADMAP**\n\n"
    gap_list = list(gaps.keys())[:4]  # Take top 4 gaps
    
    weeks = [
        f"**Week 1:** {gap_list[0] if gap_list else 'Review all skills'} - Complete tutorials + basic exercises",
        f"**Week 2:** {gap_list[1] if len(gap_list) > 1 else 'Review Week 1'} - Build first project", 
        "**Week 3:** Integration - Combine skills in real project",
        "**Week 4:** Portfolio - Deploy project + document learnings"
    ]
    return roadmap + "\n".join(weeks)
