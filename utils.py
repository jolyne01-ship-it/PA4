import google.generativeai as genai
import pandas as pd
import json
import time

# ฟังก์ชันสำหรับยิง API ไปหา Gemini
def ask_gemini(reviews, model):
    # แปลงข้อมูลเป็น json string เพื่อส่งให้ AI
    reviews_text = json.dumps(reviews, ensure_ascii=False)
    
    # คำสั่ง prompt
    prompt = f"""
    ช่วยวิเคราะห์รีวิวลูกค้าเหล่านี้ให้หน่อย:
    {reviews_text}

    โดยให้ตอบกลับมาเป็น JSON Array เท่านั้น ห้ามมีคำอธิบายอื่น
    ในแต่ละรีวิวขอข้อมูลตามนี้:
    1. id: รหัสเดิม
    2. comment: ข้อความเดิม
    3. sentiment: ให้ตอบว่า "positive", "negative", หรือ "neutral"
    4. sentiment_score: คะแนน 0-1
    5. main_topic: หัวข้อหลัก (delivery, product_quality, service, price, packaging, other)
    6. has_issue: มีปัญหาหรือไม่ (true/false)

    ตัวอย่าง format:
    [
        {{
            "id": "1",
            "comment": "ดีมาก",
            "sentiment": "positive",
            "sentiment_score": 0.9,
            "main_topic": "product_quality",
            "has_issue": false
        }}
    ]
    """
    
    try:
        # ส่ง prompt ไปถาม
        response = model.generate_content(prompt)
        text = response.text.strip()
        
        # ลบ markdown json ออกถ้ามี
        if text.startswith("```json"):
            text = text.replace("```json", "").replace("```", "")
            
        return json.loads(text)
    except:
        print("Error analyzing batch")
        return []

def analyze_reviews(df, api_key, model_name='gemini-2.5-flash', progress_bar=None):
    # ตั้งค่า API Key
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(model_name)
    
    # เช็คชื่อคอลัมน์ ถ้าไม่มี id หรือ comment ให้ลองหาดู
    if 'id' not in df.columns:
        df['id'] = df.index # ถ้าไม่มี id ให้ใช้เลขบรรทัดแทน
        
    # หาคอลัมน์ที่เป็น comment
    comment_col = 'comment'
    if 'comment' not in df.columns:
        for col in df.columns:
            if 'comment' in col.lower() or 'review' in col.lower():
                comment_col = col
                break
    
    # เปลี่ยนชื่อให้ใช้ง่ายๆ
    df = df.rename(columns={comment_col: 'comment'})
    
    # แปลง dataframe เป็น list ของ dict เพื่อเตรียมส่ง
    data = df[['id', 'comment']].to_dict('records')
    
    # แบ่งข้อมูลเป็นกลุ่มๆ ละ 10 อัน (Batch processing)
    batch_size = 10
    all_results = []
    
    total = len(data)
    
    for i in range(0, total, batch_size):
        batch = data[i : i + batch_size]
        
        # ส่งไปให้ AI ช่วยวิเคราะห์
        results = ask_gemini(batch, model)
        
        # ถ้าได้ผลลัพธ์ก็เก็บลง list
        if len(results) > 0:
            all_results.extend(results)
        else:
            # ถ้า error ก็ใส่ข้อมูลว่างๆ ไปก่อน
            for item in batch:
                item['sentiment'] = 'error'
                all_results.append(item)
        
        # อัพเดท progress bar
        if progress_bar:
            current_progress = (i + batch_size) / total
            if current_progress > 1:
                current_progress = 1
            progress_bar.progress(current_progress)
            
        # รอแปปนึงกันโดนบล็อก
        time.sleep(1)

    # แปลงกลับเป็น DataFrame
    result_df = pd.DataFrame(all_results)
    
    return result_df
