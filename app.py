import streamlit as st
import pandas as pd
import plotly.express as px

# 1. ตั้งค่าหน้าเพจ
st.set_page_config(page_title="Traffic Dashboard", layout="wide")
st.title("🚗 Interactive Dashboard: การจัดสรรการเดินทางเพื่อลดความแออัด")
st.markdown("วิเคราะห์ข้อมูลปริมาณการจราจรเพื่อหาแนวทางลดความแออัดในช่วงเวลาเร่งด่วน")

# 2. นำเข้าข้อมูล
@st.cache_data
def load_data():
    # โหลดไฟล์ข้อมูลที่ผ่านการทำ Cleansing แล้ว
    df = pd.read_csv('Cleaned_Traffic_Dashboard.csv')
    return df

df = load_data()

# 3. สร้างแถบด้านข้าง (Sidebar) สำหรับเป็น Interactive Filters ให้ผู้ใช้กดเลือกได้
st.sidebar.header("🔍 ตัวกรองข้อมูล (Filters)")

# ตัวกรองสภาพอากาศ
weather_options = df['weather_main'].unique()
selected_weather = st.sidebar.multiselect("เลือกสภาพอากาศ:", weather_options, default=weather_options)

# ตัวกรองวันในสัปดาห์ (0=จันทร์, 6=อาทิตย์)
day_options = sorted(df['day_of_week'].unique())
selected_day = st.sidebar.multiselect("เลือกวันในสัปดาห์ (0-6):", day_options, default=day_options)

# กรองข้อมูลตามที่ผู้ใช้เลือก
filtered_df = df[(df['weather_main'].isin(selected_weather)) & (df['day_of_week'].isin(selected_day))]

# 4. แสดงข้อมูลสรุปเบื้องต้น (Metrics)
st.markdown("---")
st.subheader("📊 สรุปข้อมูลตามตัวกรองที่เลือก")
col1, col2, col3 = st.columns(3)
col1.metric("จำนวนข้อมูล (ชั่วโมง)", f"{len(filtered_df):,}")
col2.metric("ปริมาณรถเฉลี่ย", f"{filtered_df['traffic_volume'].mean():.0f} คัน/ชม.")
col3.metric("อุณหภูมิเฉลี่ย", f"{filtered_df['temp'].mean():.2f} K")
st.markdown("---")

# 5. สร้างกราฟ Interactive ด้วย Plotly
col_chart1, col_chart2 = st.columns(2)

with col_chart1:
    # กราฟที่ 1: ปริมาณรถเฉลี่ยในแต่ละชั่วโมง (หาช่วงเวลาเร่งด่วน)
    hourly_traffic = filtered_df.groupby('hour')['traffic_volume'].mean().reset_index()
    fig1 = px.line(hourly_traffic, x='hour', y='traffic_volume', markers=True, 
                   title='ปริมาณการจราจรเฉลี่ยในแต่ละชั่วโมง (Rush Hour Analysis)',
                   labels={'hour': 'ชั่วโมงของวัน', 'traffic_volume': 'ปริมาณรถเฉลี่ย'})
    st.plotly_chart(fig1, use_container_width=True)

with col_chart2:
    # กราฟที่ 2: เปรียบเทียบวันหยุด vs วันธรรมดา
    weekend_traffic = filtered_df.groupby('is_weekend')['traffic_volume'].mean().reset_index()
    weekend_traffic['is_weekend'] = weekend_traffic['is_weekend'].map({0: 'วันธรรมดา', 1: 'วันหยุดสุดสัปดาห์'})
    fig2 = px.bar(weekend_traffic, x='is_weekend', y='traffic_volume', color='is_weekend',
                  title='เปรียบเทียบปริมาณรถ: วันธรรมดา vs วันหยุด',
                  labels={'is_weekend': 'ประเภทของวัน', 'traffic_volume': 'ปริมาณรถเฉลี่ย'})
    st.plotly_chart(fig2, use_container_width=True)

# กราฟที่ 3: Scatter Plot ความสัมพันธ์สภาพอากาศกับปริมาณรถ
# กรองอุณหภูมิที่ 0 K ออกเพื่อความสวยงาม
valid_temp_df = filtered_df[filtered_df['temp'] > 0]
fig3 = px.scatter(valid_temp_df, x='temp', y='traffic_volume', color='weather_main', opacity=0.5,
                  title='ความสัมพันธ์ระหว่างอุณหภูมิ, สภาพอากาศ และปริมาณการจราจร',
                  labels={'temp': 'อุณหภูมิ (Kelvin)', 'traffic_volume': 'ปริมาณรถ'})
st.plotly_chart(fig3, use_container_width=True)

st.caption("พัฒนาโดย: กลุ่มของคุณ (นายดรณ์ แก้วไทย,นายพชร แสงแก้ว,นายพสธร รักทรัพย์) | วิทยาศาสตร์ข้อมูล (Data Science)")