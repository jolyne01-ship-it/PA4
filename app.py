import streamlit as st
import pandas as pd
from utils import analyze_reviews
import plotly.express as px

# ตั้งค่าหน้าเว็บ (Page Config)
st.set_page_config(
    page_title="ReviewInsight AI",
    page_icon="✨",
    layout="wide"
)

# ใส่ CSS เพื่อตกแต่งหน้าเว็บให้สวยงาม
st.markdown("""
<style>
    /* เปลี่ยนสีพื้นหลังส่วนหลัก */
    .main {
        background-color: #f8f9fa;
    }
    /* ตกแต่งปุ่มกด */
    .stButton>button {
        width: 100%;
        background-color: #4CAF50;
        color: white;
        border-radius: 8px;
        height: 3em;
        font-weight: bold;
        border: none;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        transition: all 0.3s ease;
    }
    /* เอฟเฟกต์ตอนเอาเมาส์ไปชี้ที่ปุ่ม */
    .stButton>button:hover {
        background-color: #45a049;
        box-shadow: 0 6px 8px rgba(0,0,0,0.15);
        transform: translateY(-2px);
    }
    /* ปรับฟอนต์หัวข้อ */
    h1 {
        color: #2c3e50;
        font-family: 'Helvetica Neue', sans-serif;
    }
    /* ตกแต่งกล่องตัวเลข (Metric) */
    .stMetric {
        background-color: white;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    .css-1d391kg {
        padding-top: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# ส่วนแถบด้านข้าง (Sidebar)
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/2040/2040946.png", width=100)
    st.title("ตั้งค่า (Settings)")
    
    # ช่องกรอก API Key
    api_key = st.text_input(
        "Gemini API Key",
        type="password",
        help="รับ Key ได้จาก Google AI Studio"
    )
    
    # ตัวเลือกโมเดล AI
    model_options = ["gemini-2.5-flash", "gemini-2.5-pro", "gemini-2.0-flash"]
    selected_model = st.selectbox(
        "เลือกโมเดล Gemini",
        model_options,
        index=0,
        help="Flash จะเร็วและประหยัดกว่า, Pro จะฉลาดกว่า"
    )
    
    st.markdown("---")
    st.markdown("### เกี่ยวกับ")
    st.markdown(
        "**ReviewInsight** ใช้ Google Gemini เพื่อวิเคราะห์ความคิดเห็นลูกค้า "
        "แยกแยะอารมณ์ และจับประเด็นสำคัญให้อัตโนมัติ"
    )

# ส่วนเนื้อหาหลัก (Main Content)
st.title("✨ ReviewInsight: ระบบวิเคราะห์ความคิดเห็นอัจฉริยะ")
st.markdown("อัปโหลดไฟล์รีวิวลูกค้า (CSV/Excel) แล้วให้ AI ช่วยวิเคราะห์ข้อมูลเชิงลึกให้คุณ")

# ส่วนอัปโหลดไฟล์
st.info("💡 รูปแบบไฟล์ที่รองรับ: ไฟล์ CSV หรือ Excel ที่มีคอลัมน์ `id` และ `comment`")
with st.expander("ดูตัวอย่างรูปแบบไฟล์"):
    st.markdown("""
    ไฟล์ของคุณควรมีหน้าตาประมาณนี้:
    | id | comment |
    | :--- | :--- |
    | 1 | อาหารอร่อยมาก บริการดี |
    | 2 | ส่งของช้าไปหน่อย แต่สินค้าคุณภาพดี |
    | 3 | ไม่ประทับใจเลย แพงเกินไป |
    """)
    
uploaded_file = st.file_uploader("เลือกไฟล์", type=['csv', 'xlsx'])

if uploaded_file:
    try:
        # อ่านไฟล์ตามนามสกุล
        if uploaded_file.name.endswith('.csv'):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)
            
        st.subheader("1. ตัวอย่างข้อมูล (Data Preview)")
        st.dataframe(df, use_container_width=True)
        
        # ปุ่มเริ่มวิเคราะห์
        if st.button("🚀 เริ่มวิเคราะห์รีวิว"):
            if not api_key:
                st.error("กรุณาใส่ Gemini API Key ที่แถบด้านซ้ายก่อนครับ!")
            else:
                with st.spinner("AI กำลังวิเคราะห์ข้อมูล... กรุณารอสักครู่"):
                    progress_bar = st.progress(0)
                    try:
                        # เรียกใช้ฟังก์ชันวิเคราะห์จาก utils.py
                        df_reviews = analyze_reviews(df, api_key, selected_model, progress_bar)
                        st.success("วิเคราะห์เสร็จสิ้น!")
                        
                        # แสดงตารางผลลัพธ์
                        st.subheader("📊 ผลการวิเคราะห์ (Review Analysis)")
                        st.dataframe(df_reviews, use_container_width=True)
                        
                        # ปุ่มดาวน์โหลดไฟล์ CSV
                        csv_reviews = df_reviews.to_csv(index=False).encode('utf-8')
                        st.download_button(
                            label="📥 ดาวน์โหลดผลลัพธ์ (CSV)",
                            data=csv_reviews,
                            file_name="review_analysis.csv",
                            mime="text/csv",
                        )
                        
                        # แสดงตัวเลขสรุป (Metrics)
                        st.divider()
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("จำนวนรีวิวทั้งหมด", len(df_reviews))
                        with col2:
                            if 'sentiment_score' in df_reviews.columns:
                                avg_score = df_reviews['sentiment_score'].mean()
                                st.metric("คะแนนความรู้สึกเฉลี่ย", f"{avg_score:.2f}")
                        with col3:
                            if 'has_issue' in df_reviews.columns:
                                issue_count = df_reviews['has_issue'].sum()
                                st.metric("รีวิวที่พบปัญหา", int(issue_count))
                        
                        # แสดงกราฟ (Charts)
                        st.divider()
                        st.subheader("📈 สรุปผลด้วยกราฟ")
                        
                        chart_col1, chart_col2 = st.columns(2)
                        
                        with chart_col1:
                            st.write("**สัดส่วนความรู้สึก (Sentiment)**")
                            if 'sentiment' in df_reviews.columns:
                                sentiment_counts = df_reviews['sentiment'].value_counts().reset_index()
                                sentiment_counts.columns = ['sentiment', 'count']
                                
                                # กราฟวงกลมแสดง Sentiment
                                fig1 = px.pie(sentiment_counts, values='count', names='sentiment', 
                                              color='sentiment',
                                              color_discrete_map={'positive':'#66c2a5', 'negative':'#fc8d62', 'neutral':'#8da0cb'})
                                st.plotly_chart(fig1, use_container_width=True)

                        with chart_col2:
                            st.write("**สัดส่วนหัวข้อหลัก (Main Topic)**")
                            if 'main_topic' in df_reviews.columns:
                                topic_counts = df_reviews['main_topic'].value_counts().reset_index()
                                topic_counts.columns = ['main_topic', 'count']
                                
                                # กราฟวงกลมแสดงหัวข้อ
                                fig2 = px.pie(topic_counts, values='count', names='main_topic')
                                st.plotly_chart(fig2, use_container_width=True)
                            
                    except Exception as e:
                        st.error(f"เกิดข้อผิดพลาดระหว่างการวิเคราะห์: {str(e)}")
                        
    except Exception as e:
        st.error(f"อ่านไฟล์ไม่ได้: {str(e)}")

else:
    # โหมดทดลองพิมพ์เอง (Manual Input Mode)
    st.subheader("หรือทดลองด้วยข้อความเดียว:")
    manual_id = st.text_input("รหัสรีวิว (Review ID)", value="999")
    manual_review = st.text_area("พิมพ์รีวิวที่นี่...", height=100)
    
    if st.button("วิเคราะห์รีวิวนี้"):
        if not api_key:
            st.error("กรุณาใส่ Gemini API Key ที่แถบด้านซ้ายก่อนครับ!")
        elif not manual_review:
            st.warning("กรุณาพิมพ์ข้อความรีวิวก่อนครับ")
        else:
            with st.spinner("กำลังวิเคราะห์..."):
                single_df = pd.DataFrame({'id': [manual_id], 'comment': [manual_review]})
                df_reviews = analyze_reviews(single_df, api_key, selected_model)
                st.write("### ผลลัพธ์")
                st.dataframe(df_reviews, use_container_width=True)


