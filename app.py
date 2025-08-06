import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px

st.set_page_config(page_title="Zero Hunger AI Agent", layout="wide")
st.title(" AI Agent for Zero Hunger - SDG 2")

# Upload CSV
uploaded_file = st.file_uploader("Upload a CSV file with food production data", type=["csv"])

if uploaded_file:
    df = pd.read_csv(uploaded_file)
    st.subheader(" Uploaded Dataset")
    st.dataframe(df)

    # Basic checks
    expected_cols = {'Region', 'Crop', 'Year', 'Production_Tonnes', 'Population'}
    if not expected_cols.issubset(df.columns):
        st.error(f" CSV must contain these columns: {expected_cols}")
    else:
        # Compute per capita production
        df['Production_per_capita'] = df['Production_Tonnes'] / df['Population']

        # Set threshold (tons per person)
        threshold = st.slider("🔍 Set Risk Threshold (tons/person)", 0.05, 1.0, 0.25)

        # Flag at-risk regions
        df['At_Risk'] = df['Production_per_capita'] < threshold
        df['Suggested_Intervention'] = df['At_Risk'].apply(lambda x: "Send Aid" if x else "No Action")

        # Display results
        st.subheader(" Analysis Results")
        st.dataframe(df[['Region', 'Crop', 'Year', 'Production_Tonnes', 'Population', 
                         'Production_per_capita', 'At_Risk', 'Suggested_Intervention']])

        # Downloadable result
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button("📥 Download Results as CSV", data=csv, file_name="zero_hunger_analysis.csv", mime='text/csv')
        
        # Visualizations section
        st.subheader(" Visual Insights")

        # 1. Bar chart: Production per capita by region
        st.markdown("**🟦 Per Capita Food Production by Region**")
        fig1 = px.bar(df, x='Region', y='Production_per_capita', color='At_Risk',
                    color_discrete_map={True: 'red', False: 'green'},
                    title='Per Capita Production (Tons per Person)')
        st.plotly_chart(fig1, use_container_width=True)

        # 2. Pie chart: At Risk vs Not
        st.markdown("** Risk Distribution (Regions)**")
        risk_counts = df['At_Risk'].value_counts().rename({True: 'At Risk', False: 'Not At Risk'})
        fig2 = px.pie(names=risk_counts.index, values=risk_counts.values, 
                    title='Risk Proportion', color=risk_counts.index,
                    color_discrete_map={'At Risk': 'red', 'Not At Risk': 'green'})
        st.plotly_chart(fig2, use_container_width=True)

        # 3. Optional: Line chart for production over years (if dataset has multiple years)
        if df['Year'].nunique() > 1:
            st.markdown("** Production Over Years**")
            fig3 = px.line(df, x='Year', y='Production_Tonnes', color='Region', markers=True)
            st.plotly_chart(fig3, use_container_width=True)

else:
    st.info(" Upload a CSV to begin analysis.")

st.markdown("---")
st.markdown("Developed for **UN SDG 2: Zero Hunger** | Agent by team: The Blockheads")