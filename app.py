import streamlit as st
import google.generativeai as genai
import os

# ページ設定
st.set_page_config(page_title="Ria-Pen", page_icon="✒️")

st.title("✒️ Ria-Pen (Beta)")
st.caption("慶應生のためのリアぺ生成アシスタント")

# APIキーの読み込み（セキュアな方法）
# Streamlit Cloudの「Secrets」からキーを取得します
try:
    genai.configure(api_key=st.secrets["GOOGLE_API_KEY"])
except:
    st.error("APIキーが設定されていません。")

# モデル設定
model = genai.GenerativeModel(
    model_name="gemini-1.5-pro",
    system_instruction="""
    あなたは「単位取得のために必要最低限の労力でリアクションペーパーを提出したい大学生」です。
    ユーザーがアップロードしたファイルやメモをもとに、指定された条件に従って文章を作成してください。
    【基本ルール】
    - ターゲット: 教授への提出用（丁寧語「です・ます」）
    - スタンス: 「授業はちゃんと聞いていた」ことが伝わるように、具体的なトピックを1〜2個拾う。
    - 禁止事項: 批判的な内容は書かない。
    """
)

# ファイルアップロード
uploaded_file = st.file_uploader("講義の音声/動画/画像をアップロード", type=["mp3", "wav", "m4a", "mp4", "jpg", "png"])
user_memo = st.text_area("補足メモ（任意）", placeholder="例：〇〇教授の授業。文字数は400字で。")

if st.button("リアぺを生成する"):
    if not uploaded_file and not user_memo:
        st.warning("ファイルかメモを入力してください。")
    else:
        with st.spinner("教授の言葉を解析中...（動画は時間がかかります）"):
            try:
                # プロンプトの組み立て
                prompt_parts = []
                
                if user_memo:
                    prompt_parts.append(f"ユーザー指示: {user_memo}")
                
                if uploaded_file:
                    # データをGeminiが読める形式に変換
                    file_data = {"mime_type": uploaded_file.type, "data": uploaded_file.getvalue()}
                    prompt_parts.append(file_data)
                    prompt_parts.append("この資料の内容を踏まえて、リアクションペーパーを書いてください。")

                # 生成実行
                response = model.generate_content(prompt_parts)
                
                st.subheader("生成結果")
                st.write(response.text)
                
            except Exception as e:
                st.error(f"エラーが発生しました: {e}")
